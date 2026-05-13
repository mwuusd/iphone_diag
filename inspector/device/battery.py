from inspector.utils.shell import run


def read_battery(udid):
    out = run(f'ideviceinfo -u "{udid}" -q com.apple.mobile.battery')
    data = {}
    for line in out.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip()
    return data
