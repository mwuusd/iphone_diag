import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from inspector.runner import run_inspection


class TestLogPipeline(unittest.TestCase):
    def _build_args(self, out_path: str) -> SimpleNamespace:
        return SimpleNamespace(
            out=out_path,
            no_diagnostics=True,
            no_judge=True,
            with_logs=True,
            logs_out_dir="logs",
            no_log_filter=False,
            logarchive_only=False,
        )

    def test_logs_are_collected_filtered_and_written_to_report(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_path = f"{td}/report.json"
            args = self._build_args(out_path)

            fake_logarchive = {
                "ok": True,
                "output_path": f"{td}/logs/dev/raw/logarchive/iphone.logarchive",
            }
            fake_sysdiagnose = {
                "ok": True,
                "output_path": f"{td}/logs/dev/raw/sysdiagnose/sysdiagnose.tar.gz",
            }

            with (
                patch("inspector.runner.list_devices", return_value=["dev"]),
                patch(
                    "inspector.runner.read_basic_info", return_value={"name": "iPhone"}
                ),
                patch(
                    "inspector.runner.read_battery",
                    return_value={"BatteryCurrentCapacity": "90"},
                ),
                patch(
                    "inspector.runner.collect_logarchive", return_value=fake_logarchive
                ),
                patch(
                    "inspector.runner.collect_sysdiagnose",
                    return_value=fake_sysdiagnose,
                ),
                patch(
                    "inspector.runner.filter_log_file_by_rules",
                    return_value={"categories": {"battery": {"matches": 1}}},
                ) as filter_mock,
            ):
                run_inspection(args)

            self.assertEqual(filter_mock.call_count, 2)

    def test_filtering_skips_failed_source(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_path = f"{td}/report.json"
            args = self._build_args(out_path)

            fake_logarchive = {
                "ok": False,
                "output_path": f"{td}/logs/dev/raw/logarchive/iphone.logarchive",
                "error": "collect failed",
            }
            fake_sysdiagnose = {
                "ok": True,
                "output_path": f"{td}/logs/dev/raw/sysdiagnose/sysdiagnose.tar.gz",
            }

            with (
                patch("inspector.runner.list_devices", return_value=["dev"]),
                patch(
                    "inspector.runner.read_basic_info", return_value={"name": "iPhone"}
                ),
                patch(
                    "inspector.runner.read_battery",
                    return_value={"BatteryCurrentCapacity": "90"},
                ),
                patch(
                    "inspector.runner.collect_logarchive", return_value=fake_logarchive
                ),
                patch(
                    "inspector.runner.collect_sysdiagnose",
                    return_value=fake_sysdiagnose,
                ),
                patch(
                    "inspector.runner.filter_log_file_by_rules",
                    return_value={"categories": {"battery": {"matches": 1}}},
                ) as filter_mock,
            ):
                run_inspection(args)

            self.assertEqual(filter_mock.call_count, 1)

    def test_logarchive_only_skips_sysdiagnose_collection(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_path = f"{td}/report.json"
            args = self._build_args(out_path)
            args.logarchive_only = True

            fake_logarchive = {
                "ok": True,
                "output_path": f"{td}/logs/dev/raw/logarchive/iphone.logarchive",
            }

            with (
                patch("inspector.runner.list_devices", return_value=["dev"]),
                patch(
                    "inspector.runner.read_basic_info", return_value={"name": "iPhone"}
                ),
                patch(
                    "inspector.runner.read_battery",
                    return_value={"BatteryCurrentCapacity": "90"},
                ),
                patch(
                    "inspector.runner.collect_logarchive", return_value=fake_logarchive
                ),
                patch(
                    "inspector.runner.collect_sysdiagnose"
                ) as collect_sysdiagnose_mock,
                patch(
                    "inspector.runner.filter_log_file_by_rules",
                    return_value={"categories": {"battery": {"matches": 1}}},
                ) as filter_mock,
            ):
                collect_sysdiagnose_mock.return_value = {
                    "ok": True,
                    "output_path": f"{td}/logs/dev/raw/sysdiagnose/sysdiagnose.tar.gz",
                }
                run_inspection(args)

            collect_sysdiagnose_mock.assert_not_called()
            self.assertEqual(filter_mock.call_count, 1)
