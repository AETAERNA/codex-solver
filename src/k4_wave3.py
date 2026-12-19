"""Wave 3X: fault-tolerant cribs, width-21 geometry, and periods 8 and 13.

Sanborn's hand encipherment was not checked by Scheidt. K1–K3 contain real
hand errors, including a K2 ciphertext letter whose omission shifts the key
one step. A solver that demands 24/24 crib agreement will reject the true
cipher if one crib letter or one key step is wrong. These tests allow that
fault and still refuse to call a string a solution unless the other 73
letters are English and beat a matched null.
"""

from __future__ import annotations

import math
import random
from collections import Counter, defaultdict

from src.k4_eliminate import decrypt_index, key_index
from src.kryptos import KRYPTOS_ALPHABET, STANDARD_ALPHABET
from src.scoring import english_summary, load_quadgram_table, quadgram_logprob, trigram_logprob

FAMILIES = ("vigenere", "beaufort", "varbeaufort")
ALPHABETS = {"standard": STANDARD_ALPHABET, "kryptos": KRYPTOS_ALPHABET}


def decrypt_with_key_slip(
    ciphertext: str,
    key: str,
    slip_at: int,
    alphabet: str = KRYPTOS_ALPHABET,
    mode: str = "skip",
) -> str:
    """Decrypt with one key-phase fault.

    ``skip`` (K2's omitted ciphertext letter): from ``slip_at`` onward the key
    index is one ahead of the letter count, because a letter that should have
    advanced the key is missing. ``double`` stalls the key by one from
    ``slip_at`` onward (a key letter was used twice). Characters outside the
    alphabet are copied and do not advance the key, matching K2's question marks.
    """
    if mode not in {"skip", "double"}:
        raise ValueError(mode)
    extra = 1 if mode == "skip" else -1
    output: list[str] = []
    key_at = 0
    for index, character in enumerate(ciphertext):
        if character not in alphabet:
            output.append(character)
            continue
        shift = key_at + (extra if index >= slip_at else 0)
        key_letter = key[shift % len(key)]
        plain_i = (alphabet.index(character) - alphabet.index(key_letter)) % len(alphabet)
        output.append(alphabet[plain_i])
        key_at += 1
    return "".join(output)


def slips_containing(
    ciphertext: str,
    key: str,
    needle: str,
    alphabet: str = KRYPTOS_ALPHABET,
    mode: str = "skip",
) -> list[int]:
    """Slip indexes whose decryption contains ``needle``.

    Used as the K2 control: the announced repair is LAYER TWO, and exactly one
    skip index turns the carved tail into WESTLAYERTWO. A raw trigram maximum
    does not, because a short wrong tail such as BERTWO can outscore LAYERTWO.
    """
    return [
        slip_at
        for slip_at in range(len(ciphertext) + 1)
        if needle in decrypt_with_key_slip(ciphertext, key, slip_at, alphabet, mode)
    ]


def best_key_slip(
    ciphertext: str,
    key: str,
    alphabet: str = KRYPTOS_ALPHABET,
    mode: str = "skip",
) -> dict:
    """Slip position that maximises the trigram score of the decrypted text."""
    best_at = 0
    best_score = None
    best_text = ""
    for slip_at in range(len(ciphertext) + 1):
        text = decrypt_with_key_slip(ciphertext, key, slip_at, alphabet, mode)
        score = float(trigram_logprob(text)["mean_log2"])
        if best_score is None or score > best_score:
            best_score = score
            best_at = slip_at
            best_text = text
    return {"slip_at": best_at, "trigram_mean_log2": best_score, "plaintext": best_text, "mode": mode}


def residue_with_slip(position: int, period: int, slip_at: int | None, mode: str | None) -> int:
    """Key residue. A slip changes the phase at and after ``slip_at``."""
    if slip_at is None or position < slip_at:
        return position % period
    if mode == "skip":
        return (position + 1) % period
    if mode == "double":
        return (position - 1) % period
    raise ValueError(mode)


def majority_key(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    residue_of,
) -> dict:
    """Pick, per residue, the key index that agrees with the most cribs.

    ``matches`` is how many crib positions agree with that choice. The rest are
    the putative hand errors. Residues with no crib are absent from ``key``.
    """
    groups: dict[int, list[tuple[int, int]]] = defaultdict(list)
    for position, letter in cribs.items():
        implied = key_index(ciphertext[position], letter, alphabet, family)
        groups[residue_of(position)].append((position, implied))
    key: dict[int, int] = {}
    matches = 0
    mismatched: list[int] = []
    for residue, votes in groups.items():
        counts = Counter(implied for _position, implied in votes)
        chosen = max(counts, key=lambda index: (counts[index], -index))
        key[residue] = chosen
        for position, implied in votes:
            if implied == chosen:
                matches += 1
            else:
                mismatched.append(position)
    return {"matches": matches, "key": key, "mismatched_positions": mismatched, "n_cribs": len(cribs)}


def fault_tolerant_periodic(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    period: int,
    slip_at: int | None = None,
    mode: str | None = None,
    minimum_matches: int = 22,
) -> dict | None:
    """Return the majority key when it covers at least ``minimum_matches`` cribs."""

    def residue_of(position: int) -> int:
        return residue_with_slip(position, period, slip_at, mode)

    vote = majority_key(ciphertext, cribs, alphabet, family, residue_of)
    if vote["matches"] < minimum_matches:
        return None
    vote.update(
        {
            "period": period,
            "slip_at": slip_at,
            "mode": mode,
            "n_free": period - len(vote["key"]),
            "family": family,
        }
    )
    return vote


def decrypt_periodic_key(
    ciphertext: str,
    alphabet: str,
    family: str,
    period: int,
    key: dict[int, int],
    slip_at: int | None = None,
    mode: str | None = None,
    fill: int = 0,
) -> str:
    """Decrypt. Residues missing from ``key`` use ``fill``."""
    output = []
    for position, character in enumerate(ciphertext):
        residue = residue_with_slip(position, period, slip_at, mode)
        key_i = key.get(residue, fill)
        plain_i = decrypt_index(alphabet.index(character), key_i, family)
        output.append(alphabet[plain_i])
    return "".join(output)


def noncrib_quadgram(text: str, cribs: dict[int, str], table: list[float] | None = None) -> dict[str, float | int]:
    """Mean quadgram log probability using only quadgrams that avoid crib positions.

    Quadgrams that touch a crib are skipped, so the 24 known English letters
    cannot inflate the score by themselves.
    """
    logs = table if table is not None else load_quadgram_table()
    crib_positions = set(cribs)
    total = 0.0
    count = 0
    for index in range(len(text) - 3):
        if any((index + offset) in crib_positions for offset in range(4)):
            continue
        total += logs[
            (
                (((ord(text[index]) - 65) * 26 + (ord(text[index + 1]) - 65)) * 26 + (ord(text[index + 2]) - 65))
                * 26
                + (ord(text[index + 3]) - 65)
            )
        ]
        count += 1
    return {"mean_log2": (total / count) if count else 0.0, "n_quadgrams": count}


def gromark_match_counts(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    minimum_matches: int = 22,
    phases: range = range(10),
    offsets: range = range(26),
) -> dict:
    """How many of 100,000 primers reach ``minimum_matches`` cribs.

    A digit plus an offset only realises ten shifts. Positions whose required
    shift lies outside that arc are automatic mismatches. If more than
    ``len(cribs) - minimum_matches`` cribs are outside every arc, every primer
    fails and the Fibonacci stream is not scanned.
    """
    import numpy as np

    items = sorted(cribs.items())
    positions = [position for position, _letter in items]
    shifts = np.array(
        [key_index(ciphertext[position], letter, alphabet, family) for position, letter in items],
        dtype=np.int16,
    )
    max_outside = len(cribs) - minimum_matches
    best = 0
    upper_bound = 0
    hits: list[dict] = []
    primers_scanned = 0
    stream = None
    for offset in offsets:
        outside = int(np.sum(((shifts - offset) % 26) > 9))
        upper_bound = max(upper_bound, len(cribs) - outside)
        if outside > max_outside:
            continue
        if stream is None:
            primers = np.arange(100_000, dtype=np.int32)
            length = max(positions) + max(phases) + 1
            stream = np.empty((100_000, length), dtype=np.uint8)
            for slot in range(5):
                stream[:, slot] = (primers // 10 ** (4 - slot)) % 10
            for index in range(5, length):
                stream[:, index] = (stream[:, index - 5] + stream[:, index - 4]) % 10
        need = ((shifts - offset) % 26).astype(np.int16)
        for phase in phases:
            primers_scanned += 100_000
            columns = [position + phase for position in positions]
            agree = stream[:, columns].astype(np.int16) == need
            counts = agree.sum(axis=1)
            top = int(counts.max())
            if top > best:
                best = top
            if len(hits) >= 30:
                continue
            winners = np.flatnonzero(counts >= minimum_matches)
            for primer_id in winners[: 30 - len(hits)]:
                hits.append(
                    {
                        "primer": f"{int(primer_id):05d}",
                        "offset": int(offset),
                        "phase": int(phase),
                        "matches": int(counts[primer_id]),
                    }
                )
    return {
        "best_matches": best,
        "match_upper_bound": upper_bound,
        "hits": hits,
        "primers_scanned": primers_scanned,
        "eliminated_at_tolerance": upper_bound < minimum_matches,
    }


def vertical_bigrams(text: str, width: int) -> list[str]:
    """Letters stacked in a column, read downward, as two-letter strings."""
    rows = [text[start : start + width] for start in range(0, len(text), width)]
    pairs = []
    for column in range(width):
        stacked = [row[column] for row in rows if column < len(row)]
        pairs.extend(left + right for left, right in zip(stacked, stacked[1:]))
    return pairs


def repeated_vertical_bigram_types(text: str, width: int) -> dict:
    """Bean's width-21 statistic: how many distinct vertical bigrams occur more than once."""
    pairs = vertical_bigrams(text, width)
    counts = Counter(pairs)
    repeated = {bigram: count for bigram, count in counts.items() if count > 1}
    return {
        "width": width,
        "n_bigrams": len(pairs),
        "n_types": len(counts),
        "n_repeated_types": len(repeated),
        "repeated": repeated,
    }


def vertical_bigram_monte_carlo(text: str, width: int, draws: int = 10000, seed: int = 21) -> dict:
    """Upper-tail p-value for the number of repeated vertical-bigram types.

    Shuffles are uniform among the 97! permutations of these letters. The
    p-value is (exceedances + 1) / (draws + 1).
    """
    import numpy as np

    observed = repeated_vertical_bigram_types(text, width)
    letters = np.array(list(text))
    rng = np.random.default_rng(seed)
    exceed = 0
    for _ in range(draws):
        rng.shuffle(letters)
        statistic = repeated_vertical_bigram_types("".join(letters.tolist()), width)["n_repeated_types"]
        if statistic >= observed["n_repeated_types"]:
            exceed += 1
    return {
        **{key: value for key, value in observed.items() if key != "repeated"},
        "repeated": observed["repeated"],
        "draws": draws,
        "seed": seed,
        "exceedances": exceed,
        "p_value": (exceed + 1) / (draws + 1),
    }


def w_positions(text: str) -> list[int]:
    return [index for index, character in enumerate(text) if character == "W"]


def w_segments(text: str) -> list[tuple[int, int]]:
    """Half-open spans of letters strictly between the W delimiters, plus the ends."""
    cuts = [-1, *w_positions(text), len(text)]
    return [(cuts[index] + 1, cuts[index + 1]) for index in range(len(cuts) - 1)]


def panel_row_starts() -> list[int]:
    """K4's copper rows are 4, then 31, 31, 31. Resets fall at these indexes."""
    return [0, 4, 35, 66]


def autokey_conflicts(
    ciphertext: str,
    cribs: dict[int, str],
    alphabet: str,
    family: str,
    primer_length: int,
    kind: str,
    slip_at: int | None = None,
    mode: str | None = None,
) -> list[int]:
    """Crib positions that contradict the autokey recurrence.

    Ciphertext autokey demands that the key index equal the earlier ciphertext
    letter. Plaintext autokey demands that it equal the earlier plaintext
    letter, which is a check only when that earlier position is also a crib.
    A slip adds or subtracts one key step at and after ``slip_at``.
    """
    conflicts = []
    for position, letter in cribs.items():
        if position < primer_length:
            continue
        implied = key_index(ciphertext[position], letter, alphabet, family)
        if slip_at is not None and position >= slip_at:
            implied = (implied - (1 if mode == "skip" else -1)) % 26
        source = position - primer_length
        if kind == "ciphertext":
            actual = alphabet.index(ciphertext[source])
            if actual != implied:
                conflicts.append(position)
        elif source in cribs and alphabet.index(cribs[source]) != implied:
            conflicts.append(position)
        else:
            continue
    return conflicts


def quagmire_iii_satisfiable(
    ciphertext: str,
    cribs: dict[int, str],
    period: int,
    node_budget: int = 250_000,
) -> dict:
    """Whether some mixed alphabet makes one key index per residue fit every crib.

    This is Quagmire III with an unknown alphabet: ``σ(C) − σ(P)`` is constant
    on each residue, and ``σ`` is injective. The search assigns alphabet
    indexes to the letters that actually appear in the crib pairs and stops at
    the first complete assignment. ``unresolved`` means the budget ran out.
    """
    by_residue: dict[int, list[tuple[str, str]]] = defaultdict(list)
    letters: set[str] = set()
    for position, plain in cribs.items():
        cipher = ciphertext[position]
        by_residue[position % period].append((plain, cipher))
        letters.add(plain)
        letters.add(cipher)
    for pairs in by_residue.values():
        plain_seen: dict[str, str] = {}
        cipher_seen: dict[str, str] = {}
        for plain, cipher in pairs:
            if plain in plain_seen and plain_seen[plain] != cipher:
                return {"status": "unsatisfiable", "reason": "bijection", "period": period}
            if cipher in cipher_seen and cipher_seen[cipher] != plain:
                return {"status": "unsatisfiable", "reason": "bijection", "period": period}
            plain_seen.setdefault(plain, cipher)
            cipher_seen.setdefault(cipher, plain)
    order = sorted(letters)
    index_of = {letter: index for index, letter in enumerate(order)}
    pair_indexes = [
        [(index_of[plain], index_of[cipher]) for plain, cipher in pairs] for pairs in by_residue.values()
    ]
    nodes = 0
    budget_hit = False
    # Differences and distinctness are unchanged by adding a constant to every
    # index. Pin one letter at 0 so the search does not repeat 26 translations.
    full = (1 << 26) - 1
    pinned = 0

    def bit_values(mask: int):
        while mask:
            bit = mask & -mask
            yield bit.bit_length() - 1
            mask ^= bit

    def propagate(domains: list[int]) -> bool:
        # Domain edits only shrink, so a few dozen passes are enough. A cap
        # keeps a buggy oscillation from hanging the search; hitting the cap
        # is treated as "not proved" by the caller via budget_hit.
        nonlocal budget_hit
        for _pass in range(80):
            changed = False
            used = 0
            for mask in domains:
                if mask == 0:
                    return False
                if mask & (mask - 1) == 0:
                    if used & mask:
                        return False
                    used |= mask
            if used:
                for index, mask in enumerate(domains):
                    if mask & (mask - 1) == 0:
                        continue
                    reduced = mask & ~used
                    if reduced == 0:
                        return False
                    if reduced != mask:
                        domains[index] = reduced
                        changed = True
            for pairs in pair_indexes:
                possible = full
                for plain_i, cipher_i in pairs:
                    deltas = 0
                    plain_mask = domains[plain_i]
                    cipher_mask = domains[cipher_i]
                    for plain_value in bit_values(plain_mask):
                        for cipher_value in bit_values(cipher_mask):
                            deltas |= 1 << ((cipher_value - plain_value) % 26)
                    possible &= deltas
                    if possible == 0:
                        return False
                for plain_i, cipher_i in pairs:
                    new_plain = 0
                    for plain_value in bit_values(domains[plain_i]):
                        for cipher_value in bit_values(domains[cipher_i]):
                            if (possible >> ((cipher_value - plain_value) % 26)) & 1:
                                new_plain |= 1 << plain_value
                                break
                    new_cipher = 0
                    for cipher_value in bit_values(domains[cipher_i]):
                        for plain_value in bit_values(domains[plain_i]):
                            if (possible >> ((cipher_value - plain_value) % 26)) & 1:
                                new_cipher |= 1 << cipher_value
                                break
                    if new_plain == 0 or new_cipher == 0:
                        return False
                    if new_plain != domains[plain_i]:
                        domains[plain_i] = new_plain
                        changed = True
                    if new_cipher != domains[cipher_i]:
                        domains[cipher_i] = new_cipher
                        changed = True
            if not changed:
                return True
        budget_hit = True
        return False

    def search(domains: list[int]) -> bool:
        nonlocal nodes, budget_hit
        nodes += 1
        if nodes > node_budget:
            budget_hit = True
            return False
        if not propagate(domains):
            return False
        choice = None
        choice_size = 27
        for index, mask in enumerate(domains):
            size = mask.bit_count()
            if 1 < size < choice_size:
                choice = index
                choice_size = size
        if choice is None:
            return True
        for value in bit_values(domains[choice]):
            child = domains.copy()
            child[choice] = 1 << value
            if search(child):
                return True
            if budget_hit:
                return False
        return False

    domains0 = [full] * len(order)
    domains0[pinned] = 1
    found = search(domains0)
    if budget_hit and not found:
        return {"status": "unresolved", "period": period, "nodes": nodes, "n_letters": len(order)}
    return {
        "status": "satisfiable" if found else "unsatisfiable",
        "period": period,
        "nodes": nodes,
        "n_letters": len(order),
        "reason": None if found else "no_injective_alphabet",
    }


def anneal_quagmire_iii(
    ciphertext: str,
    cribs: dict[int, str],
    period: int,
    steps: int = 6000,
    seed: int = 8,
) -> dict:
    """Hill-climb a mixed alphabet. Crib clashes are a hard penalty; quadgrams are the objective.

    Free residues (no crib) stay at key index 0. That understates how English a
    free residue could be made, so a high score is still comparable across a
    null that uses the same freeze.
    """
    rng = random.Random(seed)
    alphabet0 = list(STANDARD_ALPHABET)
    rng.shuffle(alphabet0)

    def evaluate(order: list[str]) -> tuple[float, int, str]:
        mapping = {letter: index for index, letter in enumerate(order)}
        inverse = order
        keys: dict[int, list[int]] = defaultdict(list)
        for position, plain in cribs.items():
            keys[position % period].append((mapping[ciphertext[position]] - mapping[plain]) % 26)
        clashes = 0
        chosen: dict[int, int] = {}
        for residue, votes in keys.items():
            counts = Counter(votes)
            pick = max(counts, key=lambda index: counts[index])
            chosen[residue] = pick
            clashes += len(votes) - counts[pick]
        chars = []
        for position, character in enumerate(ciphertext):
            key_i = chosen.get(position % period, 0)
            plain_i = (mapping[character] - key_i) % 26
            chars.append(inverse[plain_i])
        text = "".join(chars)
        score = float(quadgram_logprob(text)["mean_log2"]) - 5.0 * clashes
        return score, clashes, text

    order = alphabet0[:]
    current, clashes, text = evaluate(order)
    best = (current, clashes, text, order[:])
    for step in range(steps):
        i, j = rng.randrange(26), rng.randrange(26)
        order[i], order[j] = order[j], order[i]
        trial, trial_clashes, trial_text = evaluate(order)
        temperature = 0.15 * (1 - step / steps)
        if trial >= current or (temperature > 0 and rng.random() < math.exp((trial - current) / max(temperature, 1e-6))):
            current, clashes, text = trial, trial_clashes, trial_text
            if trial > best[0]:
                best = (trial, trial_clashes, trial_text, order[:])
        else:
            order[i], order[j] = order[j], order[i]
    summary = english_summary(best[2])
    return {
        "period": period,
        "steps": steps,
        "seed": seed,
        "objective": best[0],
        "crib_clashes": best[1],
        "quadgram_mean_log2": summary["quadgram_mean_log2"],
        "trigram_mean_log2": summary["trigram_mean_log2"],
        "word_coverage": summary["word_coverage"],
        "plaintext": best[2],
        "crib_matches": sum(best[2][position] == letter for position, letter in cribs.items()),
    }


def _ordered_partitions(width: int) -> list[tuple[tuple[int, ...], ...]]:
    """Ordered set partitions of ``range(width)``. Block order is the read order.

    47,293 of these exist at width 7 (the ordered Bell number). Each one is a
    Myszkowski key: equal ranks are one block, and the block sequence is the
    alphabetical order of those ranks.
    """
    found: list[tuple[tuple[int, ...], ...]] = []

    def walk(index: int, blocks: list[list[int]]) -> None:
        if index == width:
            found.append(tuple(tuple(block) for block in blocks))
            return
        for block in blocks:
            block.append(index)
            walk(index + 1, blocks)
            block.pop()
        for slot in range(len(blocks) + 1):
            blocks.insert(slot, [index])
            walk(index + 1, blocks)
            blocks.pop(slot)

    walk(0, [])
    return found


def _myszkowski_read(n: int, width: int, blocks: tuple[tuple[int, ...], ...]) -> list[int]:
    """Plaintext indexes in the order a Myszkowski read emits them."""
    from src.k4_eliminate import column_heights

    heights = column_heights(n, width)
    order: list[int] = []
    tallest = max(heights)
    for block in blocks:
        if len(block) == 1:
            column = block[0]
            order.extend(row * width + column for row in range(heights[column]))
            continue
        for row in range(tallest):
            for column in block:
                if row < heights[column]:
                    order.append(row * width + column)
    if len(order) != n or len(set(order)) != n:
        raise RuntimeError("Myszkowski read is not a permutation")
    return order


def _amsco_chunks(n: int, n_chunks: int, start_with_pair: bool) -> list[list[int]]:
    """Alternating single letters and digraphs, stored by chunk, top to bottom."""
    pattern = [2 if (index % 2 == 0) == start_with_pair else 1 for index in range(n_chunks)]
    chunks: list[list[int]] = [[] for _ in range(n_chunks)]
    index = 0
    while index < n:
        for chunk, size in enumerate(pattern):
            for _ in range(size):
                if index >= n:
                    return chunks
                chunks[chunk].append(index)
                index += 1
    return chunks


def _triangular_columns(n: int, descending_width: int | None = None) -> list[list[int]]:
    """Irregular column fill.

    ``descending_width`` writes rows of length w, w−1, …, 1 and repeats.
    Otherwise rows grow 1, 2, 3, … until the letters run out (an ascending triangle).
    """
    columns: list[list[int]] = []
    index = 0
    if descending_width is None:
        row_length = 1
        while index < n:
            take = min(row_length, n - index)
            for column in range(take):
                while len(columns) <= column:
                    columns.append([])
                columns[column].append(index)
                index += 1
            row_length += 1
        return columns
    while index < n:
        for row_length in range(descending_width, 0, -1):
            for column in range(min(row_length, n - index)):
                while len(columns) <= column:
                    columns.append([])
                columns[column].append(index)
                index += 1
                if index >= n:
                    return columns
    return columns


def _panel_columns() -> list[list[int]]:
    """The copper rows that hold K4: 4 letters, then 31, 31, 31."""
    columns: list[list[int]] = [[] for _ in range(31)]
    for start, stop in ((0, 4), (4, 35), (35, 66), (66, 97)):
        for offset, index in enumerate(range(start, stop)):
            columns[offset].append(index)
    return columns


def _crib_positions(read_order: list[int], crib_indexes: list[int]) -> list[int]:
    locate = {plain: cipher for cipher, plain in enumerate(read_order)}
    return [locate[plain] for plain in crib_indexes]


def _forced_key(
    cipher_positions: list[int],
    plain_positions: list[int],
    implied: list[int],
    period: int,
    composition: str,
) -> tuple[dict[int, int] | None, bool]:
    """Return the forced residue keys and whether two cribs shared a residue.

    A map that never puts two cribs on one residue is ``vacuous``: it cannot
    fail, and it does not support the period either. A shared residue that
    disagrees eliminates the cell. A shared residue that agrees is a real hit.
    """
    forced: dict[int, int] = {}
    collided = False
    for slot, cipher_at in enumerate(cipher_positions):
        residue = plain_positions[slot] % period if composition == "VT" else cipher_at % period
        key_i = implied[slot]
        if residue in forced:
            collided = True
            if forced[residue] != key_i:
                return None, True
        else:
            forced[residue] = key_i
    return forced, collided


def transposition_census(
    ciphertext: str,
    cribs: dict[int, str],
    periods: range = range(1, 27),
    families: tuple[str, ...] = ("vigenere", "beaufort"),
    include_myszkowski: bool = True,
    include_width21_search: bool = True,
    node_budget: int = 20_000,
) -> dict:
    """Crib census for the width-7 / width-21 seam.

    A cell is eliminated when some crib pair demands two different key indexes
    on one residue. A cell is consistent when it does not. Consistency is not
    a plaintext. Width-21 keyed columnar is a budgeted backtrack; everything
    else in this function is a finished enumeration or a single route.
    """
    import itertools

    from src.k4_eliminate import columnar_permutation, key_index
    from src.k4_wave2 import boustrophedon_map, spiral_map

    n = len(ciphertext)
    plain_positions = sorted(cribs)
    letters = [cribs[position] for position in plain_positions]
    implied_of = {
        (alphabet_name, family): [
            [key_index(alphabet[cipher_i], letter, alphabet, family) for letter in letters]
            for cipher_i in range(26)
        ]
        for alphabet_name, alphabet in ALPHABETS.items()
        for family in families
    }
    ct_index = [ord(character) - 65 for character in ciphertext]

    def implied_for(alphabet_name: str, family: str, cipher_positions: list[int]) -> list[int]:
        table = implied_of[(alphabet_name, family)]
        return [table[ct_index[cipher_at]][slot] for slot, cipher_at in enumerate(cipher_positions)]

    counts = {"eliminated": 0, "consistent": 0, "vacuous": 0, "inconclusive": 0}
    by_family: dict[str, dict[str, int]] = {}
    fully_determined = 0
    min_free: int | None = None
    best_quad = None
    best_row: dict | None = None
    scored: list[dict] = []
    empty_bucket = {"eliminated": 0, "consistent": 0, "vacuous": 0, "inconclusive": 0}

    def note(label: str, status: str) -> None:
        counts[status] += 1
        bucket = by_family.setdefault(label, dict(empty_bucket))
        bucket[status] += 1

    def consider_map(label: str, cipher_positions: list[int], detail: dict) -> None:
        nonlocal fully_determined, best_quad, best_row, min_free
        for alphabet_name, alphabet in ALPHABETS.items():
            for family in families:
                implied = implied_for(alphabet_name, family, cipher_positions)
                for composition in ("VT", "TV"):
                    for period in periods:
                        forced, collided = _forced_key(
                            cipher_positions, plain_positions, implied, period, composition
                        )
                        if forced is None:
                            note(label, "eliminated")
                            continue
                        if not collided:
                            note(label, "vacuous")
                            continue
                        note(label, "consistent")
                        n_free = period - len(forced)
                        if min_free is None or n_free < min_free:
                            min_free = n_free
                        if n_free != 0:
                            continue
                        fully_determined += 1
                        text = _decrypt_mapped(
                            ciphertext,
                            alphabet,
                            family,
                            period,
                            composition,
                            forced,
                            detail["plain_to_cipher"],
                        )
                        noncrib = noncrib_quadgram(text, cribs)
                        row = {
                            "label": label,
                            "alphabet": alphabet_name,
                            "family": family,
                            "period": period,
                            "composition": composition,
                            "n_free": 0,
                            "noncrib_quadgram_mean_log2": noncrib["mean_log2"],
                            "preview": text[:48],
                            "plaintext": text,
                        }
                        if best_quad is None or row["noncrib_quadgram_mean_log2"] > best_quad:
                            best_quad = row["noncrib_quadgram_mean_log2"]
                            best_row = row
                        if len(scored) < 8:
                            scored.append(row)

    def register(label: str, read_order: list[int]) -> None:
        plain_to_cipher = [0] * n
        for cipher_at, plain_at in enumerate(read_order):
            plain_to_cipher[plain_at] = cipher_at
        cipher_positions = [plain_to_cipher[plain] for plain in plain_positions]
        consider_map(label, cipher_positions, {"plain_to_cipher": plain_to_cipher})

    # Fixed routes at the two widths Bean's grid suggests, plus the copper's own columns.
    for width in (7, 21):
        identity = tuple(range(width))
        reversed_order = tuple(reversed(identity))
        for direction, order in (("ltr", identity), ("rtl", reversed_order)):
            for bottom in (False, True):
                mapping = columnar_permutation(n, width, order, bottom)
                read = [0] * n
                for plain_at, cipher_at in enumerate(mapping):
                    read[cipher_at] = plain_at
                register(f"columnar-route-w{width}-{direction}-{'up' if bottom else 'down'}", read)
        register(f"boustrophedon-w{width}", [boustrophedon_map(n, width).index(i) for i in range(n)])
        register(f"spiral-w{width}", [spiral_map(n, width).index(i) for i in range(n)])
    panel = _panel_columns()
    for direction, columns in (
        ("ltr", panel),
        ("rtl", list(reversed(panel))),
    ):
        read = [plain for column in columns for plain in column]
        register(f"panel-columns-{direction}", read)
        read_up = [plain for column in columns for plain in reversed(column)]
        register(f"panel-columns-{direction}-up", read_up)

    # Keyed columnar, width 7: every column order. Width 21 is searched below.
    for order in itertools.permutations(range(7)):
        mapping = columnar_permutation(n, 7, order, False)
        read = [0] * n
        for plain_at, cipher_at in enumerate(mapping):
            read[cipher_at] = plain_at
        register("columnar-keyed-w7", read)

    # AMSCO, chunk counts 5–7, both phases, every chunk order.
    for n_chunks in (5, 6, 7):
        for start_with_pair in (False, True):
            chunks = _amsco_chunks(n, n_chunks, start_with_pair)
            phase = "pair" if start_with_pair else "single"
            for perm in itertools.permutations(range(n_chunks)):
                read = [plain for chunk_id in perm for plain in chunks[chunk_id]]
                register(f"amsco-w{n_chunks}-{phase}", read)

    # Descending triangle of width 7, every column order. Ascending triangle is wider.
    triangle7 = _triangular_columns(n, descending_width=7)
    for perm in itertools.permutations(range(len(triangle7))):
        read = [plain for column_id in perm for plain in triangle7[column_id]]
        register("triangle-descending-w7", read)

    if include_myszkowski:
        for width in (5, 6, 7):
            for blocks in _ordered_partitions(width):
                register(f"myszkowski-w{width}", _myszkowski_read(n, width, blocks))

    inconclusive = []
    if include_width21_search:
        from src.k4_frontier import search_composite

        for alphabet_name, alphabet in ALPHABETS.items():
            for family in families:
                for composition in ("VT", "TV"):
                    for period in periods:
                        result = search_composite(
                            ciphertext,
                            cribs,
                            21,
                            period,
                            alphabet,
                            family,
                            composition,
                            node_budget=node_budget,
                        )
                        status = result["status"]
                        if status == "inconclusive":
                            note("columnar-keyed-w21", "inconclusive")
                            inconclusive.append(
                                {"alphabet": alphabet_name, "family": family, "period": period, "order": composition}
                            )
                        else:
                            note("columnar-keyed-w21", "eliminated" if status == "eliminated" else "consistent")

    ascending = _triangular_columns(n)
    triangle_backtrack = _irregular_backtrack_counts(
        ciphertext, cribs, ascending, periods, families, node_budget
    )
    for status, count in triangle_backtrack["counts"].items():
        counts[status] += count
        bucket = by_family.setdefault("triangle-ascending", {"eliminated": 0, "consistent": 0, "inconclusive": 0})
        bucket[status] += count

    if best_row is not None:
        summary = english_summary(best_row.pop("plaintext"))
        best_row["word_coverage"] = summary["word_coverage"]
        best_row["trigram_mean_log2"] = summary["trigram_mean_log2"]
        best_row["quadgram_mean_log2"] = summary["quadgram_mean_log2"]
    for row in scored:
        row.pop("plaintext", None)
    return {
        "counts": counts,
        "by_family": by_family,
        "fully_determined": fully_determined,
        "min_free_residues_among_real_hits": min_free,
        "best_fully_determined": best_row,
        "scored_fully_determined_sample": scored,
        "width21_inconclusive": inconclusive[:20],
        "width21_inconclusive_count": len(inconclusive),
        "ascending_triangle_columns": len(ascending),
        "box": {
            "periods": [periods.start, periods.stop - 1],
            "families": list(families),
            "alphabets": list(ALPHABETS),
            "compositions": ["VT", "TV"],
            "myszkowski_widths": [5, 6, 7] if include_myszkowski else [],
            "amsco_chunks": [5, 6, 7],
            "keyed_columnar_widths": [7, 21],
            "routes": [7, 21],
            "width21_node_budget": node_budget,
        },
    }


def _decrypt_mapped(
    ciphertext: str,
    alphabet: str,
    family: str,
    period: int,
    composition: str,
    forced: dict[int, int],
    plain_to_cipher: list[int],
) -> str:
    """Decrypt one transposition-plus-periodic cell. Missing residues use key index 0."""
    n = len(ciphertext)
    intermediate = [""] * n
    if composition == "VT":
        for plain_at, cipher_at in enumerate(plain_to_cipher):
            key_i = forced.get(plain_at % period, 0)
            plain_i = decrypt_index(alphabet.index(ciphertext[cipher_at]), key_i, family)
            intermediate[plain_at] = alphabet[plain_i]
        return "".join(intermediate)
    cipher_to_plain = [0] * n
    for plain_at, cipher_at in enumerate(plain_to_cipher):
        cipher_to_plain[cipher_at] = plain_at
    for cipher_at in range(n):
        key_i = forced.get(cipher_at % period, 0)
        plain_i = decrypt_index(alphabet.index(ciphertext[cipher_at]), key_i, family)
        intermediate[cipher_to_plain[cipher_at]] = alphabet[plain_i]
    return "".join(intermediate)


def _irregular_backtrack_counts(
    ciphertext: str,
    cribs: dict[int, str],
    columns: list[list[int]],
    periods: range,
    families: tuple[str, ...],
    node_budget: int,
) -> dict:
    """Budgeted existence search for one irregular column set, across the period box."""
    from src.k4_eliminate import key_index

    n = len(ciphertext)
    specs = []
    for indexes in columns:
        cells = tuple(
            (offset, plain, cribs[plain]) for offset, plain in enumerate(indexes) if plain in cribs
        )
        specs.append((len(indexes), cells))
    counts = {"eliminated": 0, "consistent": 0, "inconclusive": 0}
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in families:
            for composition in ("VT", "TV"):
                for period in periods:
                    nodes = 0
                    found = False
                    exhausted = True

                    def place(cursor: int, remaining: list[int], forced: dict[int, int]) -> None:
                        nonlocal nodes, found, exhausted
                        if found:
                            return
                        if cursor == n:
                            found = sum(remaining) == 0
                            return
                        nodes += 1
                        if nodes > node_budget:
                            exhausted = False
                            return
                        for group, (height, cells) in enumerate(specs):
                            if remaining[group] == 0 or cursor + height > n:
                                continue
                            delta: list[tuple[int, int]] = []
                            ok = True
                            seen: dict[int, int] = {}
                            for offset, plain, letter in cells:
                                cipher_at = cursor + offset
                                residue = plain % period if composition == "VT" else cipher_at % period
                                implied = key_index(ciphertext[cipher_at], letter, alphabet, family)
                                previous = forced[residue] if residue in forced else seen.get(residue)
                                if previous is None:
                                    seen[residue] = implied
                                    if residue not in forced:
                                        delta.append((residue, implied))
                                elif previous != implied:
                                    ok = False
                                    break
                            if not ok:
                                continue
                            for residue, implied in delta:
                                forced[residue] = implied
                            remaining[group] -= 1
                            place(cursor + height, remaining, forced)
                            remaining[group] += 1
                            for residue, _implied in delta:
                                del forced[residue]
                            if found or not exhausted:
                                return

                    place(0, [1] * len(specs), {})
                    if found:
                        counts["consistent"] += 1
                    elif exhausted:
                        counts["eliminated"] += 1
                    else:
                        counts["inconclusive"] += 1
    return {"counts": counts, "n_columns": len(columns)}


def anneal_arbitrary_tableau(
    ciphertext: str,
    cribs: dict[int, str],
    period: int,
    steps: int = 4000,
    seed: int = 8,
) -> dict:
    """Complete an arbitrary repeating tableau, one permutation per key letter.

    Crib pairs freeze ciphertext→plaintext in that residue. The other images
    are a permutation of the leftover plaintext letters and are swapped to
    raise the quadgram score. This is the model in which the rows need not be
    shifts of one alphabet. A residue that the cribs already contradict cannot
    be repaired by those swaps; ``structural_clashes`` counts that obstruction.
    """
    rng = random.Random(seed)
    forced: list[dict[str, str]] = [dict() for _ in range(period)]
    clashes = 0
    for position, plain in cribs.items():
        residue = position % period
        cipher = ciphertext[position]
        current = forced[residue].get(cipher)
        plain_used = plain in forced[residue].values()
        if current is None and not plain_used:
            forced[residue][cipher] = plain
        elif current != plain:
            clashes += 1
    rows: list[dict[str, str]] = []
    frozen_ciphers: list[set[str]] = []
    for residue in range(period):
        used = set(forced[residue].values())
        free_plains = [letter for letter in STANDARD_ALPHABET if letter not in used]
        rng.shuffle(free_plains)
        row = dict(forced[residue])
        for cipher in STANDARD_ALPHABET:
            if cipher not in row:
                row[cipher] = free_plains.pop()
        rows.append(row)
        frozen_ciphers.append(set(forced[residue]))

    def decrypt() -> str:
        return "".join(rows[index % period][character] for index, character in enumerate(ciphertext))

    text = decrypt()
    current = float(quadgram_logprob(text)["mean_log2"]) - 5.0 * clashes
    best = (current, text)
    for step in range(steps):
        residue = rng.randrange(period)
        free = [letter for letter in STANDARD_ALPHABET if letter not in frozen_ciphers[residue]]
        if len(free) < 2:
            continue
        left, right = rng.sample(free, 2)
        rows[residue][left], rows[residue][right] = rows[residue][right], rows[residue][left]
        trial_text = decrypt()
        trial = float(quadgram_logprob(trial_text)["mean_log2"]) - 5.0 * clashes
        temperature = 0.08 * (1 - step / max(steps, 1))
        if trial >= current or (
            temperature > 0 and rng.random() < math.exp((trial - current) / max(temperature, 1e-6))
        ):
            current = trial
            text = trial_text
            if trial > best[0]:
                best = (trial, trial_text)
        else:
            rows[residue][left], rows[residue][right] = rows[residue][right], rows[residue][left]
    summary = english_summary(best[1])
    noncrib = noncrib_quadgram(best[1], cribs)
    return {
        "period": period,
        "steps": steps,
        "seed": seed,
        "structural_clashes": clashes,
        "objective": best[0],
        "quadgram_mean_log2": summary["quadgram_mean_log2"],
        "noncrib_quadgram_mean_log2": noncrib["mean_log2"],
        "trigram_mean_log2": summary["trigram_mean_log2"],
        "word_coverage": summary["word_coverage"],
        "crib_matches": sum(best[1][position] == letter for position, letter in cribs.items()),
        "plaintext": best[1],
    }


def is_english_solve(summary: dict, k1_trigram: float, null_99: float | None) -> bool:
    """Full 97-letter English, near the K1 control, and above the matched null."""
    if summary.get("n_letters") != 97:
        return False
    if summary.get("word_coverage", 0) < 0.60:
        return False
    if summary.get("trigram_mean_log2", -99) < k1_trigram - 0.75:
        return False
    if null_99 is not None and summary.get("noncrib_quadgram_mean_log2", summary.get("quadgram_mean_log2", -99)) <= null_99:
        return False
    return True
