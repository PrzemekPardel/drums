import pathlib
import sys
import unittest
from fractions import Fraction as F

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dfd  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent

README_EXAMPLE = """BPM80
BAR4/4
HH|HH|HH|HH
HH+BD|HH+SD|HH+BD|HH+BD
HH+BD:HH|HH+SD|HH+BD:HH|HH+BD
"""


def onsets(bar, symbol):
    return [leaf.start for leaf in bar.leaves if any(n.symbol == symbol for n in leaf.notes)]


def body(lines, meter="BAR4/4", bpm="BPM120"):
    return dfd.parse(f"{bpm}\n{meter}\n" + "\n".join(lines) + "\n")


class CoreTests(unittest.TestCase):
    def test_readme_example(self):
        s = dfd.parse(README_EXAMPLE)
        self.assertEqual((s.bpm, s.beats_per_bar, s.beat_unit), (80, 4, 4))
        self.assertEqual(len(s.bars), 3)
        self.assertEqual(onsets(s.bars[2], "HH"), [0, F(1, 2), 1, 2, F(5, 2), 3])

    def test_onset_formula(self):
        bar = body(["SD:SD:SD|SD:SD:SD:SD:SD|SD|SD:SD"]).bars[0]
        self.assertEqual(onsets(bar, "SD"),
                         [0, F(1, 3), F(2, 3), 1, F(6, 5), F(7, 5), F(8, 5), F(9, 5), 2, 3, F(7, 2)])

    def test_compound_meter(self):
        self.assertEqual(body(["BD|HH|HH|SD|HH|HH"], "BAR6/8").bars[0].beats, 6)

    def test_errors(self):
        bad = ["HH|HH|HH", "HH|XX|HH|HH", "HH|QR+SD|HH|HH", "HH|HH+|HH|HH",
               "ER|HH|HH|HH", "HH:QR|HH|HH|HH", "(HH:HH|HH|HH|HH", "SD*2|HH|HH|HH",
               "SD@200|HH|HH|HH", "HH.X|HH|HH|HH"]
        for line in bad:
            with self.subTest(line=line), self.assertRaises(dfd.DfdError):
                body([line])

    def test_bad_header(self):
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BAR4/4\nBPM120\nHH|HH|HH|HH\n")
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BPM120>140\nBAR4/4\nHH|HH|HH|HH\n")

    def test_expected_rest(self):
        cases = {(4, 1): "QR", (4, 2): "ER", (4, 3): "ER", (4, 4): "SR", (4, 5): "SR",
                 (4, 7): "SR", (4, 8): "TSR", (8, 1): "ER", (2, 1): "HR", (4, 16): "SFR"}
        for (unit, n), sym in cases.items():
            self.assertEqual(dfd.expected_rest(unit, n), sym)


class ExtensionTests(unittest.TestCase):
    def test_p1_universal_rest(self):
        a = body(["BD:R:BD:BD|R|HH:R:HH|R:SD"]).bars[0]
        b = body(["BD:SR:BD:BD|QR|HH:ER:HH|ER:SD"]).bars[0]
        self.assertEqual(a.leaves, b.leaves)

    def test_p2_nested_groups(self):
        bar = body(["BD:(SD:SD)|(HH:HH:HH):HH|HH|HH"]).bars[0]
        self.assertEqual(onsets(bar, "BD"), [0])
        self.assertEqual(onsets(bar, "SD"), [F(1, 2), F(3, 4)])
        self.assertEqual(onsets(bar, "HH"), [1, F(7, 6), F(4, 3), F(3, 2), 2, 3])
        # nested rests follow the same written-value rule
        body(["BD:(SR:SD)|HH|HH|HH"])
        with self.assertRaises(dfd.DfdError):
            body(["BD:(ER:SD)|HH|HH|HH"])

    def test_p3_multi_beat_tuplets(self):
        bar = body(["(SD:SD:SD)*2|(T1:T1:T1)*2"]).bars[0]
        self.assertEqual(onsets(bar, "SD"), [0, F(2, 3), F(4, 3)])
        self.assertEqual(onsets(bar, "T1"), [2, F(8, 3), F(10, 3)])
        bar = body(["(RD:RD:RD)*4"]).bars[0]
        self.assertEqual(onsets(bar, "RD"), [0, F(4, 3), F(8, 3)])
        body(["(SD:QR:SD)*2|HH|HH"])          # quarter-note triplet rest
        with self.assertRaises(dfd.DfdError):
            body(["(SD:SD:SD)*2|HH"])         # 3 beats in 4/4

    def test_p4_dynamics(self):
        notes = body(["SD@pp|SD>|BD@100|GN"]).bars[0].leaves
        self.assertEqual([lf.notes[0].velocity for lf in notes], [33, 96, 100, 33])
        self.assertEqual(body(["SD|SD|SD|SD"]).bars[0].leaves[0].notes[0].velocity, 80)

    def test_p5_articulations(self):
        n = [lf.notes[0] for lf in body(["~SD|~~SD|SD*|CC!"]).bars[0].leaves]
        self.assertEqual([x.grace for x in n], [1, 2, 0, 0])
        self.assertTrue(n[2].buzz and n[3].choke)
        rim = body(["SD^|HH|HH|HH"]).bars[0].leaves[0].notes[0]
        self.assertTrue(rim.rim)
        self.assertEqual(rim.velocity, 127)

    def test_p6_comments_sections_repeats(self):
        s = dfd.parse("""# groove study
BPM100
BAR4/4

[Verse]
HH+BD:HH|HH+SD:HH|HH+BD:HH|HH+SD:HH x3   # three times
%
[Chorus]
CC+BD|SD|BD|SD
% x2
""")
        self.assertEqual(len(s.bars), 7)
        self.assertEqual([b.section for b in s.bars], ["Verse", None, None, None, "Chorus", None, None])
        self.assertEqual(s.bars[3].leaves, s.bars[0].leaves)
        self.assertEqual(s.bars[6].leaves, s.bars[4].leaves)

    def test_p7_directives_and_ramp(self):
        s = dfd.parse("""BPM100
BAR4/4
HH|HH|HH|HH
BAR7/8=2+2+3
BPM200
HH|HH|HH|HH|HH|HH|HH
BPM100>130
BAR4/4
HH|HH|HH|HH
HH|HH|HH|HH
""")
        self.assertEqual((s.bars[1].beats, s.bars[1].unit, s.bars[1].grouping), (7, 8, (2, 2, 3)))
        self.assertEqual(s.bars[1].tempos, [200] * 7)
        ramp = s.bars[2].tempos + s.bars[3].tempos
        self.assertEqual(ramp[0], 100)
        self.assertEqual(ramp[-1], 130)
        self.assertEqual(len({b - a for a, b in zip(ramp, ramp[1:])}), 1)   # linear
        with self.assertRaises(dfd.DfdError):
            dfd.parse("BPM100\nBAR7/8=2+2+2\nHH|HH|HH|HH|HH|HH|HH\n")

    def test_p8_swing_warp(self):
        s = F(2, 3)
        self.assertEqual(dfd.swing_warp(F(1, 2), s), s)
        self.assertEqual(dfd.swing_warp(F(5, 2), s), 2 + s)
        self.assertEqual(dfd.swing_warp(F(1, 4), s), F(1, 3))
        self.assertEqual(dfd.swing_warp(F(3, 4), s), F(5, 6))
        self.assertEqual(dfd.swing_warp(F(3, 4), F(1, 2)), F(3, 4))   # SWING50 is the identity
        self.assertEqual(body(["SWING67", "HH:HH|HH:HH|HH:HH|HH:HH"]).bars[0].swing, F(67, 100))

    def test_p9_sticking(self):
        n = [lf.notes[0] for lf in body(["SD.R:SD.L:SD.R:SD.R|SD.L:SD.R:SD.L:SD.L|BD.RF|PHH.LF"]).bars[0].leaves]
        self.assertEqual([x.stick for x in n], ["R", "L", "R", "R", "L", "R", "L", "L", "RF", "LF"])

    def test_p10_voices(self):
        a = body(["RD:RD|RD:RD|RD:RD|RD:RD ; BD|SD|BD|SD"]).bars[0]
        self.assertEqual(onsets(a, "RD"), [F(k, 2) for k in range(8)])
        self.assertEqual(onsets(a, "SD"), [1, 3])
        poly = body(["(RD:RD:RD)*4 ; BD|BD|BD|BD"]).bars[0]
        self.assertEqual(onsets(poly, "RD"), [0, F(4, 3), F(8, 3)])
        with self.assertRaises(dfd.DfdError):
            body(["RD|RD|RD|RD ; BD|BD|BD"])


class MidiTests(unittest.TestCase):
    def test_header_and_end(self):
        data = dfd.to_midi(dfd.parse(README_EXAMPLE))
        self.assertTrue(data.startswith(b"MThd"))
        self.assertTrue(data.endswith(b"\xff\x2f\x00"))

    def test_vlq(self):
        self.assertEqual(dfd._vlq(0), b"\x00")
        self.assertEqual(dfd._vlq(0x80), b"\x81\x00")
        self.assertEqual(dfd._vlq(0x3FFF), b"\xff\x7f")

    def test_all_features_export(self):
        s = dfd.parse("""BPM90
BAR4/4
SWING60
[A]
~SD|~~SD.L|SD*|CC!
BD:(SD:SD)|(HH:HH:HH)*2|SD^ ; RD|RD|RD|RD x2
BPM90>120
BAR5/4=3+2
%
""".replace("%\n", "HH|HH|HH|HH|HH\n"))
        data = dfd.to_midi(s, repeat=2)
        self.assertIn(b"\xff\x06\x01A", data)
        self.assertGreater(s.duration_seconds(), 0)


class RepositoryTests(unittest.TestCase):
    def test_all_notation_files_are_valid(self):
        files = dfd.iter_notation_files([str(ROOT / "songs"), str(ROOT / "courses")])
        self.assertTrue(files)
        for f in files:
            with self.subTest(file=str(f.relative_to(ROOT))):
                dfd.parse_file(f)


if __name__ == "__main__":
    unittest.main()
