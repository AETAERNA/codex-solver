# Cryptanalysis of Siena, Concistoro 2308 fasc. 2, no. 7 (DECODE R4796)

**Verdict: UNSOLVED on the current `no07.tok` transcription.**  
No grammatical, historically coherent 15th-century Italian or Latin diplomatic text emerges from `no07.tok`, even after fixing over-split compound glyphs (`363 -> 339`) and deploying an exact 5-gram Viterbi latent 2-way sign-splitting solver that rescues 17–22%-conflated Italian positive controls to **98.0% / 86.8%** accuracy.

---

## 1. Document & Public Archival Scan Check

- **Shelfmark:** Archivio di Stato di Siena (ASSi), *Concistoro 2308*, fasc. 2 ("Lettere in cifra"), pencil no. 7; DECODE **R4796** (`Concistoro_2308_50`, 2 pp.).
- **Context:** 1450s Italian dispatch from a Sienese orator at Milan to the *Officiales Balie* of Siena (naming *messer Lionardo Benvoglienti*, the Duke of Milan, *conte Iacomo*, Genoa, and Bologna).
- **Transcription:** `data/siena_r4796/no07.tok` (SHA-256 `d11bcd336cc5f26affe4bf788dfdb2245ca913e24302e900de4312d9d706c6e8`, MIT License via `dbourdeau/cyphersolver`): 20 segments, 363 tokens, 45 distinct symbol types, plus **9 faint interlinear gloss values** (`7=l, q=a, 6=n, +=o, B3=t, 2=e, x=r, 8o=i, c=o`).
- **Public Image Check (Read-Only, No Login Bypass):**
  - `https://de-crypt.org/decrypt-web/RecordsView/4796` lists `Access mode: Authentication required`.
  - Unauthenticated HEAD requests to `IMG_R4796_I27935_P1.jpg` return only a **17,947-byte placeholder PNG** (and `TH_IMG_R4796_I27935_P1.jpg` is a 14,848-byte thumbnail, illegible for 45 lines of 15th-century handwriting).
  - Web searches across ASSi/SIAS digital catalogs and HistoCrypt 2021–2026 papers found **no public full-resolution scan or alternate transcription**.

---

## 2. Structural Diagnostics & Compound-Glyph Discovery

1. **Flat Periodic IoC:** Symbol IoC is `0.03476` (Raw-363) and `0.03236` (Merged-339). Periodic column IoC across periods `p = 2..20` stays completely flat in **`0.02621–0.03803`**, ruling out periodic polyalphabetic shifts.
2. **Compound-Glyph Over-Splitting (`363 -> 339`):**
   - `oo` is immediately preceded by `c` in **14 of 18** occurrences (`77.8%`).
   - `sl` is immediately preceded by `o` (4×) or `a` (3×) in **7 of 7** occurrences (`100.0%`).
   - Merging `c oo -> c_oo`, `o sl -> o_sl`, `a sl -> a_sl`, and `o o -> o_o` reduces the cipher from **363 tokens (45 types)** to **339 tokens (48 types)**, matching George Lasry's independent manuscript count of *"c. 330 symbols"* and nearly doubling the statistical signal above SA-overfitted shuffled ciphertext (**`z = +2.96 -> +5.07 sigma`**).

---

## 3. Positive-Control Validation (Standard + Latent 2-Way Sign-Splitting)

All language-model attacks use a 5-gram 15th-century Italian diplomatic LM trained on 402 authentic Italian diplomatic letters (~540k chars, 20-letter alphabet `abcdefghilmnopqrstuz`, bidirectional KL unigram regularization `KL = 1.5`).

Our compiled C solver (`src/siena_hom_solver.c`) extends standard homophonic+null simulated annealing with **exact 5-gram Viterbi latent 2-way sign-splitting**: up to `K` non-locked symbols (frequency >= 6) may hold two latent letters `(a | b)`, decoded per segment by exact 16-state 4-bit-history Viterbi DP with an MDL bit-cost penalty `split_bit_pen` per split-token occurrence.

| Positive Control (363-tok, 20-seg, 15th-c. Sienese Italian) | Solver Mode | 5-gram `bpc` | Accuracy | Readable Italian? |
|---|---|---:|---:|---|
| Clean homophonic + null (0% conflated) | Standard (`K=0`) | `2.48` | **100.00% (363/363)** | Yes (exact) |
| Conflated `k=6` pairs (**17.1%** tokens conflated) | Standard (`K=0`) | `3.6087` | `82.47%` (edit) | Partial |
| Conflated `k=6` pairs (**17.1%** tokens conflated) | **Latent split (`K=6, bp=0.50`)** | **`2.6453`** | **97.41% (339/348)** | **Yes** |
| Conflated `k=6` pairs (**17.1%** tokens conflated) | **Latent split (`K=6, bp=0.80`)** | **`2.6468`** | **97.99% (341/348)** | **Yes** |
| Conflated `k=9` pairs (**22.3%** tokens conflated) | Standard (`K=0`) | `3.8033` | `64.66%` (edit) | No (garbled) |
| Conflated `k=9` pairs (**22.3%** tokens conflated) | **Latent split (`K=6, bp=0.50`)** | **`2.8711`** | **86.78%** (edit) | **Yes** |

Excerpt on `pos_noisy_6.tok` (`K=6, bp=0.80`, 341/348 exact):
- **True:** `ppohumilirecomandationebperbiageoscrisesiquantofudebisogniopensolarete`
- **Dec :** `ppohumilirecomandationebperbiageoscrisesiquantopadebisogniopensolarete`

---

## 4. Siena DECODE R4796 Results vs. Matched Overfit & Null Controls

### 4.1 What Standard Sweeps Ruled Out on `no07.tok`
Plain homophonic, homophonic + nulls, doubling/cancellation operators, Latin 5-gram LM, zero-crib, soft-crib, all 9 leave-one-out and all 21 leave-two-out crib subsets, 2-letter Italian syllables/nomenclator codes, reversed segments, periodic polyalphabetic shifts, and pooling with R4807/R4809 all failed to produce coherent Italian. On `Merged-339`, standard homophonic SA reached `bpc = 3.5319` vs. 10 shuffled-ciphertext runs `3.8070 +/- 0.0542` (**`z = +5.07 sigma`**, beats 10/10; beats 1,000/1,000 shuffled-key nulls, `p = 0.0010`; restart agreement `0.559`).

### 4.2 Latent 2-Way Sign-Splitting on R4796 (35 restarts × 60,000 iters, `KL = 1.5`)

| Run | `obj` | 5g `bpc` | `cov3` | `cov4` | Null toks | Splits (`K`) | Chosen Split Symbols |
|---|---:|---:|---:|---:|---:|---:|---|
| `Merged-339 K=0` (base) | `-3.92069` | `3.77677` | `0.8885` | `0.5082` | 34 | 0 | *(none)* |
| `Merged-339 K=4 bp=0.50` | `-3.77359` | `3.46788` | `0.9082` | `0.6230` | 34 | 4 (52t) | `p=s|a V=l|s m=i|c DEL=a|i` |
| **`Merged-339 K=6 bp=0.50`** | **`-3.71592`** | **`3.31771`** | **`0.9302`** | **`0.6246`** | **38** | **6 (81t)** | `8=i|e p=t|s V=t|u m=n|o a=e|c t=s|n` |
| `Merged-339 K=6 bp=0.80` | `-3.75393` | `3.29899` | `0.9010` | `0.5281` | 36 | 6 (72t) | `c_oo=u|s 7#=t|u V=l|d f=g|c a=m|a 6~=s|t` |
| `Merged-339 K=8 bp=0.50` | `-3.68189` | `3.23839` | `0.8837` | `0.4485` | 38 | 8 (101t) | `4=e|t 7#=d|h p=a|l 9=e|u V=a|c f=n|t S=t|o DEL=p|t` |
| `Merged-339 K=6 soft-crib` | `-3.68197` | `3.30318` | `0.9164` | `0.5886` | 40 | 6 (96t) | `3=c|o 4=a|p 2=e|u p=e|l 6=n|i x=r|t` |
| `Raw-363 K=6 bp=0.50` | `-3.78247` | `3.34942` | `0.9099` | `0.5255` | 30 | 6 (105t) | `o=c|a oo=n|m 3=a|e 4=e|a p=s|c V=t|e` |
| `Raw-363 K=6 bp=0.80` | `-3.88659` | `3.38976` | `0.9146` | `0.6037` | 35 | 6 (89t) | `oo=u|a 3=i|l 4=d|e p=e|n f=n|s t=l|p` |

### 4.3 Matched Anti-Overfitting Controls (10 Shuffled-Ciphertext Runs with Exact Same Latent-Split Solver)

- **`Merged-339 K=6 bp=0.50` vs. 10 shuffled-ciphertext runs:**
  - `obj`: `-3.71592` vs. `-3.85117 +/- 0.03432` (beats **10/10**, `z = +3.94`)
  - `bpc`: `3.31771` vs. `3.45343 +/- 0.04106` (min `3.39165`, beats **10/10**, `z = +3.31`)
  - `cov3`: `0.9302` vs. `0.8861 +/- 0.0156` (beats **10/10**, `z = +2.83`)
  - `cov4`: `0.6246` vs. `0.5114 +/- 0.0391` (beats **10/10**, `z = +2.89`)
- **`Merged-339 K=6 bp=0.80` vs. 10 shuffled-ciphertext runs:**
  - `obj`: `-3.75393` vs. `-3.93537 +/- 0.05312` (beats **10/10**, `z = +3.42`)
  - `bpc`: `3.29899` vs. `3.43299 +/- 0.03706` (beats **10/10**, `z = +3.62`)
  - `cov3`: `0.9010` vs. `0.8844 +/- 0.0265` (beats 7/10, `z = +0.62`)
  - `cov4`: `0.5281` vs. `0.5226 +/- 0.0359` (beats 5/10, `z = +0.15`)
- **1,000 Shuffled-Key Null Controls (`Merged-339 K=6 bp=0.50`):**
  - `5g_bpc`: `3.3177` vs. `6.0328 +/- 0.2913` (beats **1,000/1,000**, `p = 0.0010`, `z = +9.32`)
  - `cov3`: `0.9302` vs. `0.7066 +/- 0.0608` (beats **1,000/1,000**, `p = 0.0010`, `z = +3.68`)
  - `cov4`: `0.6246` vs. `0.2461 +/- 0.0634` (beats **1,000/1,000**, `p = 0.0010`, `z = +5.97`)

---

## 5. Verbatim Best Decoded Output (`Merged-339 K=6 bp=0.50`)

```
SEG 00: iaede
SEG 01: seguenirsipo
SEG 02: ouotheneusanietlotere
SEG 03: atrecentitasuaseteraisidicedem
SEG 04: cordolieetrascriusi
SEG 05: iui
SEG 06: teuerinamsasaauooeetsapoieseciselrea
SEG 07: alodiuere
SEG 08: edecerto
SEG 09: peult
SEG 10: lanoteroio
SEG 11: aetimateeodereinnoidireticordelae
SEG 12: enteamrnero
SEG 13: sulacadi
SEG 14: edereami
SEG 15: ssononnareetscerditli
SEG 16: puresacenodiceaereoa
SEG 17: aesortsosourah
SEG 18: itredelaudarein
SEG 19: paotdrelarein
```

---

## 6. Brutally Honest Diagnosis

1. **Real signal, not a solution:** R4796 consistently beats every matched shuffled-ciphertext control (`+3.31` to `+5.07 sigma`) and every shuffled-key null (`p = 0.0010`), confirming genuine Italian homophonic structure in `no07.tok`.
2. **Why it is NOT solved:**
   - `bpc` stalls at **`3.30–3.32`**, a full **`+0.45` to `+0.67` bits/char worse** than true 17–22%-conflated Italian controls (`2.64–2.87`).
   - The chosen split symbols are **unstable across runs** (unlike `pos_noisy_6.tok`, where the solver locks onto the exact same 5 true conflated signs at 98.0% accuracy).
   - Line-by-line inspection shows **no grammatical, historically coherent 15th-century Italian diplomatic sentences** (`SEG 10: lanoteroio` is merely the locked 9-token interlinear gloss run; other fragments like `edecerto`, `cordolie`, `itredelaudarein` are phonotactic LM artifacts).
3. **Conclusion:** Computation alone (including exact 5-gram Viterbi latent 2-way sign-splitting) hits an information-theoretic wall on `no07.tok`. Cleanly solving Siena DECODE R4796 requires obtaining authenticated access to `IMG_R4796_I27935_P1.jpg` on DECODE and re-transcribing the manuscript directly to resolve multi-way glyph conflations, segment boundaries, and any unattested nomenclator/syllable signs.
