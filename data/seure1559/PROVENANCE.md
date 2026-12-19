# Provenance: Michel de Seure 1559, no. 5 (BnF NAF 6638)

## The manuscript

- Bibliothèque nationale de France, Nouvelles acquisitions françaises 6638,
  *Dépêches originales du chevalier de Seure et du Sr de Nicot, ambassadeur de
  France en Portugal* (1559–1561). Gallica: <https://gallica.bnf.fr/ark:/12148/btv1b525105423>.
- The Gallica copy is a 19th-century copy of St Petersburg, National Library of
  Russia, ms. 110 (probably the former Dupuy 475). The copyist redrew the
  cipher signs, and some original signs are split or merged in his hand.
- **No. 5**: Michel de Seure to Henri II, Lisbon, early 1559 (no date in the
  copy). Images 47–55 of the Gallica copy: 4,269 cipher signs (2,875 on images
  47–52, 1,394 on images 53–55), followed by a clear ending on images 56–59.
- **No. 4 crib**: on image 41 (page 29) a cipher block of 262 signs from no. 4
  is followed in the copy by its clear text. That clear text is
  `f041_clear_copied_after_cipher.txt`. It was used only as training evidence.

## Transcription files

The transcriptions, the copied clear text and the earlier working key come
from Daniel Bourdeau's repository **dbourdeau/cyphersolver**, directory
`targets/seure1559/`, released under the MIT License (see below). They were
produced on 9 December 2026 by Brice Dudout with AI agents, as DECODE-style
lead 7045 of that project.

| File | Content |
|---|---|
| `transcription_f041_f047-f052.tsv` | Training transcription: f041 crib block and images 47–52 |
| `transcription_f053-f055_heldout.tsv` | Blind held-out transcription of images 53–55 by a second transcriber |
| `f041_clear_copied_after_cipher.txt` | Clear text copied after the f041 cipher block |
| `key_table_working.tsv` | Earlier working value table (the "before" baseline) |
| `key_frozen.tsv` | Key frozen by this project from f041 + f047–f052 only, before f053–f055 was decoded |
| `lm_fr16.txt` | 16th-century French character n-gram and word model (see below) |

Token conventions in the transcriptions: `S001`–`S118` are neutral codes for
the signs of the seure1558 key; `C_*` are copy classes; `D_n` are numbers;
`L_*` are letter-like or clear groups; `?` marks an illegible sign; `A/B`
marks a doubtful sign with the more probable reading first; `N_*` marks a new
shape seen only by the held-out transcriber.

## Key family

The cipher belongs to the **seure1558** key family: the letters of Seure from
December 1558 (BnF fr. 3151, nos. 39–44) read by **Angus Robinson**. His sign
values were the starting point for the S codes.

## Frozen inputs

| File | SHA-256 |
|---|---|
| `key_frozen.tsv` | `4870add4fa7b2ca52f8dbbea41b820b2fcbd7914f10a96833ebb746d676f8bb6` |
| `transcription_f053-f055_heldout.tsv` | `b3a33806b6e54f3e9bed7072df3cf50d486a52fbdc96dc1b5af9e606a68632bc` |
| `transcription_f041_f047-f052.tsv` | `6052701b567fddd1c96e8ed2c83507559b0c1098d691f0e0a62b81583019f429` |
| `f041_clear_copied_after_cipher.txt` | `10fda923e491443de78097eb1ceda56bcf5f5c192e4ca360030056dfdf71a2c7` |
| `key_table_working.tsv` | `5b61e393a9bd67bc04a4e3b10a952a87d6a8bc60ef9b16dd148f182944d88fd9` |
| `lm_fr16.txt` | `f169fa0f63d7edf488b3d4b06b604e5fbf857aaa9a52e12936cffee7994769d4` |

`python -m src.seure1559 verify` checks the first two.

## Language model

`lm_fr16.txt` was built from readings and decipherments of 16th-century
French letters in dbourdeau/cyphersolver (MIT), excluding every seure1559
file, with the seure1558 readings weighted four times, plus the project's
modern French lexicon `lang/lexicons/fr.json.gz` and a short list of common
16th-century spellings. Words are lower-cased, accents are stripped, and
`v`/`j` are mapped to `u`/`i`. It holds character counts for orders 1–5 and a
word log-probability table. It is stored as plain text (about 1.9 MB) so the
repository needs no binary files and no network access.

Sections: `@n1`–`@n5` list `<gram><TAB><count>`; `@total` is the character
count; `@words` lists `<word><TAB><log probability>`.

## MIT License notice for the dbourdeau/cyphersolver material

```
MIT License

Copyright (c) 2026 Dan Bourdeau

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Manuscript images are from Gallica / Bibliothèque nationale de France and are
not redistributed here; only transcriptions of the signs are included.
