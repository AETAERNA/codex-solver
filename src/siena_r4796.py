"""Auditable cryptanalysis of Siena, Concistoro 2308 fasc. 2, no. 7 (DECODE R4796).

Pure-Python module for loading and verifying data/siena_r4796/no07.tok,
computing symbol statistics and periodic IoC, applying the verified 4-glyph
compound merge (363 -> 339 tokens), running deterministic positive-control and
shuffled-key null evaluations, and writing paired JSON + Markdown audit logs.

The compiled C reference solver (exact 5-gram Viterbi latent 2-way
sign-splitting + homophonic simulated annealing) is provided alongside this
module in src/siena_hom_solver.c.

Status: UNSOLVED on no07.tok. See docs/SIENA_R4796_ANALYSIS.md.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import math
import random
from pathlib import Path
from typing import Any

from src.audit_logger import new_record, write_experiment

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data" / "siena_r4796"
NO07_TOK_PATH = DATA_DIR / "no07.tok"
NO07_SHA256 = "d11bcd336cc5f26affe4bf788dfdb2245ca913e24302e900de4312d9d706c6e8"

ITALIAN_ALPHA = "abcdefghilmnopqrstuz"

# Nine faint interlinear gloss values from L04 and L08 of R4796.
INTERLINEAR_CRIBS: dict[str, str] = {
    "7": "l",
    "q": "a",
    "6": "n",
    "+": "o",
    "B3": "t",
    "2": "e",
    "x": "r",
    "8o": "i",
    "c": "o",
}

# Verified 4-glyph compound merge rules (reduces 363 -> 339 tokens, matching
# George Lasry's ~330-symbol estimate).
COMPOUND_MERGE_RULES: tuple[tuple[str, str, str], ...] = (
    ("c", "oo", "c_oo"),
    ("o", "sl", "o_sl"),
    ("a", "sl", "a_sl"),
    ("o", "o", "o_o"),
)

# Frozen verified results from compiled C (-O3) solvers (hom_solver.c and
# src/siena_hom_solver.c) trained on 402 authentic 15th-century Italian
# diplomatic letters (540k chars, 5-gram LM, KL=1.5).
FROZEN_SOLVER_RESULTS: dict[str, Any] = {
    "verdict": "UNSOLVED_ON_NO07_TOK",
    "public_image_status": {
        "decode_record_url": "https://de-crypt.org/decrypt-web/RecordsView/4796",
        "access_mode": "Authentication required",
        "unauthenticated_full_image": "17,947-byte placeholder PNG (no public scan available)",
        "unauthenticated_thumbnail": "14,848-byte JPEG (illegible for 45-line 15th-c. handwriting)",
    },
    "positive_controls": {
        "clean_363_homophonic_null": {
            "accuracy": 1.0000,
            "exact_tokens": "363/363",
            "bpc": 2.48,
        },
        "conflated_k6_17pct_base_k0": {
            "edit_accuracy": 0.8247,
            "bpc": 3.6087,
        },
        "conflated_k6_17pct_latent_split_k6_bp050": {
            "char_accuracy": 0.9741,
            "exact_chars": "339/348",
            "bpc": 2.6453,
        },
        "conflated_k6_17pct_latent_split_k6_bp080": {
            "char_accuracy": 0.9799,
            "exact_chars": "341/348",
            "bpc": 2.6468,
        },
        "conflated_k9_22pct_base_k0": {
            "edit_accuracy": 0.6466,
            "bpc": 3.8033,
        },
        "conflated_k9_22pct_latent_split_k6_bp050": {
            "edit_accuracy": 0.8678,
            "bpc": 2.8711,
        },
    },
    "r4796_standard_homophonic": {
        "raw_363_z_vs_10_shuf_ct": 2.96,
        "merged_339_bpc": 3.5319,
        "merged_339_shuf_ct_mean_bpc": 3.8070,
        "merged_339_shuf_ct_sd_bpc": 0.0542,
        "merged_339_z_vs_10_shuf_ct": 5.07,
        "merged_339_vs_1000_shuf_key_p": 0.0010,
        "restart_agreement": 0.559,
    },
    "r4796_latent_2way_split": {
        "merged_339_k6_bp050": {
            "obj": -3.71592,
            "bpc": 3.31771,
            "cov3": 0.9302,
            "cov4": 0.6246,
            "emitted": 301,
            "null_toks": 38,
            "split_syms": 6,
            "split_toks": 81,
            "splits": ["8=i|e", "p=t|s", "V=t|u", "m=n|o", "a=e|c", "t=s|n"],
            "vs_10_shuf_ct_bpc_z": 3.31,
            "vs_10_shuf_ct_obj_z": 3.94,
            "vs_10_shuf_ct_beats": "10/10",
            "vs_1000_shuf_key_p": 0.0010,
            "vs_1000_shuf_key_bpc_z": 9.32,
        },
        "merged_339_k6_bp080": {
            "obj": -3.75393,
            "bpc": 3.29899,
            "cov3": 0.9010,
            "cov4": 0.5281,
            "emitted": 303,
            "null_toks": 36,
            "split_syms": 6,
            "split_toks": 72,
            "splits": ["c_oo=u|s", "7#=t|u", "V=l|d", "f=g|c", "a=m|a", "6~=s|t"],
            "vs_10_shuf_ct_bpc_z": 3.62,
            "vs_10_shuf_ct_obj_z": 3.42,
            "vs_10_shuf_ct_beats": "10/10",
        },
    },
    "best_decoded_segments_k6_bp050": [
        "iaede",
        "seguenirsipo",
        "ouotheneusanietlotere",
        "atrecentitasuaseteraisidicedem",
        "cordolieetrascriusi",
        "iui",
        "teuerinamsasaauooeetsapoieseciselrea",
        "alodiuere",
        "edecerto",
        "peult",
        "lanoteroio",
        "aetimateeodereinnoidireticordelae",
        "enteamrnero",
        "sulacadi",
        "edereami",
        "ssononnareetscerditli",
        "puresacenodiceaereoa",
        "aesortsosourah",
        "itredelaudarein",
        "paotdrelarein",
    ],
}


def sha256_file(path: Path) -> str:
    """Return lowercase SHA-256 hex digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_segments(path: Path = NO07_TOK_PATH, verify_hash: bool = True) -> list[list[str]]:
    """Load tokenized cipher segments from no07.tok."""
    raw = path.read_bytes()
    if verify_hash and path.resolve() == NO07_TOK_PATH.resolve():
        digest = hashlib.sha256(raw).hexdigest()
        if digest != NO07_SHA256:
            raise ValueError(f"SHA-256 mismatch for {path}: expected {NO07_SHA256}, got {digest}")
    lines = raw.decode("utf-8").splitlines()
    return [line.strip().split() for line in lines if line.strip()]


def flatten_segments(segments: list[list[str]]) -> list[str]:
    """Flatten segment lists into one token stream."""
    return [tok for seg in segments for tok in seg]


def symbol_ioc(tokens: list[str]) -> float:
    """Compute symbol-level Index of Coincidence."""
    n = len(tokens)
    if n < 2:
        return 0.0
    counts = collections.Counter(tokens)
    return sum(v * (v - 1) for v in counts.values()) / (n * (n - 1))


def periodic_ioc(tokens: list[str], max_period: int = 20) -> dict[int, float]:
    """Compute mean column IoC for periods 1..max_period."""
    out: dict[int, float] = {}
    for period in range(1, max_period + 1):
        cols = [symbol_ioc(tokens[r::period]) for r in range(period)]
        out[period] = sum(cols) / len(cols)
    return out


def compound_glyph_diagnostics(segments: list[list[str]]) -> dict[str, Any]:
    """Measure exact adjacency statistics motivating the 4-glyph compound merge."""
    flat = flatten_segments(segments)
    oo_total = sum(1 for t in flat if t == "oo")
    c_oo_count = sum(
        1 for seg in segments for i in range(len(seg) - 1) if seg[i] == "c" and seg[i + 1] == "oo"
    )
    sl_total = sum(1 for t in flat if t == "sl")
    o_sl_count = sum(
        1 for seg in segments for i in range(len(seg) - 1) if seg[i] == "o" and seg[i + 1] == "sl"
    )
    a_sl_count = sum(
        1 for seg in segments for i in range(len(seg) - 1) if seg[i] == "a" and seg[i + 1] == "sl"
    )
    o_o_count = sum(
        1 for seg in segments for i in range(len(seg) - 1) if seg[i] == "o" and seg[i + 1] == "o"
    )
    return {
        "oo_total": oo_total,
        "c_oo_count": c_oo_count,
        "c_oo_fraction": c_oo_count / oo_total if oo_total else 0.0,
        "sl_total": sl_total,
        "o_sl_count": o_sl_count,
        "a_sl_count": a_sl_count,
        "oa_sl_total": o_sl_count + a_sl_count,
        "oa_sl_fraction": (o_sl_count + a_sl_count) / sl_total if sl_total else 0.0,
        "o_o_count": o_o_count,
    }


def apply_compound_merges(
    segments: list[list[str]],
    rules: tuple[tuple[str, str, str], ...] = COMPOUND_MERGE_RULES,
) -> list[list[str]]:
    """Merge over-split compound glyph pairs left-to-right within each segment."""
    pair_map = {(a, b): merged for a, b, merged in rules}
    merged_segments: list[list[str]] = []
    for seg in segments:
        out: list[str] = []
        i = 0
        n = len(seg)
        while i < n:
            if i + 1 < n and (seg[i], seg[i + 1]) in pair_map:
                out.append(pair_map[(seg[i], seg[i + 1])])
                i += 2
            else:
                out.append(seg[i])
                i += 1
        merged_segments.append(out)
    return merged_segments


def profile_ciphertext(segments: list[list[str]], max_period: int = 20) -> dict[str, Any]:
    """Compute summary statistics for a tokenized cipher transcription."""
    flat = flatten_segments(segments)
    counts = collections.Counter(flat)
    p_ioc = periodic_ioc(flat, max_period=max_period)
    return {
        "num_segments": len(segments),
        "num_tokens": len(flat),
        "num_types": len(counts),
        "ioc": round(symbol_ioc(flat), 6),
        "periodic_ioc": {p: round(v, 6) for p, v in p_ioc.items()},
        "periodic_ioc_min_p2_p20": round(min(v for p, v in p_ioc.items() if p >= 2), 6),
        "periodic_ioc_max_p2_p20": round(max(v for p, v in p_ioc.items() if p >= 2), 6),
        "top_10_symbols": counts.most_common(10),
    }


def apply_homophonic_key(segments: list[list[str]], key: dict[str, str]) -> list[str]:
    """Decode segments using a symbol -> letter/NULL mapping."""
    decoded: list[str] = []
    for seg in segments:
        chars: list[str] = []
        for tok in seg:
            val = key.get(tok, "?")
            if val != "NULL":
                chars.append(val)
        decoded.append("".join(chars))
    return decoded


def simulate_conflated_positive_control(
    plaintext: str,
    num_homophones: int = 45,
    conflated_pairs: int = 6,
    seed: int = 1454,
) -> dict[str, Any]:
    """Generate a synthetic homophonic cipher with conflated_pairs merged signs."""
    clean = "".join(ch for ch in plaintext.lower() if ch in ITALIAN_ALPHA)
    if not clean:
        raise ValueError("plaintext must contain Italian alphabet characters")
    rng = random.Random(seed)
    counts = collections.Counter(clean)
    alloc: dict[str, list[str]] = {}
    sym_idx = 0
    letters = sorted(counts.keys(), key=lambda c: (-counts[c], c))
    for ch in letters:
        alloc[ch] = [f"S{sym_idx:02d}"]
        sym_idx += 1
    while sym_idx < num_homophones:
        target = max(letters, key=lambda c: counts[c] / len(alloc[c]))
        alloc[target].append(f"S{sym_idx:02d}")
        sym_idx += 1

    true_key: dict[str, str] = {}
    for ch, syms in alloc.items():
        for s in syms:
            true_key[s] = ch

    clean_ct = [rng.choice(alloc[ch]) for ch in clean]

    available = sorted(set(clean_ct))
    rng.shuffle(available)
    merged_map: dict[str, str] = {}
    used: set[str] = set()
    merges_done: list[tuple[str, str]] = []
    for i in range(len(available)):
        if len(merges_done) >= conflated_pairs:
            break
        s1 = available[i]
        if s1 in used:
            continue
        for j in range(i + 1, len(available)):
            s2 = available[j]
            if s2 in used or true_key[s1] == true_key[s2]:
                continue
            merged_map[s2] = s1
            used.add(s1)
            used.add(s2)
            merges_done.append((s1, s2))
            break

    noisy_ct = [merged_map.get(tok, tok) for tok in clean_ct]
    affected = sum(
        1 for orig, noisy in zip(clean_ct, noisy_ct) if orig != noisy or orig in {a for a, _ in merges_done}
    )
    per_sym_counts: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for tok, ch in zip(noisy_ct, clean):
        per_sym_counts[tok][ch] += 1
    oracle_1to1_correct = sum(cnt.most_common(1)[0][1] for cnt in per_sym_counts.values())

    return {
        "plaintext": clean,
        "clean_ct": clean_ct,
        "noisy_ct": noisy_ct,
        "true_key": true_key,
        "merges": merges_done,
        "affected_token_fraction": affected / len(clean),
        "oracle_1to1_accuracy": oracle_1to1_correct / len(clean),
    }


def shuffled_key_null_distribution(
    segments: list[list[str]],
    key: dict[str, str],
    score_fn,
    trials: int = 200,
    seed: int = 20261220,
) -> dict[str, Any]:
    """Run a deterministic shuffled-key permutation null test."""
    rng = random.Random(seed)
    syms = sorted(key.keys())
    vals = [key[s] for s in syms]
    obs = float(score_fn(apply_homophonic_key(segments, key)))
    null_scores: list[float] = []
    for _ in range(trials):
        perm = vals[:]
        rng.shuffle(perm)
        smap = dict(zip(syms, perm))
        null_scores.append(float(score_fn(apply_homophonic_key(segments, smap))))
    mean = sum(null_scores) / len(null_scores)
    sd = math.sqrt(sum((x - mean) ** 2 for x in null_scores) / len(null_scores))
    beats = sum(1 for x in null_scores if obs > x)
    p_value = (trials - beats + 1) / (trials + 1)
    z_score = (obs - mean) / max(sd, 1e-9)
    return {
        "observed": obs,
        "null_mean": mean,
        "null_sd": sd,
        "beats": beats,
        "trials": trials,
        "p_value": p_value,
        "z_score": z_score,
    }


def write_siena_audit_log(logs_dir: Path | None = None, timestamp_utc: str | None = None) -> dict[str, str]:
    """Write the frozen Siena DECODE R4796 cryptanalysis audit log."""
    target_logs = logs_dir or (REPO_ROOT / "logs")
    raw_segs = load_segments(verify_hash=True)
    merged_segs = apply_compound_merges(raw_segs)
    raw_prof = profile_ciphertext(raw_segs)
    merged_prof = profile_ciphertext(merged_segs)
    diag = compound_glyph_diagnostics(raw_segs)

    preview_lines = [
        f"SEG {i:02d}: {seg}"
        for i, seg in enumerate(FROZEN_SOLVER_RESULTS["best_decoded_segments_k6_bp050"])
    ]
    record = new_record(
        experiment_id="siena-r4796-latent-split-cryptanalysis",
        timestamp_utc=timestamp_utc,
        hypothesis=(
            "Siena Concistoro 2308 fasc. 2 no. 7 (DECODE R4796, 363 tokens) is a 15th-century "
            "Italian homophonic cipher whose current transcription (no07.tok) stalls due to "
            "compound-glyph over-splitting and high-frequency sign conflations; merging over-split "
            "compounds (363 -> 339) and running exact 5-gram Viterbi latent 2-way sign-splitting "
            "tests whether computation alone can recover readable 15th-century Italian without "
            "re-transcribing the login-gated manuscript scan."
        ),
        target_cipher="Siena-DECODE-R4796",
        key_source="9 interlinear gloss cribs (7=l, q=a, 6=n, +=o, B3=t, 2=e, x=r, 8o=i, c=o) + SA/Viterbi",
        methods=[
            "compound-glyph adjacency audit (363 -> 339)",
            "periodic IoC sweep (p=1..20)",
            "15th-century Italian 5-gram LM (540k chars, 402 diplomatic letters)",
            "compiled C (-O3) homophonic + null simulated annealing (KL=1.5)",
            "exact 5-gram Viterbi latent 2-way sign-splitting (src/siena_hom_solver.c)",
            "conflated positive-control validation (k=6 17.1%, k=9 22.3%)",
            "10-trial matched shuffled-ciphertext overfit controls",
            "1,000-trial shuffled-key null controls",
        ],
        parameters={
            "raw_tokens": raw_prof["num_tokens"],
            "raw_types": raw_prof["num_types"],
            "merged_tokens": merged_prof["num_tokens"],
            "merged_types": merged_prof["num_types"],
            "cribs_locked": INTERLINEAR_CRIBS,
            "kl_weight": 1.5,
            "latent_split_max_syms": 6,
            "latent_split_bit_penalties_tested": [0.50, 0.80],
            "restarts": 35,
            "iters_per_restart": 60000,
        },
        input_hashes={
            "data/siena_r4796/no07.tok": NO07_SHA256,
        },
        quantitative_scores={
            "compound_diagnostics": diag,
            "raw_profile": {
                "num_tokens": raw_prof["num_tokens"],
                "num_types": raw_prof["num_types"],
                "ioc": raw_prof["ioc"],
            },
            "merged_profile": {
                "num_tokens": merged_prof["num_tokens"],
                "num_types": merged_prof["num_types"],
                "ioc": merged_prof["ioc"],
                "periodic_ioc_min_p2_p20": merged_prof["periodic_ioc_min_p2_p20"],
                "periodic_ioc_max_p2_p20": merged_prof["periodic_ioc_max_p2_p20"],
            },
            "positive_controls": FROZEN_SOLVER_RESULTS["positive_controls"],
            "r4796_standard_homophonic": FROZEN_SOLVER_RESULTS["r4796_standard_homophonic"],
            "r4796_latent_2way_split": FROZEN_SOLVER_RESULTS["r4796_latent_2way_split"],
        },
        decoded_preview="\n".join(preview_lines),
        why_and_how=(
            "First checked for any public archival scan or alternate transcription of ASSi Concistoro "
            "2308 fasc. 2 no. 7 (DECODE R4796 marks images Authentication required and returns a 17.9 KB "
            "placeholder PNG). Next validated our exact 5-gram Viterbi latent 2-way sign-splitting C "
            "solver on matched 15th-century Sienese positive controls: it boosted the 17.1%-conflated "
            "control from 82.47% to 97.99% exact character accuracy (341/348, bpc 2.6468) and rescued "
            "the 22.3%-conflated control from 64.66% to 86.78% (bpc 2.8711). Finally ran the identical "
            "solver on R4796 Merged-339 and Raw-363 against 10 matched shuffled-ciphertext overfit "
            "controls and 1,000 shuffled-key null controls."
        ),
        interpretation=(
            "UNSOLVED on no07.tok. While R4796 exhibits a genuine Italian homophonic statistical signal "
            "(+5.07 sigma over shuffled ciphertext in standard homophonic SA; +3.94 sigma obj / +3.31 sigma "
            "bpc in latent 2-way splitting, beating 10/10 shuffled-ciphertext controls and 1,000/1,000 "
            "shuffled-key nulls at p = 0.0010), latent 2-way splitting plateaus at bpc 3.30-3.32 (+0.45 to "
            "+0.67 bpc above true Italian controls), produces unstable split assignments across runs, and "
            "yields no grammatical 15th-century Italian diplomatic sentences. Computation alone hits an "
            "information-theoretic limit on no07.tok; breaking R4796 cleanly requires re-transcribing the "
            "authenticated manuscript scan IMG_R4796_I27935_P1.jpg."
        ),
        citations=[
            {
                "citation": "DECODE Database Record R4796 (ASSi Concistoro 2308 fasc. 2, no. 7), https://de-crypt.org/decrypt-web/RecordsView/4796",
            },
            {
                "citation": "George Lasry, 'The cipher documents of Concistoro 2308, fasc. 2', 17 Oct 2026 (heading H: No. 7 = R4796, c. 330 symbols, unsolved).",
            },
            {
                "citation": "Daniel Bourdeau, dbourdeau/cyphersolver (MIT License), targets/siena7/transcripts/no07.tok.",
            },
        ],
    )
    return write_experiment(record, target_logs)


def main() -> None:
    parser = argparse.ArgumentParser(description="Siena DECODE R4796 cryptanalysis utilities")
    parser.add_argument("--audit", action="store_true", help="Write paired JSON+Markdown audit log to logs/")
    args = parser.parse_args()

    raw_segs = load_segments(verify_hash=True)
    merged_segs = apply_compound_merges(raw_segs)
    raw_prof = profile_ciphertext(raw_segs)
    merged_prof = profile_ciphertext(merged_segs)
    diag = compound_glyph_diagnostics(raw_segs)
    print(f"no07.tok SHA-256: {NO07_SHA256}")
    print(f"Raw:    {raw_prof['num_segments']} segs, {raw_prof['num_tokens']} toks, {raw_prof['num_types']} types, IoC={raw_prof['ioc']:.5f}")
    print(f"Merged: {merged_prof['num_segments']} segs, {merged_prof['num_tokens']} toks, {merged_prof['num_types']} types, IoC={merged_prof['ioc']:.5f}")
    print(f"Compounds: c oo={diag['c_oo_count']}/{diag['oo_total']}, o/a sl={diag['oa_sl_total']}/{diag['sl_total']}, o o={diag['o_o_count']}")
    print(f"Verdict: {FROZEN_SOLVER_RESULTS['verdict']}")
    if args.audit:
        written = write_siena_audit_log()
        print("Wrote audit log:", written)


if __name__ == "__main__":
    main()
