"""Write the paired audit logs for the Michel de Seure 1559 no. 5 reading.

Run from the repository root: ``python -m scripts.seure1559_log``
"""

from __future__ import annotations

from pathlib import Path

from src import seure1559 as s
from src.audit_logger import new_record, write_experiment

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / "logs"

CITATIONS = [
    {"id": "gallica", "citation": "BnF NAF 6638, Gallica ark:/12148/btv1b525105423, images 41 and 47-55."},
    {"id": "bourdeau", "citation": "Daniel Bourdeau, dbourdeau/cyphersolver, targets/seure1559 (MIT License): transcriptions by Brice Dudout with AI agents, 9 Dec 2026, lead 7045."},
    {"id": "robinson", "citation": "Angus Robinson, decipherment of the seure1558 letters (BnF fr. 3151, nos. 39-44), key family used here."},
]


def r4(x):
    return round(x, 4) if isinstance(x, float) else x


def public(d):
    return {k: r4(v) for k, v in d.items()}


def main() -> None:
    res = s.evaluate_blind_holdout()
    hashes = {f"data/seure1559/{k}": v["actual"] for k, v in res["hashes"].items()}
    hashes["data/seure1559/lm_fr16.txt"] = res["lm_sha256"]
    strict = res["strict_1to1"]
    dis = res["disambiguated_4sign"]
    key = s.load_key()
    held = s.load_transcription(s.HELDOUT_TSV)
    preview = "\n".join(
        f"{lid}\t{s.line_reading(lid, toks, key)['segmented']}" for lid, toks in held[21:31]
    )

    blind = new_record(
        experiment_id="seure1559-blind-holdout",
        hypothesis=(
            "The key frozen from the f041 crib and images 47-52 decodes the unseen images 53-55 "
            "of Seure no. 5 into 16th-century French better than shuffled keys."
        ),
        target_cipher="seure1559-no5",
        key_source="data/seure1559/key_frozen.tsv",
        methods=[
            "strict 1-to-1 homophonic decoding with S018 cancellation",
            "16th-century French character 5-gram bits per character",
            "word-segmentation coverage cov3 and cov4",
            "1,000 shuffled-key null controls",
        ],
        parameters={"seed": res["seed"], "n_nulls": res["n_nulls"], "decoding": "strict 1-to-1"},
        input_hashes=hashes,
        quantitative_scores={
            "train_f047_f052": {k: public(v) for k, v in strict["train_f047_f052"].items()},
            "blind_f053_f055": {k: public(v) for k, v in strict["blind_f053_f055"].items()},
            "blind_null_controls": {
                m: {k: r4(v) for k, v in row.items()} for m, row in strict["blind_null_controls"].items()
            },
            "heldout_inventory": {k: v for k, v in res["heldout_inventory"].items() if k != "absent_codes"},
        },
        decoded_preview=preview,
        why_and_how=(
            "Images 53-55 were transcribed by a second, blind transcriber and kept unseen until the key was frozen. "
            "The frozen key is applied once, strictly one value per code. Null controls permute the frozen values "
            "among the codes present on those pages with seed 20261219."
        ),
        interpretation=(
            "Blind cov3 0.7868 beats all 1,000 nulls (p 0.0010); bpc 4.1704 beats 996 of 1,000 (p 0.0050); "
            "cov4 beats 988 of 1,000 (p 0.0130); word score is not significant (p 0.0729). Readable passages "
            "on the blind pages give Spanish naval movements and a Genoese loan of 600,000 escudos at 18 per cent. "
            "The letter is substantially read, not fully read. Pending human review."
        ),
        citations=CITATIONS,
    )

    disamb = new_record(
        experiment_id="seure1559-4sign-disambiguation",
        hypothesis=(
            "Letting only the four merged codes C_tt_gras, C_g, S028 and S111 take their second documented "
            "reading, chosen by local context, improves the 16th-century French model score."
        ),
        target_cipher="seure1559-no5",
        key_source="data/seure1559/key_frozen.tsv plus contextual choices for four codes",
        methods=["beam search over merged-sign readings", "character 5-gram plus word-segmentation window score"],
        parameters={
            "beam_width": res["beam_width"],
            "context_chars": 24,
            "merged_signs": {k: list(v) for k, v in s.MERGED_SIGNS.items()},
            "post_hoc": True,
        },
        input_hashes=hashes,
        quantitative_scores={
            part: {
                "strict": public(row["strict"]),
                "disambiguated": public(row["disambiguated"]),
                "delta": public(row["delta"]),
                "changed_occurrences": row["changed_occurrences"],
                "changed_total": row["changed_total"],
                "merged_occurrences_surviving": row["merged_occurrences_surviving"],
                "codes_touched": row["codes_touched"],
            }
            for part, row in dis.items()
        },
        decoded_preview="f048.04 strict: mil tou douze cens hom\nf048.04 disambiguated: mille ou douze cens hom",
        why_and_how=(
            "The disambiguator was added after the blind test. It branches only on the four documented merged "
            "codes and scores each candidate on a window of 24 characters either side within the decoded line."
        ),
        interpretation=(
            "Model scores improve on both page ranges, but some choices are wrong on inspection, for example "
            "'mille escuz' at f055.07 and 'uiles' at f050.01. The disambiguated text is a hypothesis per occurrence, "
            "not a corrected key. Pending human review."
        ),
        citations=CITATIONS,
    )
    for record in (blind, disamb):
        print(write_experiment(record, LOGS))


if __name__ == "__main__":
    main()
