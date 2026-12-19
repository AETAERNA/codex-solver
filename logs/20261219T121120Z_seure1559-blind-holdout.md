# seure1559-blind-holdout

- Timestamp (UTC): `20261219T121120Z`
- Target: `seure1559-no5`
- Key source: `data/seure1559/key_frozen.tsv`
- Human review: `pending_human_review`

## Hypothesis

The key frozen from the f041 crib and images 47-52 decodes the unseen images 53-55 of Seure no. 5 into 16th-century French better than shuffled keys.

## Why and how

Images 53-55 were transcribed by a second, blind transcriber and kept unseen until the key was frozen. The frozen key is applied once, strictly one value per code. Null controls permute the frozen values among the codes present on those pages with seed 20261219.

## Methods

strict 1-to-1 homophonic decoding with S018 cancellation, 16th-century French character 5-gram bits per character, word-segmentation coverage cov3 and cov4, 1,000 shuffled-key null controls

## Parameters

```json
{
  "decoding": "strict 1-to-1",
  "n_nulls": 1000,
  "seed": 20261219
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
    "before_working_key": {
      "bpc": 4.151,
      "chars": 1613,
      "cov2": 0.9287,
      "cov3": 0.775,
      "cov4": 0.4923,
      "wsc": -1.9502
    },
    "frozen_key": {
      "bpc": 4.1704,
      "chars": 1557,
      "cov2": 0.9088,
      "cov3": 0.7868,
      "cov4": 0.5498,
      "wsc": -1.8861
    }
  },
  "blind_null_controls": {
    "bpc": {
      "lower_is_better": true,
      "n_nulls": 1000,
      "null_1pct_tail": 4.3047,
      "null_best": 4.0348,
      "null_mean": 5.5271,
      "null_sd": 0.5516,
      "nulls_as_good_or_better": 4,
      "observed": 4.1704,
      "p": 0.005,
      "z": 2.4594
    },
    "cov3": {
      "lower_is_better": false,
      "n_nulls": 1000,
      "null_1pct_tail": 0.7518,
      "null_best": 0.7785,
      "null_mean": 0.6331,
      "null_sd": 0.0587,
      "nulls_as_good_or_better": 0,
      "observed": 0.7868,
      "p": 0.001,
      "z": 2.6167
    },
    "cov4": {
      "lower_is_better": false,
      "n_nulls": 1000,
      "null_1pct_tail": 0.556,
      "null_best": 0.629,
      "null_mean": 0.3434,
      "null_sd": 0.0907,
      "nulls_as_good_or_better": 12,
      "observed": 0.5498,
      "p": 0.013,
      "z": 2.2767
    },
    "wsc": {
      "lower_is_better": false,
      "n_nulls": 1000,
      "null_1pct_tail": -1.6292,
      "null_best": -1.5183,
      "null_mean": -2.3446,
      "null_sd": 0.3091,
      "nulls_as_good_or_better": 72,
      "observed": -1.8861,
      "p": 0.0729,
      "z": 1.4835
    }
  },
  "heldout_inventory": {
    "codes_absent_from_key": 47,
    "lines": 93,
    "occurrences_absent_from_key": 53,
    "tokens": 1394,
    "unique_codes": 150
  },
  "train_f047_f052": {
    "before_working_key": {
      "bpc": 4.155,
      "chars": 3241,
      "cov2": 0.9216,
      "cov3": 0.7717,
      "cov4": 0.4894,
      "wsc": -1.9639
    },
    "frozen_key": {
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
f053.22	sent que iss Z castel
f053.23	ans retournent cte an
f053.24	eue C cins nauires quilz ont faict
f053.25	ze name R D sur son A
f053.26	sa enuo ge une partye de
f053.27	S sod atz que uous aye est cri
f053.28	T quel ont uoit en and
f053.29	A ou Z ie al aolt T
f053.30	uen secs L T par des
f053.31	ou Z ie A lago L tt E
```

## Interpretation

Blind cov3 0.7868 beats all 1,000 nulls (p 0.0010); bpc 4.1704 beats 996 of 1,000 (p 0.0050); cov4 beats 988 of 1,000 (p 0.0130); word score is not significant (p 0.0729). Readable passages on the blind pages give Spanish naval movements and a Genoese loan of 600,000 escudos at 18 per cent. The letter is substantially read, not fully read. Pending human review.

## Citations

- BnF NAF 6638, Gallica ark:/12148/btv1b525105423, images 41 and 47-55.
- Daniel Bourdeau, dbourdeau/cyphersolver, targets/seure1559 (MIT License): transcriptions by Brice Dudout with AI agents, 9 Dec 2026, lead 7045.
- Angus Robinson, decipherment of the seure1558 letters (BnF fr. 3151, nos. 39-44), key family used here.
