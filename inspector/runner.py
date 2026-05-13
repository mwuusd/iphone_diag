from inspector.device.usbmux import list_devices
from inspector.device.basic_info import read_basic_info
from inspector.device.battery import read_battery
from inspector.device.diagnostics import read_diagnostics
from inspector.device.logs import collect_logarchive, collect_sysdiagnose
from inspector.judge.heuristic import heuristic_judge
from inspector.logs.filtering import filter_log_file_by_rules
from inspector.report.exporter import write_report


def run_inspection(args):
    devices = list_devices()
    if not devices:
        raise RuntimeError("No iPhone detected.")

    udid = devices[0]  # PoC stage: pick first device only

    report = {
        "udid": udid,
        "basic": read_basic_info(udid),
        "battery": read_battery(udid),
    }

    if not args.no_diagnostics:
        report["diagnostics"] = read_diagnostics(udid)

    if not args.no_judge:
        report["heuristic_judge"] = heuristic_judge(report)

    if args.with_logs:
        logarchive = collect_logarchive(udid, args.logs_out_dir)
        sysdiagnose = None
        if not args.logarchive_only:
            sysdiagnose = collect_sysdiagnose(udid, args.logs_out_dir)

        logs_report = {
            "raw": {
                "logarchive": logarchive,
            },
            "filtered": {},
        }
        if sysdiagnose is not None:
            logs_report["raw"]["sysdiagnose"] = sysdiagnose

        if not args.no_log_filter:
            if logarchive.get("ok"):
                logs_report["filtered"]["logarchive"] = filter_log_file_by_rules(
                    logarchive["output_path"],
                    f"{args.logs_out_dir}/{udid}/filtered/logarchive",
                )
            if sysdiagnose is not None and sysdiagnose.get("ok"):
                logs_report["filtered"]["sysdiagnose"] = filter_log_file_by_rules(
                    sysdiagnose["output_path"],
                    f"{args.logs_out_dir}/{udid}/filtered/sysdiagnose",
                )

        report["logs"] = logs_report

    write_report(report, args.out)
