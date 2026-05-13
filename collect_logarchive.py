import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path


def run(cmd, *, check=True):
    """Run a command and return CompletedProcess."""
    return subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=check
    )


def list_devices():
    """
    Return parsed JSON list from:
      pymobiledevice3 usbmux list
    This typically includes UniqueDeviceID, DeviceName, ConnectionType, etc.
    """
    cp = run(["pymobiledevice3", "usbmux", "list"], check=True)
    # 输出是 JSON
    return json.loads(cp.stdout)


def pick_device(devices, prefer_usb=True):
    """
    Pick one device from usbmux list results.
    Prefer USB connection when available.
    """
    if not devices:
        raise RuntimeError(
            "未发现任何 iOS 设备。请确认 USB 连接、已在手机上点过“信任此电脑”。"
        )

    if prefer_usb:
        usb = [d for d in devices if str(d.get("ConnectionType", "")).upper() == "USB"]
        if usb:
            return usb[0]

    # fallback: first device
    return devices[0]


def collect_logarchive(output_path, udid=None, timeout_seconds=None):
    """
    Collect logarchive via:
      pymobiledevice3 syslog collect <path>
    Optionally specify --udid if you有多台设备。
    """
    output_path = Path(output_path).expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = ["pymobiledevice3"]
    if udid:
        cmd += ["--udid", udid]
    cmd += ["syslog", "collect", str(output_path)]

    started_at = time.perf_counter()

    # 可选：设置超时（有些环境日志很大）
    try:
        cp = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(
            f"收集超时（>{timeout_seconds}s）。可增大 timeout 或换目录重试。"
        ) from e

    if cp.returncode != 0:
        raise RuntimeError(
            "pymobiledevice3 syslog collect 失败。\n"
            f"命令: {' '.join(cmd)}\n"
            f"STDOUT:\n{cp.stdout}\n"
            f"STDERR:\n{cp.stderr}\n"
        )

    if not output_path.exists():
        # 某些情况下工具可能输出到别处或失败但返回码异常，这里二次保险
        raise RuntimeError(f"命令执行成功但未找到输出文件: {output_path}")

    elapsed_seconds = round(time.perf_counter() - started_at, 3)
    return {
        "output_path": str(output_path),
        "elapsed_seconds": elapsed_seconds,
    }


def main():
    # 1) 找设备
    devices = list_devices()
    d = pick_device(devices, prefer_usb=True)
    udid = d.get("UniqueDeviceID")
    name = d.get("DeviceName", "iPhone")
    conn = d.get("ConnectionType", "USB")

    # 2) 设定输出路径
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = Path.cwd() / f"{name}_{conn}_{ts}.logarchive"

    # 3) 采集
    print(f"选中设备: {name} ({conn}) UDID={udid}")
    print(f"开始导出 logarchive -> {out}")
    result = collect_logarchive(out, udid=udid, timeout_seconds=None)

    print(f"✅ 导出完成: {result['output_path']}")
    print(f"耗时: {result['elapsed_seconds']}s")
    print("你可以用 macOS Console.app 直接打开该 .logarchive 查看与过滤。")


if __name__ == "__main__":
    main()
