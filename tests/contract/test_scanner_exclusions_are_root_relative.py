"""The source scanners exclude by path components below the source root.

Matching exclusions against the absolute path made a checkout that lives
beneath a directory named like an exclusion (for example a worktree under
``~/.l9/``) scan as an empty tree: the source identity, tracked-file
inventory and release bundle then held zero files.
"""

from __future__ import annotations

import importlib.util
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"


def _load(name: str):
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(
        f"{name}_root_relative_test", SCRIPTS / f"{name}.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _tree(tmp_path: Path) -> Path:
    # Every ancestor name below is itself an excluded component.
    root = tmp_path / ".l9" / ".venv" / "dist" / "repo"
    for relative in ("src/pkg/a.py", "docs/b.md", ".venv/lib/c.py", "src/__pycache__/a.pyc"):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x\n", encoding="utf-8")
    return root


def test_source_identity_scans_a_root_beneath_excluded_names(tmp_path: Path) -> None:
    root = _tree(tmp_path)
    files = _load("release_identity").source_files(root)
    assert sorted(path.relative_to(root).as_posix() for path in files) == [
        "docs/b.md",
        "src/pkg/a.py",
    ]


def test_tracked_files_scan_a_root_beneath_excluded_names(tmp_path: Path) -> None:
    root = _tree(tmp_path)
    records = _load("update_tracked_files").tracked_records(root)
    assert sorted(record["path"] for record in records) == ["docs/b.md", "src/pkg/a.py"]


def test_release_bundle_scans_a_root_beneath_excluded_names(tmp_path: Path) -> None:
    root = _tree(tmp_path)
    target = tmp_path / "bundle.zip"
    _load("release_identity").deterministic_zip(root, target)
    with zipfile.ZipFile(target) as archive:
        names = sorted(archive.namelist())
    assert "src/pkg/a.py" in names and "docs/b.md" in names
    assert not any(name.startswith(".venv/") or "__pycache__" in name for name in names)
