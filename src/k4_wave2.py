"""Wave 2 families: hand ciphers that were plausible for Sanborn and Scheidt in 1989–1990.

Every test is crib-constrained. A family is eliminated only when no key in the
family reproduces all 24 confirmed plaintext letters. A survivor is decrypted
as far as the key determines and scored. It is not a solution unless the full
97-letter string is English outside the cribs and beats a matched null.
"""

from __future__ import annotations

import math
from collections import defaultdict

from src.k4_eliminate import decrypt_index, key_index
from src.kryptos import KRYPTOS_ALPHABET, STANDARD_ALPHABET
from src.scoring import english_summary
from src.stats import letter_ioc

FAMILIES = ("vigenere", "beaufort", "varbeaufort")
ALPHABETS = {"standard": STANDARD_ALPHABET, "kryptos": KRYPTOS_ALPHABET}


def gromark_stream(primer: list[int], length: int) -> list[int]:
    """ACA Gromark digit stream. Each new digit is the units digit of the two digits five and four back.

    ``d[i] = (d[i - 5] + d[i - 4]) mod 10``. The first five digits are the primer.
    """
    if len(primer) != 5 or any(digit < 0 or digit > 9 for digit in primer):
        raise ValueError("primer must be five digits in 0..9")
    stream = list(primer)
    for index in range(5, length):
        stream.append((stream[index - 5] + stream[index - 4]) % 10)
    return stream


def gromark_window_covers(required: list[int], offset: int) -> bool:
    """True when every required shift lies in ``{offset, ..., offset+9}`` mod 26.

    A Gromark digit is only 0..9, so an additive alphabet offset can only
    produce ten consecutive shifts. If the cribs need a wider set, no primer
    works at that offset.
    """
    for value in required:
        digit = (value - offset) % 26
        if digit > 9:
            return False
    return True


def gromark_required_shifts(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
) -> list[tuple[int, int]]:
    """``(position, required key index)`` for each crib, in position order."""
    return [
        (position, key_index(ciphertext[position], letter, alphabet, family))
        for position, letter in sorted(cribs.items())
    ]


def gromark_scan(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    phases: range = range(10),
    offsets: range = range(26),
) -> dict:
    """Exhaust primers ``00000``–``99999`` at each phase and alphabet offset.

    An offset whose 10-wide shift window misses a crib is a proved zero: every
    primer fails it, and the scan does not pretend otherwise. Offsets inside
    the window are checked against the Fibonacci stream for every primer.
    """
    import numpy as np

    required = gromark_required_shifts(ciphertext, cribs, alphabet, family)
    positions = [position for position, _shift in required]
    shifts = [shift for _position, shift in required]
    feasible = [offset for offset in offsets if gromark_window_covers(shifts, offset)]
    hits: list[dict] = []
    primers_checked = 0
    if feasible:
        primers = np.arange(100_000, dtype=np.int32)
        stream = np.empty((100_000, max(positions) + max(phases) + 1), dtype=np.uint8)
        for slot in range(5):
            stream[:, slot] = (primers // 10 ** (4 - slot)) % 10
        for index in range(5, stream.shape[1]):
            stream[:, index] = (stream[:, index - 5] + stream[:, index - 4]) % 10
        primers_checked = 100_000 * len(feasible) * len(tuple(phases))
        for offset in feasible:
            need = np.array([(shift - offset) % 26 for shift in shifts], dtype=np.uint8)
            for phase in phases:
                columns = [position + phase for position in positions]
                match = np.all(stream[:, columns] == need, axis=1)
                for primer_id in np.flatnonzero(match).tolist():
                    hits.append({"primer": f"{primer_id:05d}", "offset": offset, "phase": phase})
                    if len(hits) > 20:
                        break
                if len(hits) > 20:
                    break
    return {
        "family": family,
        "feasible_offsets": feasible,
        "offsets_eliminated_by_window": [offset for offset in offsets if offset not in feasible],
        "primers_checked_on_feasible_offsets": primers_checked,
        "hit_count_capped": len(hits),
        "hits": hits,
        "eliminated": len(hits) == 0,
    }


def progressive_key_index(position: int, residue_base: int, delta: int, period: int, mode: str) -> int:
    """Key index at ``position``.

    ``per_character``: one running key, ``K_i = base + i * delta``.
    ``per_period``: a period-``p`` key whose whole alphabet step increases by
    ``delta`` on every repeat, ``K_i = base[i mod p] + (i // p) * delta``.
    """
    if mode == "per_character":
        return (residue_base + position * delta) % 26
    if mode == "per_period":
        return (residue_base + (position // period) * delta) % 26
    raise ValueError(mode)


def progressive_per_character(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    delta: int,
) -> dict | None:
    """Return the determined key base, or ``None`` if the cribs disagree.

    One crib and ``delta`` fix the base. Every other crib is then a check, and
    the resulting key decrypts all 97 letters.
    """
    items = sorted(cribs.items())
    first_pos, first_letter = items[0]
    first_key = key_index(ciphertext[first_pos], first_letter, alphabet, family)
    base = (first_key - first_pos * delta) % 26
    for position, letter in items[1:]:
        implied = key_index(ciphertext[position], letter, alphabet, family)
        if implied != progressive_key_index(position, base, delta, 1, "per_character"):
            return None
    key = [(base + index * delta) % 26 for index in range(len(ciphertext))]
    plain = []
    for index, character in enumerate(ciphertext):
        plain.append(alphabet[decrypt_index(alphabet.index(character), key[index], family)])
    text = "".join(plain)
    if any(text[position] != letter for position, letter in cribs.items()):
        return None
    return {"delta": delta, "base": base, "plaintext": text}


def progressive_per_period(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    period: int,
    delta: int,
) -> dict | None:
    """Period-p key that steps by ``delta`` after every repeat. ``None`` on a clash."""
    bases: dict[int, int] = {}
    for position, letter in cribs.items():
        implied = key_index(ciphertext[position], letter, alphabet, family)
        residue = position % period
        base = (implied - (position // period) * delta) % 26
        if residue in bases and bases[residue] != base:
            return None
        bases[residue] = base
    return {"period": period, "delta": delta, "n_forced": len(bases), "n_free": period - len(bases), "bases": bases}


def progressive_sweep(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
) -> dict:
    per_character = []
    for delta in range(1, 26):
        found = progressive_per_character(ciphertext, cribs, alphabet, family, delta)
        if found is not None:
            per_character.append(found)
    per_period_survivors = []
    eliminated_cells = 0
    for period in range(1, 31):
        for delta in range(1, 26):
            found = progressive_per_period(ciphertext, cribs, alphabet, family, period, delta)
            if found is None:
                eliminated_cells += 1
            else:
                per_period_survivors.append(
                    {"period": period, "delta": delta, "n_free": found["n_free"], "n_forced": found["n_forced"]}
                )
    return {
        "per_character_survivors": len(per_character),
        "per_character_plaintexts": [
            {"delta": row["delta"], "base": row["base"], "plaintext": row["plaintext"]} for row in per_character
        ],
        "per_period_cells": 30 * 25,
        "per_period_eliminated": eliminated_cells,
        "per_period_survivors": per_period_survivors,
    }


def running_key_fragments(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
) -> dict[str, str]:
    """Exact key letters the cribs demand on the two contiguous spans."""
    def fragment(start: int, stop: int) -> str:
        chars = []
        for position in range(start, stop):
            index = key_index(ciphertext[position], cribs[position], alphabet, family)
            chars.append(alphabet[index])
        return "".join(chars)

    return {"eastnortheast_21_33": fragment(21, 34), "berlinclock_63_73": fragment(63, 74)}


def running_key_alignment(
    keytext: str,
    cribs: dict[int, str],
    required: dict[int, str],
    wrap: bool,
) -> int:
    """Most crib key-letters matched by any alignment of ``keytext``.

    Non-wrapping alignments that cannot cover every crib position score 0.
    """
    letters = "".join(character for character in keytext.upper() if "A" <= character <= "Z")
    if not letters:
        return 0
    best = 0
    n = len(letters)
    positions = sorted(required)
    for offset in range(n if wrap else n):
        matches = 0
        covered = True
        for position in positions:
            index = offset + position
            if wrap:
                got = letters[index % n]
            elif index >= n:
                covered = False
                break
            else:
                got = letters[index]
            if got == required[position]:
                matches += 1
        if covered and (wrap or matches == len(positions) or True):
            if not wrap and any(offset + position >= n for position in positions):
                continue
            if matches > best:
                best = matches
    return best


def decrypt_running_key(
    ciphertext: str,
    keytext: str,
    offset: int,
    alphabet: str,
    family: str,
    wrap: bool,
) -> str | None:
    letters = "".join(character for character in keytext.upper() if "A" <= character <= "Z")
    output = []
    for position, character in enumerate(ciphertext):
        index = offset + position
        if wrap:
            key_letter = letters[index % len(letters)]
        elif index >= len(letters):
            return None
        else:
            key_letter = letters[index]
        plain_i = decrypt_index(alphabet.index(character), alphabet.index(key_letter), family)
        output.append(alphabet[plain_i])
    return "".join(output)


def best_corpus_running_key(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    corpus_texts: dict[str, str],
) -> dict:
    """Best crib-key match among the supplied texts, forward and reversed, wrapped and not."""
    required = {
        position: alphabet[key_index(ciphertext[position], letter, alphabet, family)]
        for position, letter in cribs.items()
    }
    best = {"matches": 0, "name": None, "wrap": None, "reversed": None, "offset": None, "plaintext": None}
    for name, text in corpus_texts.items():
        for reversed_text in (False, True):
            sample = text[::-1] if reversed_text else text
            letters = "".join(character for character in sample.upper() if "A" <= character <= "Z")
            if not letters:
                continue
            for wrap in (False, True):
                matches = running_key_alignment(letters, cribs, required, wrap)
                if matches < best["matches"]:
                    continue
                # Recover the offset that achieves this match count, then decrypt if it is total.
                n = len(letters)
                for offset in range(n):
                    ok = True
                    got_matches = 0
                    for position, letter in required.items():
                        index = offset + position
                        if not wrap and index >= n:
                            ok = False
                            break
                        if letters[index % n if wrap else index] == letter:
                            got_matches += 1
                    if not ok or got_matches != matches:
                        continue
                    plain = None
                    if matches == len(cribs):
                        plain = decrypt_running_key(ciphertext, letters, offset, alphabet, family, wrap)
                    if matches > best["matches"] or (matches == best["matches"] and best["plaintext"] is None and plain):
                        best = {
                            "matches": matches,
                            "name": name,
                            "wrap": wrap,
                            "reversed": reversed_text,
                            "offset": offset,
                            "plaintext": plain,
                        }
                    break
    best["crib_total"] = len(cribs)
    return best


def _gauss_prime(equations: list[list[int]], nvars: int, prime: int) -> bool:
    """True when the linear system is consistent mod a prime."""
    matrix = [[value % prime for value in row] for row in equations]
    rank_row = 0
    for column in range(nvars):
        pivot = None
        for row in range(rank_row, len(matrix)):
            if matrix[row][column] % prime != 0:
                pivot = row
                break
        if pivot is None:
            continue
        matrix[rank_row], matrix[pivot] = matrix[pivot], matrix[rank_row]
        inverse = pow(matrix[rank_row][column], -1, prime)
        matrix[rank_row] = [(value * inverse) % prime for value in matrix[rank_row]]
        for row in range(len(matrix)):
            if row == rank_row or matrix[row][column] % prime == 0:
                continue
            factor = matrix[row][column] % prime
            matrix[row] = [
                (matrix[row][column_index] - factor * matrix[rank_row][column_index]) % prime
                for column_index in range(nvars + 1)
            ]
        rank_row += 1
    for row in matrix:
        if all(value % prime == 0 for value in row[:-1]) and row[-1] % prime != 0:
            return False
    return True


def quagmire_status(
    ciphertext: str,
    cribs: dict[int, str],
    period: int,
    kind: str,
) -> dict:
    """Crib consistency for Quagmire I–IV with unknown keyed alphabets.

    Kinds:

    - ``I``: mixed plaintext alphabet, straight ciphertext alphabet.
    - ``II``: straight plaintext alphabet, mixed ciphertext alphabet.
    - ``III``: one mixed alphabet for both.
    - ``IV``: two independent mixed alphabets.

    Same key letter means the plaintext-to-ciphertext map is a bijection, in
    every kind. That functional test is applied first. The remaining equations
    are the equal-shift constraints of that kind, projected mod 2 and mod 13.
    Inconsistency of either projection eliminates the period. Surviving a
    projection is not an alphabet.
    """
    if kind not in {"I", "II", "III", "IV"}:
        raise ValueError(kind)
    by_residue: dict[int, list[tuple[str, str]]] = defaultdict(list)
    for position, plain in cribs.items():
        by_residue[position % period].append((plain, ciphertext[position]))
    functional_clashes = []
    for residue, pairs in by_residue.items():
        plain_to_cipher: dict[str, str] = {}
        cipher_to_plain: dict[str, str] = {}
        for plain, cipher in pairs:
            if plain in plain_to_cipher and plain_to_cipher[plain] != cipher:
                functional_clashes.append({"residue": residue, "plain": plain, "cipher": [plain_to_cipher[plain], cipher]})
            if cipher in cipher_to_plain and cipher_to_plain[cipher] != plain:
                functional_clashes.append({"residue": residue, "cipher": cipher, "plain": [cipher_to_plain[cipher], plain]})
            plain_to_cipher.setdefault(plain, cipher)
            cipher_to_plain.setdefault(cipher, plain)
    if functional_clashes:
        return {"status": "eliminated", "reason": "key_letter_is_not_a_bijection", "clashes": len(functional_clashes)}

    straight = {character: index for index, character in enumerate(STANDARD_ALPHABET)}
    # Build σ equations. Namespaces keep Quagmire IV's two alphabets apart.
    def name(side: str, letter: str) -> str:
        if kind == "IV":
            return f"{side}:{letter}"
        if kind == "I":
            return f"P:{letter}"
        if kind == "II":
            return f"C:{letter}"
        return letter

    variables: dict[str, int] = {}

    def var(token: str) -> int:
        if token not in variables:
            variables[token] = len(variables)
        return variables[token]

    equations: list[list[int]] = []
    for pairs in by_residue.values():
        plain0, cipher0 = pairs[0]
        for plain, cipher in pairs[1:]:
            if kind == "III":
                # σ(C) - σ(P) - σ(C0) + σ(P0) = 0
                tokens = [(name("C", cipher), 1), (name("P", plain), -1), (name("C", cipher0), -1), (name("P", plain0), 1)]
                rhs = 0
            elif kind == "I":
                # σ(P) - σ(P0) = straight(C) - straight(C0)
                tokens = [(name("P", plain), 1), (name("P", plain0), -1)]
                rhs = (straight[cipher] - straight[cipher0]) % 26
            elif kind == "II":
                tokens = [(name("C", cipher), 1), (name("C", cipher0), -1)]
                rhs = (straight[plain] - straight[plain0]) % 26
            else:
                tokens = [
                    (name("C", cipher), 1),
                    (name("P", plain), -1),
                    (name("C", cipher0), -1),
                    (name("P", plain0), 1),
                ]
                rhs = 0
            for token, _coef in tokens:
                var(token)
            row = [0] * (len(variables) + 1)
            # variables may grow; rebuild after the loop instead
            equations.append((tokens, rhs))
    nvars = len(variables)
    built = []
    for tokens, rhs in equations:
        row = [0] * (nvars + 1)
        for token, coefficient in tokens:
            row[variables[token]] = (row[variables[token]] + coefficient) % 26
        row[-1] = rhs % 26
        built.append(row)
    mod2 = [[value % 2 for value in row] for row in built]
    mod13 = [[value % 13 for value in row] for row in built]
    # Rebuild rows at the right width after % .
    mod2 = [row[: nvars] + [row[-1]] for row in mod2] if nvars else []
    mod13 = [row[: nvars] + [row[-1]] for row in mod13] if nvars else []
    if nvars and not _gauss_prime(mod2, nvars, 2):
        return {"status": "eliminated", "reason": "inconsistent_mod_2"}
    if nvars and not _gauss_prime(mod13, nvars, 13):
        return {"status": "eliminated", "reason": "inconsistent_mod_13"}
    return {"status": "no_contradiction", "n_variables": nvars, "n_equations": len(built)}


def bifid_impossible(ciphertext: str) -> dict:
    """A 5×5 bifid with I/J merged writes a 25-letter ciphertext alphabet.

    K4 uses 26 distinct letters, including both I and J, so no period and no
    square of that form can produce it.
    """
    distinct = sorted(set(ciphertext))
    return {
        "eliminated": len(distinct) > 25 or ("I" in distinct and "J" in distinct),
        "distinct_letters": len(distinct),
        "contains_I": "I" in distinct,
        "contains_J": "J" in distinct,
        "periods_covered": "2-97, every square, by the alphabet-size obstruction",
    }


def trifid_square(symbols: str) -> dict[str, tuple[int, int, int]]:
    if len(symbols) != 27 or len(set(symbols)) != 27:
        raise ValueError("a trifid square needs 27 distinct symbols")
    mapping = {}
    index = 0
    for layer in range(3):
        for row in range(3):
            for column in range(3):
                mapping[symbols[index]] = (layer, row, column)
                index += 1
    return mapping


def trifid_period_clash(
    ciphertext: str,
    cribs: dict[int, str],
    square: dict[str, tuple[int, int, int]],
    period: int,
) -> bool:
    """True when known coordinates contradict this square and period.

    Within a block the plaintext coordinate stream (all layers, then all rows,
    then all columns) is re-read as the ciphertext triples. A known plaintext
    letter fills three stream slots. The ciphertext letter's triple has to
    equal the three slots it is read from. Disagreement eliminates the pair
    ``(square, period)`` and nothing broader.
    """
    n = len(ciphertext)
    for start in range(0, n, period):
        block = min(period, n - start)
        stream: list[int | None] = [None] * (3 * block)
        for offset in range(block):
            position = start + offset
            if position not in cribs:
                continue
            layer, row, column = square[cribs[position]]
            stream[offset] = layer
            stream[block + offset] = row
            stream[2 * block + offset] = column
        for offset in range(block):
            triple = square[ciphertext[start + offset]]
            for component, value in enumerate(triple):
                slot = 3 * offset + component
                if stream[slot] is None:
                    stream[slot] = value
                elif stream[slot] != value:
                    return True
    return False


def rail_fence_map(n: int, rails: int) -> list[int]:
    """Plaintext index → ciphertext index for a standard zigzag rail fence."""
    if rails < 2:
        raise ValueError("rail fence needs at least 2 rails")
    rows: list[list[int]] = [[] for _ in range(rails)]
    rail = 0
    direction = 1
    for index in range(n):
        rows[rail].append(index)
        if rail == 0:
            direction = 1
        elif rail == rails - 1:
            direction = -1
        rail += direction
    order = [index for row in rows for index in row]
    plain_to_cipher = [0] * n
    for cipher_index, plain_index in enumerate(order):
        plain_to_cipher[plain_index] = cipher_index
    return plain_to_cipher


def _grid_positions(n: int, width: int) -> list[tuple[int, int]]:
    rows = math.ceil(n / width)
    positions = []
    for index in range(n):
        positions.append((index // width, index % width))
    return positions


def boustrophedon_map(n: int, width: int) -> list[int]:
    """Write row-major. Read each row in alternating directions, rows top to bottom."""
    rows = math.ceil(n / width)
    order = []
    for row in range(rows):
        cols = range(width)
        if row % 2 == 1:
            cols = range(width - 1, -1, -1)
        for column in cols:
            index = row * width + column
            if index < n:
                order.append(index)
    plain_to_cipher = [0] * n
    for cipher_index, plain_index in enumerate(order):
        plain_to_cipher[plain_index] = cipher_index
    return plain_to_cipher


def spiral_map(n: int, width: int) -> list[int]:
    """Write row-major. Read the occupied cells in a clockwise spiral."""
    rows = math.ceil(n / width)
    occupied = [[False] * width for _ in range(rows)]
    for index in range(n):
        occupied[index // width][index % width] = True
    order = []
    top, bottom, left, right = 0, rows - 1, 0, width - 1
    while len(order) < n and top <= bottom and left <= right:
        before = len(order)
        for column in range(left, right + 1):
            if 0 <= top < rows and occupied[top][column]:
                order.append(top * width + column)
        top += 1
        for row in range(top, bottom + 1):
            if 0 <= right < width and occupied[row][right]:
                order.append(row * width + right)
        right -= 1
        if top <= bottom:
            for column in range(right, left - 1, -1):
                if 0 <= bottom < rows and occupied[bottom][column]:
                    order.append(bottom * width + column)
            bottom -= 1
        if left <= right:
            for row in range(bottom, top - 1, -1):
                if 0 <= left < width and occupied[row][left]:
                    order.append(row * width + left)
            left += 1
        if len(order) == before:
            break
    if len(order) != n:
        # Fall back to row-major if a ragged spiral walk stalled.
        order = list(range(n))
    plain_to_cipher = [0] * n
    for cipher_index, plain_index in enumerate(order):
        plain_to_cipher[plain_index] = cipher_index
    return plain_to_cipher


def decimation_map(n: int, step: int) -> list[int]:
    """``cipher_index = (plain_index * step) mod n``. A permutation when ``step`` is coprime to ``n``."""
    if math.gcd(step, n) != 1:
        raise ValueError("step must be coprime to the length")
    return [(index * step) % n for index in range(n)]


def mask_periodic_ok(
    ciphertext: str,
    cribs: dict[int, str],
    plain_to_cipher: list[int],
    period: int,
    alphabet: str,
    family: str,
    order: str,
) -> bool:
    """True when this fixed permutation plus a periodic key can carry the cribs.

    ``VT`` encrypts at the plaintext index, then permutes. ``TV`` permutes
    first, then encrypts at the ciphertext index.
    """
    forced: dict[int, int] = {}
    for plain_index, letter in cribs.items():
        cipher_index = plain_to_cipher[plain_index]
        residue = plain_index % period if order == "VT" else cipher_index % period
        implied = key_index(ciphertext[cipher_index], letter, alphabet, family)
        if residue in forced and forced[residue] != implied:
            return False
        forced[residue] = implied
    return True


def mask_catalogue(n: int) -> list[tuple[str, list[int]]]:
    """Named permutations used as the masking stage."""
    masks = []
    for rails in range(2, 16):
        masks.append((f"rail-{rails}", rail_fence_map(n, rails)))
    for width in range(2, 21):
        masks.append((f"boustrophedon-{width}", boustrophedon_map(n, width)))
        masks.append((f"spiral-{width}", spiral_map(n, width)))
    for step in range(1, n):
        if math.gcd(step, n) == 1:
            masks.append((f"decimation-{step}", decimation_map(n, step)))
    return masks
