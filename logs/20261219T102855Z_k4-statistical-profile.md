# k4-statistical-profile

- Timestamp (UTC): `20261219T102855Z`
- Target: `K4`
- Key source: `none; the ciphertext is scored as a string`
- Human review: `pending_human_review`

## Hypothesis

K4's 97 ciphertext letters are statistically close to a flat alphabet and are not themselves English.

## Why and how

IoC is Σ f(f−1)/(N(N−1)). Equiprobable letters give 1/26 ≈ 0.0385; English prose is near 0.067. Chi-squared compares the 26 counts with the English frequency table (df = 25). Because several expected counts are below 5 at N = 97, a Monte Carlo tail from multinomial English draws is reported beside SciPy's chi-squared p-value. The trigram score is the mean log2 probability under the Austen model.

## Methods

letter IoC, Shannon entropy, chi-squared vs English, Monte Carlo chi-squared tail, trigram score, crib alignment

## Parameters

```json
{
  "length": 97,
  "monte_carlo_draws": 4000,
  "seed": 4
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
  "chi2_english": 571.0227802354086,
  "chi2_p_value_monte_carlo": 0.00024993751562109475,
  "chi2_p_value_scipy": 1.3341767159863251e-104,
  "crib_letters_matching_ciphertext": 2,
  "distinct_letters": 26,
  "english_ioc_reference": 0.0667,
  "entropy_bits": 4.5547809200742915,
  "ioc": 0.03608247422680412,
  "letter_deficit": {
    "E": 1
  },
  "random_ioc": 0.038461538461538464,
  "transposition_possible": false,
  "trigram_mean_log2": -17.597891400000023,
  "word_coverage": 0.10309278350515463
}
```

## Decoded preview

```
No plaintext is produced. Ciphertext: OBKRUOXOGHULBSOLIFBBWFLRVQQPRNGKSSOTWTQSJQSSEKZZWATJKLUDIAWINFBNYPVTTMZFPKWGDKZXTJCDIGKUHUAUEKCAR
```

## Interpretation

K4 IoC is 0.03608, beside the random baseline 0.03846 and the English reference 0.0667. Chi-squared against English is 571.0 (SciPy p = 1.33e-104, Monte Carlo p = 0.00025). The string uses all 26 letters. Treating the ciphertext as a candidate plaintext matches 2 of 24 crib letters, which is just the two positions where plaintext and ciphertext happen to be the same letter (S and K). This is a profile of the ciphertext, not a decryption.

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
