# Methodology

This toolkit checks published solutions and eliminates cipher families that cannot carry the public Kryptos K4 cribs. It does not claim a reading of K4. The plaintext recovered from Jim Sanborn's Smithsonian papers in September 2025 is unpublished, and the encryption method was not in those papers. Every log in `logs/` is marked `pending_human_review`.

## What is verified

The left-hand panel is 869 characters: 865 letters and 4 question marks.

| Section | Letters | Other | Method used here as a control |
|---|---:|---|---|
| K1 | 63 | — | Vigenère in the KRYPTOS alphabet, key `PALIMPSEST` |
| K2 | 369 | 3 question marks | Same alphabet, key `ABSCISSA` |
| K3 | 336 | a following `?` that is not transposed | Two clockwise route turns |
| K4 | 97 | — | Unknown. Only the public cribs are used |

The KRYPTOS alphabet is the right-hand tableau: the keyword `KRYPTOS`, then the unused letters of A–Z.

```
KRYPTOSABCDEFGHIJLMNQUVWXZ
```

K1 and K2 use that alphabet for both the plaintext and the ciphertext (the American Cryptogram Association's Quagmire III, with the straight alphabet replaced by this keyed one). With indexes in the working alphabet,

```
index(C) = index(P) + index(K)    (mod 26)
index(P) = index(C) − index(K)    (mod 26)
```

A character outside the alphabet is copied and does not step the key. That rule is required for the three `?` marks in K2. Stepping the key on `?` destroys the plaintext; the unit tests lock the distinction.

K2 on the copper is missing an `S`. Decrypting the carved text ends `WESTIDBYROWS`. Inserting `S` at 0-based index 364 is the unique insertion that keeps the prefix `ITWASTOTALLY…` and ends `WESTXLAYERTWO`, which is the correction Sanborn announced in April 2006. `UNDERGRUUND` is a separate copper reading (a ciphertext `R` where the worksheet had `E`) and is left as the sculpture decrypts it.

K3, on the 336 letters with the separator `?` removed:

1. Write rows of 24. Read columns left to right, each column bottom to top. That is a 90° clockwise rotation.
2. Repeat at width 8.

Widths 8 then 24 are the same permutation. The inverse encoding route is widths 42 then 14. `encrypt(decrypt(ciphertext))` returns the 336 letters. The plaintext is the published Howard Carter paraphrase, including the spelling `DESPARATLY`.

## K4 cribs and indexes

Sanborn and the New York Times counted positions from 1. This repository also stores the 0-based slice, because an off-by-one here would invent a different cipher.

| Plaintext | 1-based inclusive | 0-based inclusive | Slice | Ciphertext | Released |
|---|---|---|---|---|---|
| EAST | 22–25 | 21–24 | `[21:25]` | `FLRV` | August 2020 |
| NORTHEAST | 26–34 | 25–33 | `[25:34]` | `QQPRNGKSS` | 29 January 2020 |
| EASTNORTHEAST | 22–34 | 21–33 | `[21:34]` | `FLRVQQPRNGKSS` | the two rows above |
| BERLIN | 64–69 | 63–68 | `[63:69]` | `NYPVTT` | November 2010 |
| CLOCK | 70–74 | 69–73 | `[69:74]` | `MZFPK` | 20 November 2014 |
| BERLINCLOCK | 64–74 | 63–73 | `[63:74]` | `NYPVTTMZFPK` | the two rows above |

Together those are 24 positions. Two of them are fixed points: 1-based 33 is `S` in both plaintext and ciphertext, and 1-based 74 is `K` in both. A cipher that cannot encrypt a letter to itself, classical Enigma included, is incompatible with those two cribs.

The September 2025 archive recovery is recorded as provenance and is not used as data. Kobek and Byrne found the plaintext; they did not publish it; Sanborn confirmed it; the Smithsonian files were sealed until 2075; the auction of Sanborn's private archive in November 2025 did not publish the method. Elonka Dunin's distinction is the working rule here: having the words is not having the cipher.

## Periodic polyalphabetic elimination

For each crib position the ciphertext letter and the plaintext letter imply one key index.

| Family | Encryption | Key index |
|---|---|---|
| Vigenère | `C = P + K` | `K = C − P` |
| Beaufort | `C = K − P` | `K = C + P` |
| Variant Beaufort | `C = P − K` | `K = P − C` |

Indexes are mod 26, taken either in `A…Z` or in the KRYPTOS alphabet. A period `p` survives only when every pair of cribs in the same residue class modulo `p` demands the same key index. One disagreement eliminates that period. Residues that contain no crib stay free: the period is not identified, only not yet contradicted.

The 24 positions occupy 0-based indexes 21 through 73. The greatest distance is 52. A period greater than 52 cannot place two cribs in one residue, so periods 53–96 are consistent only because the test has nothing to bite on. They are reported as vacuous, not as candidate keys.

On this crib set the six models (two alphabets, three families) eliminate the same periods: 1–26 and 30–52. The only periods at which a collision exists and the implied keys agree are 27, 28, and 29. The forced keys are not the same across families; a synthetic Vigenère ciphertext is rejected by the Beaufort test, so the shared eliminated set is a fact about these 24 pairs, not a collapsed implementation. Period 27 leaves 3 key letters free, period 28 leaves 4, period 29 leaves 5.

A monoalphabetic substitution is eliminated separately: the cribs require at least one ciphertext letter to stand for two plaintext letters.

## Autokey

Ciphertext autokey with primer length `L`:

```
K_i = primer[i]    if i < L
K_i = C_{i−L}      if i ≥ L
```

A crib at `i ≥ L` checks a key letter that is already in the ciphertext. The last crib is at 0-based index 73, so every primer length 1–73 engages that check and, in all six models, fails it. Lengths 74–96 put every crib inside the primer. They are vacuous.

Plaintext autokey:

```
K_i = primer[i]    if i < L
K_i = P_{i−L}      if i ≥ L
```

Knowing `P_i` forces `P_{i−L}`, and knowing `P_{i−L}` decrypts `P_i`. The closure is run until it stops or it hits a crib with the wrong letter. The eliminated lengths for standard Vigenère are again 1–26 and 30–52. Where a length survives, the propagation often fixes most of the 97 letters. Those strings contain the cribs and are otherwise not English; their trigram scores are in the autokey log. A forced string is not a solution.

## Transposition

A pure transposition keeps letter counts. The crib letters include three `E`s (two in `EASTNORTHEAST`, one in `BERLIN`). K4 contains two `E`s, at 0-based indexes 44 and 92. The confirmed plaintext is therefore not a submultiset of the ciphertext.

That one count eliminates every rearrangement, at every width:

- single columnar transposition, top-to-bottom or bottom-to-top
- double columnar transposition
- rail-fence and route ciphers
- the K3 double rotation

K4's length is also prime, so a complete rectangle does not exist, but the count does not need that fact. Exhaustive permutation checks at small widths are in the log as a software check. They find no hits, which is what the count requires. They are not the proof.

## Composites

A substitution stage can turn an `E` into another letter, so the inventory test does not apply to "columnar, then periodic" or "periodic, then columnar".

The sweep is a declared box, not an open-ended search:

- columnar widths 2–10, row-wise fill, columns read top to bottom
- periods 1–30
- Vigenère, Beaufort, and variant Beaufort
- standard alphabet and KRYPTOS alphabet
- both orders: substitution then transposition (`VT`), transposition then substitution (`TV`)
- a node budget of 40,000 per cell

A cell is **eliminated** only when the search finishes with zero column orders. **Consistent** means at least one order and one periodic key reproduce the 24 letters; the other 73 plaintext letters are still free. **Inconclusive** means the budget stopped the search. An inconclusive cell is not an elimination and is not evidence. Bottom-to-top column reads and widths above 10 are outside this box.

A running key or one-time pad with an unknown key text of length 97 meets the cribs by revealing 24 key letters and constraining nothing else. Cribs alone cannot eliminate it. That is the period-97 case of the periodic test.

## English scores and nulls

Letter IoC and chi-squared describe a string. They do not decode one.

```
IoC = Σ f_i (f_i − 1) / (N (N − 1))
```

Equiprobable letters give `1/26 ≈ 0.0385`. English prose is near `0.0667`. K4's ciphertext IoC is about `0.0361`.

Chi-squared compares the 26 counts with the English frequency table (df = 25) via SciPy. At N = 97 several expected counts are below 5, so the chi-squared tail is only a rough probability. A Monte Carlo tail, drawing multinomial samples from the same English table, is reported beside it. K4's chi-squared against English is about 571.

Order is scored with character trigrams trained on the Project Gutenberg text of *Pride and Prejudice* (ebook 1342), Gutenberg header removed, add-one smoothing over all `26³` trigrams. The score is the mean base-2 log probability. No model call leaves the machine. A word score segments the spaceless letters by dynamic programming against word counts from the same book (words of length at least 2 seen at least five times). Coverage is the fraction of letters that land in a dictionary word.

Reference scores from the positive controls, same model:

| String | IoC | Trigram mean log2 | Word coverage |
|---|---:|---:|---:|
| K1 plaintext | 0.065 | −11.07 | 0.70 |
| K2 corrected plaintext | 0.066 | −11.59 | 0.80 |
| K3 plaintext | 0.066 | −10.90 | 0.71 |
| K4 ciphertext | 0.036 | −17.60 | 0.10 |

The null for a crib-constrained key has two pieces. Uniform random 97-letter strings estimate the score of noise. Crib-preserved strings keep `EASTNORTHEAST` and `BERLINCLOCK` in place and randomize every other letter, because those 24 letters are already English and would inflate a score that is not otherwise English. Periods 27–29 are completed exhaustively when at most three key letters are free (`26³ = 17,576` keys). The reported value is the maximum in that finite set, not a hill-climb. Periods with four or more free letters are left as underdetermined rather than partially searched and then described as best.

## Wave 2 families

Wave 1 left the columnar-plus-periodic box with cells the node budget did not finish, and with crib-consistent cells that were not scored. Wave 2 decides the unfinished cells by enumerating column orders (9! and 10! are finite) and scores every crib-consistent completion. It then tests hand-cipher families that fit a 1989–1990 collaboration between an artist and a CIA cryptographer. None of these tests uses the unpublished 2025 archive plaintext.

### Composite scores and the null

Unfixed key letters are filled by coordinate ascent on the trigram score. Quadgram score and word coverage are measured after that, not searched for. Two nulls are reported:

- **Crib-preserved.** The 24 crib letters stay put and the other 73 letters are uniform random. This is the distribution a string gets for free by containing `EASTNORTHEAST` and `BERLINCLOCK`.
- **Matched optimizer.** The same ascent is rerun after the ciphertext letters that the cribs do not determine have been replaced at random. The candidate and the null receive the same search.

Beating only the first null is what a search does to noise. A solve has to clear both, land near the K1 trigram score (about −11.1), and segment with word coverage at least 0.60 on all 97 letters.

### Gromark

The ACA Gromark extends a 5-digit primer by `d[i] = (d[i−5] + d[i−4]) mod 10`. The running symbol is a digit, so it can apply only ten shifts. An alphabet offset adds one constant to every digit, and a phase reads the stream a few places later. If the 24 required shifts do not fit in any ten-wide arc of the residue circle, every primer fails. That is an exhaustive case split, not a sample. Offsets that do fit are checked for all 100,000 primers and phases 0–9, on both alphabets and all three tableau equations.

### Progressive keys

Per letter, `K_i = base + i·delta` with `delta` from 1 to 25. One crib fixes the base, and the other 23 cribs accept or kill that delta. The plaintext is then fully determined. Per period, a length-`p` key (periods 1–30) is increased by `delta` on every repeat: `K_i = base[i mod p] + (i // p)·delta`. Residues that disagree are eliminated. Delta 0 is ordinary periodic encryption and was already tested.

### Running key

On each tableau the crib spans determine the key letters exactly: 13 letters for positions 21–33 and 11 letters for positions 63–73. Those strings are scored for trigrams, dictionary words, and IoC. The same required letters are slid across K1–K3 plaintexts and ciphertexts, forward and reversed, with and without repetition. A total alignment would decrypt K4 and face the solve gate above.

### Quagmire I–IV

The keyed alphabets are unknown. Quagmire I mixes the plaintext alphabet only, II mixes the ciphertext alphabet only, III uses one mixed alphabet for both (K1 and K2 are this family with the alphabet fixed as KRYPTOS), and IV uses two. In every kind one key letter is a bijection, so a residue that sends one plaintext letter to two ciphertext letters is impossible. The equal-shift equations that remain are projected mod 2 and mod 13. Either inconsistent projection eliminates the period. A period that survives is not a recovered alphabet.

### Bifid and trifid

A 5×5 bifid with I and J merged writes one of 25 letters. K4 uses 26 distinct letters, including both I and J, so every period from 2 to 97 and every such square is impossible. A trifid square has 27 cells (26 letters plus a spare symbol). For the alphabetical square and the KRYPTOS square, each period from 2 to 97 is checked by writing plaintext coordinates as layer, row, then column and re-reading them as ciphertext triples. A disagreement on a coordinate the cribs determine eliminates that square and period. Absence of a disagreement is not a solved square.

### Masks

The masks are one permutation each: rail fence with 2–15 rails, boustrophedon and clockwise spiral reads at widths 2–20, and every decimation step coprime to 97 (all of them, since 97 is prime). After the permutation, the Wave 1 periodic test is applied for periods 1–30, both orders, both alphabets, and all three families. Only cells whose key is fully fixed by the cribs are decrypted and scored. Underdetermined consistent cells are counted. They are not hill-climbed.

## Wave 3X

Wave 3X does not search null deletion. The archived K4 plaintext is 97 characters, the same length as the ciphertext, so a model whose plaintext is `97 − k` letters is the wrong length. Hill ciphers of size 2×2 through 4×4 are not re-run; that negative is nitsuah/kryptos (September 2026) and is cited, not reproduced, in `docs/K4_LITERATURE_AUDIT.md`.

The new tests allow the two faults Sanborn actually made on the earlier sections: one or two crib letters wrong, and one key step skipped or doubled. A hit is then scored on the letters that are not cribs. The null is the same search on random 97-letter strings. Beating that null by a fraction of a bit, with word coverage near 0.3, is not a solve. The solve gate is unchanged: 97 letters, word coverage at least 0.60, trigram within 0.75 of K1, and a non-crib quadgram above the matched null.

Gromark's digit key covers only ten shifts. If every alphabet offset leaves three or more cribs outside that arc, every primer fails and the 100,000 primers are not enumerated. The log records the resulting upper bound.

Width 21 is Bean's grid (HistoCrypt 2021): 76 vertical bigrams, counted on 8,000 uniform shuffles of these 97 letters. Routes, AMSCO, Myszkowski, and triangular fills are composed with Vigenère and Beaufort. A cell that never puts two cribs on one key letter is vacuous. A cell the cribs determine completely is decrypted. The width-21 keyed columnar search and the ascending triangle are budgeted; an unfinished cell stays inconclusive.

The shared-alphabet search is Quagmire III: one unknown alphabet, one shift per residue, indexes distinct. One letter is pinned at index 0 because adding a constant to every index does not change a difference. The same search accepts K1 at period 10 and a synthetic period-8 shift, and it rejects K4 at period 8. An arbitrary tableau is weaker. Each key letter is its own permutation. Crib pairs freeze that permutation and simulated annealing only swaps the unfixed images, on K4 and on random ciphertext.

## What a human reviewer should check

1. The 0-based slices `[21:34]` and `[63:74]` against a photograph or a second transcription, before trusting any elimination.
2. That a log marked `eliminated` describes a finished search or a count, and that `inconclusive` was not quietly treated as a negative.
3. That a `consistent` periodic or composite cell was not promoted to a plaintext. Compare its trigram score with K1 and with the crib-preserved null.
4. The K2 omission index 364, by confirming the carved ending `IDBYROWS` and the corrected ending `XLAYERTWO`.

## Citations

- Jim Sanborn, *Kryptos*, 1990, CIA Headquarters, Langley.
- David D. Stein, "The Puzzle at CIA Headquarters: Cracking the Courtyard Crypto," *Studies in Intelligence* 43, no. 1 (1999).
- James J. Gillogly, public solution of K1–K3 (1999).
- Jim Sanborn, April 2006 correction of the omitted K2 `S`.
- John Schwartz, *The New York Times*, November 2010 (`BERLIN`) and 20 November 2014 (`CLOCK`).
- John Schwartz and Jonathan Corum, *The New York Times*, 29 January 2020 (`NORTHEAST`).
- Klaus Schmeh, Cipherbrain, 24 August 2020 (`EAST`).
- *Scientific American*, 16 October 2025, "A Solution to the CIA's Kryptos Code Is Found after 35 Years."
- *WIRED*, 24 October 2025, "Inside the Messy, Accidental Kryptos Reveal."
- Artnet News, 24 November 2025, on the RR Auction sale and the seal until 2075.
- Elonka Dunin, quoted in *Scientific American* (16 October 2025), on plaintext versus method.
- Richard Bean, "Cryptodiagnosis of Kryptos K4," HistoCrypt 2021. Width-21 vertical bigrams and the Gromark discussion.
- kryptosbot.com, findings as of 16 December 2026, on which repeating-key lengths an arbitrary fixed table can still fit.
- nitsuah/kryptos, status of 30 September 2026, including the Hill 2×2–4×4 negatives this repository cites and does not re-run.
