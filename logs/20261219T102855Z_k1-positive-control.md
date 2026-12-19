# k1-positive-control

- Timestamp (UTC): `20261219T102855Z`
- Target: `K1`
- Key source: `KRYPTOS alphabet; keyword PALIMPSEST`
- Human review: `pending_human_review`

## Hypothesis

K1 is the KRYPTOS-alphabet Vigenère cipher keyed by PALIMPSEST.

## Why and how

Question marks do not occur. Encryption is index(C) = index(P) + index(K) in KRYPTOSABCDEFGHIJLMNQUVWXZ, and decryption subtracts. The stored plaintext is the published reading, including the intentional IQLUSION spelling.

## Methods

keyed Vigenère, English trigram score, letter IoC and chi-squared

## Parameters

```json
{
  "match": true,
  "roundtrip": true
}
```

## Input hashes

```json
{
  "data/english_model.json": "ae55603dd4720bc6f28c57a2ccf35e7a1a8fcc938aefbe74c1fbea87d241a5c4",
  "data/kryptos.json": "50a3f7dbea567400c00d6fb4d725bb2af3f40a00280856c067b05f38fe75c44f",
  "data/manifest.json": "e8d1183703ca099e10c780ec8a1454c388427b60803db58f3a7843c0369bd673"
}
```

## Quantitative scores

```json
{
  "alternate_route_matches": null,
  "chi2_english": 34.771698604770584,
  "chi2_p_value_scipy": 0.09241560889854769,
  "entropy_bits": 3.85086168011773,
  "exact_plaintext_match": true,
  "ioc": 0.06502816180235535,
  "n_dictionary_words": 13,
  "roundtrip": true,
  "trigram_mean_log2": -11.069894967213111,
  "word_coverage": 0.6984126984126984
}
```

## Decoded preview

```
BETWEENSUBTLESHADINGANDTHEABSENCEOFLIGHTLIESTHENUANCEOFIQLUSION
```

## Interpretation

Positive control passed.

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
