"""SDK 2.1.1 producer contract versus the harness diagnostic validator.

D1: the development fixtures in fixtures/sdk/valid must satisfy the exact
schema genuine observations are produced under.
D2: genuine SDK observations omit producer.buildDigest (the SDK sets it only
when supplied); the diagnostic path must accept that, and still reject a
digest that is present but malformed.
"""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import jsonschema
import pytest

from l9_harness.conformance.producer import run_producer_fixtures
from l9_harness.observations.index import build_index
from l9_harness.observations.validate import validate_observation

ROOT = Path(__file__).resolve().parents[2]
SDK_SCHEMA = ROOT / "tests/fixtures/sdk-contract/l9-ci-sdk-2.1.1/observation.schema.json"
SDK_SCHEMA_SHA256 = "219cbd11edb958e09578d0450469acdd85c357d18ca1de9356cd270290c56b6a"
NIGHTLY = ROOT / "tests/fixtures/sdk-observation-bundle/nightly-49089340838-l9-harness"
VALID = sorted((ROOT / "fixtures/sdk/valid").glob("*.json"))
GENUINE = sorted((NIGHTLY / "observations").glob("*.json"))


def _validator() -> jsonschema.Draft202012Validator:
    assert hashlib.sha256(SDK_SCHEMA.read_bytes()).hexdigest() == SDK_SCHEMA_SHA256
    return jsonschema.Draft202012Validator(json.loads(SDK_SCHEMA.read_text()))


def test_preserved_genuine_bytes_match_provenance():
    provenance = json.loads((NIGHTLY / "provenance.json").read_text())
    for name, digest in provenance["files"].items():
        assert "sha256:" + hashlib.sha256((NIGHTLY / name).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("path", VALID, ids=lambda path: path.name)
def test_development_fixture_satisfies_sdk_schema(path):
    errors = [error.message for error in _validator().iter_errors(json.loads(path.read_text()))]
    assert errors == []


def test_invalid_fixture_stays_invalid_under_sdk_schema():
    document = json.loads((ROOT / "fixtures/sdk/invalid/missing-fields.json").read_text())
    assert list(_validator().iter_errors(document))


@pytest.mark.parametrize("path", GENUINE, ids=lambda path: path.name)
def test_genuine_sdk_observation_without_build_digest_passes_preflight(path):
    document = json.loads(path.read_text())
    assert "buildDigest" not in document["producer"]
    assert list(_validator().iter_errors(document)) == []
    subject = json.loads((NIGHTLY / "subject.json").read_text())
    valid, reasons, _ = validate_observation(path, subject)
    assert (valid, reasons) == (True, [])


def test_genuine_failed_observation_is_evidence_not_a_projection_failure():
    # repository-metadata reports a genuine failure (manifest drift); the
    # observation itself is structurally valid evidence of that failure.
    path = NIGHTLY / "observations/repository-metadata.json"
    assert json.loads(path.read_text())["execution"]["status"] == "failed"
    subject = json.loads((NIGHTLY / "subject.json").read_text())
    assert validate_observation(path, subject)[0]


def test_genuine_bundle_indexes_and_conforms(tmp_path):
    subject = json.loads((NIGHTLY / "subject.json").read_text())
    index = build_index(GENUINE, subject, portable_root=NIGHTLY)
    assert index["counts"] == {"total": 3, "structurallyValid": 3, "invalid": 0}
    shutil.copytree(NIGHTLY / "observations", tmp_path / "observations")
    report = run_producer_fixtures(tmp_path / "observations", subject)
    assert report["pass"], report


@pytest.mark.parametrize(
    "digest",
    [
        None,
        "",
        {"algorithm": "sha256"},
        {"algorithm": "sha256", "value": "Z" * 64},
        {"algorithm": "sha256", "value": "a" * 63},
        {"algorithm": "md5", "value": "a" * 64},
        {"algorithm": "sha256", "value": "a" * 64, "extra": 1},
    ],
)
def test_malformed_build_digest_is_rejected(tmp_path, digest):
    document = json.loads(GENUINE[0].read_text())
    document["producer"]["buildDigest"] = digest
    path = tmp_path / "observation.json"
    path.write_text(json.dumps(document))
    valid, reasons, _ = validate_observation(path, document["subject"])
    assert not valid
    assert "producer:invalid-buildDigest" in reasons


def test_well_formed_build_digest_is_accepted(tmp_path):
    document = json.loads(GENUINE[0].read_text())
    document["producer"]["buildDigest"] = {"algorithm": "sha256", "value": "b" * 64}
    path = tmp_path / "observation.json"
    path.write_text(json.dumps(document))
    assert validate_observation(path, document["subject"])[:2] == (True, [])


def test_missing_producer_version_is_still_rejected(tmp_path):
    document = json.loads(GENUINE[0].read_text())
    del document["producer"]["version"]
    path = tmp_path / "observation.json"
    path.write_text(json.dumps(document))
    valid, reasons, _ = validate_observation(path, document["subject"])
    assert not valid
    assert "producer:missing-version" in reasons


def test_genuine_observation_wrong_subject_is_rejected():
    subject = json.loads((NIGHTLY / "subject.json").read_text())
    subject["revision"]["commit"] = "0" * 39 + "1"
    valid, reasons, _ = validate_observation(GENUINE[0], subject)
    assert not valid
    assert "EVIDENCE_SUBJECT_MISMATCH" in reasons
