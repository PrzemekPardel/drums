import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dfd  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent

README_EXAMPLE = """BPM80
BAR4/4
HH|HH|HH|HH
HH+BD|HH+SD|HH+BD|HH+BD
HH+BD:HH|HH+SD|HH+BD:HH|HH+BD
"""


class ParseTests(unittest.TestCase):
    def test_readme_example(self):
        s = dfd.parse(README_EXAMPLE)
        self.assertEqual((s.bpm, s.beats_per_bar, s.beat_unit), (80, 4, 4))
        self.assertEqual(len(s.bars), 3)
        self.assertEqual(s.bars[2][0], [("HH", "BD"), ("HH",)])

    def test_compound_meter(self):
        s = dfd.parse("BPM138\nBAR6/8\nBD|HH|HH|SD|HH|HH\n")
        self.assertEqual(len(s.bars[0]), 6)

    def test_wrong_beat_count(self):
        with self.assertRaises(dfd.DfdError) as ctx:
            dfd.parse("BPM120\nBAR4/4\nHH|HH|HH\n")
        self.assertEqual(ctx.exception.line, 3)

    def test_unknown_symbol(self):
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BPM120\nBAR4/4\nHH|XX|HH|HH\n")

    def test_rest_cannot_be_combined(self):
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BPM120\nBAR4/4\nHH|QR+SD|HH|HH\n")

    def test_rest_value_must_match_position(self):
        dfd.parse("BPM120\nBAR4/4\nQR|ER:HH|HH:SR:HH:HH|HH:ER:HH\n")
        dfd.parse("BPM120\nBAR6/8\nER|SR:HH|HH|HH|HH|HH\n")
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BPM120\nBAR4/4\nER|HH|HH|HH\n")
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BPM120\nBAR4/4\nHH:QR|HH|HH|HH\n")

    def test_expected_rest(self):
        cases = {(4, 1): "QR", (4, 2): "ER", (4, 3): "ER", (4, 4): "SR", (4, 5): "SR",
                 (4, 7): "SR", (4, 8): "TSR", (8, 1): "ER", (2, 1): "HR", (4, 16): "SFR"}
        for (unit, n), sym in cases.items():
            self.assertEqual(dfd.expected_rest(unit, n), sym)

    def test_empty_symbol(self):
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BPM120\nBAR4/4\nHH|HH+|HH|HH\n")

    def test_bad_header(self):
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BAR4/4\nBPM120\nHH|HH|HH|HH\n")


class MidiTests(unittest.TestCase):
    def test_header_and_length(self):
        data = dfd.to_midi(dfd.parse(README_EXAMPLE))
        self.assertTrue(data.startswith(b"MThd"))
        self.assertIn(b"MTrk", data)
        self.assertTrue(data.endswith(b"\xff\x2f\x00"))

    def test_vlq(self):
        self.assertEqual(dfd._vlq(0), b"\x00")
        self.assertEqual(dfd._vlq(0x7F), b"\x7f")
        self.assertEqual(dfd._vlq(0x80), b"\x81\x00")
        self.assertEqual(dfd._vlq(0x3FFF), b"\xff\x7f")


class RepositoryTests(unittest.TestCase):
    def test_all_notation_files_are_valid(self):
        files = dfd.iter_notation_files([str(ROOT / "songs"), str(ROOT / "courses")])
        self.assertTrue(files)
        for f in files:
            with self.subTest(file=str(f.relative_to(ROOT))):
                dfd.parse_file(f)


if __name__ == "__main__":
    unittest.main()
