"""Run Wave 2 and append timestamped logs. Does not declare a K4 solution on a score alone."""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from src.audit_logger import new_record, write_experiment
from src.data_loader import repo_root
from src.k4_eliminate import ALPHABETS, FAMILIES, decrypt_index, key_index
from src.k4_frontier import (
    best_composite_completion,
    crib_preserved_null,
    enumerate_composite,
    matched_optimizer_null,
    search_composite,
)
from src.k4_wave2 import (
    best_corpus_running_key,
    bifid_impossible,
    gromark_scan,
    gromark_stream,
    mask_catalogue,
    mask_periodic_ok,
    progressive_per_character,
    progressive_sweep,
    quagmire_status,
    running_key_fragments,
    trifid_period_clash,
    trifid_square,
)
from src.kryptos import (
    CITATIONS,
    KRYPTOS_ALPHABET,
    STANDARD_ALPHABET,
    decode_k1,
    decode_k2,
    decode_k3,
    input_hashes,
    k4_ciphertext,
    k4_cribs,
    load_kryptos,
)
from src.scoring import english_summary

LOG_DIR = repo_root() / "logs"


def _write(kwargs: dict, logs_dir: Path) -> None:
    record = new_record(**kwargs)
    paths = write_experiment(record, logs_dir)
    print(f"logged {record['experiment_id']} -> {paths['json']}", flush=True)


def _is_solve(summary: dict, k1_trigram: float, null_99: float) -> bool:
    """A solve is a full 97-letter English reading that also clears the null.

    The bar is the solved K1 control, not a trigram that merely beats shuffled
    crib letters. Word coverage has to look like the solved sections as well.
    """
    return bool(
        summary.get("n_letters") == 97
        and summary.get("word_coverage", 0) >= 0.60
        and summary.get("trigram_mean_log2", -99) >= k1_trigram - 0.75
        and summary.get("trigram_mean_log2", -99) > null_99
    )


def _frontier_job(payload: dict) -> dict:
    return classify_composite(**payload)


def run_frontier(ciphertext: str, cribs: dict[int, str], logs_dir: Path, hashes: dict) -> list[dict]:
    """Reclassify the Wave 1 box. Enumerate only the cells the backtracker cannot finish."""
    jobs = []
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            for order in ("VT", "TV"):
                for width in range(2, 11):
                    for period in range(1, 31):
                        jobs.append(
                            {
                                "ciphertext": ciphertext,
                                "cribs": cribs,
                                "width": width,
                                "period": period,
                                "alphabet": alphabet,
                                "family": family,
                                "order": order,
                                "bottom_to_top": False,
                                "node_budget": 120_000,
                                "_alphabet_name": alphabet_name,
                            }
                        )
    print(f"frontier cells {len(jobs)}", flush=True)
    # The backtracker is fast for almost every cell. Run it in-process so the
    # cipher strings are not pickled 3,240 times, and enumerate the leftovers
    # in a process pool.
    quick_results = []
    inconclusive = []
    for index, job in enumerate(jobs):
        name = job.pop("_alphabet_name")
        result = search_composite(**job)
        result["alphabet_name"] = name
        result["alphabet"] = job["alphabet"]
        if result["status"] == "inconclusive":
            inconclusive.append((name, job))
        else:
            quick_results.append(result)
        if (index + 1) % 400 == 0:
            print(f"  backtrack {index + 1}/{len(jobs)}", flush=True)
    print(f"backtrack inconclusive {len(inconclusive)}; enumerating", flush=True)
    enumerated = []
    if inconclusive:
        enum_jobs = []
        for name, job in inconclusive:
            enum_jobs.append((name, {key: value for key, value in job.items() if key != "node_budget"}))
        with ProcessPoolExecutor(max_workers=4) as pool:
            futures = []
            for name, job in enum_jobs:
                futures.append((name, pool.submit(enumerate_composite, **job)))
            for name, future in futures:
                result = future.result()
                result["alphabet_name"] = name
                result["via"] = "enumeration"
                enumerated.append(result)
    results = quick_results + enumerated
    counts = Counter(row["status"] for row in results)
    was_inconclusive = len(inconclusive)
    still = sum(1 for row in enumerated if row["status"] == "inconclusive")
    _write(
        {
            "experiment_id": "k4-wave2-composite-frontier",
            "hypothesis": "A higher-budget backtracker plus full enumeration of widths 9 and 10 decides the 39 Wave 1 inconclusive composite cells.",
            "target_cipher": "K4",
            "key_source": "columnar column order plus a periodic key",
            "methods": [
                "constraint backtracking with crib-heavy column order and identical-column grouping",
                "exhaustive column-order enumeration when the budget does not finish",
                "widths 2-10, periods 1-30, both orders, both alphabets, three families",
            ],
            "parameters": {"cells": len(jobs), "node_budget": 120_000, "wave1_inconclusive": 39},
            "input_hashes": hashes,
            "quantitative_scores": {
                "eliminated": counts.get("eliminated", 0),
                "consistent": counts.get("consistent", 0),
                "inconclusive": counts.get("inconclusive", 0),
                "sent_to_enumeration": was_inconclusive,
                "enumeration_still_inconclusive": still,
                "enumeration_eliminated": sum(1 for row in enumerated if row["status"] == "eliminated"),
                "enumeration_consistent": sum(1 for row in enumerated if row["status"] == "consistent"),
            },
            "decoded_preview": "No plaintext. This log only classifies crib consistency.",
            "why_and_how": (
                "Wave 1 stopped 39 cells at 40,000 nodes, almost all of them widths 9 and 10. "
                "Those widths have 362,880 and 3,628,800 column orders. The backtracker now tries "
                "crib-heavy columns first and treats columns with the same crib pattern as one branch. "
                "Anything still unfinished is decided by walking every column order, with no budget. "
                "Eliminated means every order contradicted a crib. Consistent means at least one order "
                "did not. Consistent is not a reading of K4."
            ),
            "interpretation": (
                f"Of {len(results)} cells, {counts.get('eliminated', 0)} are eliminated, "
                f"{counts.get('consistent', 0)} are crib-consistent, and {counts.get('inconclusive', 0)} "
                f"remain unfinished. {was_inconclusive} cells needed enumeration; "
                f"{sum(1 for row in enumerated if row['status'] == 'eliminated')} of those were eliminated and "
                f"{sum(1 for row in enumerated if row['status'] == 'consistent')} became consistent."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )
    return [row for row in results if row["status"] == "consistent"]


def run_scores(ciphertext: str, cribs: dict[int, str], consistent: list[dict], logs_dir: Path, hashes: dict, k1_trigram: float) -> None:
    print(f"scoring {len(consistent)} consistent cells", flush=True)
    null = crib_preserved_null(len(ciphertext), cribs, samples=2000, seed=19)
    scored = []
    for index, result in enumerate(consistent):
        completion = best_composite_completion(ciphertext, cribs, result, result["alphabet"], passes=2)
        scored.append(
            {
                "alphabet": result["alphabet_name"],
                "family": result["family"],
                "order": result["order"],
                "width": result["width"],
                "period": result["period"],
                "n_free": completion["n_free"],
                "trigram_mean_log2": completion["trigram_mean_log2"],
                "quadgram_mean_log2": completion["quadgram_mean_log2"],
                "word_coverage": completion["word_coverage"],
                "crib_matches": completion["crib_matches"],
                "plaintext": completion["plaintext"],
                "result": result,
                "completion": completion,
            }
        )
        if (index + 1) % 50 == 0:
            print(f"  scored {index + 1}", flush=True)
    scored.sort(key=lambda row: row["trigram_mean_log2"], reverse=True)
    top = scored[:8]
    matched = []
    for row in top[:5]:
        control = matched_optimizer_null(
            ciphertext, cribs, row["result"], row["result"]["alphabet"], row["completion"], replicates=24, seed=23
        )
        matched.append(
            {
                "cell": f"{row['alphabet']}:{row['family']}:{row['order']}:w{row['width']}:p{row['period']}",
                "candidate_trigram": row["trigram_mean_log2"],
                "matched_null_99": control["trigram_percentile_99"],
                "exceeds_matched_99": (
                    control["trigram_percentile_99"] is not None
                    and row["trigram_mean_log2"] > control["trigram_percentile_99"]
                ),
                "replicates": control["replicates"],
            }
        )
    trigram_99 = float(null["trigram_percentile_99"])
    exceed_crib_null = [row for row in scored if row["trigram_mean_log2"] > trigram_99]
    solves = []
    for row in scored:
        summary = {
            "n_letters": 97,
            "word_coverage": row["word_coverage"],
            "trigram_mean_log2": row["trigram_mean_log2"],
        }
        if _is_solve(summary, k1_trigram, trigram_99):
            solves.append(row["plaintext"])
    _write(
        {
            "experiment_id": "k4-wave2-composite-scores",
            "hypothesis": "No crib-consistent columnar-plus-periodic completion is English outside the 24 cribs.",
            "target_cipher": "K4",
            "key_source": "best trigram fill of the unfixed key residues; crib residues stay fixed",
            "methods": [
                "coordinate ascent on free key letters, two passes, 26 choices each",
                "trigram objective; quadgram and word coverage measured after the fact",
                "crib-preserved null, 2000 samples, 99th percentile",
                "matched optimizer null on the top 5 cells, 24 replicates",
            ],
            "parameters": {"cells_scored": len(scored), "null_samples": 2000, "seed": 19},
            "input_hashes": hashes,
            "quantitative_scores": {
                "cells_scored": len(scored),
                "crib_preserved_null": null,
                "k1_trigram_mean_log2": k1_trigram,
                "best_trigram_mean_log2": scored[0]["trigram_mean_log2"] if scored else None,
                "best_quadgram_mean_log2": scored[0]["quadgram_mean_log2"] if scored else None,
                "best_word_coverage": scored[0]["word_coverage"] if scored else None,
                "cells_above_crib_null_99": len(exceed_crib_null),
                "matched_optimizer_null": matched,
                "solved": bool(solves),
                "top_cells": [
                    {
                        "cell": f"{row['alphabet']}:{row['family']}:{row['order']}:w{row['width']}:p{row['period']}",
                        "n_free": row["n_free"],
                        "trigram_mean_log2": row["trigram_mean_log2"],
                        "quadgram_mean_log2": row["quadgram_mean_log2"],
                        "word_coverage": row["word_coverage"],
                        "crib_matches": row["crib_matches"],
                        "exceeds_crib_null_99": row["trigram_mean_log2"] > trigram_99,
                    }
                    for row in top
                ],
            },
            "decoded_preview": "\n".join(
                f"{row['alphabet']}:{row['family']}:{row['order']}:w{row['width']}:p{row['period']} "
                f"tri={row['trigram_mean_log2']:.3f} cov={row['word_coverage']:.3f}\n{row['plaintext']}"
                for row in top[:5]
            ),
            "why_and_how": (
                "Each consistent cell still has unfixed key letters. Those letters are filled by coordinate "
                "ascent on the trigram score, with the crib-forced residues held fixed, and the crib match is "
                "checked afterwards. The crib-preserved null keeps EASTNORTHEAST and BERLINCLOCK in place and "
                "draws the other 73 letters uniformly. Beating that 99th percentile is weak, because the "
                "candidate was searched and the null was not. The matched null reruns the same ascent after "
                "replacing only the ciphertext letters the cribs do not determine. A solve also has to reach "
                "K1's trigram level and a word coverage of at least 0.60."
            ),
            "interpretation": (
                f"Best trigram mean is {scored[0]['trigram_mean_log2'] if scored else None}; "
                f"crib-preserved 99th percentile is {trigram_99:.3f}; "
                f"K1 is {k1_trigram:.3f}. "
                f"{len(exceed_crib_null)} optimized cells sit above the unoptimized crib-preserved 99th percentile. "
                f"Matched-null comparisons: {matched}. "
                f"Solved flag: {bool(solves)}. Previews are search maxima, not a proposed plaintext."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def run(logs_dir: Path | None = None) -> None:
    destination = logs_dir or LOG_DIR
    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    hashes = input_hashes()
    k1_summary = english_summary(decode_k1())
    k1_trigram = float(k1_summary["trigram_mean_log2"])
    consistent = run_frontier(ciphertext, cribs, destination, hashes)
    run_scores(ciphertext, cribs, consistent, destination, hashes, k1_trigram)
    _run_gromark(ciphertext, cribs, destination, hashes, k1_trigram)
    _run_progressive(ciphertext, cribs, destination, hashes, k1_trigram)
    _run_running_key(ciphertext, cribs, destination, hashes, k1_trigram)
    _run_quagmire(ciphertext, cribs, destination, hashes)
    _run_fractionating(ciphertext, cribs, destination, hashes)
    _run_masks(ciphertext, cribs, destination, hashes, k1_trigram)
    print("wave 2 complete", flush=True)


def _score_gate(text: str, k1_trigram: float, null_99: float) -> dict:
    summary = english_summary(text)
    summary["solved"] = _is_solve(summary, k1_trigram, null_99)
    return summary


def _run_gromark(ciphertext, cribs, logs_dir, hashes, k1_trigram) -> None:
    print("gromark", flush=True)
    reports = {}
    plaintexts = []
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            report = gromark_scan(ciphertext, cribs, alphabet, family)
            reports[f"{alphabet_name}:{family}"] = {
                "feasible_offsets": report["feasible_offsets"],
                "n_offsets_eliminated_by_window": len(report["offsets_eliminated_by_window"]),
                "primers_checked_on_feasible_offsets": report["primers_checked_on_feasible_offsets"],
                "hits": report["hits"],
                "eliminated": report["eliminated"],
            }
            for hit in report["hits"]:
                digits = [int(character) for character in hit["primer"]]
                stream = gromark_stream(digits, len(ciphertext) + hit["phase"])
                chars = []
                for index, character in enumerate(ciphertext):
                    key = (stream[index + hit["phase"]] + hit["offset"]) % 26
                    chars.append(alphabet[decrypt_index(alphabet.index(character), key, family)])
                plaintexts.append("".join(chars))
    null = crib_preserved_null(len(ciphertext), cribs, samples=400, seed=29)
    solved = []
    for text in plaintexts:
        if _score_gate(text, k1_trigram, float(null["trigram_percentile_99"]))["solved"]:
            solved.append(text)
    _write(
        {
            "experiment_id": "k4-wave2-gromark",
            "hypothesis": "K4 is not a Gromark cipher: no 5-digit primer, phase, or alphabet offset meets all 24 cribs.",
            "target_cipher": "K4",
            "key_source": "ACA Gromark primer 00000-99999; d[i]=(d[i-5]+d[i-4]) mod 10; shift=(digit+offset) mod 26",
            "methods": [
                "window test: a digit key only covers 10 consecutive shifts",
                "exhaustive primer scan on every offset that passes the window",
                "phases 0-9",
                "standard and KRYPTOS alphabets",
                "Vigenère, Beaufort, variant Beaufort",
            ],
            "parameters": {"primers": 100000, "offsets": 26, "phases": 10},
            "input_hashes": hashes,
            "quantitative_scores": {"models": reports, "survivor_plaintexts": len(plaintexts), "solved": bool(solved)},
            "decoded_preview": plaintexts[0] if plaintexts else "No primer survived the cribs.",
            "why_and_how": (
                "The ACA Gromark extends a 5-digit primer by appending the units digit of the sum of the digits "
                "five and four places back. The running digit is only 0 through 9. An extra alphabet offset adds "
                "the same constant to every digit, so the 24 required shifts must sit inside some arc of ten "
                "consecutive residues mod 26. If they do not, every primer fails, which is an exhaustive result "
                "rather than a sample. Offsets that do fit are checked for all 100,000 primers and phases 0 through 9."
            ),
            "interpretation": (
                "A model is eliminated when its hit list is empty. "
                + " ".join(
                    f"{name}: {'eliminated' if row['eliminated'] else 'SURVIVOR'} "
                    f"({row['n_offsets_eliminated_by_window']} offsets fail the 10-wide window)."
                    for name, row in reports.items()
                )
                + f" Solved flag: {bool(solved)}."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _run_progressive(ciphertext, cribs, logs_dir, hashes, k1_trigram) -> None:
    print("progressive", flush=True)
    reports = {}
    solved = []
    null = crib_preserved_null(len(ciphertext), cribs, samples=400, seed=31)
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            sweep = progressive_sweep(ciphertext, cribs, alphabet, family)
            for row in sweep["per_character_plaintexts"]:
                gate = _score_gate(row["plaintext"], k1_trigram, float(null["trigram_percentile_99"]))
                row["trigram_mean_log2"] = gate["trigram_mean_log2"]
                row["word_coverage"] = gate["word_coverage"]
                row["solved"] = gate["solved"]
                if gate["solved"]:
                    solved.append(row["plaintext"])
            reports[f"{alphabet_name}:{family}"] = {
                "per_character_survivors": sweep["per_character_survivors"],
                "per_period_eliminated": sweep["per_period_eliminated"],
                "per_period_survivor_count": len(sweep["per_period_survivors"]),
                "per_period_cells": sweep["per_period_cells"],
                "per_character_details": [
                    {
                        "delta": row["delta"],
                        "trigram_mean_log2": row.get("trigram_mean_log2"),
                        "word_coverage": row.get("word_coverage"),
                        "solved": row.get("solved"),
                    }
                    for row in sweep["per_character_plaintexts"]
                ],
            }
    _write(
        {
            "experiment_id": "k4-wave2-progressive-key",
            "hypothesis": "No progressive-key Vigenère, Beaufort, or variant Beaufort carries the 24 cribs.",
            "target_cipher": "K4",
            "key_source": "base key plus a fixed step delta in 1..25, either every letter or every period repeat",
            "methods": [
                "per-character: K_i = base + i*delta",
                "per-period: K_i = base[i mod p] + (i // p)*delta, periods 1-30",
                "both alphabets and three families",
            ],
            "parameters": {"deltas": [1, 25], "periods": [1, 30]},
            "input_hashes": hashes,
            "quantitative_scores": {"models": reports, "solved": bool(solved)},
            "decoded_preview": "Per-character survivors, if any, are fully determined plaintexts and are scored in the JSON.",
            "why_and_how": (
                "A per-character progressive key is fixed by one crib and a delta: every later crib either agrees "
                "or kills that delta. A per-period progressive key allows a different base letter on each residue, "
                "but the same residue must agree after the delta steps are removed. Both checks are exhaustive "
                "inside deltas 1..25 and periods 1..30. Delta 0 is ordinary Vigenère and was already tested."
            ),
            "interpretation": (
                "Per-character counts are the number of deltas, out of 25, that decrypt every crib. "
                "Per-period counts are eliminated cells out of 750 (30 periods × 25 deltas) per model. "
                f"Solved flag: {bool(solved)}."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _run_running_key(ciphertext, cribs, logs_dir, hashes, k1_trigram) -> None:
    print("running key", flush=True)
    corpus = load_kryptos()
    texts = {
        "K1-plain": decode_k1(corpus),
        "K1-cipher": corpus["sections"]["K1"]["ciphertext"],
        "K2-plain-corrected": decode_k2(True, corpus),
        "K2-cipher-corrected": corpus["sections"]["K2"]["ciphertext_corrected"],
        "K3-plain": decode_k3(corpus),
        "K3-cipher": "".join(ch for ch in corpus["sections"]["K3"]["ciphertext"] if ch.isalpha()),
    }
    fragments = {}
    alignments = {}
    solved = []
    null = crib_preserved_null(len(ciphertext), cribs, samples=400, seed=37)
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            key = f"{alphabet_name}:{family}"
            parts = running_key_fragments(ciphertext, cribs, alphabet, family)
            summary_east = english_summary(parts["eastnortheast_21_33"])
            summary_berlin = english_summary(parts["berlinclock_63_73"])
            fragments[key] = {
                "eastnortheast": parts["eastnortheast_21_33"],
                "berlinclock": parts["berlinclock_63_73"],
                "east_trigram_mean_log2": summary_east["trigram_mean_log2"],
                "east_ioc": letter_ioc_safe(parts["eastnortheast_21_33"]),
                "east_words": summary_east["dictionary_words_preview"],
                "berlin_trigram_mean_log2": summary_berlin["trigram_mean_log2"],
                "berlin_ioc": letter_ioc_safe(parts["berlinclock_63_73"]),
                "berlin_words": summary_berlin["dictionary_words_preview"],
            }
            alignment = best_corpus_running_key(ciphertext, cribs, alphabet, family, texts)
            if alignment["plaintext"]:
                gate = _score_gate(alignment["plaintext"], k1_trigram, float(null["trigram_percentile_99"]))
                alignment["trigram_mean_log2"] = gate["trigram_mean_log2"]
                alignment["word_coverage"] = gate["word_coverage"]
                alignment["solved"] = gate["solved"]
                if gate["solved"]:
                    solved.append(alignment["plaintext"])
            alignments[key] = {
                "best_crib_matches": alignment["matches"],
                "crib_total": alignment["crib_total"],
                "source": alignment["name"],
                "wrap": alignment["wrap"],
                "reversed": alignment["reversed"],
                "offset": alignment["offset"],
                "solved": alignment.get("solved", False),
            }
    _write(
        {
            "experiment_id": "k4-wave2-running-key",
            "hypothesis": "The key letters demanded by the two crib spans are not English, and they are not a shift of K1–K3.",
            "target_cipher": "K4",
            "key_source": "exact keystream implied by the cribs; then K1–K3 plaintexts and ciphertexts, forward and reversed",
            "methods": [
                "K = C-P, C+P, or P-C in the standard or KRYPTOS alphabet",
                "trigram, dictionary segmentation, and IoC on each exact fragment",
                "alignment search over solved sections",
            ],
            "parameters": {"spans": ["[21:34]", "[63:74]"]},
            "input_hashes": hashes,
            "quantitative_scores": {"fragments": fragments, "alignments": alignments, "solved": bool(solved)},
            "decoded_preview": "\n".join(
                f"{name}: {row['eastnortheast']} | {row['berlinclock']}" for name, row in fragments.items()
            ),
            "why_and_how": (
                "On a contiguous crib the running-key letters are not a search. Each confirmed plaintext letter "
                "and the ciphertext letter under it fix one key letter in the chosen tableau. The two spans are "
                "13 and 11 letters. They are scored as English and compared with K1, whose trigram mean is about -11. "
                "The same required letters are then slid across K1–K3, forward and reversed, with and without "
                "repeating the text. A total hit would decrypt K4 with that running key and face the same solve gate."
            ),
            "interpretation": (
                "The six exact keystream pairs are in the preview. "
                "None is a solve unless solved is true. "
                f"Solved flag: {bool(solved)}."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def letter_ioc_safe(text: str) -> float:
    from src.stats import letter_ioc

    return letter_ioc(text)


def _run_quagmire(ciphertext, cribs, logs_dir, hashes) -> None:
    print("quagmire", flush=True)
    reports = {}
    for kind in ("I", "II", "III", "IV"):
        eliminated = []
        open_periods = []
        reasons = Counter()
        for period in range(1, 27):
            status = quagmire_status(ciphertext, cribs, period, kind)
            if status["status"] == "eliminated":
                eliminated.append(period)
                reasons[status["reason"]] += 1
            else:
                open_periods.append(period)
        reports[kind] = {
            "eliminated_periods": eliminated,
            "n_eliminated": len(eliminated),
            "no_contradiction_periods": open_periods,
            "reasons": dict(reasons),
        }
    _write(
        {
            "experiment_id": "k4-wave2-quagmire",
            "hypothesis": "No unknown keyed alphabet makes Quagmire I–IV consistent with the cribs at periods 1–26.",
            "target_cipher": "K4",
            "key_source": "unknown mixed alphabet or alphabets, plus one shift per residue",
            "methods": [
                "bijection test: one key letter cannot encrypt one plaintext letter to two ciphertext letters",
                "equal-shift equations projected mod 2 and mod 13",
                "Quagmire I, II, III, and IV",
                "periods 1-26",
            ],
            "parameters": {"periods": [1, 26], "kinds": ["I", "II", "III", "IV"]},
            "input_hashes": hashes,
            "quantitative_scores": reports,
            "decoded_preview": "No plaintext. A period with no contradiction is not an alphabet and not a solution.",
            "why_and_how": (
                "Quagmire I mixes the plaintext alphabet and leaves the ciphertext alphabet straight. "
                "Quagmire II does the opposite. Quagmire III uses one mixed alphabet for both, which is the "
                "K1/K2 family when that alphabet is the KRYPTOS alphabet; here the alphabet is unknown. "
                "Quagmire IV uses two unknown alphabets. In every kind a single key letter is a bijection, so a "
                "residue that maps one plaintext letter to two ciphertext letters is impossible for every alphabet. "
                "The remaining equal-shift equations are checked mod 2 and mod 13. Failure of either projection "
                "eliminates the period over the integers mod 26. Passing both is not a constructed alphabet."
            ),
            "interpretation": (
                "Eliminated period counts: "
                + ", ".join(f"{kind} {row['n_eliminated']}/26" for kind, row in reports.items())
                + ". Periods listed as no_contradiction were not eliminated by these tests. They are not readings."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _run_fractionating(ciphertext, cribs, logs_dir, hashes) -> None:
    print("bifid/trifid", flush=True)
    bifid = bifid_impossible(ciphertext)
    squares = {
        "alphabetical": trifid_square("ABCDEFGHIJKLMNOPQRSTUVWXYZ#"),
        "kryptos": trifid_square(KRYPTOS_ALPHABET + "#"),
    }
    trifid = {}
    for name, square in squares.items():
        clashes = [period for period in range(2, 98) if trifid_period_clash(ciphertext, cribs, square, period)]
        trifid[name] = {
            "periods_tested": [2, 97],
            "periods_with_coordinate_clash": clashes,
            "n_clash": len(clashes),
            "n_without_clash": 96 - len(clashes),
        }
    _write(
        {
            "experiment_id": "k4-wave2-bifid-trifid",
            "hypothesis": "K4 is not a 5×5 bifid, and the standard and KRYPTOS trifid squares are checked period by period.",
            "target_cipher": "K4",
            "key_source": "5×5 I/J square, or a 3×3×3 square with a spare symbol",
            "methods": [
                "bifid alphabet-size obstruction",
                "trifid coordinate check on the alphabetical square and the KRYPTOS square, periods 2-97",
            ],
            "parameters": {"bifid_periods": [2, 97], "trifid_periods": [2, 97]},
            "input_hashes": hashes,
            "quantitative_scores": {"bifid": bifid, "trifid": trifid, "solved": False},
            "decoded_preview": "No plaintext. A trifid period without a coordinate clash is not a square that has been solved.",
            "why_and_how": (
                "A 5×5 bifid with I and J merged emits one of 25 letters. K4 contains 26 distinct letters, and it "
                "contains both I and J, so every period and every 5×5 square is impossible. A trifid square has "
                "27 cells, so 26 letters plus a spare symbol fit. Inside a period block the plaintext coordinates "
                "are written as layers, then rows, then columns, and re-read as the ciphertext triples. Where a "
                "crib fills a coordinate that the ciphertext triple also claims, the two values have to agree."
            ),
            "interpretation": (
                f"Bifid eliminated: {bifid['eliminated']}. "
                + " ".join(
                    f"Trifid {name}: {row['n_clash']} periods clash, {row['n_without_clash']} do not."
                    for name, row in trifid.items()
                )
                + " No trifid reading is claimed."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _run_masks(ciphertext, cribs, logs_dir, hashes, k1_trigram) -> None:
    print("masks", flush=True)
    masks = mask_catalogue(len(ciphertext))
    counts = Counter()
    determined = []
    null = crib_preserved_null(len(ciphertext), cribs, samples=400, seed=41)
    for name, permutation in masks:
        family_name = name.split("-")[0]
        for alphabet_name, alphabet in ALPHABETS.items():
            for family in FAMILIES:
                for order in ("VT", "TV"):
                    for period in range(1, 31):
                        forced: dict[int, int] = {}
                        ok = True
                        for plain_index, letter in cribs.items():
                            cipher_index = permutation[plain_index]
                            residue = plain_index % period if order == "VT" else cipher_index % period
                            implied = key_index(ciphertext[cipher_index], letter, alphabet, family)
                            if residue in forced and forced[residue] != implied:
                                ok = False
                                break
                            forced[residue] = implied
                        label = f"{family_name}:{order}"
                        if not ok:
                            counts[f"{label}:eliminated"] += 1
                            continue
                        counts[f"{label}:consistent"] += 1
                        if len(forced) == period:
                            key = [forced[residue] for residue in range(period)]
                            chars = []
                            for plain_index, character in enumerate(ciphertext):
                                cipher_index = permutation[plain_index]
                                residue = plain_index % period if order == "VT" else cipher_index % period
                                chars.append(
                                    alphabet[
                                        decrypt_index(
                                            alphabet.index(ciphertext[cipher_index]),
                                            key[residue],
                                            family,
                                        )
                                    ]
                                )
                            text = "".join(chars)
                            gate = _score_gate(text, k1_trigram, float(null["trigram_percentile_99"]))
                            if gate["word_coverage"] >= 0.45 or gate["solved"]:
                                determined.append(
                                    {
                                        "mask": name,
                                        "alphabet": alphabet_name,
                                        "family": family,
                                        "order": order,
                                        "period": period,
                                        "trigram_mean_log2": gate["trigram_mean_log2"],
                                        "word_coverage": gate["word_coverage"],
                                        "solved": gate["solved"],
                                        "plaintext": text,
                                    }
                                )
    solved = [row for row in determined if row["solved"]]
    _write(
        {
            "experiment_id": "k4-wave2-masking",
            "hypothesis": "A rail fence, boustrophedon, spiral, or decimation mask plus a periodic cipher does not read K4.",
            "target_cipher": "K4",
            "key_source": "one fixed permutation, then a periodic Vigenère-family key",
            "methods": [
                "rail fence, rails 2-15",
                "boustrophedon and clockwise spiral, widths 2-20",
                "decimation steps coprime to 97, which is every step 1-96",
                "periods 1-30, both orders, both alphabets, three families",
            ],
            "parameters": {"masks": len(masks), "periods": [1, 30]},
            "input_hashes": hashes,
            "quantitative_scores": {
                "counts": dict(counts),
                "fully_determined_high_coverage": [
                    {key: value for key, value in row.items() if key != "plaintext"} for row in determined[:20]
                ],
                "n_fully_determined_reported": len(determined),
                "solved": bool(solved),
            },
            "decoded_preview": "\n".join(row["plaintext"] for row in determined[:5]) or "No fully determined mask cleared the coverage filter.",
            "why_and_how": (
                "Scheidt has said publicly that K4 used a mask. These masks are the simple ones a 1990 hand cipher "
                "would actually use: a rail fence, a boustrophedon or spiral route, or a decimation. Each is one "
                "permutation, not a search over keys. After the permutation, a periodic cipher is tested exactly as "
                "in Wave 1. A cell whose every key residue is fixed by a crib is decrypted in full and scored. "
                "Thousands of underdetermined consistent cells are counted and not hill-climbed; climbing them would "
                "manufacture trigram scores."
            ),
            "interpretation": (
                f"Status counts: {dict(counts)}. "
                f"Fully determined texts reported: {len(determined)}. Solved flag: {bool(solved)}."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Wave 2 K4 elimination campaign")
    parser.add_argument("--logs", type=Path, default=None)
    args = parser.parse_args()
    run(args.logs)


if __name__ == "__main__":
    main()
