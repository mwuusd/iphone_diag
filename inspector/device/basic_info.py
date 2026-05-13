from inspector.utils.shell import run


def read_basic_info(udid):
    return {
        "name": run(f'ideviceinfo -u "{udid}" -k DeviceName'),
        "model": run(f'ideviceinfo -u "{udid}" -k ProductType'),
        "ios": run(f'ideviceinfo -u "{udid}" -k ProductVersion'),
    }
