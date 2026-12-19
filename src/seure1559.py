"""Michel de Seure to Henri II, Lisbon, early 1559 (BnF NAF 6638, no. 5).

Homophonic French diplomatic cipher with nomenclator codes, 4,269 signs on
images 47-55 of the 19th-century copy. The key in ``data/seure1559/key_frozen.tsv``
was fitted on the f041 crib and on images 47-52 only. Images 53-55 were
transcribed blind and kept unseen until the key was frozen.

Two readings are kept apart everywhere in this module:

* **strict 1-to-1**: every transcription code is looked up once in the frozen
  key. ``S018`` is Robinson's cancellation triangle and removes the preceding
  emitted sign. Codes absent from the key (rare or doubtful signs, mostly
  ``A/B`` alternatives written by the blind held-out transcriber) emit nothing.
* **4-sign contextual disambiguation**: the same lookup, except that four
  codes that the copyist or the transcriber merged are allowed to take one of
  two documented readings each: ``C_tt_gras`` in {t, le}, ``C_g`` in {p, il},
  ``S028`` in {y, t}, ``S111`` in {uous, d}. A beam search picks the reading of
  each occurrence using a 16th-century French character 5-gram model and a
  word-segmentation model. No other code is ever changed.

The language model ships as ``data/seure1559/lm_fr16.txt``; nothing is
downloaded.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import math
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "seure1559"

FROZEN_KEY = DATA / "key_frozen.tsv"
WORKING_KEY = DATA / "key_table_working.tsv"
TRAIN_TSV = DATA / "transcription_f041_f047-f052.tsv"
HELDOUT_TSV = DATA / "transcription_f053-f055_heldout.tsv"
CRIB_CLEAR = DATA / "f041_clear_copied_after_cipher.txt"
LM_PATH = DATA / "lm_fr16.txt"

EXPECTED_SHA256 = {
    "key_frozen.tsv": "4870add4fa7b2ca52f8dbbea41b820b2fcbd7914f10a96833ebb746d676f8bb6",
    "transcription_f053-f055_heldout.tsv": "b3a33806b6e54f3e9bed7072df3cf50d486a52fbdc96dc1b5af9e606a68632bc",
}

CANCEL = "CANCEL"
NULL_SEED = 20261219
N_NULLS = 1000

#: The only codes the contextual disambiguator may change, with their two
#: documented readings. The first entry is the frozen-key (strict) value.
MERGED_SIGNS: dict[str, tuple[str, str]] = {
    "C_tt_gras": ("t", "le"),
    "C_g": ("p", "il"),
    "S028": ("y", "t"),
    "S111": ("uous", "d"),
}


# --------------------------------------------------------------------------
# Integrity
# --------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_hashes(data_dir: Path = DATA) -> dict[str, dict]:
    """Check SHA-256 of the frozen key and the blind held-out transcription.

    Returns ``{filename: {"expected", "actual", "ok"}}``. Raises
    ``ValueError`` on any mismatch so a changed input cannot pass silently.
    """
    report = {}
    for name, expected in EXPECTED_SHA256.items():
        actual = sha256_file(Path(data_dir) / name)
        report[name] = {"expected": expected, "actual": actual, "ok": actual == expected}
    bad = [name for name, row in report.items() if not row["ok"]]
    if bad:
        raise ValueError(f"SHA-256 mismatch: {bad}")
    return report


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------

def load_key(path: Path = FROZEN_KEY) -> dict[str, str]:
    """Load a frozen-format key: ``code<TAB>value<TAB>status``. Empty value = null."""
    key: dict[str, str] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.rstrip("\n").split("\t")
        key[parts[0].strip()] = parts[1].strip() if len(parts) > 1 else ""
    return key


def _norm_working_value(v: str) -> str:
    if v == "CANCEL":
        return "CANCEL"
    v = v.lower().replace("v", "u").replace("j", "i")
    if v == "par/per":
        return "par"
    if v == "con/com":
        return "con"
    if v == "cancellation operator":
        return "CANCEL"
    return re.sub(r"[^a-z]", "", v)


def load_working_key(path: Path = WORKING_KEY) -> dict[str, str]:
    """Load the earlier contributor working table (the 'before' baseline)."""
    key: dict[str, str] = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.rstrip("\n").split("\t")
        key[parts[0].strip()] = _norm_working_value(parts[1].strip() if len(parts) > 1 else "")
    return key


def load_transcription(path: Path) -> list[tuple[str, list[str]]]:
    """Read ``fNNN.LL<TAB>code|code|...`` lines, skipping ``#`` comments."""
    lines = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        lid, seq = line.rstrip("\n").split("\t", 1)
        lines.append((lid.strip(), [t.strip() for t in seq.split("|") if t.strip()]))
    return lines


def split_pages(lines):
    """Split the training file into the f041 crib block and pages f047-f052."""
    crib = [(lid, t) for lid, t in lines if lid.startswith("f041")]
    train = [(lid, t) for lid, t in lines if not lid.startswith("f041")]
    return crib, train


def flatten(lines) -> list[str]:
    return [t for _, toks in lines for t in toks]


# --------------------------------------------------------------------------
# Strict decoding
# --------------------------------------------------------------------------

def decode_units(tokens: list[str], key: dict[str, str], overrides: dict[int, str] | None = None):
    """Decode to a list of emitted units (one per surviving cipher sign).

    Each unit is ``(token_index, token, value)``. ``S018`` (``CANCEL``) removes
    the most recent surviving unit, i.e. the preceding emitted sign; a
    cancellation with nothing before it does nothing. Nulls (empty value) and
    codes absent from the key emit nothing and cannot be cancelled.
    ``overrides`` maps token indexes to replacement values and is only used by
    the disambiguator.
    """
    overrides = overrides or {}
    units: list[tuple[int, str, str]] = []
    for i, tok in enumerate(tokens):
        value = overrides[i] if i in overrides else key.get(tok, "")
        if value == CANCEL:
            if units:
                units.pop()
        elif value:
            units.append((i, tok, value))
    return units


def decode_tokens(tokens: list[str], key: dict[str, str], overrides: dict[int, str] | None = None) -> str:
    """Strict 1-to-1 decoding of a token list to a continuous letter string."""
    return "".join(v for _, _, v in decode_units(tokens, key, overrides))


# --------------------------------------------------------------------------
# 16th-century French language model
# --------------------------------------------------------------------------

def load_lm_file(path: Path = LM_PATH) -> dict:
    """Read the plain-text language model (sections ``@n1``..``@n5``, ``@total``, ``@words``)."""
    out: dict = {"n1": {}, "n2": {}, "n3": {}, "n4": {}, "n5": {}, "words": {}}
    section = None
    with Path(path).open(encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            if line.startswith("@"):
                head = line[1:].split()
                section = head[0]
                if section == "total":
                    out["total"] = int(line.split("\t")[1])
                continue
            gram, value = line.split("\t")
            if section == "words":
                out["words"][gram] = float(value)
            else:
                out[section][gram] = int(value)
    return out


class FrenchLM:
    """Character 5-gram (with back-off) plus a word-segmentation lexicon."""

    def __init__(self, path: Path = LM_PATH):
        lm = load_lm_file(path)
        self.n1, self.n2, self.n3 = lm["n1"], lm["n2"], lm["n3"]
        self.n4, self.n5 = lm["n4"], lm["n5"]
        self.total = lm["total"]
        self.word_logp = lm["words"]
        self.log_alpha = math.log(0.4)
        self._cache: dict[str, float] = {}
        self._seg_cache: dict[str, dict] = {}

    def _step(self, ctx: str) -> float:
        v = self._cache.get(ctx)
        if v is not None:
            return v
        L = len(ctx)
        la = self.log_alpha
        if L == 5 and ctx in self.n5:
            v = math.log(self.n5[ctx] / self.n4[ctx[:4]])
        elif L >= 4 and ctx[-4:] in self.n4:
            v = (la if L == 5 else 0.0) + math.log(self.n4[ctx[-4:]] / self.n3[ctx[-4:-1]])
        elif L >= 3 and ctx[-3:] in self.n3:
            v = la * max(0, L - 3) + math.log(self.n3[ctx[-3:]] / self.n2[ctx[-3:-1]])
        elif L >= 2 and ctx[-2:] in self.n2:
            v = la * max(0, L - 2) + math.log(self.n2[ctx[-2:]] / self.n1[ctx[-2:-1]])
        else:
            v = la * max(0, L - 1) + math.log(self.n1.get(ctx[-1], 0.5) / self.total)
        if len(self._cache) < 800000:
            self._cache[ctx] = v
        return v

    def char_logp(self, s: str) -> tuple[float, int]:
        """Total natural-log probability of ``s`` under the 5-gram model."""
        if not s:
            return -10.0, 0
        total = 0.0
        for i in range(len(s)):
            total += self._step(s[max(0, i - 4): i + 1])
        return total, len(s)

    def bits_per_char(self, s: str) -> float:
        lp, n = self.char_logp(s)
        return -lp / max(1, n) / math.log(2)

    def segment(self, s: str) -> dict:
        """Viterbi word segmentation. Characters outside the lexicon stay uppercase.

        Returns the score, the score per character, the share of characters
        covered by dictionary words of length >= 2, 3 and 4 (``cov2``,
        ``cov3``, ``cov4``) and the segmented words.
        """
        hit = self._seg_cache.get(s)
        if hit is not None:
            return hit
        n = len(s)
        dp = [-1e18] * (n + 1)
        bp: list = [None] * (n + 1)
        dp[0] = 0.0
        unk = -4.8
        wl = self.word_logp
        for i in range(n):
            base = dp[i]
            if base + unk > dp[i + 1]:
                dp[i + 1] = base + unk
                bp[i + 1] = (i, False)
            for L in range(1, min(18, n - i) + 1):
                lp = wl.get(s[i:i + L])
                if lp is not None:
                    sc = base + lp + (0.9 * L if L >= 3 else (0.3 * L if L == 2 else -1.5))
                    if sc > dp[i + L]:
                        dp[i + L] = sc
                        bp[i + L] = (i, True)
        words: list[str] = []
        cov2 = cov3 = cov4 = 0
        cur = n
        while cur > 0:
            prev, is_word = bp[cur]
            seg = cur - prev
            if is_word:
                cov2 += seg if seg >= 2 else 0
                cov3 += seg if seg >= 3 else 0
                cov4 += seg if seg >= 4 else 0
                words.append(s[prev:cur])
            else:
                words.append(s[prev:cur].upper())
            cur = prev
        words.reverse()
        out = {
            "score": dp[n],
            "score_per_char": dp[n] / max(1, n),
            "cov2": cov2 / max(1, n),
            "cov3": cov3 / max(1, n),
            "cov4": cov4 / max(1, n),
            "words": words,
        }
        if len(self._seg_cache) < 200000:
            self._seg_cache[s] = out
        return out


_LM: FrenchLM | None = None


def get_lm() -> FrenchLM:
    global _LM
    if _LM is None:
        _LM = FrenchLM()
    return _LM


def score_text(text: str, lm: FrenchLM | None = None) -> dict:
    lm = lm or get_lm()
    seg = lm.segment(text)
    return {
        "chars": len(text),
        "bpc": lm.bits_per_char(text),
        "char_logp": lm.char_logp(text)[0],
        "word_score": seg["score"],
        "wsc": seg["score_per_char"],
        "cov2": seg["cov2"],
        "cov3": seg["cov3"],
        "cov4": seg["cov4"],
        "words": seg["words"],
    }


def score_lines(lines, key, lm=None, overrides_by_line: dict | None = None) -> dict:
    """Score a page range as one continuous stream (lines joined)."""
    overrides_by_line = overrides_by_line or {}
    text = "".join(decode_tokens(toks, key, overrides_by_line.get(lid)) for lid, toks in lines)
    return score_text(text, lm)


def _public(score: dict) -> dict:
    return {k: score[k] for k in ("chars", "bpc", "wsc", "cov2", "cov3", "cov4")}


# --------------------------------------------------------------------------
# 4-sign contextual disambiguator
# --------------------------------------------------------------------------

def _window_score(window: str, lm: FrenchLM) -> float:
    """Character 5-gram log-probability plus word-segmentation score."""
    return lm.char_logp(window)[0] + lm.segment(window)["score"]


def disambiguate_merged_signs(
    lines,
    key: dict[str, str],
    lm: FrenchLM | None = None,
    beam_width: int = 32,
    context: int = 24,
) -> dict:
    """Choose readings for the four merged codes only, line by line.

    For each line the beam keeps the best ``beam_width`` partial readings.
    A candidate is scored on a window of the decoded line spanning ``context``
    characters before the changed sign through ``context`` characters after
    it, so the choice uses local 16th-century French context. Only tokens whose
    code is in ``MERGED_SIGNS`` and that survive cancellation are branched.
    The frozen-key value is preferred on exact ties.

    Returns ``{"overrides": {lid: {index: value}}, "decisions": [...]}``.
    ``overrides`` lists only occurrences whose reading differs from the
    frozen key.
    """
    lm = lm or get_lm()
    overrides: dict[str, dict[int, str]] = {}
    decisions: list[dict] = []
    for lid, toks in lines:
        surviving = {i for i, _, _ in decode_units(toks, key)}
        branch = [i for i, t in enumerate(toks) if t in MERGED_SIGNS and i in surviving]
        if not branch:
            continue
        beam: list[tuple[dict[int, str], list[dict]]] = [({}, [])]
        for pos in branch:
            code = toks[pos]
            options = MERGED_SIGNS[code]
            cand = []
            for order, (ov, dec) in enumerate(beam):
                for k, value in enumerate(options):
                    new_ov = dict(ov)
                    new_ov[pos] = value
                    units = decode_units(toks, key, new_ov)
                    text = "".join(v for _, _, v in units)
                    start = 0
                    span = None
                    for idx, _, v in units:
                        if idx == pos:
                            span = (start, start + len(v))
                            break
                        start += len(v)
                    if span is None:
                        lo, hi = 0, len(text)
                    else:
                        lo, hi = max(0, span[0] - context), min(len(text), span[1] + context)
                    sc = _window_score(text[lo:hi], lm)
                    rec = {
                        "line": lid,
                        "index": pos,
                        "code": code,
                        "strict_value": options[0],
                        "chosen": value,
                    }
                    cand.append((sc, k, order, new_ov, dec + [rec]))
            cand.sort(key=lambda c: (-c[0], c[1], c[2]))
            beam = [(c[3], c[4]) for c in cand[:beam_width]]
        best_ov, best_dec = beam[0]
        changed = {i: v for i, v in best_ov.items() if v != MERGED_SIGNS[toks[i]][0]}
        if changed:
            overrides[lid] = changed
        decisions.extend(best_dec)
    return {"overrides": overrides, "decisions": decisions}


def disambiguation_summary(lines, key, result, lm=None) -> dict:
    lm = lm or get_lm()
    strict = score_lines(lines, key, lm)
    dis = score_lines(lines, key, lm, result["overrides"])
    by_lid = dict(lines)
    counts: Counter = Counter()
    changed: Counter = Counter()
    for lid, toks in lines:
        surv = {i for i, _, _ in decode_units(toks, key)}
        for i, t in enumerate(toks):
            if t in MERGED_SIGNS and i in surv:
                counts[t] += 1
    for lid, ov in result["overrides"].items():
        for i in ov:
            changed[by_lid[lid][i]] += 1
    touched = sorted(changed)
    return {
        "strict": _public(strict),
        "disambiguated": _public(dis),
        "delta": {m: dis[m] - strict[m] for m in ("bpc", "wsc", "cov3", "cov4")},
        "delta_char_logp": dis["char_logp"] - strict["char_logp"],
        "delta_word_score": dis["word_score"] - strict["word_score"],
        "merged_occurrences_surviving": dict(sorted(counts.items())),
        "changed_occurrences": dict(sorted(changed.items())),
        "changed_total": sum(changed.values()),
        "codes_touched": touched,
        "only_merged_codes_touched": set(touched) <= set(MERGED_SIGNS),
    }


# --------------------------------------------------------------------------
# Null controls and blind evaluation
# --------------------------------------------------------------------------

def shuffled_key_nulls(lines, key, lm=None, n_nulls: int = N_NULLS, seed: int = NULL_SEED) -> dict:
    """Permute the frozen values among the codes present in ``lines``."""
    lm = lm or get_lm()
    freq = Counter(flatten(lines))
    codes = sorted(freq.keys())
    vals = [key.get(c, "") for c in codes]
    rng = random.Random(seed)
    out: dict[str, list[float]] = {"bpc": [], "wsc": [], "cov3": [], "cov4": []}
    for _ in range(n_nulls):
        perm = list(vals)
        rng.shuffle(perm)
        nk = dict(zip(codes, perm))
        text = "".join(decode_tokens(toks, nk) for _, toks in lines)
        s = score_text(text, lm)
        for m in out:
            out[m].append(s[m])
    return out


def summarize_null(obs: float, arr: list[float], lower_is_better: bool) -> dict:
    s = sorted(arr)
    mean = statistics.mean(arr)
    sd = statistics.stdev(arr)
    if lower_is_better:
        tail = s[int(0.01 * len(s))]
        best = s[0]
        as_good = sum(1 for x in arr if x <= obs)
        z = (mean - obs) / max(1e-9, sd)
    else:
        tail = s[int(0.99 * len(s))]
        best = s[-1]
        as_good = sum(1 for x in arr if x >= obs)
        z = (obs - mean) / max(1e-9, sd)
    return {
        "observed": obs,
        "null_mean": mean,
        "null_sd": sd,
        "null_1pct_tail": tail,
        "null_best": best,
        "nulls_as_good_or_better": as_good,
        "n_nulls": len(arr),
        "z": z,
        "p": (as_good + 1) / (len(arr) + 1),
        "lower_is_better": lower_is_better,
    }


def normalize_clear(raw: str) -> str:
    body = " ".join(l for l in raw.splitlines() if not l.startswith("#"))
    body = "".join(c for c in unicodedata.normalize("NFD", body.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z]", "", body).replace("v", "u").replace("j", "i")


def crib_positive_control(key=None, lm=None) -> dict:
    """Decode the f041 cipher block and compare it with the clear text copied after it."""
    key = key or load_key()
    lm = lm or get_lm()
    crib, _ = split_pages(load_transcription(TRAIN_TSV))
    decoded = "".join(decode_tokens(toks, key) for _, toks in crib)
    clear = normalize_clear(CRIB_CLEAR.read_text(encoding="utf-8"))
    sm = difflib.SequenceMatcher(None, decoded, clear, autojunk=False)
    matched = sum(b.size for b in sm.get_matching_blocks())
    return {
        "crib_signs": sum(len(t) for _, t in crib),
        "decoded_chars": len(decoded),
        "clear_chars": len(clear),
        "matched_chars": matched,
        "match_fraction_of_clear": matched / max(1, len(clear)),
        "decoded": decoded,
        "clear": clear,
        "segmented": " ".join(lm.segment(decoded)["words"]),
    }


def evaluate_blind_holdout(n_nulls: int = N_NULLS, seed: int = NULL_SEED, beam_width: int = 32) -> dict:
    """Strict blind evaluation with shuffled-key nulls, plus separate disambiguator metrics."""
    hashes = verify_hashes()
    lm = get_lm()
    key = load_key()
    working = load_working_key()
    crib, train = split_pages(load_transcription(TRAIN_TSV))
    held = load_transcription(HELDOUT_TSV)

    before = score_lines(held, working, lm)
    strict = score_lines(held, key, lm)
    nulls = shuffled_key_nulls(held, key, lm, n_nulls, seed)
    null_summary = {
        "bpc": summarize_null(strict["bpc"], nulls["bpc"], True),
        "wsc": summarize_null(strict["wsc"], nulls["wsc"], False),
        "cov3": summarize_null(strict["cov3"], nulls["cov3"], False),
        "cov4": summarize_null(strict["cov4"], nulls["cov4"], False),
    }
    train_before = score_lines(train, working, lm)
    train_strict = score_lines(train, key, lm)

    dis_train = disambiguate_merged_signs(train, key, lm, beam_width)
    dis_held = disambiguate_merged_signs(held, key, lm, beam_width)

    held_flat = flatten(held)
    freq = Counter(held_flat)
    unseen = sorted(t for t in freq if t not in key)
    return {
        "hashes": hashes,
        "lm_sha256": sha256_file(LM_PATH),
        "seed": seed,
        "n_nulls": n_nulls,
        "beam_width": beam_width,
        "strict_1to1": {
            "train_f047_f052": {"before_working_key": _public(train_before), "frozen_key": _public(train_strict)},
            "blind_f053_f055": {"before_working_key": _public(before), "frozen_key": _public(strict)},
            "blind_null_controls": null_summary,
        },
        "disambiguated_4sign": {
            "train_f047_f052": disambiguation_summary(train, key, dis_train, lm),
            "blind_f053_f055": disambiguation_summary(held, key, dis_held, lm),
        },
        "heldout_inventory": {
            "lines": len(held),
            "tokens": len(held_flat),
            "unique_codes": len(freq),
            "codes_absent_from_key": len(unseen),
            "occurrences_absent_from_key": sum(freq[t] for t in unseen),
            "absent_codes": unseen,
        },
        "_dis_train": dis_train,
        "_dis_held": dis_held,
    }


# --------------------------------------------------------------------------
# Edition helpers and CLI
# --------------------------------------------------------------------------

def line_reading(lid, toks, key, overrides=None, lm=None) -> dict:
    """Segmented reading of one line, listing codes absent from the key."""
    lm = lm or get_lm()
    text = decode_tokens(toks, key, overrides)
    words = lm.segment(text)["words"] if text else []
    absent = [t for t in toks if t not in key]
    return {"line": lid, "text": text, "segmented": " ".join(words), "absent": absent}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Michel de Seure 1559 no. 5 decoder and evaluator")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify", help="check SHA-256 of the frozen key and held-out transcription")
    d = sub.add_parser("decode", help="decode a page range")
    d.add_argument("part", choices=["crib", "train", "blind"])
    d.add_argument("--disambiguate", action="store_true", help="apply the 4-sign contextual disambiguator")
    e = sub.add_parser("evaluate", help="strict blind evaluation with nulls plus disambiguator metrics")
    e.add_argument("--nulls", type=int, default=N_NULLS)
    e.add_argument("--seed", type=int, default=NULL_SEED)
    e.add_argument("--beam", type=int, default=32)
    e.add_argument("--json", type=Path, default=None)
    sub.add_parser("crib", help="f041 crib positive control")
    args = ap.parse_args(argv)

    if args.cmd == "verify":
        print(json.dumps(verify_hashes(), indent=2))
        return 0
    if args.cmd == "crib":
        r = crib_positive_control()
        r.pop("decoded")
        r.pop("clear")
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0
    key = load_key()
    if args.cmd == "decode":
        if args.part == "blind":
            lines = load_transcription(HELDOUT_TSV)
        else:
            crib, train = split_pages(load_transcription(TRAIN_TSV))
            lines = crib if args.part == "crib" else train
        ov = disambiguate_merged_signs(lines, key)["overrides"] if args.disambiguate else {}
        label = "4-sign disambiguated" if args.disambiguate else "strict 1-to-1"
        print(f"# {args.part}: {label} frozen-key decode")
        for lid, toks in lines:
            r = line_reading(lid, toks, key, ov.get(lid))
            mark = f"\t[?]x{len(r['absent'])}" if r["absent"] else ""
            print(f"{lid}\t{r['segmented']}{mark}")
        return 0
    if args.cmd == "evaluate":
        res = evaluate_blind_holdout(args.nulls, args.seed, args.beam)
        res.pop("_dis_train")
        res.pop("_dis_held")
        txt = json.dumps(res, indent=2, sort_keys=True, ensure_ascii=False)
        if args.json:
            args.json.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
