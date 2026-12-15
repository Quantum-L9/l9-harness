"""WP4 shadow witness, Harness hop: packaging genuine PR-path test evidence.

Core's pull-request path uploads an Analyze receipt (``l9.core-analyze-receipt/v4``)
and projects no ``l9.tests`` observation. The fixtures here are four genuine
PR-path receipts (pass, fail, error, authoritative empty selection) and the
``l9.tests`` observation SDK 2.3.0 projects from each, with provenance in
``tests/fixtures/core-pr-path-receipts/provenance.json``. The Assurance hop
(admission and evaluation) is proven on the same bytes in l9-assurance.

The harness only packages: it validates each observation against its own
subject, indexes it, preserves it with its receipt as a supporting artifact in
an assurance-input set, and verifies the set. These tests prove that packaging
keeps every byte, keeps the receipt-to-observation digest chain, binds each
observation to the revision Core tested (never the consumer's PR head), and
neither changes a disposition nor produces a second execution of one.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

from l9_harness.assurance_input.export import export_files
from l9_harness.assurance_input.manifest import create_manifest
from l9_harness.assurance_input.verify import verify_manifest
from l9_harness.domain.digests import digest_canonical
from l9_harness.observations.index import build_index
from l9_harness.observations.validate import validate_observation

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests/fixtures/core-pr-path-receipts"
DISPOSITIONS = ("pass", "fail", "error", "empty_selection")


def _provenance() -> dict[str, Any]:
    data: dict[str, Any] = json.loads((FIXTURE / "provenance.json").read_text())
    return data


def _entry(disposition: str) -> dict[str, Any]:
    entries = {item["disposition"]: item for item in _provenance()["receipts"]}
    return entries[disposition]


def _subject(repository: str, commit: str) -> dict[str, Any]:
    owner, name = repository.split("/")
    return {
        "kind": "git-revision",
        "repository": {"host": "github.com", "owner": owner, "name": name},
        "revision": {"commit": commit},
    }


def _own_subject(disposition: str) -> dict[str, Any]:
    entry = _entry(disposition)
    return _subject(entry["subject_repository"], entry["tested_revision"])


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _package(disposition: str, root: Path) -> dict[str, Any]:
    entry = _entry(disposition)
    observation = FIXTURE / entry["observation"]
    receipt = FIXTURE / entry["file"]
    subject = _own_subject(disposition)
    observations, supporting = export_files([observation], [receipt], root)
    index = build_index([root / item["path"] for item in observations], subject, portable_root=root)
    index_ref = digest_canonical(index, "observation-index")
    return create_manifest(
        {
            "subject": subject,
            "subjectIdentityDigest": digest_canonical(subject, "subject-identity"),
        },
        {"profileRef": "l9.pull-request"},
        {"algorithm": "sha256", "value": "0" * 64},
        index_ref,
        observations,
        supporting,
        True,
        [],
    )


def test_every_disposition_is_recorded_once() -> None:
    recorded = [item["disposition"] for item in _provenance()["receipts"]]
    assert sorted(recorded) == sorted(DISPOSITIONS)


@pytest.mark.parametrize("disposition", DISPOSITIONS)
def test_the_fixture_bytes_are_what_provenance_records(disposition: str) -> None:
    entry = _entry(disposition)
    assert _sha256(FIXTURE / entry["file"]) == entry["sha256"]
    assert _sha256(FIXTURE / entry["observation"]) == entry["observation_sha256"]


@pytest.mark.parametrize("disposition", DISPOSITIONS)
def test_the_observation_names_its_receipt_and_core_run(disposition: str) -> None:
    entry = _entry(disposition)
    receipt = json.loads((FIXTURE / entry["file"]).read_text())
    observation = json.loads((FIXTURE / entry["observation"]).read_text())
    artifact = next(a for a in observation["artifacts"] if a["name"] == "core-analyze-receipt")
    assert artifact["digest"] == {"algorithm": "sha256", "value": entry["sha256"]}
    assert receipt["core_sha"] == entry["core_sha"]
    assert receipt["tested_revision"] == entry["tested_revision"]
    assert observation["subject"] == _own_subject(disposition)
    assert observation["execution"]["runId"] == str(receipt["run_id"]) == str(entry["run_id"])
    assert observation["execution"]["status"] == entry["execution_status"]
    identity = f"{receipt['core_sha']}:{receipt['workflow_path']}:{receipt['workflow_blob']}"
    assert observation["check"]["configurationDigest"]["value"] == (
        hashlib.sha256(identity.encode("utf-8")).hexdigest()
    )


@pytest.mark.parametrize("disposition", DISPOSITIONS)
def test_the_observation_validates_against_its_own_revision(disposition: str) -> None:
    path = FIXTURE / _entry(disposition)["observation"]
    assert validate_observation(path, _own_subject(disposition))[:2] == (True, [])


@pytest.mark.parametrize(
    "disposition",
    [d for d in DISPOSITIONS if _entry(d)["consumer_head"] is not None],
)
def test_the_observation_is_refused_at_the_consumer_head(disposition: str) -> None:
    entry = _entry(disposition)
    assert entry["consumer_head"] != entry["tested_revision"]
    subject = _subject(entry["subject_repository"], entry["consumer_head"])
    valid, reasons, _ = validate_observation(FIXTURE / entry["observation"], subject)
    assert not valid
    assert "EVIDENCE_SUBJECT_MISMATCH" in reasons


@pytest.mark.parametrize("disposition", DISPOSITIONS)
def test_the_index_records_the_observation_as_is(disposition: str) -> None:
    entry = _entry(disposition)
    path = FIXTURE / entry["observation"]
    index = build_index([path], _own_subject(disposition), portable_root=FIXTURE)
    assert index["counts"] == {"total": 1, "structurallyValid": 1, "invalid": 0}
    (row,) = index["entries"]
    assert row["path"] == entry["observation"]
    assert row["rawDigest"] == {"algorithm": "sha256", "value": entry["observation_sha256"]}
    assert (row["checkId"], row["producerId"], row["producerVersion"]) == (
        "l9.tests",
        _provenance()["projection"]["producer"],
        _provenance()["projection"]["producer_version"],
    )


@pytest.mark.parametrize("disposition", DISPOSITIONS)
def test_packaging_preserves_the_receipt_chain(disposition: str, tmp_path: Path) -> None:
    entry = _entry(disposition)
    manifest = _package(disposition, tmp_path)
    assert verify_manifest(tmp_path, manifest) == []
    (observation,) = manifest["observations"]
    (receipt,) = manifest["supportingArtifacts"]
    assert observation["rawDigest"]["value"] == entry["observation_sha256"]
    assert receipt["rawDigest"]["value"] == entry["sha256"]
    packaged = json.loads((tmp_path / observation["path"]).read_text())
    artifact = next(a for a in packaged["artifacts"] if a["name"] == "core-analyze-receipt")
    assert artifact["digest"]["value"] == receipt["rawDigest"]["value"]
    assert (tmp_path / observation["path"]).read_bytes() == (
        FIXTURE / entry["observation"]
    ).read_bytes()
    assert manifest["subject"] == _own_subject(disposition)


@pytest.mark.parametrize("disposition", DISPOSITIONS)
def test_a_tampered_packaged_observation_fails_verification(
    disposition: str, tmp_path: Path
) -> None:
    manifest = _package(disposition, tmp_path)
    (observation,) = manifest["observations"]
    target = tmp_path / observation["path"]
    document = json.loads(target.read_text())
    document["execution"]["status"] = "passed" if disposition != "pass" else "failed"
    target.write_text(json.dumps(document))
    assert verify_manifest(tmp_path, manifest) == [f"digest:{observation['path']}"]


def test_packaging_executes_nothing_and_keeps_each_core_run_once(tmp_path: Path) -> None:
    runs = []
    for disposition in DISPOSITIONS:
        manifest = _package(disposition, tmp_path / disposition)
        (observation,) = manifest["observations"]
        packaged = json.loads((tmp_path / disposition / observation["path"]).read_text())
        assert packaged["execution"]["status"] == _entry(disposition)["execution_status"]
        runs.append((packaged["execution"]["runId"], packaged["execution"]["attempt"]))
    assert len(set(runs)) == len(DISPOSITIONS)
    assert sorted(run for run, _ in runs) == sorted(str(_entry(d)["run_id"]) for d in DISPOSITIONS)


def test_only_the_empty_selection_carries_the_producer_marker() -> None:
    for disposition in DISPOSITIONS:
        observation = json.loads((FIXTURE / _entry(disposition)["observation"]).read_text())
        marker = (observation.get("extensions") or {}).get("l9.tests")
        if disposition == "empty_selection":
            assert marker == {"selection": "authoritative_empty", "executed": 0}
        else:
            assert marker is None
