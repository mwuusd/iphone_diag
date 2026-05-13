import argparse

from inspector.runner import run_inspection


def main():
    parser = argparse.ArgumentParser(
        prog="iphone_diag", description="Inspect iPhone hardware and parts authenticity"
    )

    sub = parser.add_subparsers(dest="command")

    inspect = sub.add_parser("inspect", help="Inspect connected iPhone")
    inspect.add_argument("--out", default="report.json", help="Output JSON file")
    inspect.add_argument("--no-diagnostics", action="store_true")
    inspect.add_argument("--no-judge", action="store_true")
    inspect.add_argument(
        "--with-logs",
        action="store_true",
        help="Collect logarchive/sysdiagnose and filter battery/screen/camera entries",
    )
    inspect.add_argument(
        "--logs-out-dir",
        default="logs",
        help="Directory to store raw and filtered log artifacts",
    )
    inspect.add_argument(
        "--no-log-filter",
        action="store_true",
        help="Collect raw logs only, skip subsystem-based filtering",
    )
    inspect.add_argument(
        "--logarchive-only",
        action="store_true",
        help="Collect only logarchive and skip sysdiagnose collection",
    )

    args = parser.parse_args()

    if args.command == "inspect":
        run_inspection(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
