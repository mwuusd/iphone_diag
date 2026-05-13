# iPhone Diagnostics (iphone_diag)

A lightweight Python CLI project for collecting iPhone diagnostics, exporting JSON reports, and producing a basic heuristic battery assessment.

## What this project does

- Detects connected iPhone devices
- Reads basic device information (name, model, iOS version)
- Reads battery diagnostics from `ideviceinfo`
- Optionally reads extended diagnostics from `idevicediagnostics`
- Optionally collects `logarchive` and `sysdiagnose` via `pymobiledevice3`
- Filters collected logs to battery/screen/camera related entries by subsystem keywords
- Produces a simple battery heuristic (`ok` / `suspect` / `unknown`)
- Writes report output as UTF-8 JSON

## Project Dependencies

### Runtime

- Python 3.10+ (validated on Python 3.13)

### External iOS Tooling

Install these command-line tools on the host machine:

- `idevice_id`
- `ideviceinfo`
- `idevicediagnostics`
- `pymobiledevice3`

If these tools are missing, device collection will fail or return partial data.

### Optional Dev Tools

- `ruff` (lint)
- `black` (format check)

## Repository Layout

- `main.py` - top-level CLI entrypoint
- `inspector/cli.py` - argument parsing and CLI command wiring
- `inspector/runner.py` - orchestration flow for inspection
- `inspector/device/` - device/battery/diagnostics readers
- `inspector/judge/heuristic.py` - heuristic decision logic
- `inspector/report/exporter.py` - JSON report writer
- `inspector/utils/shell.py` - subprocess shell runner
- `tests/` - unit tests

## Setup

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If you manage dependencies with a requirements file later:

```powershell
python -m pip install -r requirements.txt
```

## Run Wizard (Step-by-step)

Use this as a quick run guide from zero to report.

1. **Prepare the phone**
   - Connect iPhone via USB.
   - Unlock the phone.
   - Tap **Trust This Computer** if prompted.

2. **Verify Python environment**

```powershell
python --version
```

3. **Run CLI inspection (default output: `report.json`)**

```powershell
python main.py inspect
```

4. **Customize output path if needed**

```powershell
python main.py inspect --out my_report.json
```

5. **Skip optional stages when troubleshooting**

```powershell
python main.py inspect --no-diagnostics
python main.py inspect --no-judge
```

6. **Collect and filter logs (optional)**

```powershell
python main.py inspect --with-logs
python main.py inspect --with-logs --logs-out-dir artifacts
python main.py inspect --with-logs --no-log-filter
python main.py inspect --with-logs --logarchive-only
```

7. **Open the generated JSON report**
   - Default file: `report.json`
   - Custom file: whatever was set via `--out`

## CLI Reference

### Show help

```powershell
python main.py --help
python -m inspector.cli --help
```

### Main command

```powershell
python main.py inspect [--out report.json] [--no-diagnostics] [--no-judge] [--with-logs] [--logs-out-dir logs] [--no-log-filter] [--logarchive-only]
```

### Log filtering rules

- Battery logs: subsystem contains `battery` or `power` or `PowerLog` or `thermal`
- Screen logs: subsystem contains `display` or `backlight` or `graphics` or `HID`
- Camera logs: subsystem contains `camera` or `isp` or `avfoundation` or `truedepth`

Filtered logs are saved separately per source (`logarchive`, `sysdiagnose`) and category (`battery`, `screen`, `camera`).

## Build, Test, and Lint

### Syntax check

```powershell
python -m compileall .
```

### Run tests

```powershell
python -m unittest discover -s tests -p "test*.py"
```

### Run one test file/class/method

```powershell
python -m unittest tests.test_entrypoints
python -m unittest tests.test_entrypoints.TestEntrypoints
python -m unittest tests.test_entrypoints.TestEntrypoints.test_main_help_runs
```

### Lint (if installed)

```powershell
python -m ruff check .
python -m black --check .
```

## Known Limitations

- Inspection flow currently targets the first detected device in the CLI runner.
- Heuristic logic is intentionally minimal and currently battery-focused.
- External tooling availability and iPhone trust state directly affect results.

## Troubleshooting

- **`No iPhone detected.`**
  - Reconnect USB, unlock the device, and confirm trust prompt.
- **Command not found (`ideviceinfo`, etc.)**
  - Install missing iOS tooling and verify each binary is on `PATH`.
- **Empty or partial diagnostics**
  - Run with `--no-diagnostics` to isolate core data collection.

## Agent Guidance

If you are an autonomous coding agent, see `AGENTS.md` for coding rules, command baselines, style guidance, and known project caveats.
