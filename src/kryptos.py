"""Kryptos K1–K4: verified texts, K1–K3 decoders, and the K4 crib map.

K1 and K2 are Quagmire III / keyed Vigenère in the sculpture alphabet
``KRYPTOSABCDEFGHIJLMNQUVWXZ``. K3 is a double 90-degree clockwise route
transposition. K4 is a 97-letter ciphertext whose encryption method is still
unpublished. This module checks the public cribs; it does not contain, and
must not be given, the unpublished archive plaintext.

Indexing convention, stated once and tested:

- Sanborn's clues and the New York Times use **1-based** positions.
- EASTNORTHEAST is 1-based positions 22 through 34 inclusive.
- BERLIN is 64–69 (2010); CLOCK is 70–74 (2014); together BERLINCLOCK is 64–74.
- Those are 0-based slices ``[21:34]`` and ``[63:74]``.
"""

from __future__ import annotations

import argparse
import json

from src.data_loader import load_verified_json, repo_root, sha256_file
from src.stats import letter_profile

KRYPTOS_ALPHABET = "KRYPTOSABCDEFGHIJLMNQUVWXZ"
STANDARD_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Citations shared by the CLI summary and the experiment logs.
CITATIONS: list[dict[str, str]] = [
    {
        "id": "sanborn1990",
        "citation": "Jim Sanborn, Kryptos (copper sculpture), installed 1990 in the courtyard of CIA Headquarters, Langley, Virginia.",
    },
    {
        "id": "stein1999",
        "citation": "David D. Stein, \"The Puzzle at CIA Headquarters: Cracking the Courtyard Crypto,\" Studies in Intelligence 43, no. 1 (1999). Internal CIA solution of K1–K3 in 1998, published 1999.",
    },
    {
        "id": "gillogly1999",
        "citation": "James J. Gillogly, public solution of K1–K3 (1999), independent of Stein's earlier internal solution.",
    },
    {
        "id": "sanborn2006",
        "citation": "Jim Sanborn, April 2006: an S was omitted from the K2 ciphertext on the copper. The carved ending decrypts as WESTIDBYROWS; the intended ending is WESTXLAYERTWO.",
    },
    {
        "id": "nyt2010",
        "citation": "John Schwartz, The New York Times, November 2010: K4 positions 64–69 (1-based) decrypt to BERLIN. Ciphertext NYPVTT.",
    },
    {
        "id": "nyt2014",
        "citation": "John Schwartz, The New York Times, 20 November 2014: positions 70–74 decrypt to CLOCK. Ciphertext MZFPK. The 74th letter is K in both plaintext and ciphertext.",
    },
    {
        "id": "nyt2020",
        "citation": "John Schwartz and Jonathan Corum, The New York Times, 29 January 2020: positions 26–34 decrypt to NORTHEAST. Ciphertext QQPRNGKSS.",
    },
    {
        "id": "schmeh2020",
        "citation": "Klaus Schmeh, Cipherbrain, 24 August 2020: Sanborn confirms positions 22–25 decrypt to EAST (ciphertext FLRV), completing EASTNORTHEAST at positions 22–34.",
    },
    {
        "id": "sciam2025",
        "citation": "Scientific American, 16 October 2025, \"A Solution to the CIA's Kryptos Code Is Found after 35 Years.\" On 3 September 2025 Jarett Kobek and Richard Byrne found the K4 plaintext in Sanborn's papers at the Smithsonian Archives of American Art. Sanborn confirmed the text. They have not published it, and the encryption method was not in those scraps.",
    },
    {
        "id": "wired2025",
        "citation": "WIRED, 24 October 2025, \"Inside the Messy, Accidental Kryptos Reveal.\"",
    },
    {
        "id": "artnet2025",
        "citation": "Artnet News, 24 November 2025: RR Auction sold Sanborn's private Kryptos archive for $962,500. The Smithsonian files were sealed for 50 years, until 2075.",
    },
    {
        "id": "dunin2025",
        "citation": "Elonka Dunin, quoted in Scientific American (16 October 2025): possessing the plaintext words is not the same as possessing the method.",
    },
]


def load_kryptos() -> dict:
    """Load ``data/kryptos.json`` after the manifest hash check."""
    return load_verified_json("data/kryptos.json")


def input_hashes() -> dict[str, str]:
    """SHA-256 of the data files this toolkit reads."""
    root = repo_root()
    relative = ["data/kryptos.json", "data/english_model.json", "data/manifest.json"]
    return {name: sha256_file(root / name) for name in relative}


def _index(alphabet: str) -> dict[str, int]:
    return {character: position for position, character in enumerate(alphabet)}


def vigenere_decrypt(ciphertext: str, key: str, alphabet: str = KRYPTOS_ALPHABET) -> str:
    """Decrypt a keyed Vigenère ciphertext.

    In the alphabet ``A``, with key letter ``K`` and ciphertext letter ``C``,

        index(P) = index(C) − index(K)  (mod 26).

    Characters outside the alphabet (the three ``?`` marks in K2) are copied
    through and do **not** advance the key. Advancing the key on ``?`` destroys
    the K2 plaintext; that behavior is tested.
    """
    if not key or any(character not in alphabet for character in key):
        raise ValueError("key must be a non-empty string in the working alphabet")
    lookup = _index(alphabet)
    output: list[str] = []
    key_at = 0
    for character in ciphertext:
        if character not in lookup:
            output.append(character)
            continue
        shift = lookup[key[key_at % len(key)]]
        output.append(alphabet[(lookup[character] - shift) % len(alphabet)])
        key_at += 1
    return "".join(output)


def vigenere_encrypt(plaintext: str, key: str, alphabet: str = KRYPTOS_ALPHABET) -> str:
    """Inverse of :func:`vigenere_decrypt`. Non-alphabet characters are copied."""
    if not key or any(character not in alphabet for character in key):
        raise ValueError("key must be a non-empty string in the working alphabet")
    lookup = _index(alphabet)
    output: list[str] = []
    key_at = 0
    for character in plaintext:
        if character not in lookup:
            output.append(character)
            continue
        shift = lookup[key[key_at % len(key)]]
        output.append(alphabet[(lookup[character] + shift) % len(alphabet)])
        key_at += 1
    return "".join(output)


def rotate_clockwise(text: str, columns: int) -> str:
    """Write ``text`` row-major into ``columns`` columns and rotate 90° clockwise.

    Reading the rotated rectangle row-major is the same operation as reading
    the original columns left to right, each column from bottom to top. The
    length must divide ``columns`` evenly: K3 uses complete rectangles.
    """
    if columns <= 0 or len(text) % columns != 0:
        raise ValueError(f"length {len(text)} is not divisible by columns={columns}")
    rows = len(text) // columns
    return "".join(
        text[(rows - 1 - row) * columns + column]
        for column in range(columns)
        for row in range(rows)
    )


def k3_letters(ciphertext: str) -> str:
    """The 336 transposed letters. The terminal ``?`` is the panel separator, not a cell."""
    if ciphertext.endswith("?"):
        ciphertext = ciphertext[:-1]
    letters = "".join(ch for ch in ciphertext if ch != "?")
    if len(letters) != 336:
        raise ValueError(f"K3 transposition uses 336 letters, got {len(letters)}")
    return letters


def decrypt_k3(ciphertext: str) -> str:
    """Decrypt K3 by two clockwise quarter-turns: width 24, then width 8.

    ``rotate_clockwise(rotate_clockwise(letters, 8), 24)`` is the same
    permutation and is checked in the tests. The inverse encoding route
    (plaintext into 42 columns, then 14 columns, each read bottom to top) is
    :func:`encrypt_k3`.
    """
    letters = k3_letters(ciphertext)
    return rotate_clockwise(rotate_clockwise(letters, 24), 8)


def encrypt_k3(plaintext: str) -> str:
    """Encode K3 plaintext. Returns the 336 ciphertext letters, without the panel ``?``."""
    if len(plaintext) != 336:
        raise ValueError("K3 plaintext must be 336 letters")
    return rotate_clockwise(rotate_clockwise(plaintext, 42), 14)


def corrected_k2_ciphertext(carved: str, insert_at: int, letter: str = "S") -> str:
    """Insert the letter Sanborn omitted from the copper."""
    if not 0 <= insert_at <= len(carved):
        raise ValueError("insertion index out of range")
    return carved[:insert_at] + letter + carved[insert_at:]


def decode_k1(corpus: dict | None = None) -> str:
    data = corpus or load_kryptos()
    section = data["sections"]["K1"]
    return vigenere_decrypt(section["ciphertext"], section["key"], KRYPTOS_ALPHABET)


def decode_k2(corrected: bool = False, corpus: dict | None = None) -> str:
    data = corpus or load_kryptos()
    section = data["sections"]["K2"]
    ciphertext = section["ciphertext_carved"]
    if corrected:
        omission = section["omitted_ciphertext_letter"]
        ciphertext = corrected_k2_ciphertext(ciphertext, omission["index_0based"], omission["letter"])
    return vigenere_decrypt(ciphertext, section["key"], KRYPTOS_ALPHABET)


def decode_k3(corpus: dict | None = None) -> str:
    data = corpus or load_kryptos()
    return decrypt_k3(data["sections"]["K3"]["ciphertext"])


def k4_ciphertext(corpus: dict | None = None) -> str:
    data = corpus or load_kryptos()
    return data["sections"]["K4"]["ciphertext"]


def k4_cribs(corpus: dict | None = None) -> dict[int, str]:
    """Map 0-based position → confirmed plaintext letter. 24 entries, no overlaps."""
    data = corpus or load_kryptos()
    cribs: dict[int, str] = {}
    for anchor in data["sections"]["K4"]["cribs"]:
        start = anchor["start_0based"]
        for offset, letter in enumerate(anchor["plaintext"]):
            position = start + offset
            if position in cribs:
                raise ValueError(f"overlapping crib at {position}")
            cribs[position] = letter
    return cribs


def crib_report(corpus: dict | None = None) -> dict:
    """Check the published ciphertext fragments against the 0-based slices."""
    data = corpus or load_kryptos()
    ciphertext = data["sections"]["K4"]["ciphertext"]
    rows = []
    for anchor in data["sections"]["K4"]["cribs"]:
        start = anchor["start_0based"]
        stop = anchor["end_0based_inclusive"] + 1
        fragment = ciphertext[start:stop]
        rows.append(
            {
                "plaintext": anchor["plaintext"],
                "start_0based": start,
                "end_0based_inclusive": anchor["end_0based_inclusive"],
                "start_1based": anchor["start_1based"],
                "end_1based_inclusive": anchor["end_1based_inclusive"],
                "ciphertext_at_span": fragment,
                "expected_ciphertext": anchor["ciphertext_at_span"],
                "matches_published_ciphertext": fragment == anchor["ciphertext_at_span"],
                "length": len(anchor["plaintext"]),
            }
        )
    fixed = [
        {"position_0based": position, "position_1based": position + 1, "letter": letter}
        for position, letter in sorted(k4_cribs(data).items())
        if ciphertext[position] == letter
    ]
    return {"anchors": rows, "self_encryptions": fixed, "crib_positions": len(k4_cribs(data))}


def crib_score(candidate: str, cribs: dict[int, str] | None = None) -> dict[str, float | int]:
    """How many confirmed K4 plaintext letters a candidate reproduces.

    ``candidate`` is aligned to the ciphertext: index ``i`` is plaintext
    position ``i``. Unresolved positions may be ``?`` and count as misses.
    """
    confirmed = cribs or k4_cribs()
    matches = 0
    mismatches = []
    for position, letter in sorted(confirmed.items()):
        got = candidate[position] if position < len(candidate) else ""
        if got == letter:
            matches += 1
        else:
            mismatches.append({"position_0based": position, "expected": letter, "got": got})
    total = len(confirmed)
    return {
        "matches": matches,
        "total": total,
        "fraction": matches / total if total else 0.0,
        "mismatches": mismatches,
    }


def positive_controls(corpus: dict | None = None) -> dict:
    """Decrypt K1, carved K2, corrected K2, and K3, and compare to the stored plaintexts."""
    data = corpus or load_kryptos()
    k1 = decode_k1(data)
    k2_carved = decode_k2(False, data)
    k2_corrected = decode_k2(True, data)
    k3 = decode_k3(data)
    sections = data["sections"]
    return {
        "K1": {
            "plaintext": k1,
            "expected": sections["K1"]["plaintext"],
            "match": k1 == sections["K1"]["plaintext"],
            "roundtrip": vigenere_encrypt(k1, sections["K1"]["key"]) == sections["K1"]["ciphertext"],
            "profile": letter_profile(k1, monte_carlo_draws=400, seed=1),
        },
        "K2_carved": {
            "plaintext": k2_carved,
            "expected": sections["K2"]["plaintext_from_carved"],
            "match": k2_carved == sections["K2"]["plaintext_from_carved"],
            "roundtrip": vigenere_encrypt(k2_carved, sections["K2"]["key"]) == sections["K2"]["ciphertext_carved"],
            "profile": letter_profile(k2_carved, monte_carlo_draws=400, seed=1),
        },
        "K2_corrected": {
            "plaintext": k2_corrected,
            "expected": sections["K2"]["plaintext_from_corrected"],
            "match": k2_corrected == sections["K2"]["plaintext_from_corrected"],
            "profile": letter_profile(k2_corrected, monte_carlo_draws=400, seed=1),
        },
        "K3": {
            "plaintext": k3,
            "expected": sections["K3"]["plaintext"],
            "match": k3 == sections["K3"]["plaintext"],
            "roundtrip": encrypt_k3(k3) == k3_letters(sections["K3"]["ciphertext"]),
            "alternate_route_matches": rotate_clockwise(rotate_clockwise(k3_letters(sections["K3"]["ciphertext"]), 8), 24) == k3,
            "profile": letter_profile(k3, monte_carlo_draws=400, seed=1),
        },
    }


def _print_decode(section: str, corrected: bool) -> None:
    data = load_kryptos()
    if section == "K1":
        text = decode_k1(data)
        print(text)
    elif section == "K2":
        text = decode_k2(corrected, data)
        label = "corrected (S restored)" if corrected else "carved copper"
        print(f"# K2 {label}")
        print(text)
    elif section == "K3":
        print(decode_k3(data))
    else:
        raise SystemExit("decode supports K1, K2, K3")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Kryptos K1–K4 toolkit")
    sub = parser.add_subparsers(dest="command", required=True)

    decode = sub.add_parser("decode", help="Decrypt a solved section")
    decode.add_argument("section", choices=["K1", "K2", "K3"])
    decode.add_argument(
        "--corrected",
        action="store_true",
        help="K2 only: insert the omitted S before decrypting",
    )

    sub.add_parser("cribs", help="Print the K4 crib alignment")
    profile = sub.add_parser("profile", help="Letter statistics for a stored string")
    profile.add_argument("section", choices=["K1", "K2", "K3", "K4"])

    args = parser.parse_args(argv)
    if args.command == "decode":
        _print_decode(args.section, args.corrected)
        return
    if args.command == "cribs":
        print(json.dumps(crib_report(), indent=2))
        return
    data = load_kryptos()
    if args.section == "K1":
        text = data["sections"]["K1"]["plaintext"]
    elif args.section == "K2":
        text = data["sections"]["K2"]["plaintext_from_corrected"]
    elif args.section == "K3":
        text = data["sections"]["K3"]["plaintext"]
    else:
        text = data["sections"]["K4"]["ciphertext"]
    print(json.dumps(letter_profile(text), indent=2))


if __name__ == "__main__":
    main()
