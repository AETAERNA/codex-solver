"""Load repository data files and check them against ``data/manifest.json``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


class HashMismatch(Exception):
    """A data file's bytes do not match the SHA-256 recorded in the manifest."""


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest(path: Path | None = None) -> dict:
    manifest_path = path or (repo_root() / "data" / "manifest.json")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def verify_manifest(path: Path | None = None) -> dict:
    """Recompute every listed hash. Raise ``HashMismatch`` on the first miss.

    Paths in the manifest are relative to the repository root. The manifest
    does not hash itself.
    """
    manifest_path = path or (repo_root() / "data" / "manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    root = repo_root()
    mismatches: list[str] = []
    for relative, meta in manifest["files"].items():
        file_path = root / relative
        if not file_path.is_file():
            mismatches.append(f"{relative}: missing")
            continue
        actual = sha256_file(file_path)
        expected = meta["sha256"]
        if actual != expected:
            mismatches.append(f"{relative}: expected {expected}, got {actual}")
    if mismatches:
        raise HashMismatch("; ".join(mismatches))
    return manifest


def load_verified_json(relative: str, manifest: dict | None = None) -> dict:
    """Load a JSON data file after checking its manifest hash."""
    checked = manifest or verify_manifest()
    if relative not in checked["files"]:
        raise KeyError(f"{relative} is not listed in data/manifest.json")
    path = repo_root() / relative
    actual = sha256_file(path)
    expected = checked["files"][relative]["sha256"]
    if actual != expected:
        raise HashMismatch(f"{relative}: expected {expected}, got {actual}")
    return json.loads(path.read_text(encoding="utf-8"))
