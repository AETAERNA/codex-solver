"""Offline English scores: character-trigram log probability and word segmentation.

The model is trained once from a public-domain novel and stored in
``data/english_model.json``. Nothing in this module contacts the network.
Trigram order is what separates real English (K1–K3) from a flat string such
as K4: letter frequencies alone cannot, because a transposition or a matched
monoalphabetic cipher keeps the same frequencies while destroying the order.
"""

from __future__ import annotations

import math
from functools import lru_cache

from src.data_loader import load_verified_json

# A single unknown letter is charged this many bits. Dictionary words in the
# Austen model typically cost less per letter than a chain of these penalties,
# so the segmenter prefers real words when they are present and falls back to
# spelling the residue one letter at a time when they are not.
UNKNOWN_LETTER_PENALTY = 12.0
MAX_WORD_LENGTH = 24


@lru_cache(maxsize=1)
def load_english_model() -> dict:
    """Load and hash-check the trigram model and the word counts."""
    return load_verified_json("data/english_model.json")


def _trigram_index(a: str, b: str, c: str) -> int:
    return ((ord(a) - 65) * 26 + (ord(b) - 65)) * 26 + (ord(c) - 65)


def trigram_logprob(text: str, model: dict | None = None) -> dict[str, float | int]:
    """Mean base-2 log probability of successive character trigrams.

    Only A–Z letters are scored; case is folded. Add-one smoothing means every
    trigram has a finite log probability. ``n_trigrams`` is zero when the
    letter string is shorter than 3, and the mean is then 0.0.
    """
    payload = model or load_english_model()
    table: list[float] = payload["trigram_logprob"]
    letters = "".join(ch for ch in text.upper() if "A" <= ch <= "Z")
    if len(letters) < 3:
        return {"mean_log2": 0.0, "total_log2": 0.0, "n_trigrams": 0, "n_letters": len(letters)}
    total = 0.0
    n = len(letters) - 2
    for i in range(n):
        total += table[_trigram_index(letters[i], letters[i + 1], letters[i + 2])]
    return {
        "mean_log2": total / n,
        "total_log2": total,
        "n_trigrams": n,
        "n_letters": len(letters),
    }


def _word_logprob(model: dict) -> dict[str, float]:
    counts: dict[str, int] = model["word_counts"]
    total = sum(counts.values())
    return {word: math.log2(count / total) for word, count in counts.items()}


def segment_words(text: str, model: dict | None = None) -> dict[str, object]:
    """Dynamic-programming segmentation of a spaceless letter string.

    The score of a dictionary word is its base-2 log probability under the
    empirical word distribution. A letter that starts no dictionary word is
    charged ``UNKNOWN_LETTER_PENALTY`` bits. ``coverage`` is the fraction of
    letters that land inside a dictionary word of length at least 2. Coherent
    English such as the K1 plaintext covers most of its letters; a random
    97-letter string covers few.
    """
    payload = model or load_english_model()
    logprob = _word_logprob(payload)
    letters = "".join(ch for ch in text.upper() if "A" <= ch <= "Z")
    n = len(letters)
    if n == 0:
        return {
            "mean_log2_per_letter": 0.0,
            "total_log2": 0.0,
            "coverage": 0.0,
            "n_letters": 0,
            "n_dictionary_words": 0,
            "words": [],
        }
    negative = -1e18
    best = [negative] * (n + 1)
    best[0] = 0.0
    # prev[i] = (j, is_dictionary_word) means letters[j:i] produced best[i].
    prev: list[tuple[int, bool] | None] = [None] * (n + 1)
    for i in range(n):
        if best[i] <= negative / 2:
            continue
        penalty = best[i] - UNKNOWN_LETTER_PENALTY
        if penalty > best[i + 1]:
            best[i + 1] = penalty
            prev[i + 1] = (i, False)
        upper = min(MAX_WORD_LENGTH, n - i)
        for length in range(2, upper + 1):
            token = letters[i : i + length].lower()
            if token not in logprob:
                continue
            score = best[i] + logprob[token]
            if score > best[i + length]:
                best[i + length] = score
                prev[i + length] = (i, True)
    words: list[str] = []
    covered = 0
    cursor = n
    while cursor > 0 and prev[cursor] is not None:
        start, is_word = prev[cursor]
        chunk = letters[start:cursor]
        if is_word:
            words.append(chunk.lower())
            covered += len(chunk)
        cursor = start
    words.reverse()
    return {
        "mean_log2_per_letter": best[n] / n,
        "total_log2": best[n],
        "coverage": covered / n,
        "n_letters": n,
        "n_dictionary_words": len(words),
        "words": words,
    }


@lru_cache(maxsize=1)
def load_quadgram_table() -> list[float]:
    """Base-2 log probabilities for all 26^4 character quadgrams, add-one smoothed.

    The table is ``data/english_quadgrams.npy`` (float32, length 456976), trained
    on the same Austen text as the trigram model and checked via the manifest.
    """
    import numpy as np

    from src.data_loader import repo_root, sha256_file, verify_manifest

    manifest = verify_manifest()
    relative = "data/english_quadgrams.npy"
    if relative not in manifest["files"]:
        raise KeyError(f"{relative} is not listed in data/manifest.json")
    path = repo_root() / relative
    actual = sha256_file(path)
    expected = manifest["files"][relative]["sha256"]
    if actual != expected:
        raise RuntimeError(f"{relative} hash mismatch")
    table = np.load(path)
    if int(table.shape[0]) != 26 ** 4:
        raise RuntimeError("quadgram table has the wrong length")
    return [float(value) for value in table.tolist()]


def _quadgram_index(a: str, b: str, c: str, d: str) -> int:
    return (((((ord(a) - 65) * 26 + (ord(b) - 65)) * 26 + (ord(c) - 65)) * 26) + (ord(d) - 65))


def quadgram_logprob(text: str, table: list[float] | None = None) -> dict[str, float | int]:
    """Mean base-2 log probability of successive character quadgrams.

    Quadgrams look one letter further than trigrams, so a string that only
    matches English in short bursts scores worse here than a real sentence.
    """
    logs = table if table is not None else load_quadgram_table()
    letters = "".join(ch for ch in text.upper() if "A" <= ch <= "Z")
    if len(letters) < 4:
        return {"mean_log2": 0.0, "total_log2": 0.0, "n_quadgrams": 0, "n_letters": len(letters)}
    total = 0.0
    n = len(letters) - 3
    for i in range(n):
        total += logs[_quadgram_index(letters[i], letters[i + 1], letters[i + 2], letters[i + 3])]
    return {
        "mean_log2": total / n,
        "total_log2": total,
        "n_quadgrams": n,
        "n_letters": len(letters),
    }


def english_summary(text: str, model: dict | None = None) -> dict[str, object]:
    """Trigram, quadgram, and word-segmentation scores for one candidate plaintext."""
    payload = model or load_english_model()
    trigrams = trigram_logprob(text, payload)
    quadgrams = quadgram_logprob(text)
    words = segment_words(text, payload)
    return {
        "trigram_mean_log2": trigrams["mean_log2"],
        "trigram_n": trigrams["n_trigrams"],
        "quadgram_mean_log2": quadgrams["mean_log2"],
        "quadgram_n": quadgrams["n_quadgrams"],
        "word_coverage": words["coverage"],
        "word_mean_log2_per_letter": words["mean_log2_per_letter"],
        "n_dictionary_words": words["n_dictionary_words"],
        "n_letters": trigrams["n_letters"],
        "dictionary_words_preview": words["words"][:24],
    }


def score_random_baseline(
    length: int,
    samples: int = 200,
    seed: int = 0,
    model: dict | None = None,
) -> dict[str, float | int]:
    """Trigram-score distribution of uniform random A–Z strings.

    Used as a null for any K4 candidate. A candidate that does not clear the
    upper tail of this distribution has not shown English word order beyond
    chance. The generator is NumPy's Generator with a fixed seed so the null
    is reproducible offline.
    """
    import numpy as np

    payload = model or load_english_model()
    rng = np.random.default_rng(seed)
    alphabet = np.array(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    scores = np.empty(samples, dtype=float)
    for i in range(samples):
        chars = rng.choice(alphabet, size=length)
        scores[i] = float(trigram_logprob("".join(chars.tolist()), payload)["mean_log2"])
    return {
        "samples": samples,
        "length": length,
        "seed": seed,
        "mean": float(scores.mean()),
        "stdev": float(scores.std(ddof=1)) if samples > 1 else 0.0,
        "minimum": float(scores.min()),
        "maximum": float(scores.max()),
        "percentile_95": float(np.quantile(scores, 0.95)),
        "percentile_99": float(np.quantile(scores, 0.99)),
    }
