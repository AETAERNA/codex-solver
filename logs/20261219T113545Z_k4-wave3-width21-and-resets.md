# k4-wave3-width21-and-resets

- Timestamp (UTC): `20261219T113545Z`
- Target: `K4`
- Key source: `none for the bigram count; periodic keys that restart at W or at copper rows`
- Human review: `pending_human_review`

## Hypothesis

Bean's width-21 vertical-bigram pile-up is real, and W-delimited or panel-row key resets still do not read the cribs exactly.

## Why and how

K4 written in rows of 21 has four full rows and a 13-letter tail, which makes 76 vertical pairs. A repeated type is a two-letter column pair that occurs at least twice. The Monte Carlo shuffles these 97 letters and rebuilds the grid. The W positions are the five capitals W. The spans between them are the segment lengths. A reset cipher starts its key phase at 0 at each span, or refuses to advance the key on W the way K2 refuses to advance on '?'. Copper rows start at indexes 0, 4, 35 and 66.

## Methods

width-21 vertical bigrams, 8000 random permutations, key phase restarts on the six W-delimited spans, key does not advance on W, key phase restarts on the 4+31+31+31 copper rows, routes at widths 7 and 21 (column, boustrophedon, spiral) and the 31 copper columns, keyed columnar width 7, every order; width 21 budgeted backtrack, 20000 nodes, AMSCO chunk counts 5-7, both phases, every chunk order, Myszkowski widths 5-7, every ordered set partition, descending triangle width 7, every column order; ascending triangle, budgeted backtrack, each of those composed with standard and KRYPTOS Vigenère and Beaufort, periods 1-26, both orders, two random 97-letter nulls through the same box except Myszkowski and width-21 search

## Parameters

```json
{
  "draws": 8000,
  "seed": 21,
  "width": 21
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
  "ascending_triangle_columns": 13,
  "best_fully_determined": null,
  "fully_determined_plaintexts": 0,
  "min_free_residues_among_real_hits": 1,
  "null_without_myszkowski_or_width21": [
    {
      "consistent": 4194,
      "eliminated": 4541907,
      "fully_determined": 0,
      "min_free": 3,
      "vacuous": 0
    },
    {
      "consistent": 3598,
      "eliminated": 4542504,
      "fully_determined": 0,
      "min_free": 1,
      "vacuous": 0
    }
  ],
  "panel_row_starts": [
    0,
    4,
    35,
    66
  ],
  "repeated_bigrams": {
    "AZ": 2,
    "BS": 2,
    "IT": 2,
    "KK": 2,
    "LS": 2,
    "LW": 2,
    "PK": 2,
    "QZ": 2,
    "SN": 2,
    "WA": 2,
    "ZT": 2
  },
  "reset_exact_24": 0,
  "reset_hits_at_least_22": 0,
  "segment_lengths": [
    20,
    15,
    11,
    9,
    15,
    22
  ],
  "skip_w": [
    {
      "alphabet": "standard",
      "family": "vigenere",
      "n_free": 1,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 25,
      "preview": "MDMLSEXPGVANRHIBUOOBVEASTNORTHEASTOHCZSIYKIENXZY",
      "trigram_mean_log2": -15.824865000000017,
      "word_coverage": 0.28865979381443296
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "preview": "QDEPKOYCMJKAVIAUVFBBVEASTNORTHEASTCZYVGHDGEBRKZZ",
      "trigram_mean_log2": -16.276476168421063,
      "word_coverage": 0.26804123711340205
    },
    {
      "alphabet": "standard",
      "family": "beaufort",
      "n_free": 1,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 25,
      "preview": "QFADQWNXUHIVFJSDCOQTNEASTNORTHEASTMVGJQOSQWSPHVK",
      "trigram_mean_log2": -15.933476389473693,
      "word_coverage": 0.2268041237113402
    },
    {
      "alphabet": "standard",
      "family": "beaufort",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "preview": "SJKTQWOAWZMQFWWIJPZZNEASTNORTHEASTAJKNQJXYSBNKBB",
      "trigram_mean_log2": -16.622004400000012,
      "word_coverage": 0.1958762886597938
    },
    {
      "alphabet": "standard",
      "family": "varbeaufort",
      "n_free": 1,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 25,
      "preview": "MDMLSEXPGVANRHIBUOOBVEASTNORTHEASTOHCZSIYKIENXZY",
      "trigram_mean_log2": -15.824865000000017,
      "word_coverage": 0.28865979381443296
    },
    {
      "alphabet": "standard",
      "family": "varbeaufort",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "preview": "QDEPKOYCMJKAVIAUVFBBVEASTNORTHEASTCZYVGHDGEBRKZZ",
      "trigram_mean_log2": -16.276476168421063,
      "word_coverage": 0.26804123711340205
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "n_free": 1,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 25,
      "preview": "JSPVNFXPGPTIPLQBAOHBVEASTNORTHEASTONSGMRRCWXTSZX",
      "trigram_mean_log2": -16.113051968421065,
      "word_coverage": 0.30927835051546393
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "preview": "PEUZYOVQVFJYWWWDUFBBVEASTNORTHEASTQGUYILOEXZLKZZ",
      "trigram_mean_log2": -16.74166162105265,
      "word_coverage": 0.21649484536082475
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "n_free": 1,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 25,
      "preview": "QVOSPYHOGGMGOGMDROTMKEASTNORTHEASTUWJCDAPPUDSFRX",
      "trigram_mean_log2": -15.827932463157905,
      "word_coverage": 0.23711340206185566
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.78961992263794,
      "period": 26,
      "preview": "ZWAWFAFVKJMYIUEKWHMMKEASTNORTHEASTVCAKNGAADERKRR",
      "trigram_mean_log2": -16.459121578947386,
      "word_coverage": 0.23711340206185566
    },
    {
      "alphabet": "kryptos",
      "family": "varbeaufort",
      "n_free": 1,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 25,
      "preview": "JSPVNFXPGPTIPLQBAOHBVEASTNORTHEASTONSGMRRCWXTSZX",
      "trigram_mean_log2": -16.113051968421065,
      "word_coverage": 0.30927835051546393
    },
    {
      "alphabet": "kryptos",
      "family": "varbeaufort",
      "n_free": 2,
      "noncrib_quadgram_mean_log2": -19.961406707763672,
      "period": 26,
      "preview": "PEUZYOVQVFJYWWWDUFBBVEASTNORTHEASTQGUYILOEXZLKZZ",
      "trigram_mean_log2": -16.74166162105265,
      "word_coverage": 0.21649484536082475
    }
  ],
  "skip_w_exact_24": 12,
  "solved": false,
  "transposition_by_family": {
    "amsco-w5-pair": {
      "consistent": 2,
      "eliminated": 24958,
      "inconclusive": 0,
      "vacuous": 0
    },
    "amsco-w5-single": {
      "consistent": 36,
      "eliminated": 24924,
      "inconclusive": 0,
      "vacuous": 0
    },
    "amsco-w6-pair": {
      "consistent": 162,
      "eliminated": 149598,
      "inconclusive": 0,
      "vacuous": 0
    },
    "amsco-w6-single": {
      "consistent": 110,
      "eliminated": 149650,
      "inconclusive": 0,
      "vacuous": 0
    },
    "amsco-w7-pair": {
      "consistent": 481,
      "eliminated": 1047839,
      "inconclusive": 0,
      "vacuous": 0
    },
    "amsco-w7-single": {
      "consistent": 628,
      "eliminated": 1047692,
      "inconclusive": 0,
      "vacuous": 0
    },
    "boustrophedon-w21": {
      "consistent": 1,
      "eliminated": 207,
      "inconclusive": 0,
      "vacuous": 0
    },
    "boustrophedon-w7": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-keyed-w21": {
      "consistent": 24,
      "eliminated": 41,
      "inconclusive": 143,
      "vacuous": 0
    },
    "columnar-keyed-w7": {
      "consistent": 1620,
      "eliminated": 1046700,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-route-w21-ltr-down": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-route-w21-ltr-up": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-route-w21-rtl-down": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-route-w21-rtl-up": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-route-w7-ltr-down": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-route-w7-ltr-up": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-route-w7-rtl-down": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "columnar-route-w7-rtl-up": {
      "consistent": 1,
      "eliminated": 207,
      "inconclusive": 0,
      "vacuous": 0
    },
    "myszkowski-w5": {
      "consistent": 74,
      "eliminated": 112454,
      "inconclusive": 0,
      "vacuous": 0
    },
    "myszkowski-w6": {
      "consistent": 451,
      "eliminated": 973613,
      "inconclusive": 0,
      "vacuous": 0
    },
    "myszkowski-w7": {
      "consistent": 8062,
      "eliminated": 9828882,
      "inconclusive": 0,
      "vacuous": 0
    },
    "panel-columns-ltr": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "panel-columns-ltr-up": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "panel-columns-rtl": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "panel-columns-rtl-up": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "spiral-w21": {
      "consistent": 1,
      "eliminated": 207,
      "inconclusive": 0,
      "vacuous": 0
    },
    "spiral-w7": {
      "consistent": 0,
      "eliminated": 208,
      "inconclusive": 0,
      "vacuous": 0
    },
    "triangle-ascending": {
      "consistent": 18,
      "eliminated": 76,
      "inconclusive": 114
    },
    "triangle-descending-w7": {
      "consistent": 876,
      "eliminated": 1047444,
      "inconclusive": 0,
      "vacuous": 0
    }
  },
  "transposition_counts": {
    "consistent": 12547,
    "eliminated": 15457196,
    "inconclusive": 257,
    "vacuous": 0
  },
  "vertical_bigrams": {
    "draws": 8000,
    "exceedances": 1,
    "n_bigrams": 76,
    "n_repeated_types": 11,
    "n_types": 65,
    "p_value": 0.00024996875390576176,
    "seed": 21,
    "width": 21
  },
  "w_positions_0based": [
    20,
    36,
    48,
    58,
    74
  ],
  "width21_inconclusive_count": 143
}
```

## Decoded preview

```
Width 21: 11 repeated vertical-bigram types out of 76 pairs, Monte Carlo p = 0.00025.
```

## Interpretation

Observed repeated types: 11 / 76. Monte Carlo p-value 0.00025 on 8000 shuffles (1 were at least as large). Segment lengths: [20, 15, 11, 9, 15, 22]. Reset settings with at least 22/24: 0, exact 24/24: 0. Skip-on-W exact 24/24: 12. Transposition cells: {'eliminated': 15457196, 'consistent': 12547, 'vacuous': 0, 'inconclusive': 257}. Fully determined plaintexts: 0. Fewest free residues on a real (non-vacuous) hit: 1. Width-21 searches still open: 143. Solved flag: False.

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
- Richard Bean, historical cryptology work including HistoCrypt 2021, on Kryptos transposition statistics and the unchecked hand encipherment of K4.
