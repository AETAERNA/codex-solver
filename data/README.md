# Data

Two hashed files, listed in [`manifest.json`](manifest.json). The manifest does not hash itself. `src.data_loader.verify_manifest` recomputes both digests from the raw bytes.

| File | Role |
|---|---|
| `kryptos.json` | K1–K4 ciphertexts, K1–K3 plaintexts, K4's 24 public crib letters, panel line breaks, and the provenance of each. |
| `english_model.json` | Add-one character-trigram log probabilities and word counts, trained offline on a public-domain novel. |
| `english_quadgrams.npy` | Add-one character-quadgram log probabilities, float32, same training text. |

## Kryptos ciphertexts

`kryptos.json` is a transcription of the left-hand copper panel, cross-checked against the line layout published on the [Kryptos dashboard quick reference](https://kryptosdashboard.com/quick-ref/) and the 869-character count in the [Wikipedia article](https://en.wikipedia.org/wiki/Kryptos) (865 letters, 4 question marks).

- **K1** (63): `EMUFPHZLRFAXYUSDJKZLDKRNSHGNFIVJYQTQUXQBQVYUVLLTREVJYQTMKYRDMFD`
- **K2** (369 letters + 3 `?`): the carved string in `sections.K2.ciphertext_carved`. Question marks are literal and do not step the Vigenère key.
- **K2 correction:** Sanborn, April 2006, omitted an `S`. It is inserted at 0-based index 364. The carved decrypt ends `WESTIDBYROWS`; the corrected decrypt ends `WESTXLAYERTWO`.
- **K3** (336 letters + a separator `?`): the `?` is not a cell of the transposition rectangle.
- **K4** (97): `OBKRUOXOGHULBSOLIFBBWFLRVQQPRNGKSSOTWTQSJQSSEKZZWATJKLUDIAWINFBNYPVTTMZFPKWGDKZXTJCDIGKUHUAUEKCAR`

### Crib indexes

1-based positions are Sanborn's and the New York Times'. 0-based start = 1-based start − 1.

| Anchor | 1-based | 0-based slice | Ciphertext |
|---|---|---|---|
| `EASTNORTHEAST` | 22–34 | `[21:34]` | `FLRVQQPRNGKSS` |
| `BERLIN` | 64–69 | `[63:69]` | `NYPVTT` |
| `CLOCK` | 70–74 | `[69:74]` | `MZFPK` |
| `BERLINCLOCK` | 64–74 | `[63:74]` | `NYPVTTMZFPK` |

Sources: New York Times, November 2010 and 20 November 2014 and 29 January 2020; Klaus Schmeh, Cipherbrain, 24 August 2020.

### What is not in this file

On 3 September 2025 Jarett Kobek and Richard Byrne found the K4 plaintext in Sanborn's papers at the Smithsonian Archives of American Art. Sanborn confirmed the text. It has not been published. The Smithsonian files were sealed until 2075. RR Auction sold Sanborn's private archive in November 2025 (Artnet News, 24 November 2025, reported price $962,500). The encryption method was not part of the public record of that discovery. This file stores the ciphertext and the 24 public crib letters only.

Accounts: [*Scientific American*, 16 October 2025](https://www.scientificamerican.com/article/a-solution-to-the-cias-kryptos-code-is-found-after-35-years/); [*WIRED*, 24 October 2025](https://www.wired.com/story/kryptos-code-reveal/).

## English model

`english_model.json` was built by `scripts/build_english_model.py` from Project Gutenberg ebook 1342, *Pride and Prejudice*, Jane Austen, public domain.

- Download: <https://www.gutenberg.org/cache/epub/1342/pg1342.txt>
- SHA-256 of that download, as fetched for this build: `3f6bb9d6f78e0293b56acd4714dd68cb7d6d1d293402031ce9d5a216bcaf9d75`
- Gutenberg header and footer removed. 563,924 letters `A–Z`. Trigrams use add-one smoothing over all 17,576 possible trigrams and are stored as base-2 log probabilities.
- Word counts keep tokens of length at least 2 that occur at least 5 times (2,116 words).
- Quadgrams are the same letter stream, stored as `data/english_quadgrams.npy` (456,976 add-one log2 probabilities).

The model is English. It is the right null for K1–K4 and the wrong model for a French or Italian diplomatic cipher; see `docs/ROADMAP.md`.

## Hashes

Recompute with `python -c "from src.data_loader import verify_manifest; verify_manifest()"`.

| File | SHA-256 |
|---|---|
| `data/kryptos.json` | `50a3f7dbea567400c00d6fb4d725bb2af3f40a00280856c067b05f38fe75c44f` |
| `data/english_model.json` | `ae55603dd4720bc6f28c57a2ccf35e7a1a8fcc938aefbe74c1fbea87d241a5c4` |
| `data/english_quadgrams.npy` | `91952a4b0d023e78c53235070a1d844f907bae5e8130b1565a885a51c2302b18` |
