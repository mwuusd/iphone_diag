from pathlib import Path
import shutil
import time

from inspector.utils.shell import run


def _collect_with_command(command: str, output_path: Path) -> dict:
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        run(command)
        return {
            "ok": True,
            "output_path": str(output_path),
            "command": command,
        }
    except RuntimeError as exc:
        return {
            "ok": False,
            "output_path": str(output_path),
            "command": command,
            "error": str(exc),
        }


def _tool_missing_result(tool_name: str, output_path: Path, command: str) -> dict:
    return {
        "ok": False,
        "output_path": str(output_path),
        "command": command,
        "error": (
            f"{tool_name} not found on PATH. Install it first and retry "
            f"(for example: python -m pip install pymobiledevice3)."
        ),
    }


def collect_logarchive(udid: str, out_dir: str) -> dict:
    raw_dir = Path(out_dir) / udid / "raw" / "logarchive"
    output_path = raw_dir / "iphone.logarchive"
    command = f'pymobiledevice3 syslog collect "{output_path}"'
    started_at = time.perf_counter()

    if shutil.which("pymobiledevice3") is None:
        result = _tool_missing_result("pymobiledevice3", output_path, command)
    else:
        result = _collect_with_command(command, output_path)

    result["elapsed_seconds"] = round(time.perf_counter() - started_at, 3)
    return result


def collect_sysdiagnose(udid: str, out_dir: str) -> dict:
    raw_dir = Path(out_dir) / udid / "raw" / "sysdiagnose"
    output_path = raw_dir / "sysdiagnose.tar.gz"
    command = f'pymobiledevice3 diagnostics sysdiagnose -o "{output_path}"'
    if shutil.which("pymobiledevice3") is None:
        return _tool_missing_result("pymobiledevice3", output_path, command)
    return _collect_with_command(command, output_path)
