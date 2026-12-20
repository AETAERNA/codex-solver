# siena-r4796-latent-split-cryptanalysis

- Timestamp (UTC): `20261220T174602Z`
- Target: `Siena-DECODE-R4796`
- Key source: `9 interlinear gloss cribs (7=l, q=a, 6=n, +=o, B3=t, 2=e, x=r, 8o=i, c=o) + SA/Viterbi`
- Human review: `pending_human_review`

## Hypothesis

Siena Concistoro 2308 fasc. 2 no. 7 (DECODE R4796, 363 tokens) is a 15th-century Italian homophonic cipher whose current transcription (no07.tok) stalls due to compound-glyph over-splitting and high-frequency sign conflations; merging over-split compounds (363 -> 339) and running exact 5-gram Viterbi latent 2-way sign-splitting tests whether computation alone can recover readable 15th-century Italian without re-transcribing the login-gated manuscript scan.

## Why and how

First checked for any public archival scan or alternate transcription of ASSi Concistoro 2308 fasc. 2 no. 7 (DECODE R4796 marks images Authentication required and returns a 17.9 KB placeholder PNG). Next validated our exact 5-gram Viterbi latent 2-way sign-splitting C solver on matched 15th-century Sienese positive controls: it boosted the 17.1%-conflated control from 82.47% to 97.99% exact character accuracy (341/348, bpc 2.6468) and rescued the 22.3%-conflated control from 64.66% to 86.78% (bpc 2.8711). Finally ran the identical solver on R4796 Merged-339 and Raw-363 against 10 matched shuffled-ciphertext overfit controls and 1,000 shuffled-key null controls.

## Methods

compound-glyph adjacency audit (363 -> 339), periodic IoC sweep (p=1..20), 15th-century Italian 5-gram LM (540k chars, 402 diplomatic letters), compiled C (-O3) homophonic + null simulated annealing (KL=1.5), exact 5-gram Viterbi latent 2-way sign-splitting (src/siena_hom_solver.c), conflated positive-control validation (k=6 17.1%, k=9 22.3%), 10-trial matched shuffled-ciphertext overfit controls, 1,000-trial shuffled-key null controls

## Parameters

```json
{
  "cribs_locked": {
    "+": "o",
    "2": "e",
    "6": "n",
    "7": "l",
    "8o": "i",
    "B3": "t",
    "c": "o",
    "q": "a",
    "x": "r"
  },
  "iters_per_restart": 60000,
  "kl_weight": 1.5,
  "latent_split_bit_penalties_tested": [
    0.5,
    0.8
  ],
  "latent_split_max_syms": 6,
  "merged_tokens": 339,
  "merged_types": 48,
  "raw_tokens": 363,
  "raw_types": 45,
  "restarts": 35
}
```

## Input hashes

```json
{
  "data/siena_r4796/no07.tok": "d11bcd336cc5f26affe4bf788dfdb2245ca913e24302e900de4312d9d706c6e8"
}
```

## Quantitative scores

```json
{
  "compound_diagnostics": {
    "a_sl_count": 3,
    "c_oo_count": 14,
    "c_oo_fraction": 0.7777777777777778,
    "o_o_count": 3,
    "o_sl_count": 4,
    "oa_sl_fraction": 1.0,
    "oa_sl_total": 7,
    "oo_total": 18,
    "sl_total": 7
  },
  "merged_profile": {
    "ioc": 0.032361,
    "num_tokens": 339,
    "num_types": 48,
    "periodic_ioc_max_p2_p20": 0.038035,
    "periodic_ioc_min_p2_p20": 0.026213
  },
  "positive_controls": {
    "clean_363_homophonic_null": {
      "accuracy": 1.0,
      "bpc": 2.48,
      "exact_tokens": "363/363"
    },
    "conflated_k6_17pct_base_k0": {
      "bpc": 3.6087,
      "edit_accuracy": 0.8247
    },
    "conflated_k6_17pct_latent_split_k6_bp050": {
      "bpc": 2.6453,
      "char_accuracy": 0.9741,
      "exact_chars": "339/348"
    },
    "conflated_k6_17pct_latent_split_k6_bp080": {
      "bpc": 2.6468,
      "char_accuracy": 0.9799,
      "exact_chars": "341/348"
    },
    "conflated_k9_22pct_base_k0": {
      "bpc": 3.8033,
      "edit_accuracy": 0.6466
    },
    "conflated_k9_22pct_latent_split_k6_bp050": {
      "bpc": 2.8711,
      "edit_accuracy": 0.8678
    }
  },
  "r4796_latent_2way_split": {
    "merged_339_k6_bp050": {
      "bpc": 3.31771,
      "cov3": 0.9302,
      "cov4": 0.6246,
      "emitted": 301,
      "null_toks": 38,
      "obj": -3.71592,
      "split_syms": 6,
      "split_toks": 81,
      "splits": [
        "8=i|e",
        "p=t|s",
        "V=t|u",
        "m=n|o",
        "a=e|c",
        "t=s|n"
      ],
      "vs_1000_shuf_key_bpc_z": 9.32,
      "vs_1000_shuf_key_p": 0.001,
      "vs_10_shuf_ct_beats": "10/10",
      "vs_10_shuf_ct_bpc_z": 3.31,
      "vs_10_shuf_ct_obj_z": 3.94
    },
    "merged_339_k6_bp080": {
      "bpc": 3.29899,
      "cov3": 0.901,
      "cov4": 0.5281,
      "emitted": 303,
      "null_toks": 36,
      "obj": -3.75393,
      "split_syms": 6,
      "split_toks": 72,
      "splits": [
        "c_oo=u|s",
        "7#=t|u",
        "V=l|d",
        "f=g|c",
        "a=m|a",
        "6~=s|t"
      ],
      "vs_10_shuf_ct_beats": "10/10",
      "vs_10_shuf_ct_bpc_z": 3.62,
      "vs_10_shuf_ct_obj_z": 3.42
    }
  },
  "r4796_standard_homophonic": {
    "merged_339_bpc": 3.5319,
    "merged_339_shuf_ct_mean_bpc": 3.807,
    "merged_339_shuf_ct_sd_bpc": 0.0542,
    "merged_339_vs_1000_shuf_key_p": 0.001,
    "merged_339_z_vs_10_shuf_ct": 5.07,
    "raw_363_z_vs_10_shuf_ct": 2.96,
    "restart_agreement": 0.559
  },
  "raw_profile": {
    "ioc": 0.034762,
    "num_tokens": 363,
    "num_types": 45
  }
}
```

## Decoded preview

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

## Interpretation

UNSOLVED on no07.tok. While R4796 exhibits a genuine Italian homophonic statistical signal (+5.07 sigma over shuffled ciphertext in standard homophonic SA; +3.94 sigma obj / +3.31 sigma bpc in latent 2-way splitting, beating 10/10 shuffled-ciphertext controls and 1,000/1,000 shuffled-key nulls at p = 0.0010), latent 2-way splitting plateaus at bpc 3.30-3.32 (+0.45 to +0.67 bpc above true Italian controls), produces unstable split assignments across runs, and yields no grammatical 15th-century Italian diplomatic sentences. Computation alone hits an information-theoretic limit on no07.tok; breaking R4796 cleanly requires re-transcribing the authenticated manuscript scan IMG_R4796_I27935_P1.jpg.

## Citations

- DECODE Database Record R4796 (ASSi Concistoro 2308 fasc. 2, no. 7), https://de-crypt.org/decrypt-web/RecordsView/4796
- George Lasry, 'The cipher documents of Concistoro 2308, fasc. 2', 17 Oct 2026 (heading H: No. 7 = R4796, c. 330 symbols, unsolved).
- Daniel Bourdeau, dbourdeau/cyphersolver (MIT License), targets/siena7/transcripts/no07.tok.
