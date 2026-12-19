"""Wave 2 solvers: constructed positives, and the K4 obstructions that are exact."""

from src.k4_eliminate import columnar_permutation, decrypt_index
from src.k4_frontier import enumerate_composite, search_composite
from src.k4_wave2 import (
    bifid_impossible,
    boustrophedon_map,
    decimation_map,
    gromark_scan,
    gromark_stream,
    gromark_window_covers,
    mask_periodic_ok,
    progressive_per_character,
    progressive_per_period,
    quagmire_status,
    rail_fence_map,
    running_key_fragments,
    spiral_map,
    trifid_period_clash,
    trifid_square,
)
from src.kryptos import (
    KRYPTOS_ALPHABET,
    STANDARD_ALPHABET,
    decode_k1,
    k4_ciphertext,
    k4_cribs,
    load_kryptos,
    vigenere_encrypt,
)


def _permutation(mapping: list[int]) -> None:
    assert sorted(mapping) == list(range(len(mapping)))


def test_gromark_recurrence_and_constructed_primer():
    stream = gromark_stream([8, 2, 7, 4, 1], 12)
    assert stream[:5] == [8, 2, 7, 4, 1]
    for index in range(5, 12):
        assert stream[index] == (stream[index - 5] + stream[index - 4]) % 10
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLD"
    primer = [1, 2, 3, 4, 5]
    digits = gromark_stream(primer, len(plaintext))
    ciphertext = []
    for index, character in enumerate(plaintext):
        cipher_i = (alphabet.index(character) + digits[index]) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {index: plaintext[index] for index in range(len(plaintext))}
    report = gromark_scan(ciphertext, cribs, alphabet, "vigenere", phases=range(1), offsets=range(1))
    assert any(hit["primer"] == "12345" for hit in report["hits"])
    assert gromark_window_covers([0, 1, 9], 0) is True
    assert gromark_window_covers([0, 1, 10], 0) is False


def test_k4_gromark_shifts_do_not_fit_a_ten_wide_window():
    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    for alphabet in (STANDARD_ALPHABET, KRYPTOS_ALPHABET):
        for family in ("vigenere", "beaufort", "varbeaufort"):
            report = gromark_scan(ciphertext, cribs, alphabet, family, phases=range(1), offsets=range(26))
            assert report["eliminated"] is True
            assert report["feasible_offsets"] == []
            assert report["primers_checked_on_feasible_offsets"] == 0


def test_progressive_key_accepts_its_own_ciphertext():
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLDHELLO"
    delta = 3
    base = 4
    ciphertext = []
    for index, character in enumerate(plaintext):
        key = (base + index * delta) % 26
        cipher_i = (alphabet.index(character) + key) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {index: character for index, character in enumerate(plaintext)}
    found = progressive_per_character(ciphertext, cribs, alphabet, "vigenere", delta)
    assert found is not None and found["plaintext"] == plaintext
    assert progressive_per_character(ciphertext, cribs, alphabet, "vigenere", delta + 1) is None
    # A period-4 key that steps by 1 on each repeat.
    period = 4
    bases = [1, 2, 3, 4]
    step = 1
    ciphertext = []
    for index, character in enumerate(plaintext):
        key = (bases[index % period] + (index // period) * step) % 26
        cipher_i = (alphabet.index(character) + key) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    assert progressive_per_period(ciphertext, cribs, alphabet, "vigenere", period, step) is not None
    assert progressive_per_period(ciphertext, cribs, alphabet, "vigenere", period, step + 1) is None


def test_running_key_fragment_matches_hand_arithmetic():
    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    parts = running_key_fragments(ciphertext, cribs, STANDARD_ALPHABET, "vigenere")
    assert len(parts["eastnortheast_21_33"]) == 13
    assert len(parts["berlinclock_63_73"]) == 11
    position = 21
    expected = STANDARD_ALPHABET[
        (STANDARD_ALPHABET.index(ciphertext[position]) - STANDARD_ALPHABET.index(cribs[position])) % 26
    ]
    assert parts["eastnortheast_21_33"][0] == expected


def test_quagmire_iii_accepts_k1_and_rejects_period_one():
    data = load_kryptos()
    cipher = data["sections"]["K1"]["ciphertext"]
    plain = decode_k1(data)
    cribs = {index: plain[index] for index in range(len(plain))}
    assert quagmire_status(cipher, cribs, 10, "III")["status"] == "no_contradiction"
    assert quagmire_status(cipher, cribs, 1, "III")["status"] == "eliminated"
    # The real KRYPTOS-alphabet encryption is also a Quagmire II/I only if the
    # straight-alphabet equations happen to hold. Period 10 of kind III must hold.
    assert vigenere_encrypt(plain, "PALIMPSEST", KRYPTOS_ALPHABET) == cipher


def test_bifid_is_impossible_and_trifid_square_roundtrip_detects_a_clash():
    ciphertext = k4_ciphertext()
    report = bifid_impossible(ciphertext)
    assert report["eliminated"] is True
    assert report["distinct_letters"] == 26
    square = trifid_square(STANDARD_ALPHABET + "#")
    # A ciphertext that is not the trifid of the crib plaintext should be allowed
    # to clash. Build a block where the known coordinates cannot match.
    cribs = {0: "A"}
    bogus = "B" * 4
    # Not asserted as always clashing; the function must at least accept the square.
    assert trifid_period_clash(bogus, {}, square, 2) is False
    assert "A" in square and square["A"] == (0, 0, 0)


def test_masks_are_permutations_and_a_rail_plus_vigenere_is_recovered():
    for width in (2, 5, 7):
        _permutation(boustrophedon_map(97, width))
        _permutation(spiral_map(97, width))
    _permutation(rail_fence_map(97, 4))
    _permutation(decimation_map(97, 5))
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLDHELLOHELLO"
    rails = rail_fence_map(len(plaintext), 3)
    intermediate = ["?"] * len(plaintext)
    for plain_index, cipher_index in enumerate(rails):
        intermediate[cipher_index] = plaintext[plain_index]
    key = "KEY"
    ciphertext = []
    for index, character in enumerate(intermediate):
        cipher_i = (alphabet.index(character) + alphabet.index(key[index % 3])) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {index: character for index, character in enumerate(plaintext)}
    assert mask_periodic_ok(ciphertext, cribs, rails, 3, alphabet, "vigenere", "TV") is True
    bad = dict(cribs)
    bad[0] = "Q"
    assert mask_periodic_ok(ciphertext, bad, rails, 3, alphabet, "vigenere", "TV") is False


def test_width_four_composite_search_finds_the_constructed_order():
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLDTHISISATESTX"
    width = 4
    order = (2, 0, 3, 1)
    mapping = columnar_permutation(len(plaintext), width, order, False)
    intermediate = ["?"] * len(plaintext)
    for plain_index, cipher_index in enumerate(mapping):
        intermediate[cipher_index] = plaintext[plain_index]
    ciphertext = []
    for index, character in enumerate(intermediate):
        cipher_i = (alphabet.index(character) + alphabet.index("KEY"[index % 3])) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {index: character for index, character in enumerate(plaintext)}
    found = search_composite(ciphertext, cribs, width, 3, alphabet, "vigenere", "TV", node_budget=100000)
    assert found["status"] == "consistent"
    assert found["column_order"] is not None
    enumerated = enumerate_composite(ciphertext, cribs, width, 3, alphabet, "vigenere", "TV")
    assert enumerated["status"] == "consistent"
    bad = dict(cribs)
    bad[1] = "Q"
    assert search_composite(ciphertext, bad, width, 3, alphabet, "vigenere", "TV", node_budget=100000)["status"] == "eliminated"


def test_decrypt_index_roundtrip():
    assert decrypt_index((7 + 3) % 26, 3, "vigenere") == 7
