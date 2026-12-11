"""Observation collection must stay inside the execution workspace.

Regression for R-HOBS-F3 (campaign rem-ci-meta-topo): ``execute_step`` copied
every file an ``observationGlobs`` pattern matched and rejected only a symlink
in the final path component. A symlinked *directory* committed in the subject
repository (``reports -> /some/host/path``) therefore made the host-side
collector copy files from outside the workspace into the run's evidence, even
under the container adapter whose step could never read them.
"""

from __future__ import annotations

import sys
from pathlib import Path

from l9_harness.domain.digests import digest_bytes
from l9_harness.execution.engine import execute_step

SECRET = b'{"secret": "outside the workspace"}'


def _capability(globs: list[str]) -> dict[str, object]:
    return {
        "argv": [sys.executable, "-c", "pass"],
        "checkId": "l9.tests",
        "version": "1.0.0",
        "configurationDigest": digest_bytes(b"config"),
        "subjectDigest": digest_bytes(b"subject"),
        "observationGlobs": globs,
        "environmentAllowlist": [],
    }


def _step() -> dict[str, object]:
    return {"timeoutSeconds": 30, "network": "allowed"}


def _layout(tmp_path: Path) -> tuple[Path, Path]:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.json").write_bytes(SECRET)
    repo = tmp_path / "repo"
    repo.mkdir()
    return repo, outside


def _copied_bytes(output: Path) -> list[bytes]:
    observations = output / "observations"
    if not observations.exists():
        return []
    return [path.read_bytes() for path in sorted(observations.rglob("*")) if path.is_file()]


def test_symlinked_directory_is_not_followed_out_of_the_workspace(tmp_path: Path) -> None:
    repo, outside = _layout(tmp_path)
    (repo / "reports").symlink_to(outside, target_is_directory=True)
    output = tmp_path / "run"

    record = execute_step(_step(), _capability(["reports/*.json"]), repo, "run-1", output)

    assert record["observationRefs"] == []
    assert SECRET not in _copied_bytes(output)


def test_nested_symlinked_directory_is_not_followed(tmp_path: Path) -> None:
    repo, outside = _layout(tmp_path)
    (repo / "build").mkdir()
    (repo / "build" / "reports").symlink_to(outside, target_is_directory=True)
    output = tmp_path / "run"

    record = execute_step(_step(), _capability(["build/*/*.json"]), repo, "run-1", output)

    assert record["observationRefs"] == []
    assert SECRET not in _copied_bytes(output)


def test_symlinked_directory_inside_the_workspace_is_not_followed(tmp_path: Path) -> None:
    repo, _ = _layout(tmp_path)
    (repo / "real").mkdir()
    (repo / "real" / "obs.json").write_bytes(b"{}")
    (repo / "alias").symlink_to(repo / "real", target_is_directory=True)
    output = tmp_path / "run"

    record = execute_step(_step(), _capability(["*/obs.json"]), repo, "run-1", output)

    assert [ref["sourcePath"] for ref in record["observationRefs"]] == ["real/obs.json"]


def test_regular_nested_observations_are_still_collected(tmp_path: Path) -> None:
    repo, _ = _layout(tmp_path)
    (repo / "reports").mkdir()
    (repo / "reports" / "a.json").write_bytes(b'{"a": 1}')
    (repo / "reports" / "b.json").write_bytes(b'{"b": 2}')
    output = tmp_path / "run"

    record = execute_step(_step(), _capability(["reports/*.json"]), repo, "run-1", output)

    assert [ref["sourcePath"] for ref in record["observationRefs"]] == [
        "reports/a.json",
        "reports/b.json",
    ]
    assert (output / "observations" / "reports" / "a.json").read_bytes() == b'{"a": 1}'
