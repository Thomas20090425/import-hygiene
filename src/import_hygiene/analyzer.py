from __future__ import annotations

import ast
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


STD_LIB = set(sys.stdlib_module_names)


@dataclass
class AnalysisResult:
    project_root: str
    declared: list[str]
    imported_third_party: list[str]
    missing: list[str]
    unused: list[str]

    def to_dict(self) -> dict:
        return {
            "project_root": self.project_root,
            "declared": self.declared,
            "imported_third_party": self.imported_third_party,
            "missing": self.missing,
            "unused": self.unused,
        }


def _normalize_dep_name(name: str) -> str:
    name = name.strip()
    name = re.split(r"[<>=!~\[]", name, maxsplit=1)[0]
    return name.strip().replace("-", "_").lower()


def _iter_python_files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*.py"):
        parts = set(path.parts)
        if ".venv" in parts or "venv" in parts or "__pycache__" in parts:
            continue
        if path.name.startswith("test_") or path.match("*/tests/*"):
            continue
        yield path


def _top_level_from_import(node: ast.AST) -> set[str]:
    out: set[str] = set()
    if isinstance(node, ast.Import):
        for alias in node.names:
            out.add(alias.name.split(".")[0])
    elif isinstance(node, ast.ImportFrom):
        if node.level == 0 and node.module:
            out.add(node.module.split(".")[0])
    return out


def _read_requirements_txt(path: Path) -> set[str]:
    deps: set[str] = set()
    if not path.exists():
        return deps
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("-r "):
            continue
        deps.add(_normalize_dep_name(line))
    return deps


def _read_pyproject_deps(path: Path) -> set[str]:
    deps: set[str] = set()
    if not path.exists():
        return deps

    text = path.read_text(encoding="utf-8")
    # Lightweight parser for project.dependencies list
    match = re.search(r"(?ms)^\[project\].*?^dependencies\s*=\s*\[(.*?)\]", text)
    if not match:
        return deps

    block = match.group(1)
    for dep in re.findall(r'"([^"]+)"', block):
        deps.add(_normalize_dep_name(dep))
    return deps


def _collect_declared_deps(root: Path) -> set[str]:
    return _read_requirements_txt(root / "requirements.txt") | _read_pyproject_deps(root / "pyproject.toml")


def _collect_imported_third_party(root: Path) -> set[str]:
    imports: set[str] = set()
    for py in _iter_python_files(root):
        try:
            tree = ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            imports |= _top_level_from_import(node)

    third_party: set[str] = set()
    root_names = {p.name for p in root.iterdir() if p.is_dir()} | {p.stem for p in root.glob("*.py")}

    for mod in imports:
        n = mod.replace("-", "_").lower()
        if n in STD_LIB:
            continue
        if mod in root_names or n in root_names:
            continue
        third_party.add(n)

    return third_party


def analyze_project(root: Path) -> AnalysisResult:
    root = root.resolve()
    declared = _collect_declared_deps(root)
    imported = _collect_imported_third_party(root)

    missing = sorted(imported - declared)
    unused = sorted(declared - imported)

    return AnalysisResult(
        project_root=str(root),
        declared=sorted(declared),
        imported_third_party=sorted(imported),
        missing=missing,
        unused=unused,
    )


def result_as_text(result: AnalysisResult) -> str:
    lines = [f"Project: {result.project_root}"]
    lines.append(f"Declared deps ({len(result.declared)}): {', '.join(result.declared) if result.declared else '-'}")
    lines.append(
        f"Imported third-party ({len(result.imported_third_party)}): {', '.join(result.imported_third_party) if result.imported_third_party else '-'}"
    )
    lines.append(f"Missing deps ({len(result.missing)}): {', '.join(result.missing) if result.missing else '-'}")
    lines.append(f"Possibly unused deps ({len(result.unused)}): {', '.join(result.unused) if result.unused else '-'}")
    return "\n".join(lines)


def result_as_json(result: AnalysisResult) -> str:
    return json.dumps(result.to_dict(), indent=2)
