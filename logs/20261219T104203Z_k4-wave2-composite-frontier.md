# k4-wave2-composite-frontier

- Timestamp (UTC): `20261219T104203Z`
- Target: `K4`
- Key source: `columnar column order plus a periodic key`
- Human review: `pending_human_review`

## Hypothesis

A higher-budget backtracker plus full enumeration of widths 9 and 10 decides the 39 Wave 1 inconclusive composite cells.

## Why and how

Wave 1 stopped 39 cells at 40,000 nodes, almost all of them widths 9 and 10. Those widths have 362,880 and 3,628,800 column orders. The backtracker now tries crib-heavy columns first and treats columns with the same crib pattern as one branch. Anything still unfinished is decided by walking every column order, with no budget. Eliminated means every order contradicted a crib. Consistent means at least one order did not. Consistent is not a reading of K4.

## Methods

constraint backtracking with crib-heavy column order and identical-column grouping, exhaustive column-order enumeration when the budget does not finish, widths 2-10, periods 1-30, both orders, both alphabets, three families

## Parameters

```json
{
  "cells": 3240,
  "node_budget": 120000,
  "wave1_inconclusive": 39
}
```

## Input hashes

```json
{
  "data/english_model.json": "ae55603dd4720bc6f28c57a2ccf35e7a1a8fcc938aefbe74c1fbea87d241a5c4",
  "data/kryptos.json": "50a3f7dbea567400c00d6fb4d725bb2af3f40a00280856c067b05f38fe75c44f",
  "data/manifest.json": "2339d1c29d458cf9e436c3e6e8fd829861a1b8fe6d5fc5f860e1ba97d52069e2"
}
```

## Quantitative scores

```json
{
  "consistent": 300,
  "eliminated": 2940,
  "enumeration_consistent": 0,
  "enumeration_eliminated": 3,
  "enumeration_still_inconclusive": 0,
  "inconclusive": 0,
  "sent_to_enumeration": 3
}
```

## Decoded preview

```
No plaintext. This log only classifies crib consistency.
```

## Interpretation

Of 3240 cells, 2940 are eliminated, 300 are crib-consistent, and 0 remain unfinished. 3 cells needed enumeration; 3 of those were eliminated and 0 became consistent.

## Citations

- Jim Sanborn, Kryptos (copper sculpture), installed 1990 in the courtyard of CIA Headquarters, Langley, Virginia.
- David D. Stein, "The Puzzle at CIA Headquarters: Cracking the Courtyard Crypto," Studies in Intelligence 43, no. 1 (1999). Internal CIA solution of K1–K3 in 1998, published 1999.
- James J. Gillogly, public solution of K1–K3 (1999), independent of Stein's earlier internal solution.
- Jim Sanborn, April 2006: an S was omitted from the K2 ciphertext on the copper. The carved ending decrypts as WESTIDBYROWS; the intended ending is WESTXLAYERTWO.
- John Schwartz, The New York Times, November 2010: K4 positions 64–69 (1-based) decrypt to BERLIN. Ciphertext NYPVTT.
- John Schwartz, The New York Times, 20 November 2014: positions 70–74 decrypt to CLOCK. Ciphertext MZFPK. The 74th letter is K in both plaintext and ciphertext.
- John Schwartz and Jonathan Corum, The New York Times, 29 January 2020: positions 26–34 decrypt to NORTHEAST. Ciphertext QQPRNGKSS.
- Klaus Schmeh, Cipherbrain, 24 August 2020: Sanborn confirms positions 22–25 decrypt to EAST (ciphertext FLRV), completing EASTNORTHEAST at positions 22–34.
- Scientific American, 16 October 2025, "A Solution to the CIA's Kryptos Code Is Found after 35 Years." On 3 September 2025 Jarett Kobek and Richard Byrne found the K4 plaintext in Sanborn's papers at the Smithsonian Archives of American Art. Sanborn confirmed the text. They have not published it, and the encryption method was not in those scraps.
- WIRED, 24 October 2025, "Inside the Messy, Accidental Kryptos Reveal."
- Artnet News, 24 November 2025: RR Auction sold Sanborn's private Kryptos archive for $962,500. The Smithsonian files were sealed for 50 years, until 2075.
- Elonka Dunin, quoted in Scientific American (16 October 2025): possessing the plaintext words is not the same as possessing the method.
