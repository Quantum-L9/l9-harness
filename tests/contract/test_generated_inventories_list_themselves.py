"""A generated inventory lists itself whether or not it exists yet.

``MANIFEST.md`` and ``FILETREE.md`` both carry a row for themselves. Their
generators found that row by scanning the tree, so a first generation (no
output file yet) wrote one row fewer than the next run: 367 rows, then 368.
The committed bytes were reproducible only from a tree that already held them.

That breaks any check that regenerates from a tree with the output removed,
which is what ``l9-ci-sdk``'s declared ``command`` generator verification does
so that a generator writing nothing can never "reproduce" the committed file
(``.l9/repository-manifest.json`` declares this repository's generator).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
DECLARATION = ROOT / ".l9" / "repository-manifest.json"


def _load(name: str):
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(
        f"{name}_lists_itself_test", SCRIPTS / f"{name}.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _tree(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    for relative in ("src/pkg/a.py", "docs/b.md", "ZEBRA.md"):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("x\n", encoding="utf-8")
    return root


def test_manifest_inventory_is_the_same_before_and_after_its_first_write(
    tmp_path: Path,
) -> None:
    root = _tree(tmp_path)
    module = _load("update_manifest")

    before = module.records(root)
    (root / "MANIFEST.md").write_text("generated\n", encoding="utf-8")
    after = module.records(root)

    assert before == after
    assert [path for path, _ in before] == [
        "MANIFEST.md",
        "ZEBRA.md",
        "docs/b.md",
        "src/pkg/a.py",
    ]
    assert dict(before)["MANIFEST.md"] == "documentation"


def test_filetree_inventory_is_the_same_before_and_after_its_first_write(
    tmp_path: Path,
) -> None:
    root = _tree(tmp_path)
    module = _load("update_filetree")

    before = module.source_paths(root)
    (root / "FILETREE.md").write_text("generated\n", encoding="utf-8")
    after = module.source_paths(root)

    assert before == after
    assert before == ["FILETREE.md", "ZEBRA.md", "docs/b.md", "src/pkg/a.py"]


def test_declared_manifest_generator_is_this_repository_s_own() -> None:
    declaration = json.loads(DECLARATION.read_text(encoding="utf-8"))

    assert declaration["schema"] == "l9.repository-manifest-generator/v1"
    assert declaration["manifest"] == "MANIFEST.md"
    generator = declaration["generator"]
    assert generator["kind"] == "command"
    script = generator["argv"][-1]
    assert script == "scripts/update_manifest.py"
    assert (ROOT / script).is_file()
    assert ROOT / declaration["manifest"] == _load("update_manifest").OUTPUT
