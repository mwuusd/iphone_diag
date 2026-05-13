# AGENTS.md

Operational guidance for coding agents working in this repository.

## 1) Repository Snapshot

- Language: Python (observed `Python 3.13.x` in local environment).
- Primary code lives in `inspector/` and top-level scripts:
  - `main.py`
  - `__main__.py`
- No `pyproject.toml`, `setup.cfg`, `tox.ini`, `pytest.ini`, `Makefile`, or `requirements*.txt` detected.
- `tests/` directory exists with entrypoint regression tests.
- No CI configuration detected.

## 2) Cursor / Copilot Rules

- `.cursorrules`: not found.
- `.cursor/rules/`: not found.
- `.github/copilot-instructions.md`: not found.
- If these files are added later, treat them as higher-priority repo policy and update this document.

## 3) Environment Setup Commands

Use Windows PowerShell examples by default (repo is currently on Windows).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If this project gains pinned dependencies, install them with:

```powershell
python -m pip install -r requirements.txt
```

## 4) Run Commands (Current Working Options)

Show help:

```powershell
python main.py --help
python -m inspector.cli --help
```

Run the inspection command:

```powershell
python main.py inspect
python main.py inspect --out report.json
python main.py inspect --no-diagnostics
python main.py inspect --no-judge
python main.py inspect --with-logs
python main.py inspect --with-logs --logs-out-dir artifacts
python main.py inspect --with-logs --no-log-filter
```

## 5) Build / Lint / Test Commands

There is no formal build system, linter config, or test suite yet. Use these practical defaults.

### Build / Syntax Validation

```powershell
python -m compileall .
```

### Lint (if/when tools are installed)

```powershell
python -m ruff check .
python -m black --check .
```

If `ruff`/`black` are not project dependencies, do not enforce them in commits unless requested.

### Tests (current baseline)

Discover tests with stdlib unittest:

```powershell
python -m unittest discover -s tests -p "test*.py"
```

### Run a Single Test (important)

Run one test file:

```powershell
python -m unittest tests.test_entrypoints
```

Run one test class:

```powershell
python -m unittest tests.test_entrypoints.TestEntrypoints
```

Run one test method:

```powershell
python -m unittest tests.test_entrypoints.TestEntrypoints.test_main_help_runs
```

If pytest is introduced later, equivalent single-test command is:

```powershell
python -m pytest tests/test_entrypoints.py::TestEntrypoints::test_main_help_runs -q
```

## 6) External Tooling Assumptions

This code shells out to iOS tooling. Expect failures on machines without these commands:

- `idevice_id`
- `ideviceinfo`
- `idevicediagnostics`
- `pymobiledevice3` (for `logarchive` / `sysdiagnose` collection)

When adding tests, mock shell command execution instead of requiring real devices.

## 7) Code Style Guidelines

Follow existing repository style first; otherwise use these defaults.

### Imports

- Group imports in this order: stdlib, third-party, local.
- Keep one import per line unless importing from same module.
- Avoid unused imports.
- Prefer absolute imports inside this repo (`inspector...` or final agreed package path).

### Formatting

- Follow PEP 8.
- Use 4 spaces (no tabs).
- Keep lines near 88-100 chars max.
- Use trailing newline at end of file.
- Avoid unrelated formatting churn in touched files.

### Types

- Add type hints for new or modified functions when practical.
- Prioritize public functions and complex return values.
- Use builtin generics (`dict[str, str]`, `list[str]`) on Python 3.9+.
- Do not add heavy typing abstractions unless they clearly improve readability.

### Naming Conventions

- Functions/variables: `snake_case`.
- Constants: `UPPER_SNAKE_CASE`.
- Modules/files: `snake_case.py`.
- Classes (if introduced): `PascalCase`.
- Use descriptive names aligned with iPhone diagnostics domain.

### Functions and Structure

- Keep functions small and focused (single responsibility).
- Prefer straightforward procedural flow for CLI/data-collection steps.
- Extract helpers only when reused or when they remove non-trivial duplication.
- Do not introduce framework-like abstractions in this small codebase.

### Error Handling

- Raise explicit exceptions with actionable messages.
- Do not use bare `except:`; catch specific exception types.
- Preserve stderr/stdout context when shell commands fail.
- For best-effort collection (diagnostics), record partial failures without crashing whole report.

### Subprocess/Shell Usage

- Prefer argument lists to `subprocess.run(..., shell=True)` for new code.
- If shell invocation is required, quote user/device-derived values carefully.
- Always check return codes and surface clear errors.
- Centralize command execution through shared helper utilities when possible.

### JSON and Output

- Keep report keys stable once introduced.
- Use UTF-8 for file output.
- Prefer deterministic output formatting (`indent=2`) for human-readable reports.

### Comments and Docs

- Add comments only for non-obvious intent.
- Keep docstrings concise and behavior-focused.
- Update this file when commands/workflows change.

## 8) Testing Guidance for New Changes

- Add unit tests for parsing, judging heuristics, and command orchestration.
- Mock shell runner boundaries (`inspector.utils.shell.run`) in tests.
- Cover both success and failure paths for command execution.
- For bug fixes, add a regression test that fails before the fix.

## 9) Known Issues to Keep in Mind

- Test coverage is still minimal (currently focused on entrypoint behavior).
- Lint tooling is not pinned in project dependencies (`ruff`/`black` may be unavailable).

## 10) Agent Change Discipline

- Make surgical changes only; avoid unrelated refactors.
- Do not rewrite large files when a focused patch works.
- Validate with at least syntax check (`compileall`) after edits.
- If you add new commands/tools, document them in this file immediately.
