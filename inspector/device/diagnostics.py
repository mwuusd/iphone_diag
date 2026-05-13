from inspector.utils.shell import run


def read_diagnostics(udid):
    result = {}

    try:
        result["gasgauge"] = run(f'idevicediagnostics -u "{udid}" diagnostics gasgauge')
    except Exception as e:
        result["gasgauge_error"] = str(e)

    try:
        result["all"] = run(f'idevicediagnostics -u "{udid}" diagnostics all')
    except Exception as e:
        result["all_error"] = str(e)

    return result
