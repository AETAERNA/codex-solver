"""Crib-constrained elimination tests for Kryptos K4.

A family is **eliminated** only when every key in the family contradicts at
least one of the 24 confirmed plaintext letters. A family that survives is not
a solution: surviving periodic keys are usually only partly determined, and a
one-time pad survives by construction.

Equations, with letter indexes in a stated alphabet of 26 characters:

- Vigenère:            C = P + K, so K = C − P
- Beaufort:            C = K − P, so K = C + P
- Variant Beaufort:    C = P − K, so K = P − C

All sums are mod 26. "KRYPTOS-keyed" means the indexes are taken in
``KRYPTOSABCDEFGHIJLMNQUVWXZ`` rather than in ``ABCD...Z``. The two alphabets
are different permutations, so a key letter is not the same symbol in both,
but a contradiction (two crib positions demanding two different key indexes
for one residue) is well-defined in each alphabet separately.
"""

from __future__ import annotations

import itertools
from collections import Counter
from math import ceil

from src.kryptos import (
    KRYPTOS_ALPHABET,
    STANDARD_ALPHABET,
    k4_ciphertext,
    k4_cribs,
    load_kryptos,
)

FAMILIES = ("vigenere", "beaufort", "varbeaufort")
ALPHABETS = {"standard": STANDARD_ALPHABET, "kryptos": KRYPTOS_ALPHABET}


def key_index(ciphertext_letter: str, plaintext_letter: str, alphabet: str, family: str) -> int:
    """Key-letter index implied by one crib position."""
    cipher_i = alphabet.index(ciphertext_letter)
    plain_i = alphabet.index(plaintext_letter)
    if family == "vigenere":
        return (cipher_i - plain_i) % 26
    if family == "beaufort":
        return (cipher_i + plain_i) % 26
    if family == "varbeaufort":
        return (plain_i - cipher_i) % 26
    raise ValueError(f"unknown family {family}")


def decrypt_index(cipher_index: int, key_index_value: int, family: str) -> int:
    """Plaintext index given a ciphertext index and a key index."""
    if family == "vigenere":
        return (cipher_index - key_index_value) % 26
    if family == "beaufort":
        return (key_index_value - cipher_index) % 26
    if family == "varbeaufort":
        return (cipher_index + key_index_value) % 26
    raise ValueError(f"unknown family {family}")


def periodic_period(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    period: int,
) -> dict | None:
    """Return the forced key indexes, or ``None`` if the period contradicts the cribs.

    Residue ``r`` is forced when any crib position ``i ≡ r (mod period)``
    implies a key index. A second crib in the same residue must imply the
    same index. Residues with no crib stay free (``None`` in the returned list).
    """
    if period < 1:
        raise ValueError("period must be positive")
    forced: dict[int, int] = {}
    for position, letter in cribs.items():
        implied = key_index(ciphertext[position], letter, alphabet, family)
        residue = position % period
        if residue in forced and forced[residue] != implied:
            return None
        forced[residue] = implied
    key = [forced.get(residue) for residue in range(period)]
    return {"period": period, "key_indexes": key, "n_forced": len(forced), "n_free": period - len(forced)}


def periodic_sweep(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    period_min: int = 1,
    period_max: int = 96,
) -> dict:
    """Classify every period in ``period_min..period_max`` as eliminated or consistent."""
    eliminated = []
    consistent = []
    for period in range(period_min, period_max + 1):
        result = periodic_period(ciphertext, cribs, alphabet, family, period)
        if result is None:
            eliminated.append(period)
        else:
            symbols = []
            for index in result["key_indexes"]:
                symbols.append("?" if index is None else alphabet[index])
            result["key_preview"] = "".join(symbols)
            consistent.append(result)
    return {
        "alphabet": alphabet,
        "family": family,
        "period_min": period_min,
        "period_max": period_max,
        "eliminated_periods": eliminated,
        "consistent": consistent,
    }


def crib_span(cribs: dict[int, str]) -> dict[str, int]:
    """Why long periods cannot be eliminated: cribs that are more than ``p`` apart never collide."""
    positions = sorted(cribs)
    differences = [b - a for i, a in enumerate(positions) for b in positions[i + 1 :]]
    max_gap = max(differences) if differences else 0
    return {
        "min_position_0based": positions[0],
        "max_position_0based": positions[-1],
        "max_gap": max_gap,
        "first_vacuous_period": max_gap + 1,
        "note": (
            "Two cribs share a key residue modulo p only if p divides their "
            "distance. Every distance is at most max_gap, so every period "
            "greater than max_gap is consistent for lack of a collision, not "
            "because a key was identified."
        ),
    }


def ciphertext_autokey(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    primer_length: int,
) -> dict | None:
    """Plaintext-independent autokey: after the primer, the key letter is the earlier ciphertext letter.

    K_i = primer[i] for i < L, and K_i = C_{i−L} for i ≥ L.
    A crib at i ≥ L checks a key that is already fixed by the ciphertext.
    A crib at i < L only names the primer letter. If every crib sits inside
    the primer (L greater than the last crib), the test is vacuous.
    """
    primer: dict[int, int] = {}
    checked = 0
    for position, letter in cribs.items():
        implied = key_index(ciphertext[position], letter, alphabet, family)
        if position >= primer_length:
            actual = alphabet.index(ciphertext[position - primer_length])
            checked += 1
            if actual != implied:
                return None
        else:
            if position in primer and primer[position] != implied:
                return None
            primer[position] = implied
    return {
        "primer_length": primer_length,
        "recurrence_checks": checked,
        "vacuous": checked == 0,
        "n_primer_forced": len(primer),
    }


def ciphertext_autokey_sweep(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    length_max: int = 96,
) -> dict:
    eliminated = []
    consistent = []
    for length in range(1, length_max + 1):
        result = ciphertext_autokey(ciphertext, cribs, alphabet, family, length)
        if result is None:
            eliminated.append(length)
        else:
            consistent.append(result)
    return {
        "alphabet": alphabet,
        "family": family,
        "eliminated_lengths": eliminated,
        "consistent": consistent,
    }


def plaintext_autokey(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    primer_length: int,
) -> dict | None:
    """Propagate a plaintext autokey. Return the forced plaintext, or ``None`` on contradiction.

    K_i = primer[i] for i < L and K_i = P_{i−L} for i ≥ L. Knowing P_i (i ≥ L)
    forces P_{i−L}. Knowing P_{i−L} decrypts P_i. The primer itself is an
    external key and is not required to equal a plaintext letter.
    """
    known = dict(cribs)
    n = len(ciphertext)
    guard = 0
    changed = True
    while changed:
        changed = False
        guard += 1
        if guard > n + 2:
            raise RuntimeError("plaintext-autokey propagation did not converge")
        for position in range(primer_length, n):
            if position in known:
                implied_index = key_index(ciphertext[position], known[position], alphabet, family)
                implied_letter = alphabet[implied_index]
                previous = position - primer_length
                if previous in known:
                    if known[previous] != implied_letter:
                        return None
                else:
                    known[previous] = implied_letter
                    changed = True
            previous = position - primer_length
            if previous in known:
                key_i = alphabet.index(known[previous])
                plain_i = decrypt_index(alphabet.index(ciphertext[position]), key_i, family)
                letter = alphabet[plain_i]
                if position in known:
                    if known[position] != letter:
                        return None
                else:
                    known[position] = letter
                    changed = True
    preview = "".join(known.get(i, "?") for i in range(n))
    return {
        "primer_length": primer_length,
        "n_known": len(known),
        "plaintext_with_unknowns": preview,
    }


def plaintext_autokey_sweep(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    length_max: int = 96,
) -> dict:
    eliminated = []
    consistent = []
    for length in range(1, length_max + 1):
        result = plaintext_autokey(ciphertext, cribs, alphabet, family, length)
        if result is None:
            eliminated.append(length)
        else:
            consistent.append(result)
    return {
        "alphabet": alphabet,
        "family": family,
        "eliminated_lengths": eliminated,
        "consistent": consistent,
    }


def monoalphabetic_test(ciphertext: str, cribs: dict[int, str]) -> dict:
    """A single substitution alphabet cannot send one ciphertext letter to two plaintext letters.

    The same test rejects a ciphertext letter that would have to come from two
    different plaintext letters. K4's cribs fail this, so no monoalphabetic
    substitution (Caesar included) fits all 24 positions.
    """
    cipher_to_plain: dict[str, str] = {}
    plain_to_cipher: dict[str, str] = {}
    clashes = []
    for position, plain in sorted(cribs.items()):
        cipher = ciphertext[position]
        if cipher in cipher_to_plain and cipher_to_plain[cipher] != plain:
            clashes.append(
                {"kind": "ciphertext_letter", "letter": cipher, "plaintext": [cipher_to_plain[cipher], plain]}
            )
        if plain in plain_to_cipher and plain_to_cipher[plain] != cipher:
            clashes.append(
                {"kind": "plaintext_letter", "letter": plain, "ciphertext": [plain_to_cipher[plain], cipher]}
            )
        cipher_to_plain.setdefault(cipher, plain)
        plain_to_cipher.setdefault(plain, cipher)
    return {"eliminated": bool(clashes), "clashes": clashes, "n_pairs": len(cipher_to_plain)}


def self_encryption_positions(ciphertext: str, cribs: dict[int, str]) -> list[dict]:
    """Positions where the confirmed plaintext letter equals the ciphertext letter.

    Any cipher that forbids a letter encrypting to itself (classical Enigma,
    without a reflector trick that still forbids fixed points) is eliminated
    by a single such position. K4 has two.
    """
    return [
        {"position_0based": position, "position_1based": position + 1, "letter": letter}
        for position, letter in sorted(cribs.items())
        if ciphertext[position] == letter
    ]


def transposition_inventory(ciphertext: str, cribs: dict[int, str]) -> dict:
    """Pure transpositions preserve letter counts. The cribs already overdraw E.

    If the confirmed plaintext letters are not a submultiset of the ciphertext,
    then no rearrangement of a plaintext containing those letters can produce
    this ciphertext. That one count eliminates single and double columnar
    transposition, rail-fence, route ciphers, and the K3 double rotation,
    at every width, with or without a key.
    """
    need = Counter(cribs.values())
    have = Counter(ciphertext)
    deficit = {letter: need[letter] - have[letter] for letter in need if need[letter] > have[letter]}
    return {
        "possible": not deficit,
        "crib_counts": dict(need),
        "ciphertext_counts_for_crib_letters": {letter: have[letter] for letter in sorted(need)},
        "deficit": deficit,
    }


def column_heights(n: int, width: int) -> list[int]:
    """Row-wise fill. The first ``n % width`` columns are one row taller when the last row is short."""
    if width < 1 or width > n:
        raise ValueError("width out of range")
    rows = ceil(n / width)
    remainder = n % width
    if remainder == 0:
        return [n // width] * width
    return [rows if column < remainder else rows - 1 for column in range(width)]


def columnar_permutation(n: int, width: int, order: tuple[int, ...], bottom_to_top: bool = False) -> list[int]:
    """Map plaintext index → ciphertext index for one columnar read.

    Plaintext is written row-major. Columns are read in ``order``. Inside a
    column, the default read is top to bottom; ``bottom_to_top`` matches the
    clockwise-rotation read used by K3.
    """
    heights = column_heights(n, width)
    position = [-1] * n
    cursor = 0
    for column in order:
        height = heights[column]
        for row in range(height):
            plain_index = row * width + column
            if plain_index >= n:
                continue
            offset = (height - 1 - row) if bottom_to_top else row
            position[plain_index] = cursor + offset
        cursor += height
    if cursor != n or any(index < 0 for index in position):
        raise RuntimeError("columnar permutation did not cover the text")
    return position


def double_columnar_hits(
    ciphertext: str,
    cribs: dict[int, str],
    width_a: int,
    width_b: int,
    bottom_to_top: bool = False,
) -> int:
    """Count crib-consistent pairs of column orders. Zero means that width pair is eliminated.

    Stage A writes the plaintext and reads columns; stage B does the same to
    the intermediate string. Only the 24 crib positions are checked, which is
    enough to prove impossibility and is exact for these widths.
    """
    n = len(ciphertext)
    indexes = list(cribs)
    letters = [cribs[i] for i in indexes]

    def stage_images(width: int) -> list[list[int]]:
        images = []
        for order in itertools.permutations(range(width)):
            mapping = columnar_permutation(n, width, order, bottom_to_top)
            images.append(mapping)
        return images

    first = stage_images(width_a)
    second = stage_images(width_b)
    # Precompute where each crib goes after stage A.
    first_cribs = [tuple(mapping[i] for i in indexes) for mapping in first]
    hits = 0
    for mids in first_cribs:
        for mapping in second:
            if all(ciphertext[mapping[mids[k]]] == letters[k] for k in range(len(letters))):
                hits += 1
    return hits


def _column_cells(n: int, width: int, cribs: dict[int, str]) -> list[tuple[tuple[int, int, str], ...]]:
    """For each column, ``(row, plaintext_index, letter)`` for crib cells only."""
    heights = column_heights(n, width)
    columns = []
    for column in range(width):
        cells = []
        for row in range(heights[column]):
            plain_index = row * width + column
            if plain_index in cribs:
                cells.append((row, plain_index, cribs[plain_index]))
        columns.append(tuple(cells))
    return columns


def composite_exists(
    ciphertext: str,
    cribs: dict[int, str],
    width: int,
    period: int,
    alphabet: str,
    family: str,
    order: str,
    bottom_to_top: bool = False,
    node_budget: int = 100_000,
) -> dict:
    """Does any columnar key of this width, followed or preceded by a periodic cipher, fit the cribs?

    ``order="VT"`` is Vigenère-family encryption of the plaintext, then a
    columnar read. The repeating key is indexed by the plaintext position.

    ``order="TV"`` is a columnar read of the plaintext, then a Vigenère-family
    encryption of that intermediate string. The repeating key is indexed by
    the ciphertext position.

    The search places columns left to right against the ciphertext and stops
    at the first consistent completion. ``status`` is ``eliminated``,
    ``consistent``, or ``inconclusive`` (the node budget ran out).
    """
    if order not in {"VT", "TV"}:
        raise ValueError("order must be VT or TV")
    n = len(ciphertext)
    heights = column_heights(n, width)
    cells = _column_cells(n, width, cribs)
    # Group interchangeable columns. For VT the key residue is the plaintext
    # index mod period. For TV the residue is assigned by the ciphertext cursor,
    # so only the row/letter pattern matters.
    groups: dict[tuple, int] = {}
    for column, column_cells in enumerate(cells):
        if order == "VT":
            signature_cells = tuple((row, plain_index % period, letter) for row, plain_index, letter in column_cells)
        else:
            signature_cells = tuple((row, letter) for row, _plain_index, letter in column_cells)
        signature = (heights[column], signature_cells, column_cells)
        groups[signature] = groups.get(signature, 0) + 1
    signatures = list(groups)
    counts0 = [groups[signature] for signature in signatures]
    nodes = 0
    found = False

    def place(cursor: int, counts: list[int], forced: dict[int, int]) -> bool:
        nonlocal nodes, found
        if found or nodes >= node_budget:
            return found
        if cursor == n:
            if sum(counts) == 0:
                found = True
            return found
        nodes += 1
        for group_index, (height, _signature_cells, column_cells) in enumerate(signatures):
            if counts[group_index] == 0 or cursor + height > n:
                continue
            delta: list[tuple[int, int]] = []
            ok = True
            seen: dict[int, int] = {}
            for row, plain_index, letter in column_cells:
                offset = cursor + ((height - 1 - row) if bottom_to_top else row)
                residue_source = plain_index if order == "VT" else offset
                residue = residue_source % period
                implied = key_index(ciphertext[offset], letter, alphabet, family)
                current = forced.get(residue, seen.get(residue))
                if current is not None and current != implied:
                    ok = False
                    break
                if residue not in forced and residue not in seen:
                    seen[residue] = implied
                    delta.append((residue, implied))
            if not ok:
                continue
            for residue, implied in delta:
                forced[residue] = implied
            counts[group_index] -= 1
            if place(cursor + height, counts, forced):
                return True
            counts[group_index] += 1
            for residue, _implied in delta:
                del forced[residue]
            if nodes >= node_budget:
                return False
        return False

    place(0, counts0, {})
    if found:
        status = "consistent"
    elif nodes >= node_budget:
        status = "inconclusive"
    else:
        status = "eliminated"
    return {
        "width": width,
        "period": period,
        "family": family,
        "order": order,
        "bottom_to_top": bottom_to_top,
        "status": status,
        "nodes": nodes,
    }


def decrypt_with_key_indexes(ciphertext: str, key_indexes: list[int], alphabet: str, family: str) -> str:
    """Decrypt a fully specified periodic key. ``key_indexes`` is one period."""
    period = len(key_indexes)
    output = []
    for position, character in enumerate(ciphertext):
        plain_i = decrypt_index(alphabet.index(character), key_indexes[position % period], family)
        output.append(alphabet[plain_i])
    return "".join(output)


def best_periodic_completion(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    period: int,
    score_fn,
    free_limit: int = 3,
) -> dict:
    """Exact maximum of ``score_fn`` over the keys a surviving period still allows.

    Periods with more than ``free_limit`` unfixed residues are reported as
    underdetermined and are not searched: 26^4 is already large, and a partial
    search would be an overfit rather than a maximum.
    """
    forced = periodic_period(ciphertext, cribs, alphabet, family, period)
    if forced is None:
        return {"status": "eliminated", "period": period}
    free = [residue for residue, index in enumerate(forced["key_indexes"]) if index is None]
    if len(free) > free_limit:
        return {
            "status": "underdetermined",
            "period": period,
            "n_free": len(free),
            "n_forced": forced["n_forced"],
            "free_residues": free,
        }
    best_score = None
    best_key = None
    best_text = None
    ranges = [range(26) if residue in free else (forced["key_indexes"][residue],) for residue in range(period)]
    for choice in itertools.product(*ranges):
        text = decrypt_with_key_indexes(ciphertext, list(choice), alphabet, family)
        # The completion has to keep the cribs; a bug in the key arithmetic would show up here.
        if any(text[position] != letter for position, letter in cribs.items()):
            continue
        value = score_fn(text)
        if best_score is None or value > best_score:
            best_score = value
            best_key = "".join(alphabet[index] for index in choice)
            best_text = text
    return {
        "status": "exhaustive",
        "period": period,
        "n_free": len(free),
        "n_forced": forced["n_forced"],
        "best_score": best_score,
        "best_key": best_key,
        "best_plaintext": best_text,
        "keys_scored": 26 ** len(free),
    }


def k4_materials() -> tuple[str, dict[int, str]]:
    """Ciphertext and cribs from the verified data file."""
    corpus = load_kryptos()
    return k4_ciphertext(corpus), k4_cribs(corpus)
