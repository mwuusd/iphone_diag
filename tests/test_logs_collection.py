import unittest
from unittest.mock import patch

from inspector.device.logs import collect_logarchive


class TestLogCollectionTiming(unittest.TestCase):
    def test_collect_logarchive_records_elapsed_time(self) -> None:
        with (
            patch("inspector.device.logs.shutil.which", return_value="pymobiledevice3"),
            patch("inspector.device.logs.run", return_value="ok"),
            patch("inspector.device.logs.time.perf_counter", side_effect=[10.0, 12.5]),
        ):
            result = collect_logarchive("udid123", "logs")

        self.assertIn("elapsed_seconds", result)
        self.assertEqual(result["elapsed_seconds"], 2.5)
