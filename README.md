# Codex Solver

An auditable cryptanalysis toolkit. The current target is **Kryptos K4**: verify the solved sections, score them as English, and eliminate cipher families that cannot carry the 24 public crib letters. The encryption method of K4 is still unpublished. This repository does not contain a K4 plaintext.

K1–K3 are the positive controls.

- **K1.** Vigenère in the KRYPTOS alphabet `KRYPTOSABCDEFGHIJLMNQUVWXZ`, key `PALIMPSEST`. Plaintext begins `BETWEEN SUBTLE SHADING` and ends `IQLUSION`.
- **K2.** Same alphabet, key `ABSCISSA`. Question marks are literal and do not step the key. The copper omits an `S` at 0-based index 364; the carved ending is `WESTIDBYROWS`, and Sanborn's 2006 correction is `WESTXLAYERTWO`.
- **K3.** Two clockwise route transpositions (widths 24 then 8). Plaintext begins `SLOWLY DESPARATLY SLOWLY`.
- **K4.** 97 letters. Public cribs, in the 1-based positions Sanborn published: `EASTNORTHEAST` at 22–34 and `BERLINCLOCK` at 64–74. Those are 0-based slices `[21:34]` and `[63:74]`.

On 3 September 2025 the K4 plaintext was found in Sanborn's Smithsonian papers. It was not published, the files were sealed until 2075, and the method was not recovered. Background and the elimination proofs are in [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md). Later corpora (Voynich, Rohonc, DECODE diplomatic ciphers) are sketched in [`docs/ROADMAP.md`](docs/ROADMAP.md).

`src/beale_decoder.py` is the original stub. It is not imported by this toolkit.

## Layout

| Path | Role |
|---|---|
| `data/kryptos.json` | Ciphertexts, K1–K3 plaintexts, K4 cribs, provenance |
| `data/english_model.json` | Offline trigram and word model (Austen, Project Gutenberg 1342) |
| `data/manifest.json` | SHA-256 of those two files |
| `src/kryptos.py` | Decoders and the CLI |
| `src/k4_eliminate.py` | Crib tests: periodic, autokey, transposition, composites |
| `src/stats.py` | IoC, entropy, English chi-squared, Benford |
| `src/scoring.py` | Trigram log probability and word segmentation |
| `src/audit_logger.py` | JSON log, Markdown twin, `logs/INDEX.md` |
| `src/run_experiments.py` | Writes the logs for the controls and the K4 sweeps |
| `tests/` | Positive controls, crib indexes, elimination logic, scores, logs |
| `logs/` | The runs those commands produced |

## Run

```bash
pip install -r requirements.txt
python -m src.kryptos decode K1
python -m src.kryptos decode K2
python -m src.kryptos decode K2 --corrected
python -m src.kryptos decode K3
python -m src.kryptos cribs
python -m src.kryptos profile K4
python -m src.run_experiments
python -m pytest
```

`python -m src.run_experiments` checks K1–K3 before it writes any K4 log. Each experiment is a pair of files, `logs/<UTC timestamp>_<experiment_id>.json` and `.md`, plus a row in `logs/INDEX.md`. The review status is `pending_human_review`.

## K4 results the sweeps actually produce

These are necessary conditions. A family that fails them cannot be the cipher. A family that survives them is not a solution.

- **Pure transposition is impossible.** The cribs contain three `E`s and K4 contains two. That rules out single and double columnar transposition, rail-fence, route ciphers, and the K3 rotation, at every width.
- **Periodic Vigenère, Beaufort, and variant Beaufort**, in both the standard alphabet and the KRYPTOS alphabet, are eliminated for periods 1–26 and 30–52. Periods 27, 28, and 29 are the only periods where a repeated key letter is forced and does not clash. Periods 53–96 do not put two cribs on the same key letter, so they are untested rather than supported.
- **Ciphertext autokey** is eliminated for every primer length 1–73. Longer primers never reach the recurrence.
- **Monoalphabetic substitution** is eliminated. Positions 33 and 74 (1-based) encrypt a letter to itself, which also eliminates fixed-point-free ciphers such as classical Enigma.
- **Composites** of one columnar transposition and one periodic cipher were searched in a stated box: widths 2–10, periods 1–30, both orders, both alphabets, three families, 3,240 cells, node budget 40,000. The run recorded **2,907 eliminated**, **294 consistent**, and **39 inconclusive**. Consistent means the 24 cribs fit, not that the other 73 letters are English. Inconclusive is not a negative result.

Exact keys and previews are in `logs/`. Under the Austen trigram model, K1 scores **−11.070**, corrected K2 **−11.588**, K3 **−10.901**, and the K4 ciphertext **−17.598**. The best exhaustive period-27 completion scores **−14.918**, which does not clear the best crib-preserved random string (**−14.944**) and sits well below the solved sections. K4's letter IoC is **0.036082** (random baseline 0.03846). Chi-squared against English is **571.02** (SciPy p ≈ 1.33×10⁻¹⁰⁴; Monte Carlo p = 0.00025 on 4,000 draws).

## Hashes

`python -c "from src.data_loader import verify_manifest; verify_manifest()"` checks `data/manifest.json`. Details and source URLs are in [`data/README.md`](data/README.md).

## Siena DECODE R4796 (1450s Italian Diplomatic Cipher)

An auditable cryptanalysis of **Archivio di Stato di Siena, Concistoro 2308, fasc. 2, no. 7 (`DECODE R4796`)** is included in `src/siena_r4796.py`, `src/siena_hom_solver.c`, `data/siena_r4796/`, and [`docs/SIENA_R4796_ANALYSIS.md`](docs/SIENA_R4796_ANALYSIS.md).

- **Status:** **UNSOLVED on `no07.tok`** (no grammatical 15th-century Italian emerges).
- **Structural find:** Merging four over-split compound glyphs (`c oo` 14/18×, `o sl`/`a sl` 7/7×, `o o` 3×) reduces 363 → **339 tokens** (matching George Lasry's ~330 estimate) and raises standard homophonic signal to **`+5.07σ`** above matched shuffled-ciphertext controls (`p = 0.0010` vs. 1,000 shuffled-key nulls).
- **Latent 2-way sign-splitting (`src/siena_hom_solver.c`):** Exact 5-gram Viterbi sign-splitting rescues our 17.1%-conflated Italian positive control from 82.5% to **97.99% (341/348, `bpc 2.6468`)** and 22.3%-conflated control from 64.7% to **86.78% (`bpc 2.8711`)**, yet R4796 still stalls at **`bpc 3.30–3.32`** (`+3.31σ–+3.94σ` over 10 matched shuffled-ciphertext controls) with unstable split assignments — proving that solving R4796 cleanly requires re-transcribing the login-gated manuscript scan `IMG_R4796_I27935_P1.jpg`.

```bash
python -m src.siena_r4796
python -m src.siena_r4796 --audit
```
