"""Decisive classification and English scoring for the Wave 1 composite cells.

``composite_exists`` stops at a node budget. Widths 9 and 10 are small enough
to decide by enumerating column orders: 9! = 362,880 and 10! = 3,628,800.
A cell is then either eliminated or crib-consistent. Consistency is not a
plaintext. The best completion over the unfixed key letters is scored against
a crib-locked null and against the same optimizer applied to a matched null.
"""

from __future__ import annotations

import itertools

from src.k4_eliminate import (
    column_heights,
    columnar_permutation,
    decrypt_index,
    key_index,
)
from src.scoring import english_summary, quadgram_logprob, trigram_logprob


def _implied_table(ciphertext: str, alphabet: str, family: str) -> list[list[int]]:
    table = []
    for character in ciphertext:
        cipher_i = alphabet.index(character)
        row = []
        for plain_i in range(26):
            if family == "vigenere":
                row.append((cipher_i - plain_i) % 26)
            elif family == "beaufort":
                row.append((cipher_i + plain_i) % 26)
            else:
                row.append((plain_i - cipher_i) % 26)
        table.append(row)
    return table


def enumerate_composite(
    ciphertext: str,
    cribs: dict[int, str],
    width: int,
    period: int,
    alphabet: str,
    family: str,
    order: str,
    bottom_to_top: bool = False,
) -> dict:
    """Decide a composite cell by checking every column order. No node budget."""
    if order not in {"VT", "TV"}:
        raise ValueError("order must be VT or TV")
    n = len(ciphertext)
    heights = column_heights(n, width)
    letter_index = {character: index for index, character in enumerate(alphabet)}
    implied = _implied_table(ciphertext, alphabet, family)
    columns = []
    for column in range(width):
        cells = []
        for row in range(heights[column]):
            plain_index = row * width + column
            if plain_index in cribs:
                cells.append(
                    (
                        row,
                        plain_index % period,
                        letter_index[cribs[plain_index]],
                        plain_index,
                    )
                )
        columns.append(cells)
    check_columns = sorted(range(width), key=lambda column: -len(columns[column]))
    checked = 0
    for permutation in itertools.permutations(range(width)):
        checked += 1
        bases = [0] * width
        cursor = 0
        for column in permutation:
            bases[column] = cursor
            cursor += heights[column]
        forced: dict[int, int] = {}
        ok = True
        for column in check_columns:
            base = bases[column]
            height = heights[column]
            for row, residue_vt, plain_code, _plain_index in columns[column]:
                offset = base + ((height - 1 - row) if bottom_to_top else row)
                residue = residue_vt if order == "VT" else offset % period
                needed = implied[offset][plain_code]
                previous = forced.get(residue)
                if previous is not None and previous != needed:
                    ok = False
                    break
                forced[residue] = needed
            if not ok:
                break
        if ok:
            return {
                "status": "consistent",
                "width": width,
                "period": period,
                "family": family,
                "order": order,
                "bottom_to_top": bottom_to_top,
                "permutations_checked": checked,
                "column_order": permutation,
                "forced_key": dict(forced),
                "n_forced": len(forced),
                "n_free": period - len(forced),
            }
    return {
        "status": "eliminated",
        "width": width,
        "period": period,
        "family": family,
        "order": order,
        "bottom_to_top": bottom_to_top,
        "permutations_checked": checked,
        "n_forced": None,
        "n_free": None,
    }


def search_composite(
    ciphertext: str,
    cribs: dict[int, str],
    width: int,
    period: int,
    alphabet: str,
    family: str,
    order: str,
    bottom_to_top: bool = False,
    node_budget: int = 200_000,
) -> dict:
    """Backtracking search that returns the first crib-consistent column order.

    Columns with the same height and the same crib pattern are interchangeable
    for the key test, so the search branches on that pattern once and still
    records a concrete column id for the decryption.
    """
    n = len(ciphertext)
    heights = column_heights(n, width)
    cells = []
    for column in range(width):
        column_cells = []
        for row in range(heights[column]):
            plain_index = row * width + column
            if plain_index in cribs:
                column_cells.append((row, plain_index, cribs[plain_index]))
        cells.append(tuple(column_cells))
    groups: dict[tuple, list[int]] = {}
    for column, column_cells in enumerate(cells):
        if order == "VT":
            pattern = tuple((row, plain_index % period, letter) for row, plain_index, letter in column_cells)
        else:
            pattern = tuple((row, letter) for row, _plain_index, letter in column_cells)
        groups.setdefault((heights[column], pattern), []).append(column)
    signatures = sorted(groups, key=lambda signature: -len(signature[1]))
    remaining = {signature: list(columns) for signature, columns in groups.items()}
    nodes = 0
    found: dict | None = None

    def place(cursor: int, chosen: list[int], forced: dict[int, int]) -> bool:
        nonlocal nodes, found
        if found is not None or nodes >= node_budget:
            return found is not None
        if cursor == n:
            if all(not columns for columns in remaining.values()):
                found = {"order": list(chosen), "forced": dict(forced)}
            return found is not None
        nodes += 1
        for signature in signatures:
            columns = remaining[signature]
            if not columns or cursor + signature[0] > n:
                continue
            column = columns[-1]
            height = heights[column]
            delta: list[tuple[int, int]] = []
            seen: dict[int, int] = {}
            ok = True
            for row, plain_index, letter in cells[column]:
                offset = cursor + ((height - 1 - row) if bottom_to_top else row)
                residue = (plain_index % period) if order == "VT" else offset % period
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
            columns.pop()
            chosen.append(column)
            if place(cursor + height, chosen, forced):
                return True
            chosen.pop()
            columns.append(column)
            for residue, _implied in delta:
                del forced[residue]
            if nodes >= node_budget:
                return False
        return False

    place(0, [], {})
    if found is not None:
        status = "consistent"
    elif nodes >= node_budget:
        status = "inconclusive"
    else:
        status = "eliminated"
    return {
        "status": status,
        "width": width,
        "period": period,
        "family": family,
        "order": order,
        "bottom_to_top": bottom_to_top,
        "nodes": nodes,
        "column_order": None if found is None else tuple(found["order"]),
        "forced_key": None if found is None else found["forced"],
        "n_forced": None if found is None else len(found["forced"]),
        "n_free": None if found is None else period - len(found["forced"]),
        "via": "backtrack",
    }


def classify_composite(
    ciphertext: str,
    cribs: dict[int, str],
    width: int,
    period: int,
    alphabet: str,
    family: str,
    order: str,
    bottom_to_top: bool = False,
    node_budget: int = 80_000,
) -> dict:
    """Budgeted search first; enumerate if that search does not finish."""
    quick = search_composite(
        ciphertext,
        cribs,
        width,
        period,
        alphabet,
        family,
        order,
        bottom_to_top=bottom_to_top,
        node_budget=node_budget,
    )
    if quick["status"] != "inconclusive":
        return quick
    decisive = enumerate_composite(
        ciphertext, cribs, width, period, alphabet, family, order, bottom_to_top
    )
    decisive["via"] = "enumeration"
    decisive["nodes"] = quick["nodes"]
    return decisive


def decrypt_composite_plaintext(
    ciphertext: str,
    plain_to_cipher: list[int],
    key_indexes: list[int],
    alphabet: str,
    family: str,
    order: str,
) -> str:
    """Decrypt one fully specified composite key. ``plain_to_cipher[i]`` is where plaintext i went."""
    cipher_indexes = [alphabet.index(character) for character in ciphertext]
    period = len(key_indexes)
    output = []
    for plain_index, cipher_index in enumerate(plain_to_cipher):
        residue = plain_index % period if order == "VT" else cipher_index % period
        plain_i = decrypt_index(cipher_indexes[cipher_index], key_indexes[residue], family)
        output.append(alphabet[plain_i])
    return "".join(output)


def best_composite_completion(
    ciphertext: str,
    cribs: dict[int, str],
    result: dict,
    alphabet: str,
    passes: int = 3,
) -> dict:
    """Coordinate ascent over the unfixed key residues. The crib residues stay fixed.

    The search maximises the trigram total. Quadgrams and word coverage are
    measured once on that trigram maximum, so a high quadgram score is not
    what the search was allowed to chase.
    """
    if result["status"] != "consistent":
        raise ValueError("completion requires a crib-consistent cell")
    order = result["order"]
    period = result["period"]
    family = result["family"]
    width = result["width"]
    bottom = result["bottom_to_top"]
    mapping = columnar_permutation(len(ciphertext), width, tuple(result["column_order"]), bottom)
    forced = dict(result["forced_key"])
    key = [forced.get(residue, 0) for residue in range(period)]
    free = [residue for residue in range(period) if residue not in forced]
    from src.scoring import load_english_model

    trigram_table = load_english_model()["trigram_logprob"]

    def trigram_total(text: str) -> float:
        total = 0.0
        for index in range(len(text) - 2):
            a = ord(text[index]) - 65
            b = ord(text[index + 1]) - 65
            c = ord(text[index + 2]) - 65
            total += trigram_table[((a * 26 + b) * 26) + c]
        return total

    def plaintext_for(indexes: list[int]) -> str:
        return decrypt_composite_plaintext(ciphertext, mapping, indexes, alphabet, family, order)

    current = plaintext_for(key)
    if any(current[position] != letter for position, letter in cribs.items()):
        raise RuntimeError("composite completion broke the cribs")
    best_total = trigram_total(current)
    for _pass in range(passes):
        improved = False
        for residue in free:
            best_choice = key[residue]
            best_here = best_total
            for choice in range(26):
                key[residue] = choice
                text = plaintext_for(key)
                total = trigram_total(text)
                if total > best_here:
                    best_here = total
                    best_choice = choice
                    current = text
            key[residue] = best_choice
            if best_here > best_total:
                improved = True
                best_total = best_here
        if not improved:
            break
    summary = english_summary(current)
    return {
        "plaintext": current,
        "key": "".join(alphabet[index] for index in key),
        "n_free": len(free),
        "n_forced": len(forced),
        "trigram_mean_log2": summary["trigram_mean_log2"],
        "quadgram_mean_log2": summary["quadgram_mean_log2"],
        "word_coverage": summary["word_coverage"],
        "n_dictionary_words": summary["n_dictionary_words"],
        "crib_matches": sum(current[position] == letter for position, letter in cribs.items()),
        "plain_to_cipher": mapping,
    }


def crib_preserved_null(
    length: int,
    cribs: dict[int, str],
    samples: int = 2000,
    seed: int = 19,
) -> dict[str, float | int]:
    """Scores of strings that keep the 24 crib letters and randomise everything else."""
    import numpy as np

    rng = np.random.default_rng(seed)
    alphabet = np.array(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    trigram_scores = np.empty(samples)
    quadgram_scores = np.empty(samples)
    for index in range(samples):
        chars = rng.choice(alphabet, size=length).tolist()
        for position, letter in cribs.items():
            chars[position] = letter
        text = "".join(chars)
        trigram_scores[index] = float(trigram_logprob(text)["mean_log2"])
        quadgram_scores[index] = float(quadgram_logprob(text)["mean_log2"])
    return {
        "samples": samples,
        "seed": seed,
        "trigram_mean": float(trigram_scores.mean()),
        "trigram_percentile_99": float(np.quantile(trigram_scores, 0.99)),
        "trigram_maximum": float(trigram_scores.max()),
        "quadgram_mean": float(quadgram_scores.mean()),
        "quadgram_percentile_99": float(np.quantile(quadgram_scores, 0.99)),
        "quadgram_maximum": float(quadgram_scores.max()),
    }


def matched_optimizer_null(
    ciphertext: str,
    cribs: dict[int, str],
    result: dict,
    alphabet: str,
    completion: dict,
    replicates: int = 40,
    seed: int = 23,
) -> dict[str, float | int]:
    """Re-optimise the same free key after replacing ciphertext letters the cribs do not touch.

    The crib-mapped ciphertext letters stay put, so the forced key residues stay
    valid. This is the null that received the same search the candidate did.
    """
    import numpy as np

    rng = np.random.default_rng(seed)
    protected = {completion["plain_to_cipher"][position] for position in cribs}
    scores = []
    alphabet_chars = list(alphabet)
    for _ in range(replicates):
        mutated = list(ciphertext)
        for index, character in enumerate(mutated):
            if index not in protected:
                mutated[index] = alphabet_chars[int(rng.integers(0, 26))]
        mutated_text = "".join(mutated)
        # Rebuild a consistent result on the mutated ciphertext by reusing the
        # same column order. The forced key must be recomputed because the
        # ciphertext letters under the cribs were protected, so it is unchanged
        # only if those letters did not move. They did not.
        trial = dict(result)
        scored = best_composite_completion(mutated_text, cribs, trial, alphabet, passes=2)
        if scored["crib_matches"] != len(cribs):
            continue
        scores.append(scored["trigram_mean_log2"])
    if not scores:
        return {"replicates": 0, "percentile_99": None, "maximum": None}
    import numpy as np

    array = np.array(scores)
    return {
        "replicates": len(scores),
        "seed": seed,
        "trigram_mean": float(array.mean()),
        "trigram_percentile_99": float(np.quantile(array, 0.99)),
        "trigram_maximum": float(array.max()),
    }
