# k4-wave2-composite-scores

- Timestamp (UTC): `20261219T104207Z`
- Target: `K4`
- Key source: `best trigram fill of the unfixed key residues; crib residues stay fixed`
- Human review: `pending_human_review`

## Hypothesis

No crib-consistent columnar-plus-periodic completion is English outside the 24 cribs.

## Why and how

Each consistent cell still has unfixed key letters. Those letters are filled by coordinate ascent on the trigram score, with the crib-forced residues held fixed, and the crib match is checked afterwards. The crib-preserved null keeps EASTNORTHEAST and BERLINCLOCK in place and draws the other 73 letters uniformly. Beating that 99th percentile is weak, because the candidate was searched and the null was not. The matched null reruns the same ascent after replacing only the ciphertext letters the cribs do not determine. A solve also has to reach K1's trigram level and a word coverage of at least 0.60.

## Methods

coordinate ascent on free key letters, two passes, 26 choices each, trigram objective; quadgram and word coverage measured after the fact, crib-preserved null, 2000 samples, 99th percentile, matched optimizer null on the top 5 cells, 24 replicates

## Parameters

```json
{
  "cells_scored": 300,
  "null_samples": 2000,
  "seed": 19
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
  "best_quadgram_mean_log2": -19.961406707763672,
  "best_trigram_mean_log2": -14.154954621052639,
  "best_word_coverage": 0.3711340206185567,
  "cells_above_crib_null_99": 148,
  "cells_scored": 300,
  "crib_preserved_null": {
    "quadgram_maximum": -19.72011564133015,
    "quadgram_mean": -19.956612260410125,
    "quadgram_percentile_99": -19.83858513395837,
    "samples": 2000,
    "seed": 19,
    "trigram_maximum": -14.826058694736853,
    "trigram_mean": -16.047121575484223,
    "trigram_percentile_99": -15.232179743684224
  },
  "k1_trigram_mean_log2": -11.069894967213111,
  "matched_optimizer_null": [
    {
      "candidate_trigram": -14.154954621052639,
      "cell": "standard:vigenere:VT:w10:p30",
      "exceeds_matched_99": true,
      "matched_null_99": -14.21431073957896,
      "replicates": 24
    },
    {
      "candidate_trigram": -14.154954621052639,
      "cell": "standard:varbeaufort:VT:w10:p30",
      "exceeds_matched_99": true,
      "matched_null_99": -14.21431073957896,
      "replicates": 24
    },
    {
      "candidate_trigram": -14.2111198,
      "cell": "kryptos:vigenere:TV:w9:p29",
      "exceeds_matched_99": false,
      "matched_null_99": -14.089709239789482,
      "replicates": 24
    },
    {
      "candidate_trigram": -14.2111198,
      "cell": "kryptos:varbeaufort:TV:w9:p29",
      "exceeds_matched_99": false,
      "matched_null_99": -14.089709239789482,
      "replicates": 24
    },
    {
      "candidate_trigram": -14.216932663157896,
      "cell": "standard:vigenere:TV:w9:p30",
      "exceeds_matched_99": false,
      "matched_null_99": -13.698161204000005,
      "replicates": 24
    }
  ],
  "solved": false,
  "top_cells": [
    {
      "cell": "standard:vigenere:VT:w10:p30",
      "crib_matches": 24,
      "exceeds_crib_null_99": true,
      "n_free": 7,
      "quadgram_mean_log2": -19.961406707763672,
      "trigram_mean_log2": -14.154954621052639,
      "word_coverage": 0.3711340206185567
    },
    {
      "cell": "standard:varbeaufort:VT:w10:p30",
      "crib_matches": 24,
      "exceeds_crib_null_99": true,
      "n_free": 7,
      "quadgram_mean_log2": -19.961406707763672,
      "trigram_mean_log2": -14.154954621052639,
      "word_coverage": 0.3711340206185567
    },
    {
      "cell": "kryptos:vigenere:TV:w9:p29",
      "crib_matches": 24,
      "exceeds_crib_null_99": true,
      "n_free": 9,
      "quadgram_mean_log2": -19.961406707763672,
      "trigram_mean_log2": -14.2111198,
      "word_coverage": 0.4020618556701031
    },
    {
      "cell": "kryptos:varbeaufort:TV:w9:p29",
      "crib_matches": 24,
      "exceeds_crib_null_99": true,
      "n_free": 9,
      "quadgram_mean_log2": -19.961406707763672,
      "trigram_mean_log2": -14.2111198,
      "word_coverage": 0.4020618556701031
    },
    {
      "cell": "standard:vigenere:TV:w9:p30",
      "crib_matches": 24,
      "exceeds_crib_null_99": true,
      "n_free": 8,
      "quadgram_mean_log2": -19.961406707763672,
      "trigram_mean_log2": -14.216932663157896,
      "word_coverage": 0.4329896907216495
    },
    {
      "cell": "standard:varbeaufort:TV:w9:p30",
      "crib_matches": 24,
      "exceeds_crib_null_99": true,
      "n_free": 8,
      "quadgram_mean_log2": -19.961406707763672,
      "trigram_mean_log2": -14.216932663157896,
      "word_coverage": 0.4329896907216495
    },
    {
      "cell": "standard:beaufort:VT:w6:p29",
      "crib_matches": 24,
      "exceeds_crib_null_99": true,
      "n_free": 5,
      "quadgram_mean_log2": -19.961406707763672,
      "trigram_mean_log2": -14.231654210526319,
      "word_coverage": 0.4536082474226804
    },
    {
      "cell": "standard:vigenere:TV:w7:p30",
      "crib_matches": 24,
      "exceeds_crib_null_99": true,
      "n_free": 8,
      "quadgram_mean_log2": -19.961406707763672,
      "trigram_mean_log2": -14.276246989473687,
      "word_coverage": 0.41237113402061853
    }
  ]
}
```

## Decoded preview

```
standard:vigenere:VT:w10:p30 tri=-14.155 cov=0.371
JXUTOBWEEHBBIWNADNCYGEASTNORTHEASTAKOPJURULPROOEMILIKGUFHISRDGIBERLINCLOCKWJUSTEMAAKRRABEYAQBSASL
standard:varbeaufort:VT:w10:p30 tri=-14.155 cov=0.371
JXUTOBWEEHBBIWNADNCYGEASTNORTHEASTAKOPJURULPROOEMILIKGUFHISRDGIBERLINCLOCKWJUSTEMAAKRRABEYAQBSASL
kryptos:vigenere:TV:w9:p29 tri=-14.211 cov=0.402
TQKSYFCNOSTDISICECINDEASTNORTHEASTGPJQDUFBALLUCQUEBSUQRZINFRLYSBERLINCLOCKINAPTERNHQLWOPOECURRPDQ
kryptos:varbeaufort:TV:w9:p29 tri=-14.211 cov=0.402
TQKSYFCNOSTDISICECINDEASTNORTHEASTGPJQDUFBALLUCQUEBSUQRZINFRLYSBERLINCLOCKINAPTERNHQLWOPOECURRPDQ
standard:vigenere:TV:w9:p30 tri=-14.217 cov=0.433
VWORIGPMIGTHEGOMHJOXWEASTNORTHEASTUSONBVLWYCDFTAXSBAIONQHDYHALOBERLINCLOCKGSUFJAGELAGROWITOFSQUHA
```

## Interpretation

Best trigram mean is -14.154954621052639; crib-preserved 99th percentile is -15.232; K1 is -11.070. 148 optimized cells sit above the unoptimized crib-preserved 99th percentile. Matched-null comparisons: [{'cell': 'standard:vigenere:VT:w10:p30', 'candidate_trigram': -14.154954621052639, 'matched_null_99': -14.21431073957896, 'exceeds_matched_99': True, 'replicates': 24}, {'cell': 'standard:varbeaufort:VT:w10:p30', 'candidate_trigram': -14.154954621052639, 'matched_null_99': -14.21431073957896, 'exceeds_matched_99': True, 'replicates': 24}, {'cell': 'kryptos:vigenere:TV:w9:p29', 'candidate_trigram': -14.2111198, 'matched_null_99': -14.089709239789482, 'exceeds_matched_99': False, 'replicates': 24}, {'cell': 'kryptos:varbeaufort:TV:w9:p29', 'candidate_trigram': -14.2111198, 'matched_null_99': -14.089709239789482, 'exceeds_matched_99': False, 'replicates': 24}, {'cell': 'standard:vigenere:TV:w9:p30', 'candidate_trigram': -14.216932663157896, 'matched_null_99': -13.698161204000005, 'exceeds_matched_99': False, 'replicates': 24}]. Solved flag: False. Previews are search maxima, not a proposed plaintext.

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
