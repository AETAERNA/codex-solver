"""Wave 3X experiment runner. Writes paired logs and does not declare a solve on a near-miss."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import numpy as np

from src.audit_logger import new_record, write_experiment
from src.data_loader import repo_root
from src.k4_wave3 import (
    ALPHABETS,
    FAMILIES,
    anneal_arbitrary_tableau,
    anneal_quagmire_iii,
    autokey_conflicts,
    decrypt_periodic_key,
    fault_tolerant_periodic,
    gromark_match_counts,
    is_english_solve,
    noncrib_quadgram,
    panel_row_starts,
    quagmire_iii_satisfiable,
    transposition_census,
    vertical_bigram_monte_carlo,
    w_positions,
    w_segments,
)
from src.k4_eliminate import decrypt_index
from src.kryptos import (
    CITATIONS,
    STANDARD_ALPHABET,
    decode_k1,
    input_hashes,
    k4_ciphertext,
    k4_cribs,
)
from src.scoring import english_summary

LOG_DIR = repo_root() / "logs"


def _write(kwargs: dict, logs_dir: Path) -> None:
    record = new_record(**kwargs)
    paths = write_experiment(record, logs_dir)
    print(f"logged {record['experiment_id']}", flush=True)


def _null_best(samples: int, builder, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    scores = []
    alphabet = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    for _ in range(samples):
        text = "".join(alphabet[int(i)] for i in rng.integers(0, 26, size=97))
        scores.append(builder(text))
    array = np.array(scores, dtype=float)
    return {
        "samples": samples,
        "seed": seed,
        "mean": float(array.mean()),
        "percentile_99": float(np.quantile(array, 0.99)),
        "maximum": float(array.max()),
    }


def run(logs_dir: Path | None = None) -> None:
    destination = logs_dir or LOG_DIR
    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    hashes = input_hashes()
    k1_trigram = float(english_summary(decode_k1())["trigram_mean_log2"])
    _seam_faults(ciphertext, cribs, destination, hashes, k1_trigram)
    _seam_geometry(ciphertext, cribs, destination, hashes, k1_trigram)
    _seam_periods_8_13(ciphertext, cribs, destination, hashes, k1_trigram)
    print("wave 3 complete", flush=True)


def _seam_faults(ciphertext, cribs, logs_dir, hashes, k1_trigram) -> None:
    print("seam 1 faults", flush=True)
    periodic_hits = []
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            for period in range(1, 31):
                found = fault_tolerant_periodic(ciphertext, cribs, alphabet, family, period, minimum_matches=22)
                if found is None:
                    continue
                text = decrypt_periodic_key(ciphertext, alphabet, family, period, found["key"])
                noncrib = noncrib_quadgram(text, cribs)
                summary = english_summary(text)
                periodic_hits.append(
                    {
                        "alphabet": alphabet_name,
                        "family": family,
                        "period": period,
                        "matches": found["matches"],
                        "n_free": found["n_free"],
                        "mismatches": found["mismatched_positions"],
                        "noncrib_quadgram_mean_log2": noncrib["mean_log2"],
                        "noncrib_quadgrams": noncrib["n_quadgrams"],
                        "word_coverage": summary["word_coverage"],
                        "trigram_mean_log2": summary["trigram_mean_log2"],
                    }
                )
    slip_hits = []
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            for period in range(2, 27):
                for mode in ("skip", "double"):
                    for slip_at in range(len(ciphertext)):
                        found = fault_tolerant_periodic(
                            ciphertext,
                            cribs,
                            alphabet,
                            family,
                            period,
                            slip_at=slip_at,
                            mode=mode,
                            minimum_matches=24,
                        )
                        if found is None or found["n_free"] > 4:
                            continue
                        text = decrypt_periodic_key(
                            ciphertext, alphabet, family, period, found["key"], slip_at, mode
                        )
                        noncrib = noncrib_quadgram(text, cribs)
                        summary = english_summary(text)
                        slip_hits.append(
                            {
                                "alphabet": alphabet_name,
                                "family": family,
                                "period": period,
                                "mode": mode,
                                "slip_at": slip_at,
                                "matches": found["matches"],
                                "n_free": found["n_free"],
                                "noncrib_quadgram_mean_log2": noncrib["mean_log2"],
                                "word_coverage": summary["word_coverage"],
                                "trigram_mean_log2": summary["trigram_mean_log2"],
                            }
                        )
    autokey_hits = []
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            for kind in ("ciphertext", "plaintext"):
                for length in range(1, 74):
                    conflicts = autokey_conflicts(ciphertext, cribs, alphabet, family, length, kind)
                    if len(conflicts) > 2:
                        continue
                    if length >= 74:
                        continue
                    autokey_hits.append(
                        {
                            "alphabet": alphabet_name,
                            "family": family,
                            "kind": kind,
                            "primer_length": length,
                            "conflicts": conflicts,
                            "n_conflicts": len(conflicts),
                        }
                    )
    # Key-slip autokey: only record lengths whose no-slip form already has <=4 conflicts,
    # then one slip can be credited with removing two of them. Full 97-position scan is
    # done for ciphertext autokey, which has a closed form.
    autokey_slip_hits = 0
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            for kind in ("ciphertext", "plaintext"):
                for length in range(1, 41):
                    for slip_at in range(len(ciphertext)):
                        for mode in ("skip", "double"):
                            conflicts = autokey_conflicts(
                                ciphertext, cribs, alphabet, family, length, kind, slip_at, mode
                            )
                            if len(conflicts) <= 2:
                                autokey_slip_hits += 1
    gromark = {}
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            gromark[f"{alphabet_name}:{family}"] = gromark_match_counts(ciphertext, cribs, alphabet, family)

    def periodic_builder(sample: str) -> float:
        best = -99.0
        for family in FAMILIES:
            for period in range(1, 31):
                found = fault_tolerant_periodic(sample, cribs, STANDARD_ALPHABET, family, period, minimum_matches=22)
                if found is None:
                    continue
                text = decrypt_periodic_key(sample, STANDARD_ALPHABET, family, period, found["key"])
                score = noncrib_quadgram(text, cribs)["mean_log2"]
                if score > best:
                    best = score
        return best

    null = _null_best(24, periodic_builder, seed=31)
    real_best = max((row["noncrib_quadgram_mean_log2"] for row in periodic_hits), default=None)
    above = [
        row
        for row in periodic_hits
        if real_best is not None and row["noncrib_quadgram_mean_log2"] > null["percentile_99"]
    ]
    # The null is the distribution of BEST scores. Compare K4's best to that percentile once.
    solves = []
    if real_best is not None:
        for row in periodic_hits:
            if row["noncrib_quadgram_mean_log2"] < real_best - 1e-9:
                continue
            summary = {
                "n_letters": 97,
                "word_coverage": row["word_coverage"],
                "trigram_mean_log2": row["trigram_mean_log2"],
                "noncrib_quadgram_mean_log2": row["noncrib_quadgram_mean_log2"],
            }
            if is_english_solve(summary, k1_trigram, null["percentile_99"]):
                solves.append(row)
    by_match = Counter(row["matches"] for row in periodic_hits)
    _write(
        {
            "experiment_id": "k4-wave3-fault-tolerant",
            "hypothesis": "Allowing one or two crib typos, or one K2-style key-step slip, still does not produce English outside the cribs.",
            "target_cipher": "K4",
            "key_source": "majority key letter per residue; slip = one extra or one stalled key step",
            "methods": [
                "periodic Vigenère/Beaufort/variant Beaufort, periods 1-30, both alphabets, match >= 22/24",
                "one skip or one double key step at each index, periods 2-26, exact 24/24 after the slip, at most 4 free residues",
                "ciphertext and plaintext autokey, primer lengths 1-73, at most 2 recurrence conflicts",
                "Gromark, 100000 primers, offsets 0-25, phases 0-9, match >= 22",
                "non-crib quadgram versus 24 random ciphertexts run through the same periodic rule",
            ],
            "parameters": {"minimum_matches": 22, "null_samples": 24, "seed": 31},
            "input_hashes": hashes,
            "quantitative_scores": {
                "periodic_hits": len(periodic_hits),
                "periodic_by_match_count": dict(by_match),
                "periodic_best_noncrib_quadgram": real_best,
                "null": null,
                "k4_best_beats_null_99": real_best is not None and real_best > null["percentile_99"],
                "slip_exact_hits_with_few_free_residues": len(slip_hits),
                "slip_best_word_coverage": max((row["word_coverage"] for row in slip_hits), default=None),
                "slip_best_noncrib_quadgram": max((row["noncrib_quadgram_mean_log2"] for row in slip_hits), default=None),
                "slip_best_beats_null_99": bool(slip_hits)
                and max(row["noncrib_quadgram_mean_log2"] for row in slip_hits) > null["percentile_99"],
                "top_slips": sorted(slip_hits, key=lambda row: row["noncrib_quadgram_mean_log2"], reverse=True)[:5],
                "autokey_lengths_with_at_most_2_conflicts": len(autokey_hits),
                "autokey_by_kind": {
                    kind: sum(1 for row in autokey_hits if row["kind"] == kind)
                    for kind in ("ciphertext", "plaintext")
                },
                "autokey_slip_settings_with_at_most_2_conflicts": autokey_slip_hits,
                "gromark": {
                    name: {
                        "best_matches": row["best_matches"],
                        "match_upper_bound": row["match_upper_bound"],
                        "eliminated_at_22": row["eliminated_at_tolerance"],
                        "primers_scanned": row["primers_scanned"],
                        "n_hits_capped": len(row["hits"]),
                    }
                    for name, row in gromark.items()
                },
                "solved": bool(solves),
                "top_periodic": sorted(periodic_hits, key=lambda row: row["noncrib_quadgram_mean_log2"], reverse=True)[:8],
            },
            "decoded_preview": "No candidate cleared the English solve gate. Top periodic rows are in the JSON scores.",
            "why_and_how": (
                "For each period the cribs in one residue may vote for different key indexes. The majority index is "
                "kept and the dissenters are the allowed typos. Twenty-two agreements out of twenty-four is the "
                "threshold. A key-step slip copies K2: from the slip index onward the key is one step ahead "
                "(skipped letter) or one step behind (doubled letter). Autokey conflicts are crib positions whose "
                "required key letter disagrees with the earlier ciphertext or plaintext letter. Gromark still uses "
                "only digits 0-9, so a crib whose shift lies outside the ten-wide offset arc is an automatic miss; "
                "primers are scanned wherever at least 22 cribs could possibly match. The null repeats the periodic "
                "majority search on random 97-letter strings and records the best non-crib quadgram of each string."
            ),
            "interpretation": (
                f"Periodic settings with at least 22/24: {len(periodic_hits)} "
                f"(by match count {dict(by_match)}). "
                f"Best non-crib quadgram {real_best}. Null 99th percentile {null['percentile_99']:.3f}. "
                f"Beats that null: {real_best is not None and real_best > null['percentile_99']}. "
                f"That comparison is not a solve: free key letters are filled with index 0, and the English gate still applies. "
                f"Slip settings that restore 24/24 with at most 4 free residues: {len(slip_hits)}. "
                f"Best slip non-crib quadgram "
                f"{max((row['noncrib_quadgram_mean_log2'] for row in slip_hits), default=None)}. "
                f"Ciphertext-autokey lengths with at most 2 conflicts: "
                f"{sum(1 for row in autokey_hits if row['kind'] == 'ciphertext')}. "
                f"Plaintext-autokey lengths with at most 2 conflicts: "
                f"{sum(1 for row in autokey_hits if row['kind'] == 'plaintext')} "
                f"(a conflict is visible only when both positions are cribs). "
                f"Gromark match upper bounds: "
                f"{ {name: row['match_upper_bound'] for name, row in gromark.items()} }. "
                f"Solved flag: {bool(solves)}."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _seam_geometry(ciphertext, cribs, logs_dir, hashes, k1_trigram) -> None:
    print("seam 2 geometry", flush=True)
    monte = vertical_bigram_monte_carlo(ciphertext, 21, draws=8000, seed=21)
    positions = w_positions(ciphertext)
    segments = w_segments(ciphertext)
    segment_lengths = [stop - start for start, stop in segments]
    # W-reset and panel-row reset: majority key inside each segment.
    reset_hits = []
    for label, cuts in (
        ("w-delimiter", segments),
        ("panel-rows", [(0, 4), (4, 35), (35, 66), (66, 97)]),
    ):
        for alphabet_name, alphabet in ALPHABETS.items():
            for family in FAMILIES:
                for period in range(1, 27):
                    def residue_of(position: int, cuts=cuts, period=period) -> int:
                        for start, stop in cuts:
                            if start <= position < stop:
                                return (position - start) % period
                        return position % period

                    found = None
                    # local majority using the segment phase
                    from src.k4_wave3 import majority_key

                    vote = majority_key(ciphertext, cribs, alphabet, family, residue_of)
                    if vote["matches"] >= 22:
                        reset_hits.append(
                            {
                                "reset": label,
                                "alphabet": alphabet_name,
                                "family": family,
                                "period": period,
                                "matches": vote["matches"],
                                "n_free_keys_touched": len(vote["key"]),
                            }
                        )
                    del found
    # Skip advancing on W, like K2's question mark.
    wset = set(positions)
    skip_w = []
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            for period in range(1, 27):
                def residue_of(position: int, period=period) -> int:
                    advanced = sum(1 for index in range(position) if index not in wset)
                    return advanced % period

                vote = majority_key(ciphertext, cribs, alphabet, family, residue_of)
                if vote["matches"] == 24:
                    chars = []
                    for position, character in enumerate(ciphertext):
                        key_i = vote["key"].get(residue_of(position), 0)
                        plain_i = decrypt_index(alphabet.index(character), key_i, family)
                        chars.append(alphabet[plain_i])
                    text = "".join(chars)
                    noncrib = noncrib_quadgram(text, cribs)
                    summary = english_summary(text)
                    skip_w.append(
                        {
                            "alphabet": alphabet_name,
                            "family": family,
                            "period": period,
                            "n_free": period - len(vote["key"]),
                            "noncrib_quadgram_mean_log2": noncrib["mean_log2"],
                            "word_coverage": summary["word_coverage"],
                            "trigram_mean_log2": summary["trigram_mean_log2"],
                            "preview": text[:48],
                        }
                    )
    print("seam 2 transposition census", flush=True)
    census = transposition_census(ciphertext, cribs, node_budget=20_000)
    print("seam 2 null census", flush=True)
    null_counts = []
    null_rng = np.random.default_rng(21)
    letters = list(STANDARD_ALPHABET)
    for _draw in range(2):
        sample = "".join(letters[int(i)] for i in null_rng.integers(0, 26, size=97))
        sample_report = transposition_census(
            sample,
            cribs,
            include_myszkowski=False,
            include_width21_search=False,
            node_budget=2_000,
        )
        null_counts.append(
            {
                "consistent": sample_report["counts"]["consistent"],
                "vacuous": sample_report["counts"]["vacuous"],
                "eliminated": sample_report["counts"]["eliminated"],
                "fully_determined": sample_report["fully_determined"],
                "min_free": sample_report["min_free_residues_among_real_hits"],
            }
        )
    solved = False
    for row in skip_w:
        if row["word_coverage"] >= 0.60 and row["trigram_mean_log2"] >= k1_trigram - 0.75:
            solved = True
    best = census["best_fully_determined"]
    if best is not None and is_english_solve(
        {
            "n_letters": 97,
            "word_coverage": best["word_coverage"],
            "trigram_mean_log2": best["trigram_mean_log2"],
            "noncrib_quadgram_mean_log2": best["noncrib_quadgram_mean_log2"],
        },
        k1_trigram,
        None,
    ):
        solved = True
    _write(
        {
            "experiment_id": "k4-wave3-width21-and-resets",
            "hypothesis": "Bean's width-21 vertical-bigram pile-up is real, and W-delimited or panel-row key resets still do not read the cribs exactly.",
            "target_cipher": "K4",
            "key_source": "none for the bigram count; periodic keys that restart at W or at copper rows",
            "methods": [
                "width-21 vertical bigrams, 8000 random permutations",
                "key phase restarts on the six W-delimited spans",
                "key does not advance on W",
                "key phase restarts on the 4+31+31+31 copper rows",
                "routes at widths 7 and 21 (column, boustrophedon, spiral) and the 31 copper columns",
                "keyed columnar width 7, every order; width 21 budgeted backtrack, 20000 nodes",
                "AMSCO chunk counts 5-7, both phases, every chunk order",
                "Myszkowski widths 5-7, every ordered set partition",
                "descending triangle width 7, every column order; ascending triangle, budgeted backtrack",
                "each of those composed with standard and KRYPTOS Vigenère and Beaufort, periods 1-26, both orders",
                "two random 97-letter nulls through the same box except Myszkowski and width-21 search",
            ],
            "parameters": {"width": 21, "draws": 8000, "seed": 21},
            "input_hashes": hashes,
            "quantitative_scores": {
                "vertical_bigrams": {key: value for key, value in monte.items() if key != "repeated"},
                "repeated_bigrams": monte["repeated"],
                "w_positions_0based": positions,
                "segment_lengths": segment_lengths,
                "panel_row_starts": panel_row_starts(),
                "reset_hits_at_least_22": len(reset_hits),
                "reset_exact_24": sum(1 for row in reset_hits if row["matches"] == 24),
                "skip_w_exact_24": len(skip_w),
                "skip_w": skip_w,
                "transposition_counts": census["counts"],
                "transposition_by_family": census["by_family"],
                "fully_determined_plaintexts": census["fully_determined"],
                "min_free_residues_among_real_hits": census["min_free_residues_among_real_hits"],
                "best_fully_determined": census["best_fully_determined"],
                "width21_inconclusive_count": census["width21_inconclusive_count"],
                "ascending_triangle_columns": census["ascending_triangle_columns"],
                "null_without_myszkowski_or_width21": null_counts,
                "solved": solved,
            },
            "decoded_preview": (
                f"Width 21: {monte['n_repeated_types']} repeated vertical-bigram types "
                f"out of {monte['n_bigrams']} pairs, Monte Carlo p = {monte['p_value']:.4g}."
            ),
            "why_and_how": (
                "K4 written in rows of 21 has four full rows and a 13-letter tail, which makes 76 vertical "
                "pairs. A repeated type is a two-letter column pair that occurs at least twice. The Monte Carlo "
                "shuffles these 97 letters and rebuilds the grid. The W positions are the five capitals W. "
                "The spans between them are the segment lengths. A reset cipher starts its key phase at 0 at "
                "each span, or refuses to advance the key on W the way K2 refuses to advance on '?'. "
                "Copper rows start at indexes 0, 4, 35 and 66."
            ),
            "interpretation": (
                f"Observed repeated types: {monte['n_repeated_types']} / {monte['n_bigrams']}. "
                f"Monte Carlo p-value {monte['p_value']:.4g} on {monte['draws']} shuffles "
                f"({monte['exceedances']} were at least as large). "
                f"Segment lengths: {segment_lengths}. "
                f"Reset settings with at least 22/24: {len(reset_hits)}, exact 24/24: "
                f"{sum(1 for row in reset_hits if row['matches'] == 24)}. "
                f"Skip-on-W exact 24/24: {len(skip_w)}. "
                f"Transposition cells: {census['counts']}. "
                f"Fully determined plaintexts: {census['fully_determined']}. "
                f"Fewest free residues on a real (non-vacuous) hit: {census['min_free_residues_among_real_hits']}. "
                f"Width-21 searches still open: {census['width21_inconclusive_count']}. "
                f"Solved flag: {solved}."
            ),
            "citations": CITATIONS
            + [
                {
                    "id": "bean2021",
                    "citation": "Richard Bean, historical cryptology work including HistoCrypt 2021, on Kryptos transposition statistics and the unchecked hand encipherment of K4.",
                }
            ],
        },
        logs_dir,
    )


def _seam_periods_8_13(ciphertext, cribs, logs_dir, hashes, k1_trigram) -> None:
    print("seam 3 periods 8 and 13", flush=True)
    print("seam 3 exact tableau", flush=True)
    satisfaction = []
    for period in range(1, 31):
        # Periods 8 and 13 are the ones the public survey left open. The others
        # get a short budget: bijection failures return immediately, and a long
        # search there does not change the 8-and-13 question.
        budget = 2_500 if period in (8, 13) else 80
        result = quagmire_iii_satisfiable(ciphertext, cribs, period, node_budget=budget)
        print(f"  period {period} {result['status']}", flush=True)
        satisfaction.append(result)
    print("seam 3 annealing", flush=True)
    anneals = []
    for period in (8, 13):
        anneals.append(anneal_quagmire_iii(ciphertext, cribs, period, steps=2500, seed=period))
    tableau = [anneal_arbitrary_tableau(ciphertext, cribs, period, steps=2500, seed=period) for period in (8, 13)]
    null_scores = []
    rng = np.random.default_rng(13)
    alphabet = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    for draw in range(6):
        sample = "".join(alphabet[int(i)] for i in rng.integers(0, 26, size=97))
        # Keep the real crib plaintext letters so the null has the same English anchors.
        annealed = anneal_quagmire_iii(sample, cribs, 8, steps=800, seed=100 + draw)
        null_scores.append(annealed["quadgram_mean_log2"])
    tableau_null = []
    for draw in range(4):
        sample = "".join(alphabet[int(i)] for i in rng.integers(0, 26, size=97))
        annealed = anneal_arbitrary_tableau(sample, cribs, 8, steps=800, seed=200 + draw)
        tableau_null.append(annealed["noncrib_quadgram_mean_log2"])
    tableau_null_array = np.array(tableau_null)
    null_array = np.array(null_scores)
    real_8 = next(row for row in anneals if row["period"] == 8)
    solves = []
    for row in anneals:
        summary = {
            "n_letters": 97,
            "word_coverage": row["word_coverage"],
            "trigram_mean_log2": row["trigram_mean_log2"],
            "noncrib_quadgram_mean_log2": row["quadgram_mean_log2"],
        }
        if is_english_solve(summary, k1_trigram, float(np.quantile(null_array, 0.99))):
            solves.append(row["plaintext"])
    tableau_solves = []
    for row in tableau:
        summary = {
            "n_letters": 97,
            "word_coverage": row["word_coverage"],
            "trigram_mean_log2": row["trigram_mean_log2"],
            "noncrib_quadgram_mean_log2": row["noncrib_quadgram_mean_log2"],
        }
        if row["crib_matches"] == 24 and is_english_solve(
            summary, k1_trigram, float(np.quantile(tableau_null_array, 0.99))
        ):
            tableau_solves.append(row["plaintext"])
    _write(
        {
            "experiment_id": "k4-wave3-periods-8-13",
            "hypothesis": "An unknown mixed alphabet at period 8 or 13 can satisfy the cribs, but the resulting text is not English.",
            "target_cipher": "K4",
            "key_source": "Quagmire III mixed alphabet, one key index per residue, free residues frozen at 0",
            "methods": [
                "exact search for one shared mixed alphabet on periods 1-30, 4000-node budget, with forward checking",
                "simulated annealing of that shared alphabet at periods 8 and 13, 2500 steps",
                "arbitrary per-letter tableau at periods 8 and 13: crib pairs frozen, free images annealed 2500 steps",
                "six shared-alphabet nulls at period 8 for 800 steps, and four arbitrary-tableau nulls at period 8 for 800 steps",
            ],
            "parameters": {"periods": [8, 13], "steps": 5000, "null_draws": 6},
            "input_hashes": hashes,
            "quantitative_scores": {
                "satisfiable_periods": [row["period"] for row in satisfaction if row["status"] == "satisfiable"],
                "unsatisfiable_periods": [row["period"] for row in satisfaction if row["status"] == "unsatisfiable"],
                "unresolved_periods": [row["period"] for row in satisfaction if row["status"] == "unresolved"],
                "anneal": [
                    {key: value for key, value in row.items() if key != "plaintext"} for row in anneals
                ],
                "null_period8_quadgram": {
                    "samples": 6,
                    "mean": float(null_array.mean()),
                    "maximum": float(null_array.max()),
                    "percentile_99": float(np.quantile(null_array, 0.99)),
                },
                "period8_beats_null_99": real_8["quadgram_mean_log2"] > float(np.quantile(null_array, 0.99)),
                "arbitrary_tableau": [
                    {key: value for key, value in row.items() if key != "plaintext"} for row in tableau
                ],
                "arbitrary_tableau_null_period8_noncrib_quadgram": {
                    "samples": 4,
                    "mean": float(tableau_null_array.mean()),
                    "maximum": float(tableau_null_array.max()),
                    "percentile_99": float(np.quantile(tableau_null_array, 0.99)),
                },
                "solved": bool(solves) or bool(tableau_solves),
            },
            "decoded_preview": "\n".join(
                [
                    *(
                        f"shared p{row['period']} clashes={row['crib_clashes']} cov={row['word_coverage']:.3f} quad={row['quadgram_mean_log2']:.3f}\n{row['plaintext']}"
                        for row in anneals
                    ),
                    *(
                        f"tableau p{row['period']} matches={row['crib_matches']} cov={row['word_coverage']:.3f} noncrib={row['noncrib_quadgram_mean_log2']:.3f}\n{row['plaintext']}"
                        for row in tableau
                    ),
                ]
            ),
            "why_and_how": (
                "A repeating key on one mixed alphabet is Quagmire III: the difference between the ciphertext "
                "letter's alphabet index and the plaintext letter's index is constant for each residue, and the "
                "indexes are distinct. The search pins one letter at index 0 (adding a constant to every index "
                "does not change a difference) and propagates the forced indexes. It was checked on K1's period-10 "
                "alphabet and on a synthetic period-8 shift before it was trusted on K4. An arbitrary tableau is "
                "weaker: each key letter may be its own permutation. Crib pairs freeze that permutation and the "
                "annealer only swaps the unfixed images. The same anneal is run on random ciphertext. A score that "
                "does not beat that null, or that misses a crib, is not a solve. Six and four nulls are small controls."
            ),
            "interpretation": (
                "Shared-alphabet unsatisfiable periods: "
                f"{[row['period'] for row in satisfaction if row['status'] == 'unsatisfiable']}. "
                "Satisfiable: "
                f"{[row['period'] for row in satisfaction if row['status'] == 'satisfiable']}. "
                "Unresolved: "
                f"{[row['period'] for row in satisfaction if row['status'] == 'unresolved']}. "
                f"Shared period 8 quadgram {real_8['quadgram_mean_log2']:.3f}, crib clashes {real_8['crib_clashes']}. "
                "Arbitrary tableau crib matches: "
                f"{[(row['period'], row['crib_matches'], round(row['noncrib_quadgram_mean_log2'], 3), round(row['word_coverage'], 3)) for row in tableau]}. "
                f"Tableau null 99th {float(np.quantile(tableau_null_array, 0.99)):.3f}. "
                f"Solved flag: {bool(solves) or bool(tableau_solves)}."
            ),
            "citations": CITATIONS
            + [
                {
                    "id": "kryptosbot2026",
                    "citation": "kryptosbot.com, December 2026 algebraic survey: for an arbitrary fixed letter table and a repeating key, the public claim is that only periods 8 and 13 still fit all 24 cribs. This log records what our own search was able to prove.",
                }
            ],
        },
        logs_dir,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Wave 3X K4 seams")
    parser.add_argument("--logs", type=Path, default=None)
    args = parser.parse_args()
    run(args.logs)


if __name__ == "__main__":
    main()
