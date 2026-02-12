# Import Hygiene

A small CLI that catches dependency drift in Python projects by comparing what your code imports vs what your project declares.

## Problem

Dependency drift is common in fast-moving projects:

- New imports get added but never declared in `requirements.txt` / `pyproject.toml`
- Old dependencies remain declared even after code stops using them
- CI failures happen later (or only in fresh environments)

## Solution

`import-hygiene` statically scans Python source files and reports:

- **Missing dependencies**: imported by code but not declared
- **Possibly unused dependencies**: declared but not imported

It is lightweight, no network calls, and works as a pre-commit or CI gate.

## Setup

```bash
cd nightly-projects/2026-02-12-import-hygiene
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

Analyze current directory:

```bash
import-hygiene
```

Analyze another project:

```bash
import-hygiene /path/to/project
```

JSON output for tooling:

```bash
import-hygiene --json
```

Fail CI on missing deps:

```bash
import-hygiene --strict
```

## Architecture

- `src/import_hygiene/analyzer.py`
  - Parses Python AST imports
  - Reads dependencies from `requirements.txt` and `[project].dependencies` in `pyproject.toml`
  - Filters standard-library and local-module imports
- `src/import_hygiene/cli.py`
  - CLI argument parsing
  - Human-readable / JSON output
  - `--strict` exit behavior for CI
- `tests/test_analyzer.py`
  - Functional tests for missing/unused detection and local-module filtering

## Validation

Run tests:

```bash
python -m pytest -q
```

## Limitations

- Uses a lightweight parser for `pyproject.toml` dependency extraction (focuses on `[project].dependencies`)
- Does not resolve optional extras/groups or environment markers deeply
- Some imports map to differently named packages (e.g., `PIL` vs `pillow`) and may need manual allowlists in future

## Future Improvements

- Add configurable import-to-package mapping (`yaml` or `toml` allowlist)
- Parse Poetry/PDM dependency groups explicitly
- Add machine-readable SARIF output for code scanning platforms
- Include ignore rules for generated files and namespace packages

## Attribution

This project is an original implementation created by **Thomas20090425**.  
No external code was copied. Conceptually inspired by common dependency-audit workflows in Python tooling ecosystems.

## License

MIT License (see `LICENSE`).

---
Created on 2026-02-12 (UTC)
