import json
from pathlib import Path
import tempfile
import unittest

from send_command import build_log, generate_serials, read_serials


class SimulationTests(unittest.TestCase):
    def test_generated_list_spans_two_batches_and_deduplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "devices.csv"
            generate_serials(source, 501, 42)
            first = read_serials(source)[0]
            with source.open("a", encoding="utf-8") as stream:
                stream.write(first + "\n")
            log = build_log(read_serials(source), "DEMO_PING", None)
            self.assertEqual(log["device_count"], 501)
            self.assertEqual(
                [(batch["device_count"], batch["simulated_offset_seconds"]) for batch in log["batches"]],
                [(500, 0), (1, 300)],
            )

    def test_rejects_non_demo_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "devices.csv"
            source.write_text("serial\nNOT-A-DEMO-SERIAL\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "synthetic"):
                read_serials(source)
        with self.assertRaisesRegex(ValueError, "SIM-"):
            build_log([], None, "STATUS")

    def test_example_log_matches_simulation(self):
        examples = Path(__file__).parent
        expected = json.loads((examples / "example_log.json").read_text(encoding="utf-8"))
        actual = build_log(read_serials(examples / "example_serials.csv"), None, "SIM-CHECK")
        self.assertEqual(actual, expected)
