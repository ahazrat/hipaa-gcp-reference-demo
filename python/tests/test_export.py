import pytest
from refdemo.export import SchemaError, validate_row, verify_export, write_export

ROWS = [
    {"assessment_id": "b", "tenant_id": "acme", "score": 7.5},
    {"assessment_id": "a", "tenant_id": "acme", "score": 9},
]


def test_same_input_same_checksum(tmp_path):
    m1 = write_export(ROWS, tmp_path / "one", "run")
    m2 = write_export(list(reversed(ROWS)), tmp_path / "two", "run")
    assert m1["sha256"] == m2["sha256"]  # row order does not matter, output is stable
    assert m1["rows"] == 2


def test_verify_detects_tampering(tmp_path):
    write_export(ROWS, tmp_path, "run")
    assert verify_export(tmp_path, "run")
    (tmp_path / "run.jsonl").write_text("tampered\n")
    assert not verify_export(tmp_path, "run")


def test_missing_column_rejected():
    with pytest.raises(SchemaError):
        validate_row({"assessment_id": "a", "tenant_id": "acme"})


def test_extra_columns_allowed():
    validate_row({"assessment_id": "a", "tenant_id": "acme", "score": 1, "new_col": "x"})
