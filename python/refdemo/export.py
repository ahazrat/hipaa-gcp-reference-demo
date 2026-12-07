"""Checksummed, schema-versioned research export.

Design points:
- Every export has a manifest with schema version, row count and SHA-256 of the data file.
- Same input always gives the same bytes and checksum (sorted keys, stable row order),
  so reruns are idempotent and a changed checksum means changed data.
- Schemas are validated, but additive columns are allowed (limited flexibility).
"""
import hashlib
import json
from pathlib import Path

SCHEMA_VERSION = "1.0"
REQUIRED = {"assessment_id": str, "tenant_id": str, "score": (int, float)}


class SchemaError(ValueError):
    pass


def validate_row(row: dict) -> None:
    for col, typ in REQUIRED.items():
        if col not in row:
            raise SchemaError(f"missing column: {col}")
        if not isinstance(row[col], typ) or isinstance(row[col], bool):
            raise SchemaError(f"bad type for {col}: {type(row[col]).__name__}")
    # extra columns are allowed on purpose (additive schema changes)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_export(rows: list[dict], out_dir: Path, name: str) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    for r in rows:
        validate_row(r)
    ordered = sorted(rows, key=lambda r: r["assessment_id"])
    data_path = out_dir / f"{name}.jsonl"
    with data_path.open("w", encoding="utf-8", newline="\n") as f:
        for r in ordered:
            f.write(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n")
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "file": data_path.name,
        "rows": len(ordered),
        "sha256": _sha256(data_path),
    }
    (out_dir / f"{name}.manifest.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2), encoding="utf-8"
    )
    return manifest


def verify_export(out_dir: Path, name: str) -> bool:
    manifest = json.loads((out_dir / f"{name}.manifest.json").read_text(encoding="utf-8"))
    data_path = out_dir / manifest["file"]
    return _sha256(data_path) == manifest["sha256"]
