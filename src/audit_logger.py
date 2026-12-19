"""Write one experiment as a JSON record, a Markdown twin, and an index row.

Every record is marked ``pending_human_review``. The logger does not decide
that a cipher is solved. It freezes the hypothesis, the parameters, the input
hashes, and the numbers so a later reader can rerun or reject the claim.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = (
    "experiment_id",
    "timestamp_utc",
    "hypothesis",
    "target_cipher",
    "key_source",
    "methods",
    "parameters",
    "input_hashes",
    "quantitative_scores",
    "decoded_preview",
    "why_and_how",
    "interpretation",
    "human_review_status",
    "citations",
)


def utc_timestamp(now: datetime | None = None) -> str:
    """Filesystem-safe UTC timestamp, ``YYYYMMDDTHHMMSSZ``."""
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _json_ready(value: Any) -> Any:
    """Convert tuples, sets, and non-finite floats into JSON-safe values."""
    if isinstance(value, dict):
        return {str(key): _json_ready(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_ready(item) for item in value]
    if isinstance(value, set):
        return sorted(_json_ready(item) for item in value)
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            return None
        return value
    if isinstance(value, Path):
        return str(value)
    return value


def new_record(
    *,
    experiment_id: str,
    hypothesis: str,
    target_cipher: str,
    key_source: str,
    methods: list[str],
    parameters: dict,
    input_hashes: dict,
    quantitative_scores: dict,
    decoded_preview: str,
    why_and_how: str,
    interpretation: str,
    citations: list[dict],
    timestamp_utc: str | None = None,
) -> dict:
    """Assemble a record. Review status is always pending; callers cannot set it."""
    record = {
        "experiment_id": experiment_id,
        "timestamp_utc": timestamp_utc or utc_timestamp(),
        "hypothesis": hypothesis,
        "target_cipher": target_cipher,
        "key_source": key_source,
        "methods": list(methods),
        "parameters": parameters,
        "input_hashes": input_hashes,
        "quantitative_scores": quantitative_scores,
        "decoded_preview": decoded_preview,
        "why_and_how": why_and_how,
        "interpretation": interpretation,
        "human_review_status": "pending_human_review",
        "citations": citations,
    }
    missing = [field for field in REQUIRED_FIELDS if field not in record]
    if missing:
        raise ValueError(f"incomplete experiment record: {missing}")
    return record


def _markdown(record: dict) -> str:
    scores = json.dumps(record["quantitative_scores"], indent=2, sort_keys=True)
    parameters = json.dumps(record["parameters"], indent=2, sort_keys=True)
    hashes = json.dumps(record["input_hashes"], indent=2, sort_keys=True)
    citation_lines = []
    for item in record["citations"]:
        if isinstance(item, dict):
            citation_lines.append(f"- {item.get('citation', item)}")
        else:
            citation_lines.append(f"- {item}")
    methods = ", ".join(record["methods"])
    preview = record["decoded_preview"].rstrip() or "(none)"
    return "\n".join(
        [
            f"# {record['experiment_id']}",
            "",
            f"- Timestamp (UTC): `{record['timestamp_utc']}`",
            f"- Target: `{record['target_cipher']}`",
            f"- Key source: `{record['key_source']}`",
            f"- Human review: `{record['human_review_status']}`",
            "",
            "## Hypothesis",
            "",
            record["hypothesis"],
            "",
            "## Why and how",
            "",
            record["why_and_how"],
            "",
            "## Methods",
            "",
            methods,
            "",
            "## Parameters",
            "",
            "```json",
            parameters,
            "```",
            "",
            "## Input hashes",
            "",
            "```json",
            hashes,
            "```",
            "",
            "## Quantitative scores",
            "",
            "```json",
            scores,
            "```",
            "",
            "## Decoded preview",
            "",
            "```",
            preview,
            "```",
            "",
            "## Interpretation",
            "",
            record["interpretation"],
            "",
            "## Citations",
            "",
            "\n".join(citation_lines),
            "",
        ]
    )


def _rebuild_index(logs_dir: Path) -> None:
    rows: list[dict] = []
    for path in sorted(logs_dir.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows.append(payload)
    lines = [
        "# Experiment index",
        "",
        "Each row is one frozen run. `human_review_status` stays",
        "`pending_human_review` until a person reads the paired Markdown file",
        "and accepts or rejects the interpretation. These logs do not assert",
        "that K4 has been solved.",
        "",
        "| timestamp_utc | experiment_id | target | review | json | markdown |",
        "|---|---|---|---|---|---|",
    ]
    for record in rows:
        stamp = record["timestamp_utc"]
        experiment = record["experiment_id"]
        json_name = f"{stamp}_{experiment}.json"
        md_name = f"{stamp}_{experiment}.md"
        lines.append(
            f"| `{stamp}` | `{experiment}` | `{record['target_cipher']}` | "
            f"`{record['human_review_status']}` | `{json_name}` | `{md_name}` |"
        )
    lines.append("")
    (logs_dir / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def write_experiment(record: dict, logs_dir: Path) -> dict[str, str]:
    """Write ``logs/<timestamp>_<id>.json`` and ``.md``, then refresh ``INDEX.md``."""
    missing = [field for field in REQUIRED_FIELDS if field not in record]
    if missing:
        raise ValueError(f"incomplete experiment record: {missing}")
    if record["human_review_status"] != "pending_human_review":
        raise ValueError("human_review_status must be pending_human_review")
    logs_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{record['timestamp_utc']}_{record['experiment_id']}"
    json_path = logs_dir / f"{stem}.json"
    md_path = logs_dir / f"{stem}.md"
    ready = _json_ready(record)
    json_path.write_text(json.dumps(ready, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md_path.write_text(_markdown(ready), encoding="utf-8")
    _rebuild_index(logs_dir)
    return {"json": str(json_path), "markdown": str(md_path), "index": str(logs_dir / "INDEX.md")}
