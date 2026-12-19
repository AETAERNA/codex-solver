"""Michel de Seure 1559 no. 5: hashes, cancellation, crib, blind test, disambiguator."""

import shutil

import pytest

from src import seure1559 as s


@pytest.fixture(scope="module")
def key():
    return s.load_key()


@pytest.fixture(scope="module")
def pages():
    crib, train = s.split_pages(s.load_transcription(s.TRAIN_TSV))
    held = s.load_transcription(s.HELDOUT_TSV)
    return crib, train, held


def test_frozen_input_hashes():
    report = s.verify_hashes()
    assert report["key_frozen.tsv"]["actual"] == (
        "4870add4fa7b2ca52f8dbbea41b820b2fcbd7914f10a96833ebb746d676f8bb6"
    )
    assert report["transcription_f053-f055_heldout.tsv"]["actual"] == (
        "b3a33806b6e54f3e9bed7072df3cf50d486a52fbdc96dc1b5af9e606a68632bc"
    )


def test_hash_mismatch_is_rejected(tmp_path):
    for name in s.EXPECTED_SHA256:
        shutil.copy(s.DATA / name, tmp_path / name)
    with (tmp_path / "key_frozen.tsv").open("a", encoding="utf-8") as fh:
        fh.write("# changed\n")
    with pytest.raises(ValueError):
        s.verify_hashes(tmp_path)


def test_sign_counts(pages):
    crib, train, held = pages
    assert sum(len(t) for _, t in crib) == 262
    assert sum(len(t) for _, t in train) == 2875
    assert sum(len(t) for _, t in held) == 1394


def test_frozen_key_marks_cancellation(key):
    assert key["S018"] == "CANCEL"


def test_cancellation_removes_preceding_emitted_sign(key):
    assert s.decode_tokens(["S007", "S004", "S018"], key) == "e"
    # A multi-letter sign is removed whole.
    assert s.decode_tokens(["S007", "S111", "S018"], key) == "e"
    # Nulls emit nothing, so the cancellation reaches the sign before the null.
    nulls = [c for c, v in key.items() if v == "" and c != "S018"]
    assert nulls
    assert s.decode_tokens(["S007", "S004", nulls[0], "S018"], key) == "e"


def test_cancellation_edge_cases(key):
    assert s.decode_tokens(["S018"], key) == ""
    assert s.decode_tokens(["S018", "S007"], key) == "e"
    assert s.decode_tokens(["S007", "S004", "S018", "S018"], key) == ""
    assert s.decode_tokens(["S007", "S018", "S004"], key) == "n"
    # A code absent from the key emits nothing.
    assert s.decode_tokens(["S007", "NOT_A_CODE"], key) == "e"


def test_cancellation_occurs_in_the_letter(key, pages):
    _, train, held = pages
    flat_train = s.flatten(train)
    flat_held = s.flatten(held)
    assert flat_train.count("S018") == 12
    assert flat_held.count("S018") == 3
    kept = len(s.decode_units(flat_train, key))
    assert kept < sum(1 for t in flat_train if key.get(t, ""))


def test_f041_crib_positive_control(key):
    crib, _ = s.split_pages(s.load_transcription(s.TRAIN_TSV))
    first = s.decode_tokens(crib[0][1] + crib[1][1], key)
    assert first.startswith("paronuostre")
    whole = "".join(s.decode_tokens(t, key) for _, t in crib)
    for phrase in ("besongnes", "uousnauezlapaix", "retour", "flote"):
        assert phrase in whole
    result = s.crib_positive_control(key)
    assert result["crib_signs"] == 262
    assert result["matched_chars"] >= 240


def test_blind_holdout_recovers_verified_phrases(key, pages):
    _, _, held = pages
    text = "".join(s.decode_tokens(t, key) for _, t in held)
    for phrase in ("nauires", "laredo", "dixhuict", "pourcent", "cartagena", "escuz"):
        assert phrase in text, phrase
    # Broken only by a code absent from the key.
    assert "gen" in text and "uoys" in text


@pytest.fixture(scope="module")
def evaluation():
    return s.evaluate_blind_holdout(n_nulls=200, seed=s.NULL_SEED)


def test_blind_holdout_beats_shuffled_nulls(evaluation):
    strict = evaluation["strict_1to1"]["blind_f053_f055"]["frozen_key"]
    assert strict["cov3"] == pytest.approx(0.7868, abs=5e-4)
    assert strict["bpc"] == pytest.approx(4.1704, abs=5e-4)
    nulls = evaluation["strict_1to1"]["blind_null_controls"]
    assert nulls["cov3"]["observed"] > nulls["cov3"]["null_best"]
    assert nulls["bpc"]["observed"] < nulls["bpc"]["null_mean"] - 2 * nulls["bpc"]["null_sd"]
    assert evaluation["n_nulls"] == 200


def test_disambiguator_only_changes_the_four_merged_signs(key, pages):
    _, train, held = pages
    for lines in (train, held):
        result = s.disambiguate_merged_signs(lines, key)
        by_lid = dict(lines)
        for lid, overrides in result["overrides"].items():
            for index, value in overrides.items():
                code = by_lid[lid][index]
                assert code in s.MERGED_SIGNS
                assert value in s.MERGED_SIGNS[code]
                assert value != key[code]
        # Every other token decodes exactly as in the strict reading.
        for lid, toks in lines:
            overrides = result["overrides"].get(lid, {})
            strict_units = {i: v for i, _, v in s.decode_units(toks, key)}
            dis_units = {i: v for i, _, v in s.decode_units(toks, key, overrides)}
            for i in set(strict_units) | set(dis_units):
                if toks[i] not in s.MERGED_SIGNS:
                    assert strict_units.get(i) == dis_units.get(i)


def test_disambiguator_improves_language_model_score(evaluation):
    for part in ("train_f047_f052", "blind_f053_f055"):
        row = evaluation["disambiguated_4sign"][part]
        assert row["only_merged_codes_touched"]
        assert row["changed_total"] > 0
        assert row["disambiguated"]["bpc"] < row["strict"]["bpc"]
        assert row["disambiguated"]["wsc"] > row["strict"]["wsc"]
        assert row["delta_char_logp"] > 0
        assert row["delta_word_score"] > 0


def test_heldout_absent_codes_are_counted(evaluation):
    inv = evaluation["heldout_inventory"]
    assert inv["codes_absent_from_key"] == 47
    assert inv["occurrences_absent_from_key"] == 53
