# Edition: Michel de Seure to Henri II, Lisbon, early 1559 (BnF NAF 6638, no. 5)

## Executive summary

No. 5 is a homophonic French diplomatic cipher with nomenclator codes,
4,269 signs on images 47–55 of the 19th-century Gallica copy. The earlier
contributor status was "attempted, open (not read)": isolated words were
visible, but no sentence was read.

This repository reconstructs a key from the f041 crib (a cipher block of no. 4
followed in the copy by its clear text) and from images 47–52. The key was
frozen before images 53–55 were decoded. On those blind pages the strict
1-to-1 decoding beats 1,000 shuffled-key controls on 3+ letter word coverage
(0 of 1,000 nulls as good or better) and on character 5-gram bits per
character (4 of 1,000). The readable passages describe a plan for a raid on
the Peru silver fleet through the Caribbean and Panama (f047–f052), and
Spanish naval preparations plus a Genoese loan of 600,000 escudos at 18 per
cent (f053–f055).

**Status: substantially read, not fully read, pending human review.** About
15 per cent of the decoded letters remain locally noisy under strict lookup.
The 4-sign contextual disambiguator improves the language-model scores, but it
also makes some wrong choices, listed below. No contemporary decipherment of
no. 5 has been compared with this reading.

Reproduce everything offline:

```bash
python -m src.seure1559 verify
python -m src.seure1559 crib
python -m src.seure1559 decode train
python -m src.seure1559 decode blind --disambiguate
python -m src.seure1559 evaluate
python -m pytest
```

## Provenance and hashes

See [`data/seure1559/PROVENANCE.md`](../data/seure1559/PROVENANCE.md) for the
manuscript, the MIT-licensed transcription source (Daniel Bourdeau,
dbourdeau/cyphersolver; work by Brice Dudout, lead 7045) and the seure1558 key
family read by Angus Robinson.

| File | SHA-256 | Check |
|---|---|---|
| `data/seure1559/key_frozen.tsv` | `4870add4fa7b2ca52f8dbbea41b820b2fcbd7914f10a96833ebb746d676f8bb6` | matches |
| `data/seure1559/transcription_f053-f055_heldout.tsv` | `b3a33806b6e54f3e9bed7072df3cf50d486a52fbdc96dc1b5af9e606a68632bc` | matches |
| `data/seure1559/lm_fr16.txt` | `f169fa0f63d7edf488b3d4b06b604e5fbf857aaa9a52e12936cffee7994769d4` | recorded |

## Method

1. **Crib alignment.** The 262-sign f041 block was aligned sign by sign with
   the clear text copied after it. This exposed errors in the working table:
   several frequent copyist signs had been collapsed to `e` or `s` where
   they read `g`, `b`, `pour` or `nauires`, and `S018` is Robinson's
   cancellation triangle, not a null.
2. **Key repair on f047–f052.** Values were corrected from repeated contexts
   and from Robinson's seure1558 values, then checked with the 16th-century
   French model. Examples: `S027 = s`, `S054 = o`, `S055 = S057 = et`,
   `C_C3 = C_eps = g`, `C_A = pour`, `C_alpha = b`, `C_p = c`,
   `C_pbarre = f`, `C_zz = p`, `C_eta = z`, `L_tas = nauires`.
3. **Freeze.** `key_frozen.tsv` was written and hashed while f053–f055 was
   still unseen.
4. **Blind test.** f053–f055 was decoded once with the frozen key, strict
   1-to-1, and compared with 1,000 shuffled-key controls (seed 20261219). Each
   control permutes the frozen values among the codes that occur on f053–f055.
5. **Disambiguator, afterwards.** The 4-sign contextual disambiguator was
   added after the blind test. Its numbers are reported separately and are
   not part of the blind result.

### Two readings, kept apart

- **Strict 1-to-1.** Each code is looked up once in the frozen key. `S018`
  cancels the preceding emitted sign. Codes absent from the key emit nothing.
- **4-sign contextual disambiguation.** Same lookup, except four codes that the
  copyist or transcriber merged may take a second documented reading:
  `C_tt_gras` ∈ {t, le}, `C_g` ∈ {p, il}, `S028` ∈ {y, t},
  `S111` ∈ {uous, d}. A beam search (width 32) chooses per occurrence from a
  local window of the decoded line, scored by character 5-gram
  log-probability plus word-segmentation score. No other code is changed.

## Metrics

Scores are computed on each page range joined into one letter stream.
`bpc` = character 5-gram bits per character (lower is better). `wsc` = word
segmentation score per character (higher is better). `cov3` / `cov4` = share
of characters covered by dictionary words of at least 3 / 4 letters.

### Strict 1-to-1: before (working table) vs after (frozen key)

| Pages | Key | chars | bpc | wsc | cov3 | cov4 |
|---|---|---|---|---|---|---|
| f047–f052 (training) | working table | 3241 | 4.1550 | −1.9639 | 0.7717 | 0.4894 |
| f047–f052 (training) | frozen key | 3239 | 3.9749 | −1.7949 | 0.7845 | 0.5780 |
| f053–f055 (blind) | working table | 1613 | 4.1510 | −1.9502 | 0.7750 | 0.4923 |
| f053–f055 (blind) | frozen key | 1557 | 4.1704 | −1.8861 | 0.7868 | 0.5498 |

On the blind pages the frozen key improves `cov3`, `cov4` and `wsc`, but its
`bpc` (4.1704) is slightly worse than the working table's (4.1510). The frozen
key emits fewer characters there (1557 vs 1613).

### Strict 1-to-1 blind test vs 1,000 shuffled-key nulls (seed 20261219)

| Metric | Observed | Null mean (sd) | Null 1% tail | Best null | Nulls as good or better | p | z |
|---|---|---|---|---|---|---|---|
| cov3 | 0.7868 | 0.6331 (0.0587) | 0.7518 | 0.7785 | 0 / 1000 | 0.0010 | +2.62 |
| bpc | 4.1704 | 5.5271 (0.5516) | 4.3047 | 4.0348 | 4 / 1000 | 0.0050 | +2.46 |
| cov4 | 0.5498 | 0.3434 (0.0907) | 0.5560 | 0.6290 | 12 / 1000 | 0.0130 | +2.28 |
| wsc | −1.8861 | −2.3446 (0.3091) | −1.6292 | −1.5183 | 72 / 1000 | 0.0729 | +1.48 |

p = (nulls as good or better + 1) / 1001. The word-score metric alone is not
significant at 0.05.

### 4-sign contextual disambiguator (post hoc, not part of the blind test)

| Pages | Reading | chars | bpc | wsc | cov3 | cov4 |
|---|---|---|---|---|---|---|
| f047–f052 | strict 1-to-1 | 3239 | 3.9749 | −1.7949 | 0.7845 | 0.5780 |
| f047–f052 | 4-sign disambiguated | 3273 | 3.7821 | −1.6921 | 0.8014 | 0.6043 |
| f053–f055 | strict 1-to-1 | 1557 | 4.1704 | −1.8861 | 0.7868 | 0.5498 |
| f053–f055 | 4-sign disambiguated | 1579 | 3.9574 | −1.7679 | 0.8113 | 0.5757 |

Occurrences changed: f047–f052, 62 of 152 surviving merged-sign occurrences
(`C_tt_gras` 38, `S028` 12, `C_g` 8, `S111` 4). f053–f055, 31 of 73
(`C_tt_gras` 23, `S028` 5, `C_g` 2, `S111` 1). Only those four codes were
touched.

The language-model gain is real but does not mean every choice is right.
Good choices include `mil tou douze cens` → `mille ou douze cens` (f048.04),
`ou P Z pourront` → `ou ilz pourront` (f048.06), `seuil T` → `seuille`
(f048.18), `gran Y` → `grant` (f049.08), `flote des euil T` → `flote de
seuille` (f050.18) and `el test deca` → `elle est deca` (f053.18). Wrong or
doubtful choices include `cens mil T escuz` → `cens mille escuz` (f055.07,
where `mil` is expected), `U pes et baste aulx` → `uiles et ...` (f050.01,
where `chalupes` is expected), `que uous aye est cri T` → `que date est cri`
(f053.27) and `ua si mil T` → `ua si mille` (f053.06). Treat the
disambiguated text as a hypothesis about each occurrence, not as a corrected
key.

## Reading conventions

- The French text below is a **normalized reading**: word boundaries and
  missing letters are restored where the decoded stream supports them, in
  16th-century spelling with `u` for `v`.
- `[?]` marks letters or words that the decode does not support, including
  every code absent from the frozen key.
- `{t/le}`, `{p/il}`, `{y/t}`, `{uous/d}` mark places where the 4-sign
  disambiguator chose the second reading. The strict reading is the first
  option.
- The appendix gives the unmodified machine output line by line.

## f047–f052: the Caribbean and Panama plan against the Peru fleet

### f047

Strict machine output, f047.18–f047.30:

```
de porto rico et caus L T / des an domingo qui U mai / nte nent ferme de cur /
S de tee eadem S par faictz / la ou P N neur ouer ont G / uiere S de resistance /
et si feront ung bon but / en et sans sos guieres E / ler la tirent or O /
is tau nombre de dios O / U C Z tro E eront as eu / rement tout largent qui ser /
auenu ce A ne du A
```

Normalized reading:

> … de Porto Rico et ceulx de San Domingo … [?] guieres de resistance, et si
> feront ung bon butin … [?] Nombre de Dios ou [il]z troueront asseurement
> tout l'argent qui sera uenu …

English:

> … of Puerto Rico and those of Santo Domingo … [?] little resistance, and
> they will make a good haul … [?] Nombre de Dios, where they will certainly
> find all the silver that will have arrived …

f047.01–f047.17 is mostly unreadable in this decode: `[?]`. A few words show
through, such as `douze bons nauires` (f047.11, "twelve good ships").

### f048

Strict machine output, f048.01–f048.09:

```
C tendre la uenu D de / la E lot E F deca et en / ung be soon G auecques /
mil tou douze cens hom / es trauerser iusques / span ame ou P Z pourront ou /
L tre T bien quilz S trou / eront sr R rendre / toute ce flote ou
```

Normalized reading:

> … actendre la uenue de la flote deca, et en ung besoing auecques mil {t/le} ou
> douze cens homes trauerser iusques a Panama ou {p/il}z pourront … [?]
> surprendre toute ceste flote …

English:

> … wait for the arrival of the fleet on this side, and if need be, with a
> thousand or twelve hundred men, cross over as far as Panama, where they
> could … [?] surprise this whole fleet …

f048.10–f048.31, normalized where readable:

> … iusques en septembre, et apres … pourront [?] demeurer quelque temps,
> actendant la flote qui s'appreste a Seuille {t/le} maintenant … iusques a la
> coste de Honduras … [?] la Vere Crue [Veracruz] … ou … la flote qui …
> maintenant traictera la Neufue Espaigne, et defferoient un[g] …

English:

> … until September, and afterwards … could [?] stay some time, waiting for
> the fleet that is being prepared at Seville now … as far as the coast of
> Honduras … [?] Veracruz … or … the fleet that … now will trade with New
> Spain, and they would destroy a …

### f049

> … la fortification que l'on y faict [?] … grand {y/t} seruice … [?] le gain
> … [?] San Domingo et Nombre de Dios et autres endroictz, et le dommage qu'ilz
> feroient a uostre ennemy … [?] nauire pour y traicter [?] … Panama. Cela se
> faict sans danger, car [l'enne]my n'est [?] … habitans de la de petite
> resistance … ce qu'ilz pourroient mener, forces chal-

English:

> … the fortification that is being built there [?] … great service … [?] the
> gain … [?] Santo Domingo and Nombre de Dios and other places, and the damage
> they would do to your enemy … [?] ship to trade [?] … Panama. This is done
> without danger, for the enemy is not [?] … the inhabitants there are of
> little resistance … what they could bring, forces of shal-

### f050

> -upes et basteaulx [?] … par la riuiere de Chagre qui uient [?] pres du
> Nombre de Dios, laquelle [?] … quatre lieues … desquelz {p/il}z [?] se
> seruiroient au retour pour [?] leur {t/le} butin et ce qu'ilz auroient [?] …
> nauires … [?] la flote de Seuille {t/le} qui [ar]riuera … et demeurer la
> quelque temps auecques [?] gardes … [?] tous [?] nauires … en ung besoing …
> port de San Domingo …

English:

> -lops and boats [?] … by the Chagres river, which comes [?] near Nombre de
> Dios, which [?] … four leagues … which they [?] would use on the return to
> [?] their booty and what they had [?] … ships … [?] the Seville fleet which
> will arrive … and stay there some time with [?] guards … [?] all [?] ships
> … if need be … the port of Santo Domingo …

### f051

> … tous les {t/le} basteaulx du port de [?] … port de Plata … [?] ceulx qui en
> auront … [?] patience attendre … [?] la ou [?] trouuroient forces [?]
> besongnes … [?] autres foys escript …

English:

> … all the boats of the port of [?] … port of Plata … [?] those who will have
> … [?] patience to wait … [?] where [?] they would find many [?] matters …
> [?] written other times …

Most of f051 is unreadable in this decode: `[?]`.

### f052

> … don Aluaro qui a [?] quatre ou cinq nauires pour [?] … d'ores [en avant?]
> armer nauires … en uoz costes qui soient … [?] que don Aluaro retourna [?] …
> nombre de nauires qu'il n'a acoustume de ceste premiere [?] … aisement en
> passant … entendu par de[ca?] … secrettement … [?] de la riuiere des
> Amazones autrement …

English:

> … Don Álvaro, who has [?] four or five ships to [?] … henceforth arm ships
> … on your coasts that are … [?] that Don Álvaro returned [?] … number of
> ships that he is not accustomed [to have] this first [?] … easily in
> passing … heard on this side … secretly … [?] of the river of the Amazons,
> otherwise …

## f053–f055 (blind held-out): Spanish naval forces and the Genoese loan

These pages were decoded only after the key was frozen.

### f053

f053.01–f053.21 is largely unreadable: `[?]`.

Strict machine output, f053.22–f053.31:

```
sent que iss Z castel / ans retournent cte an / eue C cins nauires quilz ont faict /
ze name R D sur son A / sa enuo ge une partye de / S sod atz que uous aye est cri /
T quel ont uoit en and / A ou Z ie al aolt T / uen secs L T par des /
ou Z ie A lago L tt E
```

Normalized reading:

> … disent que [?] les Castellans retournent ceste annee auec cinq nauires
> qu'ilz ont faict[z] … [?] une partie des soldatz que uous ay escript que l'on
> uoit en Andalouzie … [?] a la Golette [?] …

English:

> … they say that [?] the Castilians return this year with five ships that
> they have built … [?] part of the soldiers that I wrote to you are seen in
> Andalusia … [?] at La Goletta [?] …

### f054

> … par des nauires qu'ilz auoient a Malaga [?] et Cartagena, l'armee est bien
> grosse … [?] que [ce] que l'on porte a Barcelone … appartient aux Genouoys …
> [?] ung million [et] demy … on a faict acheminer a Laredo … [?] une [?] de
> six cens mil[le] escuz que l'on [b]aille pardeca pour liurer en Flandres …
> [?] dix huict pour cent …

English:

> … by ships that they had at Málaga [?] and Cartagena; the army is very
> large … [?] what is carried to Barcelona … belongs to the Genoese … [?] one
> and a half million … has been sent on to Laredo … [?] six hundred thousand
> escudos which are paid here to be delivered in Flanders … [?] eighteen per
> cent …

### f055

> pour cent. … [?] leur {t/le} demeure [?] d'argent … des deux millions trois
> cens mil[le] escuz uenuz dernierement du [Perou?], car [il]z ont paye huict
> cens mil[le] escuz qu'ilz deuoient …

English:

> per cent. … [?] remains [?] of silver … of the two million three hundred
> thousand escudos lately arrived from [Peru?], for they have paid eight
> hundred thousand escudos that they owed …

The word "Perou" is not in the strict decode at f055.08–09 (`du / car`); it
is inferred from context and from no. 4, and is marked as uncertain.

f055.12–f055.31 is largely unreadable: `[?]`.

The figures match the news in no. 4 of the same volume as described by the
transcribers: a Genoese asiento of 600,000 escudos at 18 per cent, and Laredo.
That agreement supports the reading, but it is not an independent
decipherment of no. 5.

## Honest limits and remaining gaps

- **Not letter-perfect.** Under strict 1-to-1 lookup, roughly 15 per cent of
  letters are locally noisy. Long stretches of f047.01–17, f051 and
  f053.01–21 and f055.12–31 cannot be read as sentences.
- **Four merged signs.** `C_tt_gras` (t/le), `C_g` (p/il), `S028` (y/t) and
  `S111` (uous/d) each stand for two readings. The disambiguator resolves some
  occurrences and misreads others (see above). Resolving them from the images
  would need a fresh paleographic check.
- **47 codes absent from the frozen key on f053–f055** (53 occurrences). They
  are 34 doubtful `A/B` slash tokens, 8 new `N_` shapes and 5 `L_` groups.
  Strict decoding drops them, which removes letters and breaks words such as
  `genouoys` (`gen N uoys`). They are shown in the appendix.
- **The f041 crib is only partly matched.** The frozen key decodes the crib
  block to text that shares 246 letters with the 408-letter copied clear text
  (longest-common-subsequence count). The clear text is longer than the
  decoded block (310 letters), and the crib block uses copyist forms that the
  key does not fully capture. The crib supports the key family, not a
  letter-perfect reading.
- **Blind caveat on bpc.** On f053–f055 the frozen key's 5-gram bpc is slightly
  worse than the earlier working table's. The evidence for the frozen key on
  the blind pages rests on cov3, cov4, the null controls and the readable
  passages.
- **No external check yet.** A contemporary decipherment may exist in St
  Petersburg ms. 110 or BnF fr. 15871. Neither has been compared.
- **Human review pending.** The audit logs are marked
  `pending_human_review`.

## Appendix: line-by-line machine output

Strict 1-to-1 output and, where the disambiguator changed the line, the
4-sign disambiguated output (`=` means unchanged). Uppercase letters are
characters the segmenter could not place in a dictionary word.

### Crib block f041 (training evidence)

| line | strict 1-to-1 | 4-sign disambiguated | changes | codes absent from key |
|---|---|---|---|---|
| f041.01 | paron | = |  |  |
| f041.02 | uostre M ce age de peu U C tue uous | = |  |  |
| f041.03 | oir et lo C X A sion D of nt | = |  |  |
| f041.04 | ete il eumes C rir lau | = |  | `C_phi_petit` |
| f041.05 | E A cause dela este nue del | = |  |  |
| f041.06 | A flote et ne au coin ces S P | A flote et ne au coin ces sil | `C_g` p→il |  |
| f041.07 | uisque E fees ten ce bone uol | = |  |  |
| f041.08 | U nte dent en uous R fate F | U nte D entend R fate F | `S111` uous→d |  |
| f041.09 | E sets I neces E ires be son G N | = |  |  |
| f041.10 | E set que A se fes et si necesa | = |  |  |
| f041.11 | ires besongne ance de uostre en | = |  |  |
| f041.12 | E C B si uous N auez la paix mise | = |  |  |
| f041.13 | sur le la ret retour de | = |  |  |
| f041.14 | ces E flote qui uem ai | = |  |  |
| f041.15 | N tenant lequel A en lo | = |  |  |
| f041.16 | res quel T C | res quelle C | `C_tt_gras` t→le |  |

### Training pages f047–f052

| line | strict 1-to-1 | 4-sign disambiguated | changes | codes absent from key |
|---|---|---|---|---|
| f047.01 | na uous B C R terie P S des R | = |  |  |
| f047.02 | E par temens emene race | = |  |  |
| f047.03 | R nai ph cent tos soul U | = |  |  |
| f047.04 | an remis ions D ser pour | = |  |  |
| f047.05 | is ties et pour ses dro | = |  |  |
| f047.06 | ict Z O idi saires I | = |  |  |
| f047.07 | eius S daduis sien au | = |  |  |
| f047.08 | N Z ten que enuoie Z ace | = |  |  |
| f047.09 | S de mes prochain O | = |  |  |
| f047.10 | up cus tost si et oue Z di | = |  |  |
| f047.11 | cou O ou ze bons nauires deg U | = |  |  |
| f047.12 | ele en ces eu A cui ers | = |  |  |
| f047.13 | la esquelz P say tlu in ze O | la esquelz ils at tlu in ze O | `C_g` p→il, `S028` y→t |  |
| f047.14 | use ie cens bons of mes O | = |  |  |
| f047.15 | U le rets mar ns fr S | = |  |  |
| f047.16 | qui A il T nt sa ce O ere T B R | qui aillent sa ce O ere T B R | `C_tt_gras` t→le |  |
| f047.17 | U stre N pas ant list | = |  |  |
| f047.18 | de porto rico et caus L T | = |  |  |
| f047.19 | des an domingo qui U mai | = |  |  |
| f047.20 | nte nent ferme de cur | = |  |  |
| f047.21 | S de tee eadem S par faictz | = |  |  |
| f047.22 | la ou P N neur ouer ont G | la ou il N neur ouer ont G | `C_g` p→il |  |
| f047.23 | uiere S de resistance | = |  |  |
| f047.24 | et si feront ung bon but | = |  |  |
| f047.25 | en et sans sos guieres E | = |  |  |
| f047.26 | ler la tirent or O | = |  |  |
| f047.27 | is tau nombre de dios O | = |  |  |
| f047.28 | U C Z tro E eront as eu | = |  |  |
| f047.29 | rement tout largent qui ser | = |  |  |
| f047.30 | auenu ce A ne du A | = |  |  |
| f048.01 | C tendre la uenu D de | = |  |  |
| f048.02 | la E lot E F deca et en | = |  |  |
| f048.03 | ung be soon G auecques | = |  |  |
| f048.04 | mil tou douze cens hom | mille ou douze cens hom | `C_tt_gras` t→le |  |
| f048.05 | es trauerser iusques | = |  |  |
| f048.06 | span ame ou P Z pourront ou | span ame ou ilz pourront ou | `C_g` p→il |  |
| f048.07 | L tre T bien quilz S trou | L tre le bien quilz S trou | `C_tt_gras` t→le |  |
| f048.08 | eront sr R rendre | = |  |  |
| f048.09 | toute ce flote ou | = |  |  |
| f048.10 | au por N dela si la la quel | = |  |  |
| f048.11 | T L Z trouer ont E | le L Z trouer ont E | `C_tt_gras` t→le |  |
| f048.12 | P se C parce quel T Y demeure | P se C parce quelle T demeure | `C_tt_gras` t→le, `S028` y→t |  |
| f048.13 | R A iusques en septe M | = |  |  |
| f048.14 | bre et apres si bon tu | bre et apres si bon leu | `C_tt_gras` t→le |  |
| f048.15 | R sem B T pourront le de | R semble pourront le de | `C_tt_gras` t→le |  |
| f048.16 | mou repre quelque temps | = |  |  |
| f048.17 | actend ant la flote qui | = |  |  |
| f048.18 | sa prie A seuil T mai | sa prie A seuille mai | `C_tt_gras` t→le |  |
| f048.19 | N tenant ou G Z fer oie | = |  |  |
| f048.20 | nt ung beaucoup oub | = |  |  |
| f048.21 | I entire iusques A la | = |  |  |
| f048.22 | caste de fon duras | = |  |  |
| f048.23 | ete or to dela sae tos quilz | = |  |  |
| f048.24 | S stage R O ent aussi | = |  |  |
| f048.25 | ent A sante T delai U | = |  |  |
| f048.26 | S que sa laue ie cru X O | = |  |  |
| f048.27 | uiz sest rr rend roi F L T | = |  |  |
| f048.28 | ou cela flote qui ce uam | = |  |  |
| f048.29 | as N tenant trai | = |  |  |
| f048.30 | C tera la neufue espaigne | = |  |  |
| f048.31 | et de feroient un | = |  |  |
| f049.01 | G bon B U la defend T | = |  |  |
| f049.02 | R A D A seroient al | = |  |  |
| f049.03 | ao euan A ou P pour roi en | ao euan A ou il pour roi en | `C_g` p→il |  |
| f049.04 | T des co et I R can one L | led esco et I R can one L | `C_tt_gras` t→le |  |
| f049.05 | T fortif T facio N quel | = |  |  |
| f049.06 | on Y faict as res un B et de cela | ont faict as res un B et de cela | `S028` y→t |  |
| f049.07 | reuu C iroit U not rei | = |  |  |
| f049.08 | gran Y seruice am mas | grant seruice am mas | `S028` y→t |  |
| f049.09 | est ear ou C tre T gain O | est ear ou C tre le gain O | `C_tt_gras` t→le |  |
| f049.10 | tous B iure quilz F E roi | = |  |  |
| f049.11 | ent au sal du ss and | = |  |  |
| f049.12 | O min go et nombre de D | = |  |  |
| f049.13 | io set autres end roi | = |  |  |
| f049.14 | F T Z et T dd mas ge quilz | F T Z et le dd mas ge quilz | `C_tt_gras` t→le |  |
| f049.15 | fer O tenta uostre E O E my | = |  |  |
| f049.16 | L Z mel tro sent tout | = |  |  |
| f049.17 | est S mente les R O | es les mente les R O | `C_tt_gras` t→le |  |
| f049.18 | S que de deux oubt roy sa | = |  |  |
| f049.19 | N set seul T estre du ran | = |  |  |
| f049.20 | T ceste ouer es N enuie N | = |  |  |
| f049.21 | droict ung seuls | = |  |  |
| f049.22 | ou lans Y roi to uus en | ou lans troi to uus en | `S028` y→t |  |
| f049.23 | D R S ct marchant del | = |  |  |
| f049.24 | ans nauire pour Y traic | ans nauire pour T traic | `S028` y→t |  |
| f049.25 | ter G santa A lari uu | = |  |  |
| f049.26 | que sa pan ama cela se faict S | = |  |  |
| f049.27 | ans dane er car tt B | ans dane er car let B | `C_tt_gras` t→le |  |
| f049.28 | E my nest se Y it et T so | E my nest set it et les O | `S028` y→t, `C_tt_gras` t→le |  |
| f049.29 | A bitans dela de petite | = |  |  |
| f049.30 | resistance ouf tee ce quilz pour | = |  |  |
| f049.31 | R oint mener forces hal | = |  |  |
| f050.01 | U pes et baste aulx co A | uiles et baste aulx co A | `C_g` p→il |  |
| f050.02 | R O E Z deu iur us par la riu I | = |  |  |
| f050.03 | ere de cra gre qui uient | = |  |  |
| f050.04 | C faicte O L R pres du nom B | = |  |  |
| f050.05 | re de dios D la quel T N as | re de dios D laquelle N as | `C_tt_gras` t→le |  |
| f050.06 | sta eu atre lieues D | = |  |  |
| f050.07 | U cessa nace desquelz P Z O | U cessa nace desquelz ilz O | `C_g` p→il |  |
| f050.08 | E seruir O ent aure | = |  |  |
| f050.09 | tour pour A sorte R tur but I | tour pour A sorte R leur but I | `C_tt_gras` t→le |  |
| f050.10 | N et ce quilz auroient sa ca | = |  |  |
| f050.11 | O E so Z O Z nauires que ies Z pour roi | = |  |  |
| f050.12 | en Y aussi si bon uous se | ent aussi si bonds E | `S028` y→t, `S111` uous→d |  |
| f050.13 | M B tal trac tendre pour | mble aller actend re pour | `C_tt_gras` t→le, `C_tt_gras` t→le |  |
| f050.14 | tout ius le tes is T | tout ius le tes isle | `C_tt_gras` t→le |  |
| f050.15 | S do cini C que ou de sea de | = |  |  |
| f050.16 | qui uont aua A E age D S N | = |  |  |
| f050.17 | S P uan domino O la | silua N domino O la | `C_g` p→il |  |
| f050.18 | flote des euil T qui sa | flote de seuille qui sa | `C_tt_gras` t→le |  |
| f050.19 | riuer A en stem pul | = |  |  |
| f050.20 | A A uelus tost et demeu | = |  |  |
| f050.21 | rer la quelque T emus auec | rer la quelque le emus auec | `C_tt_gras` t→le |  |
| f050.22 | que S boa E O gardes | = |  |  |
| f050.23 | et forces bar uous se noue | = |  |  |
| f050.24 | ct ce raz ne faul dro | = |  |  |
| f050.25 | S pert uoi N ct de at R | = |  |  |
| f050.26 | auer tous tu nauires T sceu | = |  |  |
| f050.27 | nos as re O T S autre | nos as reole S autre | `C_tt_gras` t→le |  |
| f050.28 | set en ung be soi | = |  |  |
| f050.29 | no lacte N uous reau me | no la C tendre aume | `S111` uous→d |  |
| f050.30 | sme port des and D | = |  |  |
| f050.31 | min go apres L auo | = |  |  |
| f051.01 | sr bru ste T stre E A | sr brusle et stre E A | `C_tt_gras` t→le |  |
| f051.02 | ssi Z de tous T S baste | ssi Z de tous les baste | `C_tt_gras` t→le |  |
| f051.03 | auf X du porte T decele dup | = |  |  |
| f051.04 | ort de plata qui nau no | = |  |  |
| f051.05 | R dd else tac S nde | = |  |  |
| f051.06 | tur oster rende la | leur oster rende la | `C_tt_gras` t→le |  |
| f051.07 | D uertir qui sser ost | = |  |  |
| f051.08 | une bot emane ere E | = |  |  |
| f051.09 | que cele ou ceulxqui en aur on | = |  |  |
| f051.10 | T co ar O E uoul ss | = |  |  |
| f051.11 | ent A uos R paci en | = |  |  |
| f051.12 | ce acte I dre X mef O | = |  |  |
| f051.13 | N tt S cors as res de T | nt les cors as res de le | `C_tt_gras` t→le, `C_tt_gras` t→le |  |
| f051.14 | uant tur se nec ss | uant leurs E nec ss | `C_tt_gras` t→le |  |
| f051.15 | A la et oste A uacque S so | = |  |  |
| f051.16 | N G U ect apres E ce C | = |  |  |
| f051.17 | U T S suf as ls este en | = |  |  |
| f051.18 | tr F urs N se pour R osent | = |  |  |
| f051.19 | tous sous adt R la ou | tous sousa D ler la ou | `C_tt_gras` t→le |  |
| f051.20 | se uous as I as ou G Z tro E E | sed as I as ou G Z tro E E | `S111` uous→d |  |
| f051.21 | roient forces B ote | = |  |  |
| f051.22 | S be so P nes qui U tout | = |  |  |
| f051.23 | ce que pus S uous en uous et ce que E | = |  |  |
| f051.24 | N ayse ua prend R pns | = |  |  |
| f051.25 | ayant tes uant ar | = |  |  |
| f051.26 | ua G tendre F sa sor | = |  |  |
| f051.27 | ess me uous as autres F | ess me das autres F | `S111` uous→d |  |
| f051.28 | oys escrit mes F M | = |  |  |
| f051.29 | B T que sera peyne pe | ble que sera peyne pe | `C_tt_gras` t→le |  |
| f051.30 | R due garde puis cu | = |  |  |
| f051.31 | te dern ser con A aum | = |  |  |
| f052.01 | ente aron aluaro qui A | = |  |  |
| f052.02 | U cite U atre O uci | U cite ualere O uci | `C_tt_gras` t→le |  |
| f052.03 | ns nauires pour R S G orte D | = |  |  |
| f052.04 | autre tant T nt pos R | = |  |  |
| f052.05 | B T des ore armer nauires L este | ble des ore armer nauires L este | `C_tt_gras` t→le |  |
| f052.06 | en uoz cosne S qui soie | = |  |  |
| f052.07 | nt pour et orter de rian ce | = |  |  |
| f052.08 | que R sport U G ays M | que R sport U G ats M | `S028` y→t |  |
| f052.09 | marans qui sont H abs T | = |  |  |
| f052.10 | ans dela nen aduis | = |  |  |
| f052.11 | ent deca X M F G Z fei | = |  |  |
| f052.12 | rent de rise recent | = |  |  |
| f052.13 | que T bag on dec leres S | que le bag on dec leres S | `C_tt_gras` t→le |  |
| f052.14 | ort st qui fes todas io | orl est qui fes todas io | `C_tt_gras` t→le |  |
| f052.15 | N que don aluaro ret | = |  |  |
| f052.16 | our nae nar sere et M | = |  |  |
| f052.17 | en A prus oran T N C M | en A prus oran len C M | `C_tt_gras` t→le |  |
| f052.18 | bre de nauires quil nau ost ce A C | = |  |  |
| f052.19 | ous tumee de ceste pre M | = |  |  |
| f052.20 | iere trous enee eu | = |  |  |
| f052.21 | en Y doubt U mr car P F | ent double U mr car ilf | `S028` y→t, `C_tt_gras` t→le, `C_g` p→il |  |
| f052.22 | aul P U B L ser quilz un | = |  |  |
| f052.23 | nys aca iour T S sa | nt sa ca iour les sa | `S028` y→t, `C_tt_gras` t→le |  |
| f052.24 | nar ses sme G Z F E rose | = |  |  |
| f052.25 | nt aisement en pas | = |  |  |
| f052.26 | ant say E I tendu par de | an les aye I tendu par de | `C_tt_gras` t→le |  |
| f052.27 | sport U G A F S se C R | = |  |  |
| f052.28 | et ement G est so O S | = |  |  |
| f052.29 | ease U he ses aulo | = |  |  |
| f052.30 | N G de lari uye re des | N G dela riu tere des | `S028` y→t |  |
| f052.31 | ama zones autre M | = |  |  |

### Blind held-out pages f053–f055

| line | strict 1-to-1 | 4-sign disambiguated | changes | codes absent from key |
|---|---|---|---|---|
| f053.01 | ent se or et la nac ca | = |  | `C_J7/C_7queue` |
| f053.02 | S fus S rande riu sus | = |  |  |
| f053.03 | E dont C D nait S G noi | = |  | `N_C_cinv` |
| f053.04 | sance et P renan ars | = |  | `C_6/S048`, `C_zeta/S070` |
| f053.05 | ance au qui T du et court | = |  | `C_C/C_6_tilde` |
| f053.06 | ua si mil T lse ses so | ua si mille lse ses so | `C_tt_gras` t→le |  |
| f053.07 | U B Z T qui no C I ale L test de D | U B Z le qui no C ial elle est de D | `C_tt_gras` t→le, `C_tt_gras` t→le |  |
| f053.08 | is C il rete pour nauires R | = |  | `C_p/C_P`, `N_8_point` |
| f053.09 | dz et ne se ete ult C S | = |  | `S095/C_mm`, `L_pour` |
| f053.10 | E X queste quel uec des F U | = |  |  |
| f053.11 | ste set bri pantin S | = |  |  |
| f053.12 | der meun peu P cant R L | = |  |  |
| f053.13 | E mierement quelques en | = |  |  |
| f053.14 | dro iut Z pres dela A | = |  |  |
| f053.15 | la mesme oste T S P | la mesme oste les P | `C_tt_gras` t→le | `C_plus_crochet/S041` |
| f053.16 | H R tu G ass le maint | = |  |  |
| f053.17 | ie nent de tur repart | ie nent de leur repart | `C_tt_gras` t→le |  |
| f053.18 | scion E el test deca S | scion E elle est deca S | `C_tt_gras` t→le | `C_gamma/S070` |
| f053.19 | T il enc set ure N la | T il enc se leur en la | `C_tt_gras` t→le |  |
| f053.20 | is et debats me enco | = |  | `S063/S001` |
| f053.21 | E de mal ueu O ou G Z D | = |  | `C_vv/C_w`, `C_ll_barre/C_ll` |
| f053.22 | sent que iss Z castel | = |  |  |
| f053.23 | ans retournent cte an | = |  |  |
| f053.24 | eue C cins nauires quilz ont faict | = |  | `S057/D_4` |
| f053.25 | ze name R D sur son A | = |  | `N_phi_demi` |
| f053.26 | sa enuo ge une partye de | = |  |  |
| f053.27 | S sod atz que uous aye est cri | S sod atz que date est cri | `S111` uous→d, `S028` y→t | `N_phi_demi` |
| f053.28 | T quel ont uoit en and | lequel ont uoit en and | `C_tt_gras` t→le |  |
| f053.29 | A ou Z ie al aolt T | A ou Z ie A la O ll et | `C_tt_gras` t→le | `C_C3/C_Cr` |
| f053.30 | uen secs L T par des | uen secs lle par des | `C_tt_gras` t→le |  |
| f053.31 | ou Z ie A lago L tt E | ou Z ie A lago L lete | `C_tt_gras` t→le |  |
| f054.01 | ense C il T par des nauires | ense C ille par des nauires | `C_tt_gras` t→le |  |
| f054.02 | quilz auoient amat | = |  | `L_do` |
| f054.03 | pae T cartagena la L | = |  |  |
| f054.04 | armees T bien gros | = |  |  |
| f054.05 | E alase pol ite ca | = |  |  |
| f054.06 | R drag U T sen uar | = |  |  |
| f054.07 | O de to unis ace qui D ss | = |  | `S028/S062` |
| f054.08 | ens ilz N X re mud | = |  | `S028/S062` |
| f054.09 | ie it G ont en estoy L de | = |  |  |
| f054.10 | ieu cel T cor cem U L R T | ieu celle cor cem U L R T | `C_tt_gras` t→le |  |
| f054.11 | Z G harpe Z dee al R | = |  | `C_hz/C_h_barre` |
| f054.12 | sau aaa dol S cet sa | = |  |  |
| f054.13 | R selon E pour eu uos S | = |  |  |
| f054.14 | R O ors despaigne E santa cel | = |  |  |
| f054.15 | que que on porte A bar se | = |  |  |
| f054.16 | lons pas partient au | = |  |  |
| f054.17 | L X gen N uoys qui fei R | = |  |  |
| f054.18 | ent T part C teste pa | ent le part C teste pa | `C_tt_gras` t→le | `S072/C_C` |
| f054.19 | sets quelz eur nt lice N | se lesquelz eur nt lice N | `C_tt_gras` t→le |  |
| f054.20 | ce de tirer part urs par Y Y U | ce de tirer parleurs party U | `C_tt_gras` t→le, `S028` y→t |  |
| f054.21 | N P M lion demy D S | = |  | `N_sev_tilde` |
| f054.22 | uant al autre lon | = |  |  |
| f054.23 | una faict acheminer | = |  |  |
| f054.24 | A laredo quelques meet S ie | = |  | `S070/C_zeta` |
| f054.25 | faict un co ange desia ns | = |  | `N_R_petit` |
| f054.26 | ier R seau N P autre G | = |  |  |
| f054.27 | une uoys de six cens M | = |  |  |
| f054.28 | L T ecu Z quelon et sail | lle ecu Z quelon et sail | `C_tt_gras` t→le |  |
| f054.29 | T pardeca pour liur un L | = |  | `C_f_chevron/S063`, `S072/C_C` |
| f054.30 | andres pour tout ma si | = |  | `C_zb_barre/S111` |
| f054.31 | G paine dix huict | = |  | `N_R_petit` |
| f055.01 | pour cent cest poursuit R T S | pour cent cest poursuit R les | `C_tt_gras` t→le |  |
| f055.02 | despence se to A Z ard Z dela | = |  |  |
| f055.03 | mer N roy en quil ne | = |  | `N_slong_crochet_point` |
| f055.04 | tur demeure P useres | leur demeure P useres | `C_tt_gras` t→le |  |
| f055.05 | dargent M S nte ante mai | = |  | `S095/S019`, `C_gamma/C_zeta` |
| f055.06 | ns des deux milon st | = |  |  |
| f055.07 | rot S cens mil T escuz U | rot S cens mille escuz U | `C_tt_gras` t→le |  |
| f055.08 | enu derniere C S nt du | = |  |  |
| f055.09 | car G Z ont pese H U | = |  |  |
| f055.10 | R ct cens il T escu | R ct cens ille escu | `C_tt_gras` t→le | `S098/C_mm` |
| f055.11 | Z quilz de uos entame O | = |  |  |
| f055.12 | in aura ss que cela tur T | in aura ss que cela leur T | `C_tt_gras` t→le |  |
| f055.13 | ung en de trouer | = |  |  |
| f055.14 | nouu au cre set T sr | nouu au cre set les R | `C_tt_gras` t→le | `L_po` |
| f055.15 | U as Z on Y un co | U as Z on tunc O | `S028` y→t | `S072/C_e`, `L_pora`, `C_eps/S007` |
| f055.16 | res atre ape deu Y | res atre ape deu T | `S028` y→t | `C_eps/?` |
| f055.17 | S cela deux cens R L tes | = |  | `S098/C_mm` |
| f055.18 | cu Z qu inuo sent sur | = |  | `S013/C_dieze_boucle` |
| f055.19 | E gie trez G S ota E | = |  | `S098/C_mm` |
| f055.20 | R scel et qui cest de sem B | = |  | `S070/C_J7` |
| f055.21 | arque E ao reue I sim | = |  |  |
| f055.22 | E quilz ns pr oster | = |  | `C_C_barre/?` |
| f055.23 | on Y R sens car P Z O | ont R sens car ilz O | `S028` y→t, `C_g` p→il |  |
| f055.24 | nte U trop de loysir P | nte U trop de loysir il | `C_g` p→il |  |
| f055.25 | ont E quelque alarmed | = |  | `S063/C_eta`, `S001/C_zeta` |
| f055.26 | U rode E ce cela see | = |  | `N_r_rotunda`, `C_tt_gras/C_tt_bas` |
| f055.27 | esse N auoient | = |  |  |
| f055.28 | P rande C saincte | = |  |  |
| f055.29 | pour tre assez N des | = |  | `C_pbarre/C_P` |
| f055.30 | de nus ie Z uous D H oo | = |  |  |
| f055.31 | es uous ce | = |  | `S015/?`, `S099/D_100`, `N_cercle_point`, `L_HARA` |

