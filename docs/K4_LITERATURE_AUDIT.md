# K4 literature audit and negative space

Wave 3X. This note separates three kinds of statement: a result proved in this repository, a result cited from outside and not re-run, and a search that stopped before it could decide. A cited negative is not our proof. An unfinished search is not an elimination. No result here is a K4 plaintext.

The unpublished September 2025 archive text is not in this repository. Scores use only the 24 public crib letters.

## Why null deletion was not run

K4's ciphertext is 97 letters. The plaintext recovered from Sanborn's Smithsonian papers in September 2025 is the same message, and the reporting treated in this audit (Scientific American, 16 October 2025, and the later auction coverage) describes that recovered text as the 97-character K4 plaintext. A search that deletes `k` ciphertext letters and decrypts a string of length `97 − k` is then the wrong length: it cannot be that plaintext.

kryptosbot retired an earlier statistical "null palette" after the same count on shuffled text did not support it. nitsuah/kryptos separately eliminated nulls placed between the cribs for periods up to 23, and still lists some insert-or-drop masks as open. Those are different claims. This repository simply does not spend a search on a shorter plaintext.

## Cited negatives that this wave did not re-run

| Claim | Source | What this repo did |
|---|---|---|
| Hill 2×2 and 3×3, every alignment, both directions: no consistent matrix. Hill 4×4: no invertible matrix fits. | nitsuah/kryptos, `K4_CAPABILITY_TABLE.md` and `K4_NEGATIVE_SPACE.md`, September 2026 | Not re-run. Not extended to 5×5 or larger. |
| Repeating key on an arbitrary fixed letter table: lengths 1–7, 9–12, and 14 cannot fit the 24 cribs, whatever the table. Lengths 8 and 13 can. | kryptosbot.com, 16 December 2026 | Not treated as our proof. Our own shared-alphabet search is below, and it is a different model. |
| One keyword-mixed alphabet, used as K1 and K2 use one: lengths 1–22, 24, and 25 ruled out for a keyword alphabet. Two different mixed alphabets: eight lengths still open, including 8 and 13. | kryptosbot.com findings, December 2026 | Wave 2's mod-2 / mod-13 filter is weaker than a keyword search. It is not this claim. |
| Width-21 vertical bigrams: 11 repeated types out of 76, about 1 in 6,750 shuffles. | Richard Bean, "Cryptodiagnosis of Kryptos K4," HistoCrypt 2021 | Reproduced below on our own shuffles. His Gromark conclusion is not reproduced. |

Bean 2021 also quotes Scheidt: K4 is "more than one stage," and the cryptography is the sort of thing that could be given to an agent. The paper does not, in the text we checked, say that Scheidt never looked at Sanborn's K4 worksheet. The hand errors themselves are not in doubt. This repository's K1–K3 controls decrypt them: `IQLUSION`, `UNDERGRUUND`, `DESPARATLY`, and the omitted ciphertext `S` at 0-based index 364. The Wave 3X slip test finds that index on its own. Among every skip of `ABSCISSA` on the carved K2 string, index 364 is the only one whose plaintext contains `WESTLAYERTWO`. A trigram maximum does not find it. The short wrong tail `BERTWO` outscores `LAYERTWO`. The control is the repaired ending, not the trigram argmax.

## What Waves 1 and 2 already removed

These are proved in `logs/` by the earlier runs. Wave 3X does not reopen them.

- Pure transposition of every kind. The cribs contain three `E`s and the ciphertext contains two.
- Vigenère, Beaufort, and variant Beaufort, standard alphabet and KRYPTOS alphabet, periods 1–26 and 30–52, at an exact 24/24. Periods 27–29 are the only periods in 1–52 that force a repeated key letter and do not clash. Periods 53–96 put no two cribs on the same key letter.
- Ciphertext autokey, primer lengths 1–73, at an exact match.
- Monoalphabetic substitution, and any cipher that forbids a letter encrypting to itself. Positions 33 and 74 (1-based) are fixed points.
- Columnar-plus-periodic in the stated box (widths 2–10, periods 1–30, both orders, both alphabets, three families): 2,940 eliminated, 300 crib-consistent, 0 inconclusive. Best trigram fill −14.155, word coverage 0.371. The matched optimizer null is −14.214. Not a solve.
- Gromark at an exact 24/24, every primer, phase, and offset. The 24 required shifts never sit in a 10-wide arc.
- Progressive key, per letter, every delta 1–25.
- Bifid on a 25-letter square. K4 uses all 26 letters, including both I and J.
- The two tested trifid squares, every period from 2 to 97.

## Seam 1 — one or two wrong crib letters, or one slipped key step

Periodic search, periods 1–30, both alphabets, three families, majority key, threshold 22/24:

| Matches | Settings |
|---:|---:|
| 24 | 18 |
| 23 | 12 |
| 22 | 0 |

The 18 exact settings are the six models at periods 27, 28, and 29. Fault tolerance did not restore any period that an exact solver had eliminated. The 12 single-letter misses are real majority votes, not a second plaintext.

Best non-crib quadgram: **−19.611** (standard Beaufort, period 29, exact, five key letters free and filled with index 0). Word coverage 0.299. Trigram −16.010. K1's trigram is −11.070.

Null: 24 random 97-letter strings, same majority search, seed 31. Mean non-crib quadgram −19.897. 99th percentile **−19.774**. Maximum −19.771. The period-29 fill is 0.16 bits above that percentile. The English gate requires coverage at least 0.60 and a trigram within 0.75 of K1. The fill fails both. Free residues were not hill-climbed. The same freeze was used on the null, so the comparison is matched and still not a decryption of the other 73 letters.

One skipped or doubled key step, periods 2–26, exact 24/24 after the slip, at most four free residues: **185** settings. Best non-crib quadgram **−19.961** (standard Vigenère, period 26, a doubled step at index 28, three free). Coverage 0.320. Trigram −15.746. It does not beat the null.

Ciphertext autokey, lengths 1–73, at most two recurrence conflicts: **16** settings, and none of them have zero conflicts. Exact ciphertext autokey stays eliminated. Plaintext autokey reports 265 lengths with at most two conflicts. A conflict there is visible only when the earlier position is also a crib, so most of those 265 were barely tested. They are not candidate plaintexts. The slip-by-slip autokey count (24,591 settings with at most two conflicts) has the same limit and was not decrypted.

Gromark, six models. A digit plus an offset realizes ten shifts. The best offset still leaves cribs outside that arc:

| Model | Most cribs that can fall inside any window |
|---|---:|
| Standard Vigenère | 14 |
| Standard variant Beaufort | 14 |
| Standard Beaufort | 16 |
| KRYPTOS, all three families | 13 |

Twenty-two is impossible, so none of the 100,000 primers were scanned. This is stronger than the Wave 2 exact-match elimination, and it rejects Bean's Gromark candidate under this additive model. It does not reject a Gromark whose alphabet or digit rule is different from the six models tested.

Solved flag: false.

## Seam 2 — width 21, the W's, and transposition plus a periodic key

K4 written in rows of 21 has row lengths 21, 21, 21, 21, 13. That is 76 vertical bigrams, 65 distinct, **11** repeated (each twice). The repeated types are `AZ BS IT KK LS LW PK QZ SN WA ZT`. Eight thousand uniform shuffles of these letters, seed 21, produced **1** shuffle with at least 11 repeated types. The Monte Carlo p-value is `(1 + 1) / (8000 + 1) = 0.00025`. Bean's published estimate was about 1 in 6,750. The count matches. The p-value is the same kind of rarity, estimated on a smaller sample than his, so the third digit is not a new constant. kryptosbot's later note is also right in spirit: the anomaly is about positions, and deleting letters moves the grid. We did not delete the W's to "explain" it.

The five `W`s are at 0-based indexes 20, 36, 48, 58, and 74. The spans between them, W's excluded, have lengths **20, 15, 11, 9, 15, 22**. Index 20 is the letter before `EASTNORTHEAST`. Index 74 is the letter after `BERLINCLOCK`.

| Key rule | Result |
|---|---|
| Period restarts at each W, or at the copper rows 0, 4, 35, 66. Periods 1–26, both alphabets, three families. | 0 settings reach 22/24 |
| Key does not advance on `W`, the way K2 does not advance on `?` | 12 settings are exact 24/24, all at periods 25 or 26, with 1 or 2 key letters free |

The best skip-on-W completion, free letters filled with index 0, has non-crib quadgram **−19.790**, word coverage 0.237, trigram −16.459 (KRYPTOS Beaufort, period 26). The other eleven are at −19.961 or worse. None are English.

Transposition composed with standard and KRYPTOS Vigenère and Beaufort, periods 1–26, encrypt-then-transpose and transpose-then-encrypt:

| Family | What was enumerated | Consistent cells that survived a real crib collision |
|---|---|---:|
| Column routes, boustrophedon, spiral, widths 7 and 21, and the 31 copper columns, both directions | one map each | 3 |
| Keyed columnar, width 7, every column order | 7! | 1,620 |
| Keyed columnar, width 21 | backtrack, 20,000 nodes | 24 consistent, 41 eliminated, 143 inconclusive |
| AMSCO, 5–7 chunks, both phases, every order | finished | 1,419 |
| Myszkowski, widths 5–7, every ordered set partition | 541 + 4,683 + 47,293 keys | 8,587 |
| Descending triangle, width 7, every column order | finished | 876 |
| Ascending triangle, 13 columns | backtrack, 20,000 nodes | 18 consistent, 76 eliminated, 114 inconclusive |

Totals: **15,457,196** eliminated, **12,547** consistent, **0** vacuous, **257** inconclusive. Vacuous means the cribs never shared a key letter, so the period could not fail. Every consistent cell in the finished enumerations survived at least one such collision. **No cell was fully determined.** The fewest free key letters on a real hit is 1. There is no 97-letter plaintext from this box to score as English.

Two random ciphertexts were put through the same box except Myszkowski and the width-21 search, with a smaller triangle budget. They produced 4,194 and 3,598 consistent cells. K4's matching sub-box is about 3,900. The crib constraints are not lighting up on K4 relative to noise. Solved flag: false.

## Seam 3 — periods 8 and 13

Two models. They are not the same search.

**One shared mixed alphabet** (Quagmire III, the K1/K2 mechanism). Cipher index minus plain index is constant on each residue, and the alphabet indexes are distinct. The search pins one letter at 0, because a constant added to every index does not change a difference, and it propagates forced indexes. Checked first on K1 at period 10 (satisfiable in 4 nodes) and on a synthetic period-8 shift (satisfiable). On K4, node budget 2,500 at periods 8 and 13 and 80 elsewhere:

| Status | Periods |
|---|---|
| Unsatisfiable | 1–7, 8, 9, 10, 14, 15, 17, 21, 25 |
| Satisfiable | 27, 28, 29, 30 |
| Unresolved | 11, 12, 13, 16, 18, 19, 20, 22, 23, 24, 26 |

Period **8 is impossible** for this model. The search closed it in 1,130 nodes. That is our proof, not a citation. It does not by itself contradict kryptosbot's claim that *some* fixed table of period 8 can fit the cribs, because that claim allows a table that is not one shifted alphabet. It does mean K4 is not K1's cipher at period 8.

Period 13 of the same model was not decided. At 2,500 nodes the search was still open. Annealing a shared alphabet there cannot remove the obstruction when the obstruction is real, and on period 8 the anneal still has **5 crib clashes** (19 of 24 letters). On period 13 it has 3 clashes (21 of 24). Those strings are not decryptions.

Periods 27–30 are satisfiable because a long key barely repeats across the cribs. Satisfiable is not English, and it is not new: Waves 1–2 already left 27–29 underdetermined.

**Arbitrary tableau.** Each key letter is its own permutation. Nothing forces the rows to be shifts of one alphabet. Periods 8 and 13 have no row clash, so the 24 crib pairs can be frozen. Simulated annealing (2,500 steps) swaps only the unfixed images.

| Period | Crib matches | Structural clashes | Non-crib quadgram | Word coverage | Trigram |
|---:|---:|---:|---:|---:|---:|
| 8 | 24 | 0 | −19.610 | 0.299 | −15.539 |
| 13 | 24 | 0 | −19.961 | 0.320 | −15.872 |

Four random ciphertexts, same anneal at period 8, 800 steps: non-crib quadgram 99th percentile **−19.775**, maximum −19.775. Period 8's −19.610 is 0.16 bits higher on a four-draw null. Coverage 0.30 and trigram −15.5 are not English. The gate rejects it. A four-draw 99th percentile is almost the maximum of the sample; it is a check against a gross miss, not a precise tail. Solved flag: false.

## What is still open

Not a menu of likely answers. A list of searches that did not finish, or that finished without determining the other 73 letters.

- Periodic periods 27, 28, and 29, and the longer periods that never repeat a crib residue. Underdetermined, not supported.
- Quagmire III periods 11, 12, 13, 16, 18–20, 22–24, and 26, at the node budgets above. Period 8 is closed.
- Arbitrary tableaux other than the period-8 and period-13 anneals. Those two fit the cribs and do not read as English under this anneal.
- Width-21 keyed columnar: 143 of 208 cells hit the 20,000-node budget. Ascending triangle: 114 cells inconclusive.
- Wave 2's 300 crib-consistent composite cells, the 76 underdetermined progressive periods, and the mask cells whose keys the cribs do not fix.
- Trifid squares other than the two that were tested. A 27-cell square is not ruled out in general.
- Ciphertext autokey with one or two conflicts: 16 lengths, unscored as prose because the other letters are not determined by those conflicts.
- Hill matrices larger than 4×4, and any cipher that is not a periodic substitution, a tableau of the two kinds above, or a transposition in the box that was enumerated.
- The method that produced the sealed 97-letter archive plaintext. It is not in this repository.

## Solve gate

A flag is set only when the decryption has 97 letters, word coverage at least 0.60, a trigram mean within 0.75 of K1 (−11.070), and a non-crib quadgram above the matched null. Every seam in this wave fails that gate. K4 is not solved here.
