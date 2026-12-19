"""The audit logger writes a JSON record, a Markdown twin, and the index."""

import json
from pathlib import Path

from src.audit_logger import new_record, utc_timestamp, write_experiment


def test_logger_writes_pair_and_index(tmp_path: Path):
    stamp = "20261219T120000Z"
    record = new_record(
        experiment_id="unit-audit",
        hypothesis="A logger test is not a decryption.",
        target_cipher="K4",
        key_source="none",
        methods=["write"],
        parameters={"example": 1},
        input_hashes={"data/kryptos.json": "abc"},
        quantitative_scores={"ioc": 0.036},
        decoded_preview="OBKR",
        why_and_how="The test writes both renderings and refuses a solved status.",
        interpretation="Pending review.",
        citations=[{"id": "test", "citation": "Unit test citation."}],
        timestamp_utc=stamp,
    )
    assert record["human_review_status"] == "pending_human_review"
    paths = write_experiment(record, tmp_path)
    json_path = Path(paths["json"])
    md_path = Path(paths["markdown"])
    assert json_path.name == f"{stamp}_unit-audit.json"
    loaded = json.loads(json_path.read_text(encoding="utf-8"))
    assert loaded["experiment_id"] == "unit-audit"
    assert loaded["human_review_status"] == "pending_human_review"
    markdown = md_path.read_text(encoding="utf-8")
    assert "Pending review." in markdown
    assert "unit-audit" in markdown
    index = (tmp_path / "INDEX.md").read_text(encoding="utf-8")
    assert "unit-audit" in index
    assert "pending_human_review" in index
    # A second record rebuilds the index rather than dropping the first row.
    other = dict(record)
    other["experiment_id"] = "unit-audit-2"
    other["timestamp_utc"] = "20261219T120100Z"
    write_experiment(other, tmp_path)
    index = (tmp_path / "INDEX.md").read_text(encoding="utf-8")
    assert "unit-audit" in index and "unit-audit-2" in index


def test_timestamp_shape():
    stamp = utc_timestamp()
    assert stamp.endswith("Z")
    assert len(stamp) == 16
