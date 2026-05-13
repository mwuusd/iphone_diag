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
    inspect.add_argument("--official", default=None, help="Path to official parts history json (manual input)")


    args = parser.parse_args()

    if args.command == "inspect":
        run_inspection(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
