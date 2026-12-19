# seure1559-4sign-disambiguation

- Timestamp (UTC): `20261219T121120Z`
- Target: `seure1559-no5`
- Key source: `data/seure1559/key_frozen.tsv plus contextual choices for four codes`
- Human review: `pending_human_review`

## Hypothesis

Letting only the four merged codes C_tt_gras, C_g, S028 and S111 take their second documented reading, chosen by local context, improves the 16th-century French model score.

## Why and how

The disambiguator was added after the blind test. It branches only on the four documented merged codes and scores each candidate on a window of 24 characters either side within the decoded line.

## Methods

beam search over merged-sign readings, character 5-gram plus word-segmentation window score

## Parameters

```json
{
  "beam_width": 32,
  "context_chars": 24,
  "merged_signs": {
    "C_g": [
      "p",
      "il"
    ],
    "C_tt_gras": [
      "t",
      "le"
    ],
    "S028": [
      "y",
      "t"
    ],
    "S111": [
      "uous",
      "d"
    ]
  },
  "post_hoc": true
}
```

## Input hashes

```json
{
  "data/seure1559/key_frozen.tsv": "4870add4fa7b2ca52f8dbbea41b820b2fcbd7914f10a96833ebb746d676f8bb6",
  "data/seure1559/lm_fr16.txt": "f169fa0f63d7edf488b3d4b06b604e5fbf857aaa9a52e12936cffee7994769d4",
  "data/seure1559/transcription_f053-f055_heldout.tsv": "b3a33806b6e54f3e9bed7072df3cf50d486a52fbdc96dc1b5af9e606a68632bc"
}
```

## Quantitative scores

```json
{
  "blind_f053_f055": {
    "changed_occurrences": {
      "C_g": 2,
      "C_tt_gras": 23,
      "S028": 5,
      "S111": 1
    },
    "changed_total": 31,
    "codes_touched": [
      "C_g",
      "C_tt_gras",
      "S028",
      "S111"
    ],
    "delta": {
      "bpc": -0.213,
      "cov3": 0.0245,
      "cov4": 0.0259,
      "wsc": 0.1182
    },
    "disambiguated": {
      "bpc": 3.9574,
      "chars": 1579,
      "cov2": 0.9253,
      "cov3": 0.8113,
      "cov4": 0.5757,
      "wsc": -1.7679
    },
    "merged_occurrences_surviving": {
      "C_g": 10,
      "C_tt_gras": 47,
      "S028": 13,
      "S111": 3
    },
    "strict": {
      "bpc": 4.1704,
      "chars": 1557,
      "cov2": 0.9088,
      "cov3": 0.7868,
      "cov4": 0.5498,
      "wsc": -1.8861
    }
  },
  "train_f047_f052": {
    "changed_occurrences": {
      "C_g": 8,
      "C_tt_gras": 38,
      "S028": 12,
      "S111": 4
    },
    "changed_total": 62,
    "codes_touched": [
      "C_g",
      "C_tt_gras",
      "S028",
      "S111"
    ],
    "delta": {
      "bpc": -0.1928,
      "cov3": 0.0169,
      "cov4": 0.0264,
      "wsc": 0.1027
    },
    "disambiguated": {
      "bpc": 3.7821,
      "chars": 3273,
      "cov2": 0.9352,
      "cov3": 0.8014,
      "cov4": 0.6043,
      "wsc": -1.6921
    },
    "merged_occurrences_surviving": {
      "C_g": 28,
      "C_tt_gras": 97,
      "S028": 20,
      "S111": 7
    },
    "strict": {
      "bpc": 3.9749,
      "chars": 3239,
      "cov2": 0.9197,
      "cov3": 0.7845,
      "cov4": 0.578,
      "wsc": -1.7949
    }
  }
}
```

## Decoded preview

```
f048.04 strict: mil tou douze cens hom
f048.04 disambiguated: mille ou douze cens hom
```

## Interpretation

Model scores improve on both page ranges, but some choices are wrong on inspection, for example 'mille escuz' at f055.07 and 'uiles' at f050.01. The disambiguated text is a hypothesis per occurrence, not a corrected key. Pending human review.

## Citations

- BnF NAF 6638, Gallica ark:/12148/btv1b525105423, images 41 and 47-55.
- Daniel Bourdeau, dbourdeau/cyphersolver, targets/seure1559 (MIT License): transcriptions by Brice Dudout with AI agents, 9 Dec 2026, lead 7045.
- Angus Robinson, decipherment of the seure1558 letters (BnF fr. 3151, nos. 39-44), key family used here.
