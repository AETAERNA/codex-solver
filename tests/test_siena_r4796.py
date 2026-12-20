"""Tests for the Siena DECODE R4796 cryptanalysis module."""

from __future__ import annotations

import json
from pathlib import Path

from src.siena_r4796 import (
    FROZEN_SOLVER_RESULTS,
    INTERLINEAR_CRIBS,
    NO07_SHA256,
    NO07_TOK_PATH,
    apply_compound_merges,
    apply_homophonic_key,
    compound_glyph_diagnostics,
    flatten_segments,
    load_segments,
    profile_ciphertext,
    sha256_file,
    shuffled_key_null_distribution,
    simulate_conflated_positive_control,
    write_siena_audit_log,
)


def test_no07_integrity_and_dimensions() -> None:
    assert NO07_TOK_PATH.exists()
    assert sha256_file(NO07_TOK_PATH) == NO07_SHA256
    segs = load_segments(verify_hash=True)
    prof = profile_ciphertext(segs)
    assert prof["num_segments"] == 20
    assert prof["num_tokens"] == 363
    assert prof["num_types"] == 45
    assert 0.030 < prof["ioc"] < 0.040


def test_compound_glyph_diagnostics_and_merge() -> None:
    raw = load_segments(verify_hash=True)
    diag = compound_glyph_diagnostics(raw)
    assert diag["c_oo_count"] == 14
    assert diag["oo_total"] == 18
    assert diag["oa_sl_total"] == 7
    assert diag["sl_total"] == 7
    assert diag["o_o_count"] == 3

    merged = apply_compound_merges(raw)
    prof = profile_ciphertext(merged)
    assert prof["num_segments"] == 20
    assert prof["num_tokens"] == 339
    assert prof["num_types"] == 48


def test_periodic_ioc_is_flat() -> None:
    merged = apply_compound_merges(load_segments(verify_hash=True))
    prof = profile_ciphertext(merged, max_period=20)
    assert 0.025 <= prof["periodic_ioc_min_p2_p20"] <= 0.045
    assert 0.025 <= prof["periodic_ioc_max_p2_p20"] <= 0.045


def test_interlinear_cribs_present_in_transcription() -> None:
    raw_vocab = set(flatten_segments(load_segments(verify_hash=True)))
    assert len(INTERLINEAR_CRIBS) == 9
    for sym in INTERLINEAR_CRIBS:
        assert sym in raw_vocab


def test_conflated_positive_control_mechanics() -> None:
    sample_italian = (
        "magnificietexcelsidominiofficialesbalieposthumilemcommendationem"
        "comemiscripselillustrissimosignoreducadimilanoaperlasignoriadisiena"
        "intuttelecosenecessarieetopportuneperlonoreelstatodellacitta"
    )
    ctrl = simulate_conflated_positive_control(sample_italian, num_homophones=45, conflated_pairs=6, seed=1454)
    assert len(ctrl["clean_ct"]) == len(ctrl["plaintext"])
    assert len(ctrl["noisy_ct"]) == len(ctrl["plaintext"])
    assert len(ctrl["merges"]) == 6
    assert 0.05 < ctrl["affected_token_fraction"] < 0.60
    assert ctrl["oracle_1to1_accuracy"] < 1.0
    decoded_clean = apply_homophonic_key([ctrl["clean_ct"]], ctrl["true_key"])[0]
    assert decoded_clean == ctrl["plaintext"]


def test_shuffled_key_null_distribution_deterministic() -> None:
    merged = apply_compound_merges(load_segments(verify_hash=True))
    vocab = sorted(set(flatten_segments(merged)))
    dummy_key = {s: INTERLINEAR_CRIBS.get(s, "a") for s in vocab}
    res1 = shuffled_key_null_distribution(
        merged, dummy_key, lambda segs: sum(seg.count("o") for seg in segs), trials=50, seed=42
    )
    res2 = shuffled_key_null_distribution(
        merged, dummy_key, lambda segs: sum(seg.count("o") for seg in segs), trials=50, seed=42
    )
    assert res1 == res2
    assert 0.0 < res1["p_value"] <= 1.0


def test_verdict_and_audit_logging(tmp_path: Path) -> None:
    assert FROZEN_SOLVER_RESULTS["verdict"] == "UNSOLVED_ON_NO07_TOK"
    written = write_siena_audit_log(logs_dir=tmp_path, timestamp_utc="20261220T180000Z")
    json_path = Path(written["json"])
    md_path = Path(written["markdown"])
    index_path = tmp_path / "INDEX.md"
    assert json_path.exists()
    assert md_path.exists()
    assert index_path.exists()
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["target_cipher"] == "Siena-DECODE-R4796"
    assert payload["human_review_status"] == "pending_human_review"
    assert payload["input_hashes"]["data/siena_r4796/no07.tok"] == NO07_SHA256
    assert "UNSOLVED on no07.tok" in payload["interpretation"]
