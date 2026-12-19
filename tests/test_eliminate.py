"""Elimination logic on constructed ciphers, plus the K4 facts that are exact and fast."""

from src.k4_eliminate import (
    ciphertext_autokey,
    columnar_permutation,
    composite_exists,
    crib_span,
    decrypt_with_key_indexes,
    double_columnar_hits,
    key_index,
    monoalphabetic_test,
    periodic_period,
    periodic_sweep,
    plaintext_autokey,
    self_encryption_positions,
    transposition_inventory,
)
from src.kryptos import KRYPTOS_ALPHABET, STANDARD_ALPHABET, k4_ciphertext, k4_cribs, vigenere_encrypt


def _encrypt_family(plaintext: str, key: str, alphabet: str, family: str) -> str:
    indexes = [alphabet.index(character) for character in key]
    output = []
    for position, character in enumerate(plaintext):
        plain_i = alphabet.index(character)
        key_i = indexes[position % len(key)]
        if family == "vigenere":
            cipher_i = (plain_i + key_i) % 26
        elif family == "beaufort":
            cipher_i = (key_i - plain_i) % 26
        else:
            cipher_i = (plain_i - key_i) % 26
        output.append(alphabet[cipher_i])
    return "".join(output)


def test_synthetic_vigenere_period_is_not_the_beaufort_period():
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLDHELLO"
    ciphertext = _encrypt_family(plaintext, "ABC", alphabet, "vigenere")
    cribs = {i: plaintext[i] for i in range(len(plaintext))}
    vig = periodic_period(ciphertext, cribs, alphabet, "vigenere", 3)
    beau = periodic_period(ciphertext, cribs, alphabet, "beaufort", 3)
    assert vig is not None and vig["n_free"] == 0
    assert "".join(alphabet[i] for i in vig["key_indexes"]) == "ABC"
    assert beau is None


def test_kryptos_alphabet_roundtrip_matches_elimination_arithmetic():
    plaintext = "BETWEENSUBTLESHADING"
    ciphertext = vigenere_encrypt(plaintext, "PALIMPSEST", KRYPTOS_ALPHABET)
    cribs = {i: plaintext[i] for i in range(len(plaintext))}
    forced = periodic_period(ciphertext, cribs, KRYPTOS_ALPHABET, "vigenere", len("PALIMPSEST"))
    assert forced is not None and forced["n_free"] == 0
    recovered = decrypt_with_key_indexes(ciphertext, forced["key_indexes"], KRYPTOS_ALPHABET, "vigenere")
    assert recovered == plaintext


def test_plaintext_autokey_accepts_its_own_ciphertext_and_rejects_a_flip():
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLD"
    primer = "AB"
    # K_i = primer[i] for i < 2, else P_{i-2}. Vigenère.
    key_letters = []
    for i, _character in enumerate(plaintext):
        key_letters.append(primer[i] if i < 2 else plaintext[i - 2])
    ciphertext = _encrypt_family(plaintext, "".join(key_letters), alphabet, "vigenere")
    # The helper repeats the key; plaintext autokey is not periodic, so encrypt position-wise.
    ciphertext = []
    for i, character in enumerate(plaintext):
        key_letter = primer[i] if i < 2 else plaintext[i - 2]
        cipher_i = (alphabet.index(character) + alphabet.index(key_letter)) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {i: plaintext[i] for i in range(len(plaintext))}
    assert plaintext_autokey(ciphertext, cribs, alphabet, "vigenere", 2) is not None
    bad = dict(cribs)
    bad[4] = "Q" if cribs[4] != "Q" else "Z"
    assert plaintext_autokey(ciphertext, bad, alphabet, "vigenere", 2) is None


def test_ciphertext_autokey_accepts_and_rejects():
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLD"
    primer = "XY"
    ciphertext = []
    for i, character in enumerate(plaintext):
        if i < 2:
            key_letter = primer[i]
        else:
            key_letter = ciphertext[i - 2]
        cipher_i = (alphabet.index(character) + alphabet.index(key_letter)) % 26
        ciphertext.append(alphabet[cipher_i])
    ciphertext = "".join(ciphertext)
    cribs = {i: plaintext[i] for i in range(len(plaintext))}
    assert ciphertext_autokey(ciphertext, cribs, alphabet, "vigenere", 2) is not None
    bad = dict(cribs)
    bad[5] = "Q" if cribs[5] != "Q" else "Z"
    assert ciphertext_autokey(ciphertext, bad, alphabet, "vigenere", 2) is None


def test_columnar_then_vigenere_finds_the_constructed_key():
    alphabet = STANDARD_ALPHABET
    plaintext = "HELLOWORLDTHISISATESTX"
    width = 4
    order = (2, 0, 3, 1)
    mapping = columnar_permutation(len(plaintext), width, order, False)
    intermediate = ["?"] * len(plaintext)
    for plain_index, cipher_index in enumerate(mapping):
        intermediate[cipher_index] = plaintext[plain_index]
    intermediate = "".join(intermediate)
    ciphertext = _encrypt_family(intermediate, "KEY", alphabet, "vigenere")
    cribs = {i: plaintext[i] for i in range(len(plaintext))}
    found = composite_exists(
        ciphertext, cribs, width, 3, alphabet, "vigenere", "TV", node_budget=100000
    )
    assert found["status"] == "consistent"
    # A contradictory crib cannot survive.
    bad = dict(cribs)
    bad[0] = "Q" if cribs[0] != "Q" else "Z"
    rejected = composite_exists(
        ciphertext, bad, width, 3, alphabet, "vigenere", "TV", node_budget=100000
    )
    assert rejected["status"] == "eliminated"


def test_double_columnar_finds_a_constructed_message():
    plaintext = "ABCDEFGHIJKLMNOPQRSTUVWXYZ12"
    # 28 letters. Use a message of letters only so the inventory is not the point.
    plaintext = "ABCDEFGHIJKLMNOPQRSTUVWXYZAB"
    width = 4
    first = columnar_permutation(len(plaintext), width, (1, 3, 0, 2), False)
    intermediate = ["?"] * len(plaintext)
    for plain_index, mid_index in enumerate(first):
        intermediate[mid_index] = plaintext[plain_index]
    intermediate = "".join(intermediate)
    second = columnar_permutation(len(intermediate), width, (2, 0, 1, 3), False)
    ciphertext = ["?"] * len(plaintext)
    for mid_index, cipher_index in enumerate(second):
        ciphertext[cipher_index] = intermediate[mid_index]
    ciphertext = "".join(ciphertext)
    cribs = {i: plaintext[i] for i in range(0, len(plaintext), 2)}
    hits = double_columnar_hits(ciphertext, cribs, width, width, False)
    assert hits >= 1


def test_k4_transposition_is_impossible_because_of_e():
    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    inventory = transposition_inventory(ciphertext, cribs)
    assert inventory["possible"] is False
    assert inventory["deficit"]["E"] == 1
    assert ciphertext.count("E") == 2
    assert sum(letter == "E" for letter in cribs.values()) == 3


def test_k4_short_periods_and_vacuous_tail():
    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    span = crib_span(cribs)
    assert span["max_gap"] == 52
    assert span["first_vacuous_period"] == 53
    sweep = periodic_sweep(ciphertext, cribs, STANDARD_ALPHABET, "vigenere", 1, 96)
    eliminated = set(sweep["eliminated_periods"])
    assert set(range(1, 27)) <= eliminated
    assert 30 in eliminated and 52 in eliminated
    assert 27 not in eliminated and 28 not in eliminated and 29 not in eliminated
    assert set(range(53, 97)).isdisjoint(eliminated)
    # Beaufort is a different equation; the synthetic test shows it can disagree.
    # On these 24 K4 cribs the eliminated *set* matches, and the forced keys do not.
    beau = periodic_sweep(ciphertext, cribs, STANDARD_ALPHABET, "beaufort", 1, 96)
    assert beau["eliminated_periods"] == sweep["eliminated_periods"]
    vig27 = next(row for row in sweep["consistent"] if row["period"] == 27)
    beau27 = next(row for row in beau["consistent"] if row["period"] == 27)
    assert vig27["key_preview"] != beau27["key_preview"]
    kry = periodic_sweep(ciphertext, cribs, KRYPTOS_ALPHABET, "vigenere", 1, 30)
    assert kry["eliminated_periods"] == [p for p in sweep["eliminated_periods"] if p <= 30]


def test_k4_monoalphabetic_and_fixed_points():
    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    mono = monoalphabetic_test(ciphertext, cribs)
    assert mono["eliminated"] is True
    fixed = self_encryption_positions(ciphertext, cribs)
    assert [row["position_1based"] for row in fixed] == [33, 74]


def test_k4_small_columnar_widths_agree_with_the_inventory():
    ciphertext = k4_ciphertext()
    cribs = k4_cribs()
    for width_a, width_b in ((2, 3), (4, 4)):
        assert double_columnar_hits(ciphertext, cribs, width_a, width_b, False) == 0
    # A pure columnar read is a permutation. The E deficit says no permutation works,
    # so a width-5 identity-order check fails, and so does every order we sample via width 3.
    identity = columnar_permutation(len(ciphertext), 5, (0, 1, 2, 3, 4), False)
    assert any(ciphertext[identity[i]] != letter for i, letter in cribs.items())


def test_key_index_equations():
    alphabet = STANDARD_ALPHABET
    # P=H (7), K=C (2), Vigenère C=J (9). K = C - P = 2.
    assert key_index("J", "H", alphabet, "vigenere") == 2
    # Beaufort C = K - P => K = C + P. If we want K=C=2, C = 2 - 7 = -5 = 21 = V.
    assert key_index("V", "H", alphabet, "beaufort") == 2
