# k4-wave2-progressive-key

- Timestamp (UTC): `20261219T104207Z`
- Target: `K4`
- Key source: `base key plus a fixed step delta in 1..25, either every letter or every period repeat`
- Human review: `pending_human_review`

## Hypothesis

No progressive-key Vigenère, Beaufort, or variant Beaufort carries the 24 cribs.

## Why and how

A per-character progressive key is fixed by one crib and a delta: every later crib either agrees or kills that delta. A per-period progressive key allows a different base letter on each residue, but the same residue must agree after the delta steps are removed. Both checks are exhaustive inside deltas 1..25 and periods 1..30. Delta 0 is ordinary Vigenère and was already tested.

## Methods

per-character: K_i = base + i*delta, per-period: K_i = base[i mod p] + (i // p)*delta, periods 1-30, both alphabets and three families

## Parameters

```json
{
  "deltas": [
    1,
    25
  ],
  "periods": [
    1,
    30
  ]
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
  "models": {
    "kryptos:beaufort": {
      "per_character_details": [],
      "per_character_survivors": 0,
      "per_period_cells": 750,
      "per_period_eliminated": 674,
      "per_period_survivor_count": 76
    },
    "kryptos:varbeaufort": {
      "per_character_details": [],
      "per_character_survivors": 0,
      "per_period_cells": 750,
      "per_period_eliminated": 674,
      "per_period_survivor_count": 76
    },
    "kryptos:vigenere": {
      "per_character_details": [],
      "per_character_survivors": 0,
      "per_period_cells": 750,
      "per_period_eliminated": 674,
      "per_period_survivor_count": 76
    },
    "standard:beaufort": {
      "per_character_details": [],
      "per_character_survivors": 0,
      "per_period_cells": 750,
      "per_period_eliminated": 674,
      "per_period_survivor_count": 76
    },
    "standard:varbeaufort": {
      "per_character_details": [],
      "per_character_survivors": 0,
      "per_period_cells": 750,
      "per_period_eliminated": 674,
      "per_period_survivor_count": 76
    },
    "standard:vigenere": {
      "per_character_details": [],
      "per_character_survivors": 0,
      "per_period_cells": 750,
      "per_period_eliminated": 674,
      "per_period_survivor_count": 76
    }
  },
  "solved": false
}
```

## Decoded preview

```
Per-character survivors, if any, are fully determined plaintexts and are scored in the JSON.
```

## Interpretation

Per-character counts are the number of deltas, out of 25, that decrypt every crib. Per-period counts are eliminated cells out of 750 (30 periods × 25 deltas) per model. Solved flag: False.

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
