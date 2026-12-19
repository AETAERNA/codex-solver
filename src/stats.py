"""Statistical measures used to compare a candidate string with English or with noise.

The functions here are deliberately small and equation-first. A high index of
coincidence or a small chi-squared value is not, by itself, a decryption: K4's
letter distribution is already close to flat, and a wrong key can still imitate
English letter frequencies. Order-sensitive scores live in :mod:`src.scoring`.
"""

from __future__ import annotations

import math
from collections import Counter

import numpy as np
from scipy import stats

# English letter probabilities, as fractions, from the widely republished
# corpus counts (the same table used by practicalcryptography.com / Lee).
# They are normalized again at import so the 26 values sum to 1 exactly.
_ENGLISH_PERCENT = {
    "A": 8.167, "B": 1.492, "C": 2.782, "D": 4.253, "E": 12.702,
    "F": 2.228, "G": 2.015, "H": 6.094, "I": 6.966, "J": 0.153,
    "K": 0.772, "L": 4.025, "M": 2.406, "N": 6.749, "O": 7.507,
    "P": 1.929, "Q": 0.095, "R": 5.987, "S": 6.327, "T": 9.056,
    "U": 2.758, "V": 0.978, "W": 2.360, "X": 0.150, "Y": 1.974,
    "Z": 0.074,
}
_ENGLISH_TOTAL = sum(_ENGLISH_PERCENT.values())
ENGLISH_LETTER_FREQ: dict[str, float] = {
    letter: value / _ENGLISH_TOTAL for letter, value in _ENGLISH_PERCENT.items()
}

# Random equiprobable letters have IoC = 1/26. Literary English is near 0.0667
# because a few letters (E, T, A, O, I, N) are reused.
RANDOM_IOC = 1.0 / 26.0
ENGLISH_IOC = 0.0667


def alphabetic_letters(text: str) -> str:
    """Return the A–Z letters of ``text``, uppercased, in order."""
    return "".join(ch for ch in text.upper() if "A" <= ch <= "Z")


def index_of_coincidence(symbols: list | str) -> float:
    """Index of coincidence of a sequence of hashable symbols.

    IoC = Σ f_i (f_i − 1) / (N (N − 1)), where f_i is the count of symbol i.
    It is the probability that two distinct positions carry the same symbol.
    Equiprobable letters give about 0.0385; English prose gives about 0.0667.
    The same formula applies to cipher integers (a repeated book-cipher index
    raises the value) and to letters.
    """
    values = list(symbols)
    n = len(values)
    if n < 2:
        return 0.0
    counts = Counter(values)
    numerator = sum(count * (count - 1) for count in counts.values())
    return numerator / (n * (n - 1))


def letter_ioc(text: str) -> float:
    """Index of coincidence of the A–Z letters in ``text``."""
    return index_of_coincidence(alphabetic_letters(text))


def shannon_entropy(symbols: list | str) -> dict[str, float]:
    """Shannon entropy, in bits, of the empirical symbol distribution.

    H = − Σ p_i log2(p_i). ``normalized`` divides by log2(of the number of
    distinct symbols actually observed), so a uniform distribution scores 1.
    A one-time-pad-like letter string sits near log2(26) ≈ 4.70 bits; English
    prose is lower because the distribution is peaked.
    """
    values = list(symbols)
    n = len(values)
    if n == 0:
        return {"entropy_bits": 0.0, "normalized": 0.0, "distinct": 0, "n": 0}
    counts = Counter(values)
    entropy = 0.0
    for count in counts.values():
        probability = count / n
        entropy -= probability * math.log2(probability)
    distinct = len(counts)
    maximum = math.log2(distinct) if distinct > 1 else 0.0
    normalized = entropy / maximum if maximum else 0.0
    return {
        "entropy_bits": entropy,
        "normalized": normalized,
        "distinct": distinct,
        "n": n,
    }


def uniqueness_summary(symbols: list | str) -> dict[str, float | int | None]:
    """Distinct-symbol ratio, length, and extremes.

    ``ratio`` is |set(symbols)| / N. A long random letter string uses most of
    the alphabet, so the ratio is uninformative by itself; paired with the
    minimum and maximum it is the right summary for integer cipher sequences
    (how much of the key range is actually touched).
    """
    values = list(symbols)
    n = len(values)
    if n == 0:
        return {"n": 0, "distinct": 0, "ratio": 0.0, "minimum": None, "maximum": None}
    distinct = len(set(values))
    return {
        "n": n,
        "distinct": distinct,
        "ratio": distinct / n,
        "minimum": min(values),
        "maximum": max(values),
    }


def chi_squared_english(text: str, freqs: dict[str, float] | None = None) -> dict[str, float | int]:
    """Chi-squared goodness of fit of letter counts against English frequencies.

    With N alphabetic characters and expected count E_i = N p_i,

        χ² = Σ (O_i − E_i)² / E_i,    df = 25.

    The p-value is the upper tail of the chi-squared distribution with 25
    degrees of freedom, computed by SciPy. A small p-value means the counts
    are a poor match to this English table.

    Caveat: several English letters (J, Q, X, Z) have E_i < 5 when N is near
    100, so the chi-squared tail probability is only an approximation for a
    string the length of K4. The statistic itself remains comparable across
    candidates. :func:`monte_carlo_english_pvalue` does not rely on that
    approximation.
    """
    table = ENGLISH_LETTER_FREQ if freqs is None else freqs
    letters = alphabetic_letters(text)
    n = len(letters)
    if n == 0:
        return {"chi2": 0.0, "p_value": 1.0, "df": 25, "n": 0}
    observed = np.array([letters.count(chr(ord("A") + i)) for i in range(26)], dtype=float)
    expected = np.array([table[chr(ord("A") + i)] * n for i in range(26)], dtype=float)
    if np.any(expected <= 0):
        raise ValueError("English frequency table contains a non-positive probability")
    chi2, p_value = stats.chisquare(observed, expected)
    return {"chi2": float(chi2), "p_value": float(p_value), "df": 25, "n": n}


def monte_carlo_english_pvalue(text: str, draws: int = 2000, seed: int = 0) -> dict[str, float | int]:
    """Monte Carlo p-value for the English letter chi-squared statistic.

    Draw ``draws`` multinomial samples of the same length from the English
    frequency table and ask how often their chi-squared statistic is at least
    as large as the observed one. This stays valid when some expected counts
    are below 5. The returned p-value includes the +1 correction
    (count + 1) / (draws + 1).
    """
    observed = chi_squared_english(text)
    n = int(observed["n"])
    if n == 0:
        return {"p_value": 1.0, "draws": draws, "statistic": 0.0}
    probabilities = np.array([ENGLISH_LETTER_FREQ[chr(ord("A") + i)] for i in range(26)])
    rng = np.random.default_rng(seed)
    samples = rng.multinomial(n, probabilities, size=draws)
    expected = probabilities * n
    stats_mc = np.sum((samples - expected) ** 2 / expected, axis=1)
    exceed = int(np.sum(stats_mc >= float(observed["chi2"])))
    return {
        "p_value": (exceed + 1) / (draws + 1),
        "draws": draws,
        "statistic": float(observed["chi2"]),
        "seed": seed,
    }


def benford_first_digit(numbers: list[int] | tuple[int, ...]) -> dict[str, object]:
    """Benford's law test on the leading decimal digits of positive integers.

    Benford's law says the leading digit d ∈ {1,…,9} of many naturally
    generated quantities occurs with probability log10(1 + 1/d). Cipher
    indices and other human-written integers often violate it. Zeros are
    ignored because they have no leading digit under this definition.

    The chi-squared comparison uses eight degrees of freedom (nine digits,
    probabilities constrained to sum to 1) and SciPy's chi-squared tail.
    """
    digits: list[int] = []
    for number in numbers:
        value = abs(int(number))
        if value == 0:
            continue
        digits.append(int(str(value)[0]))
    n = len(digits)
    observed = [digits.count(digit) for digit in range(1, 10)]
    expected_p = [math.log10(1.0 + 1.0 / digit) for digit in range(1, 10)]
    if n == 0:
        return {
            "n": 0,
            "observed": observed,
            "expected_probability": expected_p,
            "chi2": 0.0,
            "p_value": 1.0,
            "df": 8,
        }
    expected = [probability * n for probability in expected_p]
    chi2, p_value = stats.chisquare(observed, expected)
    return {
        "n": n,
        "observed": observed,
        "expected_probability": expected_p,
        "expected_counts": expected,
        "chi2": float(chi2),
        "p_value": float(p_value),
        "df": 8,
    }


def letter_profile(text: str, monte_carlo_draws: int = 2000, seed: int = 0) -> dict[str, object]:
    """Letter IoC, entropy, uniqueness, and English chi-squared for one string."""
    letters = alphabetic_letters(text)
    chi = chi_squared_english(letters)
    monte = monte_carlo_english_pvalue(letters, draws=monte_carlo_draws, seed=seed)
    entropy = shannon_entropy(letters)
    unique = uniqueness_summary(letters)
    return {
        "n_letters": len(letters),
        "ioc": letter_ioc(letters),
        "random_ioc": RANDOM_IOC,
        "english_ioc_reference": ENGLISH_IOC,
        "entropy_bits": entropy["entropy_bits"],
        "entropy_normalized": entropy["normalized"],
        "distinct_letters": unique["distinct"],
        "distinct_ratio": unique["ratio"],
        "chi2_english": chi["chi2"],
        "chi2_df": chi["df"],
        "chi2_p_value_scipy": chi["p_value"],
        "chi2_p_value_monte_carlo": monte["p_value"],
        "monte_carlo_draws": monte_carlo_draws,
        "letter_counts": {chr(ord("A") + i): letters.count(chr(ord("A") + i)) for i in range(26)},
    }
