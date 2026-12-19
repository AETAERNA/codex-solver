# k4-transposition-and-composite

- Timestamp (UTC): `20261219T102911Z`
- Target: `K4`
- Key source: `columnar column order, and a periodic key when a substitution stage is present`
- Human review: `pending_human_review`

## Hypothesis

K4 is not a pure transposition, and the crib test is then applied to columnar-plus-periodic composites inside a declared search box.

## Why and how

A pure transposition's ciphertext is a rearrangement of its plaintext, so every confirmed plaintext letter has to occur at least that often in the ciphertext. The 24 crib letters contain three E's (two in EASTNORTHEAST, one in BERLIN). K4 contains two E's, at 0-based indexes 44 and 92. The deficit eliminates every rearrangement: single columnar, double columnar, rail-fence, route ciphers, and the K3 double rotation, at every width. The small exhaustive columnar counts are a software check that the permutation code agrees with that count; they are not the proof. A substitution stage can change E into something else, so columnar-then-periodic and periodic-then-columnar are searched separately. A cell is eliminated only when the backtracking search finishes with zero column orders. 'Consistent' means at least one order and one periodic key reproduce the 24 letters. 'Inconclusive' means the node budget stopped the search before either outcome.

## Methods

letter-inventory obstruction for every pure transposition, exhaustive single columnar widths 2–8, both read directions, exhaustive double columnar sample of width pairs up to 6, Vigenère/Beaufort/variant Beaufort before or after a columnar read, widths 2–10, periods 1–30, both alphabets, top-to-bottom read, node budget 40000

## Parameters

```json
{
  "composite_periods": [
    1,
    30
  ],
  "composite_widths": [
    2,
    10
  ],
  "inventory_deficit": {
    "E": 1
  },
  "node_budget": 40000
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
  "ciphertext_counts_for_those_letters": {
    "A": 4,
    "B": 5,
    "C": 2,
    "E": 2,
    "H": 2,
    "I": 4,
    "K": 8,
    "L": 4,
    "N": 3,
    "O": 5,
    "R": 4,
    "S": 6,
    "T": 6
  },
  "composite_consistent_examples": [
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 2,
      "order": "VT",
      "period": 27,
      "width": 2
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 2,
      "order": "VT",
      "period": 28,
      "width": 2
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 2,
      "order": "VT",
      "period": 29,
      "width": 2
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 3,
      "order": "VT",
      "period": 26,
      "width": 3
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 3,
      "order": "VT",
      "period": 27,
      "width": 3
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 3,
      "order": "VT",
      "period": 28,
      "width": 3
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 3,
      "order": "VT",
      "period": 29,
      "width": 3
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 4,
      "order": "VT",
      "period": 27,
      "width": 4
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 4,
      "order": "VT",
      "period": 28,
      "width": 4
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 4,
      "order": "VT",
      "period": 29,
      "width": 4
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 15,
      "order": "VT",
      "period": 26,
      "width": 5
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 5,
      "order": "VT",
      "period": 27,
      "width": 5
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 5,
      "order": "VT",
      "period": 28,
      "width": 5
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 5,
      "order": "VT",
      "period": 29,
      "width": 5
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 6,
      "order": "VT",
      "period": 27,
      "width": 6
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 6,
      "order": "VT",
      "period": 28,
      "width": 6
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 6,
      "order": "VT",
      "period": 29,
      "width": 6
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 9,
      "order": "VT",
      "period": 26,
      "width": 7
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 7,
      "order": "VT",
      "period": 27,
      "width": 7
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 7,
      "order": "VT",
      "period": 28,
      "width": 7
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 7,
      "order": "VT",
      "period": 29,
      "width": 7
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 17,
      "order": "VT",
      "period": 30,
      "width": 7
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 4010,
      "order": "VT",
      "period": 26,
      "width": 8
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 8,
      "order": "VT",
      "period": 27,
      "width": 8
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 8,
      "order": "VT",
      "period": 28,
      "width": 8
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 8,
      "order": "VT",
      "period": 29,
      "width": 8
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 416,
      "order": "VT",
      "period": 30,
      "width": 8
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 408,
      "order": "VT",
      "period": 25,
      "width": 9
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 51,
      "order": "VT",
      "period": 26,
      "width": 9
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 9,
      "order": "VT",
      "period": 27,
      "width": 9
    }
  ],
  "composite_inconclusive_examples": [
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 40000,
      "order": "VT",
      "period": 16,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 40000,
      "order": "TV",
      "period": 30,
      "width": 9
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 40000,
      "order": "TV",
      "period": 18,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 40000,
      "order": "TV",
      "period": 21,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "vigenere",
      "nodes": 40000,
      "order": "TV",
      "period": 26,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "beaufort",
      "nodes": 40000,
      "order": "VT",
      "period": 16,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "beaufort",
      "nodes": 40000,
      "order": "VT",
      "period": 24,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "beaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 30,
      "width": 9
    },
    {
      "alphabet": "standard",
      "family": "beaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 18,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "beaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 21,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "beaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 26,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "varbeaufort",
      "nodes": 40000,
      "order": "VT",
      "period": 16,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "varbeaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 30,
      "width": 9
    },
    {
      "alphabet": "standard",
      "family": "varbeaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 18,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "varbeaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 21,
      "width": 10
    },
    {
      "alphabet": "standard",
      "family": "varbeaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 26,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "nodes": 40000,
      "order": "VT",
      "period": 16,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "nodes": 40000,
      "order": "VT",
      "period": 24,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "nodes": 40000,
      "order": "VT",
      "period": 30,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "nodes": 40000,
      "order": "TV",
      "period": 18,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "nodes": 40000,
      "order": "TV",
      "period": 21,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "nodes": 40000,
      "order": "TV",
      "period": 26,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "vigenere",
      "nodes": 40000,
      "order": "TV",
      "period": 27,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "nodes": 40000,
      "order": "VT",
      "period": 16,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "nodes": 40000,
      "order": "VT",
      "period": 24,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "nodes": 40000,
      "order": "VT",
      "period": 25,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "nodes": 40000,
      "order": "VT",
      "period": 30,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 30,
      "width": 9
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 18,
      "width": 10
    },
    {
      "alphabet": "kryptos",
      "family": "beaufort",
      "nodes": 40000,
      "order": "TV",
      "period": 21,
      "width": 10
    }
  ],
  "composite_status_counts": {
    "consistent": 294,
    "eliminated": 2907,
    "inconclusive": 39
  },
  "crib_letter_counts": {
    "A": 2,
    "B": 1,
    "C": 2,
    "E": 3,
    "H": 1,
    "I": 1,
    "K": 1,
    "L": 2,
    "N": 2,
    "O": 2,
    "R": 2,
    "S": 2,
    "T": 3
  },
  "deficit": {
    "E": 1
  },
  "double_columnar_hits": {
    "2x2": 0,
    "2x6": 0,
    "3x4": 0,
    "4x4": 0,
    "5x5": 0,
    "6x3": 0,
    "6x6": 0
  },
  "pure_transposition_possible": false,
  "single_columnar_hits_widths_2_to_8": {
    "bottom:w2": {
      "hits": 0,
      "orders": 2
    },
    "bottom:w3": {
      "hits": 0,
      "orders": 6
    },
    "bottom:w4": {
      "hits": 0,
      "orders": 24
    },
    "bottom:w5": {
      "hits": 0,
      "orders": 120
    },
    "bottom:w6": {
      "hits": 0,
      "orders": 720
    },
    "bottom:w7": {
      "hits": 0,
      "orders": 5040
    },
    "bottom:w8": {
      "hits": 0,
      "orders": 40320
    },
    "top:w2": {
      "hits": 0,
      "orders": 2
    },
    "top:w3": {
      "hits": 0,
      "orders": 6
    },
    "top:w4": {
      "hits": 0,
      "orders": 24
    },
    "top:w5": {
      "hits": 0,
      "orders": 120
    },
    "top:w6": {
      "hits": 0,
      "orders": 720
    },
    "top:w7": {
      "hits": 0,
      "orders": 5040
    },
    "top:w8": {
      "hits": 0,
      "orders": 40320
    }
  }
}
```

## Decoded preview

```
Pure transposition produces no candidate: the crib letters are not a submultiset of K4. Composite searches that remain consistent are existence results for a key, not decryptions.
```

## Interpretation

Pure transposition is impossible (deficit {'E': 1}). That includes the entire single- and double-columnar families and the K3 route. Composite search status counts: {'eliminated': 2907, 'consistent': 294, 'inconclusive': 39}. A consistent composite cell is not a solution of K4; the unknown letters are still free to be non-English, and this sweep does not claim the artist used any of these widths. Inconclusive cells are not eliminations and are not evidence.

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
