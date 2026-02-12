from pathlib import Path

from import_hygiene.analyzer import analyze_project


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_detects_missing_and_unused_dependencies(tmp_path: Path):
    write_file(
        tmp_path / "pyproject.toml",
        """
[project]
name = "demo"
dependencies = [
  "requests>=2.31",
  "numpy",
]
""",
    )
    write_file(
        tmp_path / "app.py",
        """
import requests
import pandas as pd
import json
""",
    )

    result = analyze_project(tmp_path)

    assert result.missing == ["pandas"]
    assert result.unused == ["numpy"]


def test_local_module_not_counted_as_third_party(tmp_path: Path):
    write_file(tmp_path / "requirements.txt", "rich\n")
    write_file(
        tmp_path / "main.py",
        """
import helper
from helper import tool
""",
    )
    write_file(tmp_path / "helper.py", "def tool():\n    return 1\n")

    result = analyze_project(tmp_path)

    assert result.missing == []
    assert result.unused == ["rich"]
