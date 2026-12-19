# k4-wave2-running-key

- Timestamp (UTC): `20261219T104208Z`
- Target: `K4`
- Key source: `exact keystream implied by the cribs; then K1–K3 plaintexts and ciphertexts, forward and reversed`
- Human review: `pending_human_review`

## Hypothesis

The key letters demanded by the two crib spans are not English, and they are not a shift of K1–K3.

## Why and how

On a contiguous crib the running-key letters are not a search. Each confirmed plaintext letter and the ciphertext letter under it fix one key letter in the chosen tableau. The two spans are 13 and 11 letters. They are scored as English and compared with K1, whose trigram mean is about -11. The same required letters are then slid across K1–K3, forward and reversed, with and without repeating the text. A total hit would decrypt K4 with that running key and face the same solve gate.

## Methods

K = C-P, C+P, or P-C in the standard or KRYPTOS alphabet, trigram, dictionary segmentation, and IoC on each exact fragment, alignment search over solved sections

## Parameters

```json
{
  "spans": [
    "[21:34]",
    "[63:74]"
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
  "alignments": {
    "kryptos:beaufort": {
      "best_crib_matches": 5,
      "crib_total": 24,
      "offset": 128,
      "reversed": true,
      "solved": false,
      "source": "K2-plain-corrected",
      "wrap": false
    },
    "kryptos:varbeaufort": {
      "best_crib_matches": 5,
      "crib_total": 24,
      "offset": 151,
      "reversed": true,
      "solved": false,
      "source": "K3-plain",
      "wrap": false
    },
    "kryptos:vigenere": {
      "best_crib_matches": 6,
      "crib_total": 24,
      "offset": 91,
      "reversed": true,
      "solved": false,
      "source": "K3-plain",
      "wrap": false
    },
    "standard:beaufort": {
      "best_crib_matches": 6,
      "crib_total": 24,
      "offset": 164,
      "reversed": false,
      "solved": false,
      "source": "K2-cipher-corrected",
      "wrap": false
    },
    "standard:varbeaufort": {
      "best_crib_matches": 4,
      "crib_total": 24,
      "offset": 53,
      "reversed": false,
      "solved": false,
      "source": "K1-plain",
      "wrap": true
    },
    "standard:vigenere": {
      "best_crib_matches": 6,
      "crib_total": 24,
      "offset": 242,
      "reversed": true,
      "solved": false,
      "source": "K2-cipher-corrected",
      "wrap": false
    }
  },
  "fragments": {
    "kryptos:beaufort": {
      "berlin_ioc": 0.03636363636363636,
      "berlin_trigram_mean_log2": -18.79720111111111,
      "berlin_words": [],
      "berlinclock": "RGTGNWRJLFK",
      "east_ioc": 0.05128205128205128,
      "east_trigram_mean_log2": -18.31043145454546,
      "east_words": [
        "to"
      ],
      "eastnortheast": "WXAKGZTOAXAFD"
    },
    "kryptos:varbeaufort": {
      "berlin_ioc": 0.01818181818181818,
      "berlin_trigram_mean_log2": -17.623712888888893,
      "berlin_words": [],
      "berlinclock": "ICXUEILMNSK",
      "east_ioc": 0.05128205128205128,
      "east_trigram_mean_log2": -18.40134054545455,
      "east_words": [],
      "eastnortheast": "ZJOBZEXPUXAKX"
    },
    "kryptos:vigenere": {
      "berlin_ioc": 0.01818181818181818,
      "berlin_trigram_mean_log2": -16.723347555555556,
      "berlin_words": [],
      "berlinclock": "ELYOIECBAQK",
      "east_ioc": 0.05128205128205128,
      "east_trigram_mean_log2": -17.044767181818184,
      "east_words": [
        "mr"
      ],
      "eastnortheast": "RDUMRIYWOYNKY"
    },
    "standard:beaufort": {
      "berlin_ioc": 0.07272727272727272,
      "berlin_trigram_mean_log2": -17.902773444444446,
      "berlin_words": [
        "go"
      ],
      "berlinclock": "OCGGBGOKTRU",
      "east_ioc": 0.10256410256410256,
      "east_trigram_mean_log2": -17.950959,
      "east_words": [
        "de"
      ],
      "eastnortheast": "JLJODEGKUKKKL"
    },
    "standard:varbeaufort": {
      "berlin_ioc": 0.01818181818181818,
      "berlin_trigram_mean_log2": -19.149415,
      "berlin_words": [],
      "berlinclock": "OGCQPUQMJNA",
      "east_ioc": 0.0641025641025641,
      "east_trigram_mean_log2": -18.545428090909095,
      "east_words": [
        "by"
      ],
      "eastnortheast": "ZPBYXYCCUYQAB"
    },
    "standard:vigenere": {
      "berlin_ioc": 0.01818181818181818,
      "berlin_trigram_mean_log2": -17.401874111111113,
      "berlin_words": [
        "or"
      ],
      "berlinclock": "MUYKLGKORNA",
      "east_ioc": 0.0641025641025641,
      "east_trigram_mean_log2": -18.364927909090913,
      "east_words": [],
      "eastnortheast": "BLZCDCYYGCKAZ"
    }
  },
  "solved": false
}
```

## Decoded preview

```
standard:vigenere: BLZCDCYYGCKAZ | MUYKLGKORNA
standard:beaufort: JLJODEGKUKKKL | OCGGBGOKTRU
standard:varbeaufort: ZPBYXYCCUYQAB | OGCQPUQMJNA
kryptos:vigenere: RDUMRIYWOYNKY | ELYOIECBAQK
kryptos:beaufort: WXAKGZTOAXAFD | RGTGNWRJLFK
kryptos:varbeaufort: ZJOBZEXPUXAKX | ICXUEILMNSK
```

## Interpretation

The six exact keystream pairs are in the preview. None is a solve unless solved is true. Solved flag: False.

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
