"""Wave 3X: the K2 slip must be found, and the new checks must accept their own examples."""

from src.k4_wave3 import (
    _amsco_chunks,
    _forced_key,
    _myszkowski_read,
    _ordered_partitions,
    decrypt_with_key_slip,
    fault_tolerant_periodic,
    gromark_match_counts,
    quagmire_iii_satisfiable,
    repeated_vertical_bigram_types,
    slips_containing,
    w_positions,
    w_segments,
)
from src.k4_wave2 import gromark_stream
from src.kryptos import KRYPTOS_ALPHABET, STANDARD_ALPHABET, k4_ciphertext, k4_cribs, load_kryptos


def test_k2_slip_detector_finds_the_omitted_s():
    data = load_kryptos()
    carved = data["sections"]["K2"]["ciphertext_carved"]
    expected = data["sections"]["K2"]["omitted_ciphertext_letter"]["index_0based"]
    hits = slips_containing(carved, "ABSCISSA", "WESTLAYERTWO", KRYPTOS_ALPHABET, "skip")
    assert hits == [expected]
    text = decrypt_with_key_slip(carved, "ABSCISSA", expected, KRYPTOS_ALPHABET, "skip")
    assert text.endswith("WESTLAYERTWO")


def test_one_crib_typo_still_clears_23_of_24():
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLDHELLOHELLOHELL"
    key = "ABCDE"
    ciphertext = []
    for index, character in enumerate(plaintext):
        cipher_i = (alphabet.index(character) + alphabet.index(key[index % 5])) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {index: character for index, character in enumerate(plaintext)}
    cribs[3] = "Q" if plaintext[3] != "Q" else "Z"
    found = fault_tolerant_periodic(ciphertext, cribs, alphabet, "vigenere", 5, minimum_matches=22)
    assert found is not None
    assert found["matches"] >= 23
    assert 3 in found["mismatched_positions"]


def test_gromark_partial_scan_recovers_a_short_primer():
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLDHELLOHELLO"
    digits = gromark_stream([1, 2, 3, 4, 5], len(plaintext))
    ciphertext = []
    for index, character in enumerate(plaintext):
        cipher_i = (alphabet.index(character) + digits[index]) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {index: character for index, character in enumerate(plaintext)}
    # Flip two crib letters. The true primer must still reach at least len-2 matches.
    cribs[0] = "Q"
    cribs[1] = "Z" if plaintext[1] != "Z" else "Y"
    report = gromark_match_counts(
        ciphertext, cribs, alphabet, "vigenere", minimum_matches=len(plaintext) - 2, phases=range(1), offsets=range(1)
    )
    assert report["best_matches"] >= len(plaintext) - 2
    assert any(hit["primer"] == "12345" for hit in report["hits"])


def test_gromark_cannot_reach_22_cribs_on_k4():
    from src.k4_wave3 import ALPHABETS

    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    for alphabet in ALPHABETS.values():
        for family in ("vigenere", "beaufort", "varbeaufort"):
            report = gromark_match_counts(ciphertext, cribs, alphabet, family)
            assert report["primers_scanned"] == 0
            assert report["eliminated_at_tolerance"] is True
            assert report["match_upper_bound"] <= 16


def test_width21_bigrams_and_w_segments_match_the_panel():
    ciphertext = k4_ciphertext()
    stats = repeated_vertical_bigram_types(ciphertext, 21)
    assert stats["n_bigrams"] == 76
    assert stats["n_repeated_types"] == 11
    assert w_positions(ciphertext) == [20, 36, 48, 58, 74]
    assert [stop - start for start, stop in w_segments(ciphertext)] == [20, 15, 11, 9, 15, 22]
    # The first W sits immediately before EASTNORTHEAST, the last immediately after BERLINCLOCK.
    cribs = k4_cribs()
    assert ciphertext[20] == "W" and min(cribs) == 21
    assert ciphertext[74] == "W" and max(cribs) == 73


def test_myszkowski_and_amsco_match_a_hand_worked_grid():
    # Width 4, six letters, blocks (0,2) then (1,3): read across the tied columns.
    assert "".join("ABCDEF"[index] for index in _myszkowski_read(6, 4, ((0, 2), (1, 3)))) == "ACEBDF"
    assert len(_ordered_partitions(5)) == 541
    chunks = _amsco_chunks(10, 3, False)
    assert chunks == [[0, 4, 8], [1, 2, 5, 6, 9], [3, 7]]


def test_forced_key_accepts_its_own_period_and_rejects_a_clash():
    # Identity map, one key letter per residue of period 2, then a planted clash.
    positions = [0, 1, 2, 3]
    implied = [3, 5, 3, 5]
    forced, collided = _forced_key(positions, positions, implied, 2, "VT")
    assert collided and forced == {0: 3, 1: 5}
    implied[2] = 4
    assert _forced_key(positions, positions, implied, 2, "VT")[0] is None


def test_shared_alphabet_search_finds_a_real_period_8_and_keeps_the_cribs():
    from src.k4_wave3 import anneal_arbitrary_tableau, quagmire_iii_satisfiable

    alphabet = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
    plaintext = ("EASTNORTHEASTBERLINCLOCK" + "THEQUICKBROWNFOX")[:32]
    key = "ABSCISSA"
    ciphertext = "".join(
        alphabet[(alphabet.index(character) + alphabet.index(key[index % 8])) % 26]
        for index, character in enumerate(plaintext)
    )
    cribs = {index: character for index, character in enumerate(plaintext)}
    assert quagmire_iii_satisfiable(ciphertext, cribs, 8, node_budget=4000)["status"] == "satisfiable"
    # K4's period 8 is not that kind of alphabet: the same search closes it.
    from src.kryptos import k4_ciphertext, k4_cribs

    k4 = quagmire_iii_satisfiable(k4_ciphertext(), k4_cribs(), 8, node_budget=4000)
    assert k4["status"] == "unsatisfiable"
    locked = anneal_arbitrary_tableau(k4_ciphertext(), k4_cribs(), 8, steps=30, seed=1)
    assert locked["structural_clashes"] == 0
    assert locked["crib_matches"] == 24


def test_quagmire_period_search_accepts_a_real_period_and_rejects_a_clash():
    alphabet = STANDARD_ALPHABET
    plaintext = "ABCDEFGHIJKLMNOPQRSTUVWXYZAB"
    key_letter = "C"
    ciphertext = []
    for character in plaintext:
        cipher_i = (alphabet.index(character) + alphabet.index(key_letter)) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {index: character for index, character in enumerate(plaintext)}
    # Period 1 is a single shift of the straight alphabet, which is a mixed alphabet too.
    assert quagmire_iii_satisfiable(ciphertext, cribs, 1, node_budget=5000)["status"] == "satisfiable"
    cribs[0] = "B" if plaintext[0] != "B" else "D"
    # Two plaintext letters now claim different ciphertext letters under one key, or the
    # same ciphertext letter is claimed twice. Either way the bijection test fires.
    refused = quagmire_iii_satisfiable(ciphertext, cribs, 1, node_budget=1000)
    assert refused["status"] == "unsatisfiable"
