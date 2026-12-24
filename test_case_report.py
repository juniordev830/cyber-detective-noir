import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from case_report import summary, load_case
from investigation import demo_case


class CaseReportTests(unittest.TestCase):
    def test_clue_progress_and_reachable(self):
        case = demo_case()
        report = summary(case)
        self.assertEqual(report["collected"], 0)
        self.assertEqual(report["available_clues"], ["badge", "camera"])
        self.assertEqual(report["blocked_prerequisites"], {"terminal": ["badge"]})
        self.assertFalse(report["solved_all"])

        case.inspect("badge", "alley")
        report = summary(case)
        self.assertIn("terminal", report["available_clues"])
        self.assertEqual(report["remaining"], 2)

    def test_report_does_not_mutate_case(self):
        case = demo_case()
        original = case.to_dict()
        self.assertEqual(summary(case), summary(case))
        self.assertEqual(case.to_dict(), original)

    def test_save_load_roundtrip(self):
        case = demo_case()
        case.inspect("camera", "alley")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            path.write_text(json.dumps(case.to_dict()), encoding="utf-8")
            restored = load_case(path)
            self.assertEqual(summary(case), summary(restored))

    def test_cli_counts_share_progress_without_clue_identifiers(self):
        case = demo_case()
        case.inspect("camera", "alley")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            path.write_text(json.dumps(case.to_dict()), encoding="utf-8")
            before = path.read_bytes()
            script = Path(__file__).resolve().parent / "case_report.py"
            output = subprocess.check_output([sys.executable, script, path, "--counts"], text=True)
            detailed = summary(case)
            self.assertEqual(json.loads(output), {
                "collected": detailed["collected"], "total": detailed["total"],
                "remaining": detailed["remaining"], "available": len(detailed["available_clues"]),
                "blocked": len(detailed["blocked_prerequisites"]), "solved_all": detailed["solved_all"],
            })
            for identifier in case.clues:
                self.assertNotIn(identifier, output)
            self.assertEqual(path.read_bytes(), before)

    def test_counts_rejects_inconsistent_save(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            path.write_text("{}", encoding="utf-8")
            script = Path(__file__).resolve().parent / "case_report.py"
            result = subprocess.run([sys.executable, script, "--counts", path], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertEqual(path.read_text(encoding="utf-8"), "{}")

    def test_counts_rejects_ambiguous_or_inconsistent_game_save(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            script = Path(__file__).resolve().parent / "case_report.py"
            case = demo_case().to_dict()
            case["clues"][0]["identifier"] = "FICTITIOUS_PRIVATE_CLUE"
            case["clues"][0]["unlocks"] = ["missing"]
            invalid = [
                json.dumps(case),
                '{"version":2,"version":1,"clues":[],"discovered":[]}',
            ]
            for raw in invalid:
                path.write_text(raw, encoding="utf-8")
                before = path.read_bytes()
                result = subprocess.run([sys.executable, script, path, "--counts"], capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"FICTITIOUS_PRIVATE_CLUE", result.stderr)
                self.assertEqual(path.read_bytes(), before)

    def test_report_byte_limit_and_regular_file(self):
        case = demo_case()
        with TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            valid = json.dumps(case.to_dict()).encode("utf-8")
            maximum = 1_048_576
            at_limit = valid + b" " * (maximum - len(valid))
            for raw in (at_limit[:-1], at_limit):
                path.write_bytes(raw)
                self.assertEqual(summary(load_case(path)), summary(case))
            path.write_bytes(at_limit + b" ")
            with self.assertRaises(ValueError):
                load_case(path)
            with self.assertRaises((ValueError, OSError)):
                load_case(Path(directory))

    def test_invalid_file_is_rejected(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "save.json"
            with self.assertRaises(ValueError):
                load_case(path)
            path.write_text("x" * 1_048_577)
            with self.assertRaises(ValueError):
                load_case(path)


if __name__ == "__main__":
    unittest.main()
