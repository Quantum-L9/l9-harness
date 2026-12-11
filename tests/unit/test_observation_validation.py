import json
from pathlib import Path

import pytest

from l9_harness.observations.index import build_index
from l9_harness.observations.validate import validate_observation

ROOT = Path(__file__).resolve().parents[2]


def test_valid_sdk_observation_passes_preflight():
    fixture = ROOT / "fixtures/sdk/valid/lint.json"
    subject = json.loads(fixture.read_text())["subject"]
    valid, reasons, _ = validate_observation(fixture, subject)
    assert valid
    assert reasons == []


def test_invalid_json_remains_in_index(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{")
    index = build_index([path], {"kind": "git-revision"}, portable_root=tmp_path)
    assert index["counts"] == {"total": 1, "structurallyValid": 0, "invalid": 1}
    assert index["entries"][0]["path"] == "broken.json"
    assert index["entries"][0]["canonicalPayloadDigest"] is None


def test_summary_count_mismatch_fails(tmp_path):
    fixture = json.loads((ROOT / "fixtures/sdk/valid/lint.json").read_text())
    fixture["summary"]["findingCount"] = 1
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(fixture))
    valid, reasons, _ = validate_observation(path, fixture["subject"])
    assert not valid
    assert "summary:finding-count-mismatch" in reasons


# R-HOBS-F4: the count check used isinstance(value, int), which admits JSON
# booleans (bool is an int subclass), and ``False == 0`` also satisfied the
# finding-count cross-check, so an observation with boolean summary counts
# passed preflight and producer conformance.
@pytest.mark.parametrize(
    "field", ["findingCount", "warningCount", "errorCount", "informationalCount"]
)
@pytest.mark.parametrize("value", [False, True])
def test_boolean_summary_count_is_rejected(tmp_path, field, value):
    fixture = json.loads((ROOT / "fixtures/sdk/valid/lint.json").read_text())
    fixture["summary"][field] = value
    path = tmp_path / "bool.json"
    path.write_text(json.dumps(fixture))
    valid, reasons, _ = validate_observation(path, fixture["subject"])
    assert not valid
    assert f"summary:invalid-{field}" in reasons
