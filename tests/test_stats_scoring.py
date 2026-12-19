"""Statistical functions and the offline English scorer."""

from src.kryptos import decode_k1, k4_ciphertext
from src.scoring import english_summary, score_random_baseline, trigram_logprob
from src.stats import (
    ENGLISH_IOC,
    RANDOM_IOC,
    benford_first_digit,
    chi_squared_english,
    index_of_coincidence,
    letter_ioc,
    letter_profile,
    shannon_entropy,
)


def test_ioc_extremes():
    assert letter_ioc("A") == 0.0
    assert abs(letter_ioc("A" * 50) - 1.0) < 1e-12
    flat = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 20
    # Not exactly 1/26 because the string is a repeated alphabet, which is uniform.
    assert abs(index_of_coincidence(flat) - RANDOM_IOC) < 0.002


def test_k1_is_more_english_than_k4_ciphertext():
    k1 = decode_k1()
    k4 = k4_ciphertext()
    assert letter_ioc(k1) > letter_ioc(k4)
    assert letter_ioc(k1) > 0.055
    assert letter_ioc(k4) < 0.05
    assert letter_ioc(k4) < ENGLISH_IOC
    k1_chi = chi_squared_english(k1)
    k4_chi = chi_squared_english(k4)
    assert k1_chi["chi2"] < k4_chi["chi2"]
    assert k4_chi["p_value"] < 0.01
    profile = letter_profile(k4, monte_carlo_draws=300, seed=2)
    assert profile["distinct_letters"] == 26
    assert profile["chi2_p_value_monte_carlo"] < 0.05


def test_entropy_and_benford():
    entropy = shannon_entropy("AAAA")
    assert entropy["entropy_bits"] == 0.0
    mixed = shannon_entropy("AABB")
    assert 0.9 < mixed["entropy_bits"] < 1.1
    # A Benford-like sample of powers of two, plus a uniform control that should look worse.
    powers = [2 ** n for n in range(1, 80)]
    benford = benford_first_digit(powers)
    uniform = benford_first_digit(list(range(1, 500)))
    assert benford["p_value"] > uniform["p_value"]
    assert benford["df"] == 8
    assert len(benford["observed"]) == 9


def test_trigram_and_word_score_separate_english_from_k4():
    k1 = decode_k1()
    k4 = k4_ciphertext()
    english = english_summary(k1)
    cipher = english_summary(k4)
    assert english["trigram_mean_log2"] > cipher["trigram_mean_log2"]
    assert english["word_coverage"] > 0.6
    assert cipher["word_coverage"] < english["word_coverage"]
    # Known words from the K1 reading.
    joined = " ".join(english["dictionary_words_preview"])
    assert "between" in english["dictionary_words_preview"] or "between" in joined
    baseline = score_random_baseline(len(k1), samples=40, seed=3)
    assert english["trigram_mean_log2"] > baseline["percentile_95"]
    direct = trigram_logprob("THE")
    assert direct["n_trigrams"] == 1
    assert direct["mean_log2"] < 0
