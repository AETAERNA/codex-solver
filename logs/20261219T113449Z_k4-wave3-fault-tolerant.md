# k4-wave3-fault-tolerant

- Timestamp (UTC): `20261219T113449Z`
- Target: `K4`
- Key source: `majority key letter per residue; slip = one extra or one stalled key step`
- Human review: `pending_human_review`

## Hypothesis

Allowing one or two crib typos, or one K2-style key-step slip, still does not produce English outside the cribs.

## Why and how

For each period the cribs in one residue may vote for different key indexes. The majority index is kept and the dissenters are the allowed typos. Twenty-two agreements out of twenty-four is the threshold. A key-step slip copies K2: from the slip index onward the key is one step ahead (skipped letter) or one step behind (doubled letter). Autokey conflicts are crib positions whose required key letter disagrees with the earlier ciphertext or plaintext letter. Gromark still uses only digits 0-9, so a crib whose shift lies outside the ten-wide offset arc is an automatic miss; primers are scanned wherever at least 22 cribs could possibly match. The null repeats the periodic majority search on random 97-letter strings and records the best non-crib quadgram of each string.

## Methods

periodic Vigenère/Beaufort/variant Beaufort, periods 1-30, both alphabets, match >= 22/24, one skip or one double key step at each index, periods 2-26, exact 24/24 after the slip, at most 4 free residues, ciphertext and plaintext autokey, primer lengths 1-73, at most 2 recurrence conflicts, Gromark, 100000 primers, offsets 0-25, phases 0-9, match >= 22, non-crib quadgram versus 24 random ciphertexts run through the same periodic rule

## Parameters

```json
{
  "minimum_matches": 22,
  "null_samples": 24,
  "seed": 31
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
  "autokey_by_kind": {
    "ciphertext": 16,
    "plaintext": 265
  },
  "autokey_lengths_with_at_most_2_conflicts": 281,
  "autokey_slip_settings_with_at_most_2_conflicts": 24591,
  "gromark": {
    "kryptos:beaufort": {
      "best_matches": 0,
      "eliminated_at_22": true,
      "match_upper_bound": 13,
      "n_hits_capped": 0,
      "primers_scanned": 0
    },
    "kryptos:varbeaufort": {
      "best_matches": 0,
      "eliminated_at_22": true,
      "match_upper_bound": 13,
      "n_hits_capped": 0,
      "primers_scanned": 0
    },
    "kryptos:vigenere": {
      "best_matches": 0,
      "eliminated_at_22": true,
      "match_upper_bound": 13,
      "n_hits_capped": 0,
      "primers_scanned": 0
    },
    "standard:beaufort": {
      "best_matches": 0,
      "eliminated_at_22": true,
      "match_upper_bound": 16,
      "n_hits_capped": 0,
      "primers_scanned": 0
    },
    "standard:varbeaufort": {
      "best_matches": 0,
      "eliminated_at_22": true,
      "match_upper_bound": 14,
      "n_hits_capped": 0,
      "primers_scanned": 0
    },
    "standard:vigenere": {
      "best_matches": 0,
      "eliminated_at_22": true,
      "match_upper_bound": 14,
      "n_hits_capped": 0,
      "primers_scanned": 0
    }
  },
  "k4_best_beats_null_99": true,
  "null": {
    "maximum": -19.770873241126537,
    "mean": -19.896851113376517,
    "percentile_99": -19.7735449963063,
    "samples": 24,
    "seed": 31
  },
  "periodic_best_noncrib_quadgram": -19.611027494072914,
  "periodic_by_match_count": {
    "23": 12,
    "24": 18
  },
  "periodic_hits": 30,
  "slip_best_beats_null_99": false,
  "slip_best_noncrib_quadgram": -19.961406707763672,
  "slip_best_word_coverage": 0.3711340206185567,
  "slip_exact_hits_with_few_free_residues": 185,
  "solved": false,
  "top_periodic": [
    {
      "alphabet": "standard",
      "family": "beaufort",
      "matches": 24,
      "mismatches": [],
      "n_free": 5,
      "noncrib_quadgram_mean_log2": -19.611027494072914,
      "noncrib_quadgrams": 64,
      "period": 29,
      "trigram_mean_log2": -16.009576652631587,
      "word_coverage": 0.29896907216494845
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 24,
      "mismatches": [],
      "n_free": 5,
      "noncrib_quadgram_mean_log2": -19.787381201982498,
      "noncrib_quadgrams": 64,
      "period": 29,
      "trigram_mean_log2": -16.32510269473686,
      "word_coverage": 0.28865979381443296
    },
    {
      "alphabet": "standard",
      "family": "varbeaufort",
      "matches": 24,
      "mismatches": [],
      "n_free": 5,
      "noncrib_quadgram_mean_log2": -19.787381201982498,
      "noncrib_quadgrams": 64,
      "period": 29,
      "trigram_mean_log2": -16.32510269473686,
      "word_coverage": 0.28865979381443296
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "matches": 24,
      "mismatches": [],
      "n_free": 4,
      "noncrib_quadgram_mean_log2": -19.78961992263794,
      "noncrib_quadgrams": 64,
      "period": 28,
      "trigram_mean_log2": -16.333321715789488,
      "word_coverage": 0.25773195876288657
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 23,
      "mismatches": [
        21
      ],
      "n_free": 3,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "noncrib_quadgrams": 64,
      "period": 26,
      "trigram_mean_log2": -16.009949789473694,
      "word_coverage": 0.30927835051546393
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 24,
      "mismatches": [],
      "n_free": 3,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "noncrib_quadgrams": 64,
      "period": 27,
      "trigram_mean_log2": -15.769226031578956,
      "word_coverage": 0.29896907216494845
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 24,
      "mismatches": [],
      "n_free": 4,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "noncrib_quadgrams": 64,
      "period": 28,
      "trigram_mean_log2": -16.130167936842113,
      "word_coverage": 0.30927835051546393
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 23,
      "mismatches": [
        33
      ],
      "n_free": 7,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "noncrib_quadgrams": 64,
      "period": 30,
      "trigram_mean_log2": -15.603031568421054,
      "word_coverage": 0.32989690721649484
    }
  ],
  "top_slips": [
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 24,
      "mode": "double",
      "n_free": 3,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "slip_at": 28,
      "trigram_mean_log2": -15.745821726315798,
      "word_coverage": 0.31958762886597936
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 24,
      "mode": "double",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "slip_at": 34,
      "trigram_mean_log2": -15.776110210526332,
      "word_coverage": 0.32989690721649484
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 24,
      "mode": "double",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "slip_at": 35,
      "trigram_mean_log2": -15.613756884210542,
      "word_coverage": 0.35051546391752575
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 24,
      "mode": "double",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "slip_at": 36,
      "trigram_mean_log2": -15.613756884210542,
      "word_coverage": 0.35051546391752575
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "matches": 24,
      "mode": "double",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "slip_at": 37,
      "trigram_mean_log2": -15.69790066315791,
      "word_coverage": 0.35051546391752575
    }
  ]
}
```

## Decoded preview

```
No candidate cleared the English solve gate. Top periodic rows are in the JSON scores.
```

## Interpretation

Periodic settings with at least 22/24: 30 (by match count {23: 12, 24: 18}). Best non-crib quadgram -19.611027494072914. Null 99th percentile -19.774. Beats that null: True. That comparison is not a solve: free key letters are filled with index 0, and the English gate still applies. Slip settings that restore 24/24 with at most 4 free residues: 185. Best slip non-crib quadgram -19.961406707763672. Ciphertext-autokey lengths with at most 2 conflicts: 16. Plaintext-autokey lengths with at most 2 conflicts: 265 (a conflict is visible only when both positions are cribs). Gromark match upper bounds: {'standard:vigenere': 14, 'standard:beaufort': 16, 'standard:varbeaufort': 14, 'kryptos:vigenere': 13, 'kryptos:beaufort': 13, 'kryptos:varbeaufort': 13}. Solved flag: False.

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
