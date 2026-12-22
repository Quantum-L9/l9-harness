"""The build record names the commit it was built from, and only when that is true."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def _load():
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(
        "finalize_distribution_under_test", SCRIPTS / "finalize_distribution.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _git(root: Path, *arguments: str) -> str:
    return subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",
            *arguments,
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    (tmp_path / "docs/validation").mkdir(parents=True)
    (tmp_path / "docs/validation/repository-validation.json").write_text("{}\n", encoding="utf-8")
    (tmp_path / "source.py").write_text("x = 1\n", encoding="utf-8")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "source.py", "docs/validation/repository-validation.json")
    _git(tmp_path, "commit", "-q", "-m", "source")
    return tmp_path


def test_a_clean_checkout_is_named_by_its_commit(checkout: Path) -> None:
    assert _load().source_commit(checkout) == _git(checkout, "rev-parse", "HEAD")


def test_the_validation_report_a_build_rewrites_does_not_hide_the_commit(checkout: Path) -> None:
    (checkout / "docs/validation/repository-validation.json").write_text("[]\n", encoding="utf-8")
    assert _load().source_commit(checkout) == _git(checkout, "rev-parse", "HEAD")


def test_changed_sources_are_not_credited_to_the_commit(checkout: Path) -> None:
    (checkout / "source.py").write_text("x = 2\n", encoding="utf-8")
    module = _load()
    assert module.source_commit(checkout) == module.UNKNOWN_COMMIT


@pytest.mark.parametrize("where", ["outside a checkout", "inside another checkout"])
def test_an_unpacked_source_archive_has_no_commit(
    where: str, tmp_path: Path, checkout: Path
) -> None:
    root = (
        checkout / "unpacked" if where == "inside another checkout" else tmp_path.parent / "alone"
    )
    root.mkdir(exist_ok=True)
    module = _load()
    assert module.source_commit(root) == module.UNKNOWN_COMMIT
