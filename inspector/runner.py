from inspector.device.usbmux import list_devices
from inspector.device.basic_info import read_basic_info
from inspector.device.battery import read_battery
from inspector.device.diagnostics import read_diagnostics
from inspector.judge.heuristic import heuristic_judge
from inspector.report.exporter import write_report


def run_inspection(args):
    devices = list_devices()
    if not devices:
        raise RuntimeError("No iPhone detected.")

    udid = devices[0]  # PoC 阶段只取一个
    
    report = {
    "udid": udid,
    "basic": read_basic_info(udid),
    "battery": read_battery(udid),
    "diagnostics": read_diagnostics(udid),
    }


    # 官方强判定（可选）：用户手工提供
    report["official_check"] = load_official_json(getattr(args, "official", None))

    if not args.no_diagnostics:
        report["diagnostics"] = read_diagnostics(udid)

    if not args.no_judge:
        report["heuristic_judge"] = heuristic_judge(report)

    write_report(report, args.out)
