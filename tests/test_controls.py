"""K1–K3 must decrypt to the published plaintexts, and the K4 crib indexes must match."""

from src.data_loader import verify_manifest
from src.kryptos import (
    crib_report,
    decode_k1,
    decode_k2,
    decode_k3,
    encrypt_k3,
    k3_letters,
    k4_ciphertext,
    k4_cribs,
    load_kryptos,
    positive_controls,
    rotate_clockwise,
    vigenere_decrypt,
    vigenere_encrypt,
)


def test_manifest_matches_bytes():
    manifest = verify_manifest()
    assert "data/kryptos.json" in manifest["files"]
    assert "data/english_model.json" in manifest["files"]


def test_panel_totals_and_line_joins():
    data = load_kryptos()
    sections = data["sections"]
    assert "".join(sections["K1"]["panel_lines"]) == sections["K1"]["ciphertext"]
    assert "".join(sections["K2"]["panel_lines"]) == sections["K2"]["ciphertext_carved"]
    assert "".join(sections["K3"]["panel_lines"]) == sections["K3"]["ciphertext"]
    assert "".join(sections["K4"]["panel_lines"]) == sections["K4"]["ciphertext"]
    letters = (
        len(sections["K1"]["ciphertext"])
        + sum(ch.isalpha() for ch in sections["K2"]["ciphertext_carved"])
        + 336
        + 97
    )
    questions = sections["K2"]["ciphertext_carved"].count("?") + 1
    assert letters == 865
    assert questions == 4
    assert letters + questions == 869


def test_k1_positive_control_and_roundtrip():
    controls = positive_controls()
    assert controls["K1"]["match"] is True
    assert controls["K1"]["roundtrip"] is True
    assert controls["K1"]["plaintext"] == (
        "BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFIQLUSION"
    )
    assert "IQLUSION" in controls["K1"]["plaintext"]
    assert "ILLUSION" not in controls["K1"]["plaintext"]


def test_k2_carved_and_corrected():
    controls = positive_controls()
    carved = controls["K2_carved"]["plaintext"]
    corrected = controls["K2_corrected"]["plaintext"]
    assert controls["K2_carved"]["match"] and controls["K2_carved"]["roundtrip"]
    assert controls["K2_corrected"]["match"]
    assert "UNDERGRUUND" in carved
    assert carved.endswith("WESTIDBYROWS")
    assert corrected.endswith("WESTXLAYERTWO")
    assert carved[:-8] == corrected[: len(carved) - 8]
    # Stepping the key on '?' destroys the control.
    data = load_kryptos()
    ciphertext = data["sections"]["K2"]["ciphertext_carved"]
    stepped = []
    key = "ABSCISSA"
    alphabet = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
    key_at = 0
    for character in ciphertext:
        if character not in alphabet:
            stepped.append(character)
            key_at += 1
            continue
        shift = alphabet.index(key[key_at % len(key)])
        stepped.append(alphabet[(alphabet.index(character) - shift) % 26])
        key_at += 1
    assert "".join(stepped) != carved


def test_k2_omitted_s_is_the_unique_prefix_preserving_fix():
    data = load_kryptos()
    carved = data["sections"]["K2"]["ciphertext_carved"]
    omission = data["sections"]["K2"]["omitted_ciphertext_letter"]
    hits = []
    for index in range(len(carved) + 1):
        trial = carved[:index] + "S" + carved[index:]
        plain = vigenere_decrypt(trial, "ABSCISSA")
        if plain.startswith("ITWASTOTALLY") and plain.endswith("WESTXLAYERTWO"):
            hits.append(index)
    assert hits == [omission["index_0based"]]
    assert vigenere_encrypt(decode_k2(True), "ABSCISSA") == data["sections"]["K2"]["ciphertext_corrected"]


def test_k3_both_routes_and_inverse():
    controls = positive_controls()
    assert controls["K3"]["match"] is True
    assert controls["K3"]["roundtrip"] is True
    assert controls["K3"]["alternate_route_matches"] is True
    plain = controls["K3"]["plaintext"]
    assert plain.startswith("SLOWLYDESPARATLYSLOWLY")
    assert plain.endswith("CANYOUSEEANYTHINGQ")
    assert "DESPARATLY" in plain
    letters = k3_letters(load_kryptos()["sections"]["K3"]["ciphertext"])
    assert rotate_clockwise(rotate_clockwise(letters, 24), 8) == plain
    assert encrypt_k3(plain) == letters
    assert len(letters) == 336


def test_k4_length_and_crib_indexes():
    data = load_kryptos()
    ciphertext = k4_ciphertext(data)
    assert ciphertext == (
        "OBKRUOXOGHULBSOLIFBBWFLRVQQPRNGKSSOTWTQSJQSSEKZZWATJKLUDIAWINFBNYPVTTMZFPKWGDKZXTJCDIGKUHUAUEKCAR"
    )
    assert len(ciphertext) == 97
    cribs = k4_cribs(data)
    assert len(cribs) == 24
    assert "".join(cribs[i] for i in range(21, 34)) == "EASTNORTHEAST"
    assert "".join(cribs[i] for i in range(63, 74)) == "BERLINCLOCK"
    # 1-based 22–34 and 64–74.
    assert ciphertext[21:34] == "FLRVQQPRNGKSS"
    assert ciphertext[63:74] == "NYPVTTMZFPK"
    assert cribs[32] == "S" and ciphertext[32] == "S"  # 1-based 33
    assert cribs[73] == "K" and ciphertext[73] == "K"  # 1-based 74
    report = crib_report(data)
    assert all(row["matches_published_ciphertext"] for row in report["anchors"])
    assert [row["position_1based"] for row in report["self_encryptions"]] == [33, 74]


def test_decode_entrypoint_matches_sections():
    assert len(decode_k1()) == 63
    assert len(decode_k2(False)) == 372
    assert len(decode_k2(True)) == 373
    assert len(decode_k3()) == 336
