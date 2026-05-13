import tempfile
import unittest
from pathlib import Path

from inspector.logs.filtering import filter_log_file_by_rules


class TestLogFiltering(unittest.TestCase):
    def test_filters_battery_screen_camera_by_subsystem_keywords(self) -> None:
        lines = [
            "2026-01-01 subsystem=com.apple.powerd message=ok",
            "2026-01-01 subsystem=com.apple.display.backlight message=dim",
            "2026-01-01 subsystem=com.apple.avfoundation.camera message=start",
            "2026-01-01 subsystem=com.apple.bluetooth message=skip",
        ]

        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "source.log"
            source.write_text("\n".join(lines) + "\n", encoding="utf-8")

            out_dir = Path(td) / "filtered"
            result = filter_log_file_by_rules(str(source), str(out_dir))

            self.assertEqual(result["categories"]["battery"]["matches"], 1)
            self.assertEqual(result["categories"]["screen"]["matches"], 1)
            self.assertEqual(result["categories"]["camera"]["matches"], 1)

    def test_matching_is_case_insensitive(self) -> None:
        lines = [
            "subsystem=PowerLog.Core message=1",
            "subsystem=HID.EventDriver message=2",
            "subsystem=TrueDepth.Engine message=3",
        ]

        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "source.log"
            source.write_text("\n".join(lines) + "\n", encoding="utf-8")

            out_dir = Path(td) / "filtered"
            result = filter_log_file_by_rules(str(source), str(out_dir))

            self.assertEqual(result["categories"]["battery"]["matches"], 1)
            self.assertEqual(result["categories"]["screen"]["matches"], 1)
            self.assertEqual(result["categories"]["camera"]["matches"], 1)

    def test_writes_empty_files_when_no_matches(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "source.log"
            source.write_text(
                "subsystem=com.apple.bluetooth message=none\n", encoding="utf-8"
            )

            out_dir = Path(td) / "filtered"
            result = filter_log_file_by_rules(str(source), str(out_dir))

            for category in ("battery", "screen", "camera"):
                path = Path(result["categories"][category]["output_path"])
                self.assertTrue(path.exists())
                self.assertEqual(path.read_text(encoding="utf-8"), "")
