from inspector.utils.shell import run


def list_devices():
    out = run("idevice_id -l")
    return [line.strip() for line in out.splitlines() if line.strip()]
