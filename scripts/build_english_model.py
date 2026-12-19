#!/usr/bin/env python3
"""Build the offline English trigram and word model from a public-domain text.

The committed model was trained on the Project Gutenberg transcription of
Jane Austen's Pride and Prejudice (ebook 1342). Re-run this script only when
refreshing that model; the tests pin the committed file's SHA-256.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_body(raw: str) -> str:
    start = raw.find("*** START OF THE PROJECT GUTENBERG EBOOK")
    end = raw.find("*** END OF THE PROJECT GUTENBERG EBOOK")
    if start < 0 or end < 0 or end <= start:
        raise SystemExit("Gutenberg header markers not found")
    body = raw[raw.find("\n", start) + 1 : end]
    return body


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--min-count", type=int, default=5)
    parser.add_argument("--quadgrams", type=Path, default=None)
    args = parser.parse_args()

    raw = args.source.read_text(encoding="utf-8", errors="replace")
    body = extract_body(raw)
    letters = re.sub(r"[^A-Za-z]", "", body).upper()
    words = re.findall(r"[A-Za-z]+", body.lower())
    if len(letters) < 1000:
        raise SystemExit("training text is unexpectedly short")

    alphabet = 26
    trigram_slots = alphabet ** 3
    counts = [0] * trigram_slots
    for i in range(len(letters) - 2):
        a = ord(letters[i]) - 65
        b = ord(letters[i + 1]) - 65
        c = ord(letters[i + 2]) - 65
        counts[(a * 26 + b) * 26 + c] += 1
    total = sum(counts)
    # Add-one smoothing. Every trigram, including those absent from Austen,
    # has a defined log-probability, so scoring never depends on a network.
    denom = total + trigram_slots
    logprob = [round(__import__("math").log2((count + 1) / denom), 6) for count in counts]

    word_counts = Counter(word for word in words if len(word) >= 2)
    kept = {word: count for word, count in word_counts.items() if count >= args.min_count}
    kept = dict(sorted(kept.items()))

    payload = {
        "schema": "codex-solver.english-model.v1",
        "source": {
            "title": "Pride and Prejudice",
            "author": "Jane Austen",
            "url": "https://www.gutenberg.org/cache/epub/1342/pg1342.txt",
            "rights": "Public domain (Project Gutenberg ebook 1342).",
            "sha256": sha256(args.source),
            "training_letters": len(letters),
            "training_word_tokens": len(words),
            "note": (
                "Gutenberg header and footer removed. Trigrams are counted on "
                "A–Z letters only, case-folded. Word counts use the same body."
            ),
        },
        "smoothing": "add-one over all 26^3 character trigrams",
        "log_base": 2,
        "trigram_offset": "index = (ord(a)-65)*676 + (ord(b)-65)*26 + (ord(c)-65)",
        "trigram_logprob": logprob,
        "word_min_count": args.min_count,
        "word_counts": kept,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {args.out} letters={len(letters)} words_kept={len(kept)}")

    if args.quadgrams is not None:
        import numpy as np

        q_slots = 26 ** 4
        q_counts = np.zeros(q_slots, dtype=np.int32)
        ords = np.frombuffer(letters.encode("ascii"), dtype=np.uint8) - 65
        idx = (((ords[:-3] * 26 + ords[1:-2]) * 26 + ords[2:-1]) * 26 + ords[3:]).astype(np.int32)
        np.add.at(q_counts, idx, 1)
        q_total = int(q_counts.sum())
        q_log = np.log2((q_counts.astype(np.float64) + 1.0) / (q_total + q_slots)).astype(np.float32)
        args.quadgrams.parent.mkdir(parents=True, exist_ok=True)
        np.save(args.quadgrams, q_log)
        print(f"wrote {args.quadgrams} quadgrams={q_slots} observations={q_total}")


if __name__ == "__main__":
    main()
