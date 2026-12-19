# Roadmap

K4 is the current target. The modules under `src/stats.py`, `src/scoring.py`, and `src/audit_logger.py` are not Kryptos-specific. A later cipher should be a new decoder plus a new verified data file, writing the same experiment record.

## K4, still inside classical families

The sweeps in this repository are a box, not a proof that no classical cipher remains.

- **Wider composites.** Columnar widths above 10, bottom-to-top reads, and periods above 30 were not finished. Extend a cell only with the same three statuses: eliminated, consistent, inconclusive. Do not average them.
- **Hill cipher.** The extra `L` on the tableau has been read as spelling `HILL` down a column (Bauer, Link, and Molle). A 2×2 Hill test is finite: invertible matrices over the integers mod 26, two block phases, checked against the 24 cribs. It belongs in this toolkit as another elimination, not as a search for a pretty matrix.
- **Running key against a stated book.** An unknown running key cannot be eliminated by cribs. A named key text can. Any such test should hash the key text the way `data/kryptos.json` is hashed, and should score the result against the crib-preserved null before anyone reads it as English.
- **If the plaintext is published later.** The 2025 archive text is not in this repository. If a public, attributable copy appears, the first use of it is a known-plaintext check of a proposed *method*, not a search that assumes the text in order to rediscover it. Until then, the only plaintext constraints are the 24 public letters.

## Human review

Each experiment writes `logs/<timestamp>_<id>.json`, a Markdown twin, and a row in `logs/INDEX.md`. The status on every row is `pending_human_review`. The software does not flip that field.

A review pass is a short written decision, stored next to the log it judges:

1. **Indexes.** Confirm the crib slices against the panel, including the 1-based versus 0-based note. A wrong slice makes every elimination look rigorous and be wrong.
2. **Status words.** `Eliminated` means a finished proof or a finished search. `Inconclusive` means the budget ran out. `Consistent` means the cribs do not forbid the family. Only the first of those is a negative result.
3. **Scores.** Put the candidate's trigram mean next to K1 (about −11.1) and next to the crib-preserved null. A string that matches the cribs and scores like the null is the cribs, not a message.
4. **Decision.** Accept the negative result, reject it with a reason, or ask for a wider box. Record the reviewer's name and the date in the Markdown file. Leave the JSON status as it was unless the project adopts an explicit second field for the human decision; do not silently rewrite a log.

The same four steps are the gate for any later script, including the ones below.

## Voynich manuscript

The Voynich manuscript is not a substitution of K4 and should not be forced through the Vigenère sweep. The reusable measurements, applied to a transcription that is hashed and cited (EVA or a named diplomatic transcription, stated which), are:

- **Zipf.** Rank-frequency slope of the word tokens, with the transcription's own word breaks. Report the slope and the range of ranks used. Do not call a slope near −1 a decipherment.
- **Conditional character entropy.** `H(X_{n+1} | X_n)` and, if the sample allows, one step further. Compare with Latin, Italian, and a matched randomisation that preserves the unigram counts. Voynich-like word grammars sit between natural language and a monoalphabetic cipher; the number is the result.
- **Word-length distribution.** Histogram of token lengths, mean and variance, against the same comparison texts.
- **Currier A and B.** Compute each statistic on the two hands separately and on the pooled text. A difference between A and B is a property of the book. It is not evidence that one language model should be trained on both.

A proposed Voynich reading gets the same audit record as a K4 candidate: hypothesis, transcription hash, scores, and `pending_human_review`. No reading is accepted because its word breaks look plausible.

## Rohonc codex

The Rohonc codex is a different object again: a long symbolic text with a debated script inventory, not a 97-letter panel. Before any decipherment attempt:

- Freeze one page image set and one symbol inventory, with hashes.
- Publish the inventory size, the repeat rate, and the conditional entropy of the symbol stream.
- Separate "this symbol inventory is stable across pages" from "this inventory is a cipher alphabet." Those are different claims.
- Any proposed mapping to a language is an experiment record with a crib, if a crib exists, or an explicit statement that there is no crib. Without a crib, a language score is a prior, not a solution, and the null is a shuffle of the same symbol multiset.

## DECODE diplomatic ciphers

DECRYPT / DECODE project diplomatic ciphers are mostly early-modern European nomenclators and homophonic ciphers with known historical context. They are the right place for the pieces this repository already has:

- Homophone index of coincidence and repeat rate (`src.stats.index_of_coincidence` on the integer tokens).
- Benford and leading-digit tests on the code numbers, which is what `benford_first_digit` is for. A human-written nomenclator and a book cipher do not have the same leading-digit behaviour; report the test, do not treat a small p-value as a plaintext.
- Crib tests when a probable word or a repeated formula is historically attested. The K4 elimination code is the pattern: a family is out when the crib contradicts it, and a family that survives is queued for a person.
- Language scoring only after the symbol map is explicit. The Austen trigram model is English. It is the wrong language model for a French or Italian dispatch; train or cite a model in the candidate language and hash it.

## Order of work

1. Keep K1–K3 green. A change that breaks a positive control stops the K4 work.
2. Extend one K4 family at a time, with the status words above, and log it.
3. Only after a K4 method is either eliminated inside a stated box or handed to a reviewer should a second corpus (Voynich, Rohonc, or a DECODE cipher) get its own data file and its own logs.
