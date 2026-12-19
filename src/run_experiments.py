"""Run the K1–K3 controls and the K4 elimination sweeps, and write the audit log.

The run is deterministic apart from the UTC timestamp on each file. Re-running
adds a new timestamped pair; it does not rewrite older logs.
"""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import numpy as np

from src.audit_logger import new_record, write_experiment
from src.data_loader import repo_root
from src.k4_eliminate import (
    ALPHABETS,
    FAMILIES,
    best_periodic_completion,
    ciphertext_autokey_sweep,
    composite_exists,
    crib_span,
    double_columnar_hits,
    monoalphabetic_test,
    periodic_sweep,
    plaintext_autokey_sweep,
    self_encryption_positions,
    transposition_inventory,
)
from src.kryptos import (
    CITATIONS,
    STANDARD_ALPHABET,
    crib_report,
    crib_score,
    input_hashes,
    k4_ciphertext,
    k4_cribs,
    load_kryptos,
    positive_controls,
)
from src.scoring import english_summary, score_random_baseline, trigram_logprob
from src.stats import letter_profile

LOG_DIR = repo_root() / "logs"


def _preview(text: str, limit: int = 220) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def _write(record_kwargs: dict, logs_dir: Path) -> None:
    record = new_record(**record_kwargs)
    paths = write_experiment(record, logs_dir)
    print(f"logged {record['experiment_id']} -> {paths['json']}")


def _control_logs(controls: dict, hashes: dict, logs_dir: Path) -> None:
    specs = [
        (
            "k1-positive-control",
            "K1",
            "K1 is the KRYPTOS-alphabet Vigenère cipher keyed by PALIMPSEST.",
            "KRYPTOS alphabet; keyword PALIMPSEST",
            controls["K1"],
            "Question marks do not occur. Encryption is index(C) = index(P) + index(K) in KRYPTOSABCDEFGHIJLMNQUVWXZ, and decryption subtracts. The stored plaintext is the published reading, including the intentional IQLUSION spelling.",
        ),
        (
            "k2-carved-positive-control",
            "K2",
            "The copper K2 ciphertext is the KRYPTOS-alphabet Vigenère cipher keyed by ABSCISSA. Literal question marks are not encrypted and do not step the key.",
            "KRYPTOS alphabet; keyword ABSCISSA; carved ciphertext",
            controls["K2_carved"],
            "The three '?' characters are copied through and the key does not advance on them. Advancing the key there produces garbage, which is why the rule is part of the control. The carved ending is WESTIDBYROWS because an S was left off the copper. UNDERGRUUND is the sculpture's reading (a ciphertext R where the worksheet had E).",
        ),
        (
            "k2-corrected-positive-control",
            "K2",
            "Restoring the omitted ciphertext S at 0-based index 364 yields Sanborn's intended K2 ending, WESTXLAYERTWO.",
            "KRYPTOS alphabet; keyword ABSCISSA; S inserted at index 364",
            controls["K2_corrected"],
            "Sanborn's 2006 correction says the omitted ciphertext letter is an S and the missing plaintext letter is the X of 'X LAYER TWO'. The letters before WEST are unchanged because the omission is after them, so the key phase up to that point matches the carved control.",
        ),
        (
            "k3-positive-control",
            "K3",
            "K3 is a double clockwise route transposition. Decrypting widths 24 then 8 recovers the published Carter paraphrase, including DESPARATLY.",
            "336 letters; terminal '?' excluded; rotate 90° clockwise at width 24, then at width 8",
            controls["K3"],
            "Write the 336 letters in rows of 24 and read columns left to right, bottom to top. Repeat at width 8. The same permutation is obtained by widths 8 then 24. The inverse, widths 42 then 14, regenerates the ciphertext. The '?' between K3 and K4 on the panel is a separator, not a cell of the rectangle.",
        ),
    ]
    for experiment_id, target, hypothesis, key_source, result, why in specs:
        profile = result["profile"]
        scores = english_summary(result["plaintext"])
        _write(
            {
                "experiment_id": experiment_id,
                "hypothesis": hypothesis,
                "target_cipher": target,
                "key_source": key_source,
                "methods": ["keyed Vigenère" if target != "K3" else "double rotational transposition", "English trigram score", "letter IoC and chi-squared"],
                "parameters": {"match": result["match"], "roundtrip": result.get("roundtrip")},
                "input_hashes": hashes,
                "quantitative_scores": {
                    "exact_plaintext_match": result["match"],
                    "roundtrip": result.get("roundtrip"),
                    "alternate_route_matches": result.get("alternate_route_matches"),
                    "ioc": profile["ioc"],
                    "chi2_english": profile["chi2_english"],
                    "chi2_p_value_scipy": profile["chi2_p_value_scipy"],
                    "entropy_bits": profile["entropy_bits"],
                    "trigram_mean_log2": scores["trigram_mean_log2"],
                    "word_coverage": scores["word_coverage"],
                    "n_dictionary_words": scores["n_dictionary_words"],
                },
                "decoded_preview": result["plaintext"],
                "why_and_how": why,
                "interpretation": (
                    "Positive control passed."
                    if result["match"] and result.get("roundtrip", True)
                    else "POSITIVE CONTROL FAILED. Do not trust downstream K4 tests until this is explained."
                ),
                "citations": CITATIONS,
            },
            logs_dir,
        )


def _k4_profile(ciphertext: str, cribs: dict[int, str], hashes: dict, logs_dir: Path) -> None:
    profile = letter_profile(ciphertext, monte_carlo_draws=4000, seed=4)
    scores = english_summary(ciphertext)
    crib_on_cipher = crib_score(ciphertext, cribs)
    inventory = transposition_inventory(ciphertext, cribs)
    _write(
        {
            "experiment_id": "k4-statistical-profile",
            "hypothesis": "K4's 97 ciphertext letters are statistically close to a flat alphabet and are not themselves English.",
            "target_cipher": "K4",
            "key_source": "none; the ciphertext is scored as a string",
            "methods": ["letter IoC", "Shannon entropy", "chi-squared vs English", "Monte Carlo chi-squared tail", "trigram score", "crib alignment"],
            "parameters": {"length": len(ciphertext), "monte_carlo_draws": 4000, "seed": 4},
            "input_hashes": hashes,
            "quantitative_scores": {
                "ioc": profile["ioc"],
                "random_ioc": profile["random_ioc"],
                "english_ioc_reference": profile["english_ioc_reference"],
                "entropy_bits": profile["entropy_bits"],
                "distinct_letters": profile["distinct_letters"],
                "chi2_english": profile["chi2_english"],
                "chi2_p_value_scipy": profile["chi2_p_value_scipy"],
                "chi2_p_value_monte_carlo": profile["chi2_p_value_monte_carlo"],
                "trigram_mean_log2": scores["trigram_mean_log2"],
                "word_coverage": scores["word_coverage"],
                "crib_letters_matching_ciphertext": crib_on_cipher["matches"],
                "transposition_possible": inventory["possible"],
                "letter_deficit": inventory["deficit"],
            },
            "decoded_preview": (
                "No plaintext is produced. Ciphertext: " + ciphertext
            ),
            "why_and_how": (
                "IoC is Σ f(f−1)/(N(N−1)). Equiprobable letters give 1/26 ≈ 0.0385; "
                "English prose is near 0.067. Chi-squared compares the 26 counts with "
                "the English frequency table (df = 25). Because several expected counts "
                "are below 5 at N = 97, a Monte Carlo tail from multinomial English draws "
                "is reported beside SciPy's chi-squared p-value. The trigram score is the "
                "mean log2 probability under the Austen model."
            ),
            "interpretation": (
                f"K4 IoC is {profile['ioc']:.5f}, beside the random baseline {profile['random_ioc']:.5f} "
                f"and the English reference {profile['english_ioc_reference']:.4f}. "
                f"Chi-squared against English is {profile['chi2_english']:.1f} "
                f"(SciPy p = {profile['chi2_p_value_scipy']:.3g}, Monte Carlo p = {profile['chi2_p_value_monte_carlo']:.3g}). "
                "The string uses all 26 letters. Treating the ciphertext as a candidate plaintext "
                f"matches {crib_on_cipher['matches']} of 24 crib letters, which is just the two "
                "positions where plaintext and ciphertext happen to be the same letter (S and K). "
                "This is a profile of the ciphertext, not a decryption."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _periodic_log(ciphertext: str, cribs: dict[int, str], hashes: dict, logs_dir: Path) -> dict:
    span = crib_span(cribs)
    sweeps = {}
    eliminated_sets = []
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            sweep = periodic_sweep(ciphertext, cribs, alphabet, family, 1, 96)
            sweeps[f"{alphabet_name}:{family}"] = {
                "eliminated_periods": sweep["eliminated_periods"],
                "consistent_periods": [row["period"] for row in sweep["consistent"]],
                "consistent_detail": [
                    {
                        "period": row["period"],
                        "n_forced": row["n_forced"],
                        "n_free": row["n_free"],
                        "key_preview": row["key_preview"],
                    }
                    for row in sweep["consistent"]
                    if row["period"] <= span["max_gap"]
                ],
            }
            eliminated_sets.append(tuple(sweep["eliminated_periods"]))
    shared = len(set(eliminated_sets)) == 1
    eliminated = list(eliminated_sets[0]) if shared else []
    informative = [period for period in range(1, span["first_vacuous_period"]) if period not in eliminated]
    mono = monoalphabetic_test(ciphertext, cribs)
    fixed = self_encryption_positions(ciphertext, cribs)
    _write(
        {
            "experiment_id": "k4-periodic-elimination",
            "hypothesis": "No short periodic Vigenère, Beaufort, or variant Beaufort key, in the standard alphabet or the KRYPTOS alphabet, satisfies all 24 crib positions.",
            "target_cipher": "K4",
            "key_source": "none hypothesized; the test asks whether any periodic key is consistent with the cribs",
            "methods": [
                "Vigenère K = C − P",
                "Beaufort K = C + P",
                "variant Beaufort K = P − C",
                "standard alphabet and KRYPTOS alphabet",
                "periods 1–96",
            ],
            "parameters": {
                "periods": [1, 96],
                "families": list(FAMILIES),
                "alphabets": list(ALPHABETS),
                "crib_span": span,
            },
            "input_hashes": hashes,
            "quantitative_scores": {
                "same_eliminated_set_for_all_six_models": shared,
                "eliminated_periods": eliminated,
                "n_eliminated": len(eliminated),
                "informative_survivor_periods": informative,
                "first_vacuous_period": span["first_vacuous_period"],
                "max_crib_gap": span["max_gap"],
                "monoalphabetic_eliminated": mono["eliminated"],
                "monoalphabetic_clash_count": len(mono["clashes"]),
                "self_encryption_positions_1based": [row["position_1based"] for row in fixed],
                "models": sweeps,
            },
            "decoded_preview": (
                "No decrypted message. Self-encryptions (1-based): "
                + ", ".join(f"{row['position_1based']}={row['letter']}" for row in fixed)
            ),
            "why_and_how": (
                "For a period p, crib positions in the same residue class modulo p must imply the same key index. "
                "Vigenère uses K = C − P, Beaufort uses K = C + P, and variant Beaufort uses K = P − C, each mod 26, "
                "with indexes taken in the chosen alphabet. A single disagreeing pair eliminates that period for that model. "
                f"Crib positions span 0-based {span['min_position_0based']}–{span['max_position_0based']}, so the greatest "
                f"distance is {span['max_gap']}. Any period above {span['max_gap']} cannot put two cribs in one residue, "
                "and is therefore consistent only because the test has nothing to check. Those periods are not evidence of a key. "
                "A monoalphabetic cipher is the special case in which one permutation has to serve every position; it is tested by "
                "looking for a ciphertext letter that the cribs send to two plaintext letters. Self-encryption (plaintext letter "
                "equal to ciphertext letter) is recorded because it eliminates any cipher that forbids fixed points."
            ),
            "interpretation": (
                f"All six models (2 alphabets × 3 families) share one eliminated set: {shared}. "
                f"{len(eliminated)} periods in 1–96 are inconsistent with the cribs. "
                f"Inside the range where a collision is possible (periods 1–{span['max_gap']}), "
                f"the only survivors are {informative}. "
                f"Periods {span['first_vacuous_period']}–96 are vacuous. "
                f"Monoalphabetic substitution is eliminated ({len(mono['clashes'])} clashes). "
                f"Plaintext equals ciphertext at 1-based positions "
                f"{[row['position_1based'] for row in fixed]}, so a fixed-point-free cipher such as classical Enigma is eliminated. "
                "A surviving period still has free key letters. It is not a reading of K4."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )
    return {"sweeps": sweeps, "informative": informative, "span": span, "eliminated": eliminated}


def _autokey_log(ciphertext: str, cribs: dict[int, str], hashes: dict, logs_dir: Path) -> None:
    ct_sweeps = {}
    pt_sweeps = {}
    ct_sets = []
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            ct_result = ciphertext_autokey_sweep(ciphertext, cribs, alphabet, family, 96)
            pt_result = plaintext_autokey_sweep(ciphertext, cribs, alphabet, family, 96)
            ct_sweeps[f"{alphabet_name}:{family}"] = {
                "eliminated_lengths": ct_result["eliminated_lengths"],
                "consistent_lengths": [row["primer_length"] for row in ct_result["consistent"]],
                "n_vacuous": sum(1 for row in ct_result["consistent"] if row["vacuous"]),
            }
            ct_sets.append(tuple(ct_result["eliminated_lengths"]))
            # Keep the forced plaintext only for non-vacuous survivors so the log stays readable.
            survivors = []
            for row in pt_result["consistent"]:
                if row["n_known"] >= len(ciphertext) - 20:
                    survivors.append(
                        {
                            "primer_length": row["primer_length"],
                            "n_known": row["n_known"],
                            "preview": row["plaintext_with_unknowns"][:97],
                            "trigram_mean_log2_known_runs": _masked_trigram(row["plaintext_with_unknowns"]),
                        }
                    )
            pt_sweeps[f"{alphabet_name}:{family}"] = {
                "eliminated_lengths": pt_result["eliminated_lengths"],
                "n_eliminated": len(pt_result["eliminated_lengths"]),
                "n_consistent": len(pt_result["consistent"]),
                "highly_determined_survivors": survivors[:12],
            }
    last_crib = max(cribs)
    _write(
        {
            "experiment_id": "k4-autokey-elimination",
            "hypothesis": "Neither ciphertext-autokey nor plaintext-autokey, with a primer of length 1–96, reproduces the 24 cribs in either alphabet.",
            "target_cipher": "K4",
            "key_source": "autokey primer, otherwise the previous plaintext or ciphertext letter",
            "methods": [
                "ciphertext autokey K_i = C_{i−L} for i ≥ L",
                "plaintext autokey K_i = P_{i−L} for i ≥ L",
                "both tableaux",
                "Vigenère, Beaufort, variant Beaufort",
            ],
            "parameters": {"primer_lengths": [1, 96], "families": list(FAMILIES), "alphabets": list(ALPHABETS)},
            "input_hashes": hashes,
            "quantitative_scores": {
                "ciphertext_autokey_same_eliminated_set": len(set(ct_sets)) == 1,
                "ciphertext_autokey": ct_sweeps,
                "plaintext_autokey": pt_sweeps,
                "last_crib_0based": last_crib,
            },
            "decoded_preview": (
                "Ciphertext-autokey does not emit a candidate once it is eliminated. "
                "Plaintext-autokey survivors, where the recurrence forces most of the string, "
                "are scored inside quantitative_scores and are not English readings."
            ),
            "why_and_how": (
                "Ciphertext autokey with primer length L uses an external primer for the first L positions and then "
                "the ciphertext letter L steps back. Any crib at index i ≥ L therefore predicts a key letter that is "
                f"already sitting in the ciphertext. The last crib is at 0-based index {last_crib}, so a primer longer "
                "than that never reaches the recurrence and the test is vacuous. "
                "Plaintext autokey instead sets the key letter equal to the plaintext letter L steps back. "
                "Knowing one crib forces the plaintext L steps earlier and decrypts the letter L steps later; "
                "the closure is checked against every other crib. A survivor of that propagation is a nearly "
                "determined string and is scored with the trigram model on its known runs. A high letter count "
                "with a random-like trigram score means the recurrence fits the cribs and still does not produce English."
            ),
            "interpretation": (
                "Ciphertext-autokey is eliminated at every primer length that actually engages the recurrence, "
                "in all six models; longer primers are vacuous because every crib falls inside the primer. "
                "Plaintext-autokey eliminates a different set. Where it survives and forces most of the 97 letters, "
                "the trigram score of that forced string is reported above and is the quantity to compare with the "
                "K1–K3 controls in the null-control log. None of these survivors is offered as a solution."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _masked_trigram(text: str) -> float | None:
    """Mean trigram log probability using only runs of known letters of length ≥ 3."""
    chunks = [chunk for chunk in text.split("?") if len(chunk) >= 3]
    if not chunks:
        return None
    total = 0.0
    count = 0
    for chunk in chunks:
        scored = trigram_logprob(chunk)
        total += float(scored["total_log2"])
        count += int(scored["n_trigrams"])
    if count == 0:
        return None
    return total / count


def _columnar_and_composite(ciphertext: str, cribs: dict[int, str], hashes: dict, logs_dir: Path) -> None:
    inventory = transposition_inventory(ciphertext, cribs)
    # Corroboration: small exact searches must agree with the inventory proof.
    single_hits = {}
    for bottom in (False, True):
        for width in range(2, 9):
            # One representative order search via double-width trick is unnecessary;
            # a width-w single columnar is double_columnar with the second stage width 1,
            # but width 1 is just the identity read. Count permutations directly.
            orders = 0
            hits = 0
            from src.k4_eliminate import columnar_permutation
            import itertools

            for order in itertools.permutations(range(width)):
                orders += 1
                mapping = columnar_permutation(len(ciphertext), width, order, bottom)
                if all(ciphertext[mapping[i]] == letter for i, letter in cribs.items()):
                    hits += 1
            single_hits[f"{'bottom' if bottom else 'top'}:w{width}"] = {"orders": orders, "hits": hits}
    double_hits = {}
    for width_a, width_b in ((2, 2), (3, 4), (4, 4), (5, 5), (6, 6), (2, 6), (6, 3)):
        double_hits[f"{width_a}x{width_b}"] = double_columnar_hits(ciphertext, cribs, width_a, width_b, False)

    # Composites are not killed by the letter inventory. Sweep a declared rectangle of the family.
    composite_counts = Counter()
    consistent_examples = []
    inconclusive = []
    widths = range(2, 11)
    periods = range(1, 31)
    for alphabet_name, alphabet in ALPHABETS.items():
        for family in FAMILIES:
            for order in ("VT", "TV"):
                print(f"composite {alphabet_name} {family} {order}", flush=True)
                for width in widths:
                    for period in periods:
                        result = composite_exists(
                            ciphertext,
                            cribs,
                            width,
                            period,
                            alphabet,
                            family,
                            order,
                            bottom_to_top=False,
                            node_budget=40_000,
                        )
                        composite_counts[result["status"]] += 1
                        if result["status"] == "consistent" and len(consistent_examples) < 30:
                            consistent_examples.append(
                                {
                                    "alphabet": alphabet_name,
                                    "family": family,
                                    "order": order,
                                    "width": width,
                                    "period": period,
                                    "nodes": result["nodes"],
                                }
                            )
                        elif result["status"] == "inconclusive" and len(inconclusive) < 30:
                            inconclusive.append(
                                {
                                    "alphabet": alphabet_name,
                                    "family": family,
                                    "order": order,
                                    "width": width,
                                    "period": period,
                                    "nodes": result["nodes"],
                                }
                            )
    _write(
        {
            "experiment_id": "k4-transposition-and-composite",
            "hypothesis": "K4 is not a pure transposition, and the crib test is then applied to columnar-plus-periodic composites inside a declared search box.",
            "target_cipher": "K4",
            "key_source": "columnar column order, and a periodic key when a substitution stage is present",
            "methods": [
                "letter-inventory obstruction for every pure transposition",
                "exhaustive single columnar widths 2–8, both read directions",
                "exhaustive double columnar sample of width pairs up to 6",
                "Vigenère/Beaufort/variant Beaufort before or after a columnar read",
                "widths 2–10, periods 1–30, both alphabets, top-to-bottom read, node budget 40000",
            ],
            "parameters": {
                "inventory_deficit": inventory["deficit"],
                "composite_widths": [2, 10],
                "composite_periods": [1, 30],
                "node_budget": 40000,
            },
            "input_hashes": hashes,
            "quantitative_scores": {
                "pure_transposition_possible": inventory["possible"],
                "deficit": inventory["deficit"],
                "crib_letter_counts": inventory["crib_counts"],
                "ciphertext_counts_for_those_letters": inventory["ciphertext_counts_for_crib_letters"],
                "single_columnar_hits_widths_2_to_8": single_hits,
                "double_columnar_hits": double_hits,
                "composite_status_counts": dict(composite_counts),
                "composite_consistent_examples": consistent_examples,
                "composite_inconclusive_examples": inconclusive,
            },
            "decoded_preview": (
                "Pure transposition produces no candidate: the crib letters are not a submultiset of K4. "
                "Composite searches that remain consistent are existence results for a key, not decryptions."
            ),
            "why_and_how": (
                "A pure transposition's ciphertext is a rearrangement of its plaintext, so every confirmed "
                "plaintext letter has to occur at least that often in the ciphertext. The 24 crib letters "
                "contain three E's (two in EASTNORTHEAST, one in BERLIN). K4 contains two E's, at 0-based "
                "indexes 44 and 92. The deficit eliminates every rearrangement: single columnar, double "
                "columnar, rail-fence, route ciphers, and the K3 double rotation, at every width. "
                "The small exhaustive columnar counts are a software check that the permutation code agrees "
                "with that count; they are not the proof. "
                "A substitution stage can change E into something else, so columnar-then-periodic and "
                "periodic-then-columnar are searched separately. A cell is eliminated only when the "
                "backtracking search finishes with zero column orders. 'Consistent' means at least one "
                "order and one periodic key reproduce the 24 letters. 'Inconclusive' means the node budget "
                "stopped the search before either outcome."
            ),
            "interpretation": (
                f"Pure transposition is impossible (deficit {inventory['deficit']}). "
                "That includes the entire single- and double-columnar families and the K3 route. "
                f"Composite search status counts: {dict(composite_counts)}. "
                "A consistent composite cell is not a solution of K4; the unknown letters are still free "
                "to be non-English, and this sweep does not claim the artist used any of these widths. "
                "Inconclusive cells are not eliminations and are not evidence."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _null_log(ciphertext: str, cribs: dict[int, str], hashes: dict, controls: dict, logs_dir: Path) -> None:
    k1_score = float(english_summary(controls["K1"]["plaintext"])["trigram_mean_log2"])
    k2_score = float(english_summary(controls["K2_corrected"]["plaintext"])["trigram_mean_log2"])
    k3_score = float(english_summary(controls["K3"]["plaintext"])["trigram_mean_log2"])
    cipher_score = float(trigram_logprob(ciphertext)["mean_log2"])
    random_null = score_random_baseline(len(ciphertext), samples=300, seed=11)
    rng = np.random.default_rng(11)
    alphabet = np.array(list(STANDARD_ALPHABET))
    crib_preserved = []
    for _ in range(300):
        chars = rng.choice(alphabet, size=len(ciphertext))
        text = chars.tolist()
        for position, letter in cribs.items():
            text[position] = letter
        crib_preserved.append(float(trigram_logprob("".join(text))["mean_log2"]))
    preserved = np.array(crib_preserved)

    completions = {}
    for alphabet_name, alphabet_string in ALPHABETS.items():
        for family in FAMILIES:
            for period in (27, 28, 29):
                result = best_periodic_completion(
                    ciphertext,
                    cribs,
                    alphabet_string,
                    family,
                    period,
                    score_fn=lambda text: float(trigram_logprob(text)["mean_log2"]),
                    free_limit=3,
                )
                key = f"{alphabet_name}:{family}:p{period}"
                if result["status"] != "exhaustive":
                    completions[key] = {
                        "status": result["status"],
                        "n_free": result.get("n_free"),
                        "n_forced": result.get("n_forced"),
                    }
                    continue
                text = result["best_plaintext"]
                assert text is not None
                completions[key] = {
                    "status": "exhaustive",
                    "n_free": result["n_free"],
                    "n_forced": result["n_forced"],
                    "keys_scored": result["keys_scored"],
                    "best_trigram_mean_log2": result["best_score"],
                    "best_key": result["best_key"],
                    "word_coverage": english_summary(text)["word_coverage"],
                    "crib_matches": crib_score(text, cribs)["matches"],
                    "preview": text,
                }
    best_values = [
        row["best_trigram_mean_log2"]
        for row in completions.values()
        if row.get("status") == "exhaustive"
    ]
    best_overall = max(best_values) if best_values else None
    _write(
        {
            "experiment_id": "k4-null-controls",
            "hypothesis": "The best crib-consistent short periodic keys do not reach the English trigram level of K1–K3, once the cribs' own English is included in the null.",
            "target_cipher": "K4",
            "key_source": "exhaustive completion of periods 27–29, the only non-vacuous periodic survivors, when at most three key letters are free",
            "methods": [
                "exhaustive 26^k scoring of free key letters",
                "uniform random 97-letter null",
                "crib-preserved random null",
                "K1–K3 plaintext scores as the English reference",
            ],
            "parameters": {"periods": [27, 28, 29], "free_limit": 3, "random_samples": 300, "seed": 11},
            "input_hashes": hashes,
            "quantitative_scores": {
                "k1_trigram_mean_log2": k1_score,
                "k2_corrected_trigram_mean_log2": k2_score,
                "k3_trigram_mean_log2": k3_score,
                "k4_ciphertext_trigram_mean_log2": cipher_score,
                "uniform_random_null": random_null,
                "crib_preserved_null": {
                    "samples": 300,
                    "seed": 11,
                    "mean": float(preserved.mean()),
                    "stdev": float(preserved.std(ddof=1)),
                    "maximum": float(preserved.max()),
                    "percentile_95": float(np.quantile(preserved, 0.95)),
                    "percentile_99": float(np.quantile(preserved, 0.99)),
                },
                "best_periodic_completion_trigram": best_overall,
                "completions": {
                    key: {field: value for field, value in row.items() if field != "preview"}
                    for key, row in completions.items()
                },
            },
            "decoded_preview": _completion_preview(completions),
            "why_and_how": (
                "Periods 27, 28, and 29 are the only periods at which two cribs can land on the same key letter "
                "and the implied letters still agree. Each free residue is filled exhaustively (26 choices) rather "
                "than by hill-climbing, so the reported score is the maximum inside that finite set, not a search artifact. "
                "The uniform null is the trigram distribution of random 97-letter strings. The crib-preserved null "
                "fixes the 24 known letters in place and randomizes every other position, which is the right baseline: "
                "EASTNORTHEAST and BERLINCLOCK are English, and a score must beat strings that already contain them. "
                "K1, corrected K2, and K3 are the positive English references from the same scorer."
            ),
            "interpretation": (
                f"K1/K2/K3 trigram means are {k1_score:.3f} / {k2_score:.3f} / {k3_score:.3f}. "
                f"K4's ciphertext scores {cipher_score:.3f}. "
                f"Uniform-random 95th percentile is {random_null['percentile_95']:.3f}; "
                f"crib-preserved maximum is {float(preserved.max()):.3f}. "
                f"The best exhaustive short-period completion scores {best_overall}. "
                "If that best value sits with the crib-preserved null and far below K1–K3, the cribs are doing the "
                "English work and the periodic family is not producing a message. Previews below are maxima inside "
                "a crib-constrained key set. They are not proposed plaintext."
            ),
            "citations": CITATIONS,
        },
        logs_dir,
    )


def _completion_preview(completions: dict) -> str:
    lines = []
    for key, row in completions.items():
        if row.get("status") != "exhaustive":
            lines.append(f"{key}: {row['status']} free={row.get('n_free')}")
            continue
        lines.append(
            f"{key}: score={row['best_trigram_mean_log2']:.3f} cribs={row['crib_matches']}/24 "
            f"key={row['best_key']}"
        )
        lines.append(row["preview"])
    return "\n".join(lines)


def run(logs_dir: Path | None = None) -> None:
    destination = logs_dir or LOG_DIR
    corpus = load_kryptos()
    ciphertext = k4_ciphertext(corpus)
    cribs = k4_cribs(corpus)
    hashes = input_hashes()
    controls = positive_controls(corpus)
    if not all(controls[name]["match"] for name in ("K1", "K2_carved", "K2_corrected", "K3")):
        raise SystemExit("K1–K3 positive controls failed; refusing to log K4 sweeps")
    _control_logs(controls, hashes, destination)
    _k4_profile(ciphertext, cribs, hashes, destination)
    _periodic_log(ciphertext, cribs, hashes, destination)
    _autokey_log(ciphertext, cribs, hashes, destination)
    _columnar_and_composite(ciphertext, cribs, hashes, destination)
    _null_log(ciphertext, cribs, hashes, controls, destination)
    # Touch the crib report so a broken alignment fails the run, not only the unit tests.
    report = crib_report(corpus)
    if not all(row["matches_published_ciphertext"] for row in report["anchors"]):
        raise SystemExit("K4 crib ciphertext fragments do not match the published spans")
    print("experiments complete")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Kryptos controls and K4 elimination logs")
    parser.add_argument("--logs", type=Path, default=None, help="Directory for JSON and Markdown logs")
    args = parser.parse_args()
    run(args.logs)


if __name__ == "__main__":
    main()
