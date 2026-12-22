from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "FILETREE.md"
# Kept identical across release_identity.py, update_filetree.py,
# update_manifest.py, and update_tracked_files.py: the four scanners must agree
# on the source graph or the manifest and the identity record drift apart.
# Entries are matched against every path COMPONENT below the scanned root
# (never its ancestors, which may legitimately be named ".l9" and the like), so
# a bare filename here excludes that file as well as a directory of that name.
#
# ".claude", ".cursor", ".cursor-commands", ".l9" and ".mcp.json" are
# tool-plane artifacts the governance/agent tooling writes into a working copy.
# None is tracked, none appears in the approved source graph, and ".claude" is
# a directory of symlinks that made source_files() abort outright.
EXCLUDED_DIRS = {
    ".git",
    ".venv",
    ".claude",
    ".cursor",
    ".l9",
    ".mcp.json",
    ".cursor-commands",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}


def source_paths(root: Path = ROOT) -> list[str]:
    # The file tree lists itself, so its own entry is named here instead of
    # being found by the scan: found by the scan, a first generation wrote one
    # entry fewer than the next run (see update_manifest.records).
    relatives = {OUTPUT.relative_to(ROOT).as_posix()}
    relatives.update(
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file()
        and not path.is_symlink()
        and not any(part in EXCLUDED_DIRS for part in path.relative_to(root).parts)
    )
    return sorted(relatives)


def render(paths: list[str]) -> str:
    lines = [
        "# File Tree",
        "",
        "Deterministic source-pack inventory. Built distribution artifacts are indexed by `dist/distribution-manifest.json` and are intentionally excluded here to avoid a source-to-output identity cycle.",
        "",
        f"Source-pack files: **{len(paths)}**",
        "",
    ]
    lines.extend(f"- `{path}`" for path in paths)
    return "\n".join(lines) + "\n"


def main() -> None:
    paths = source_paths()
    OUTPUT.write_text(render(paths), encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(ROOT)} with {len(paths)} paths")


if __name__ == "__main__":
    main()
