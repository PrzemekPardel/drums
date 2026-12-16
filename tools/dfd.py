#!/usr/bin/env python3
"""Drums for Developers (DfD) notation tools.

Commands:
    validate  check one or more files (or directories) against the DfD specification
    grid      print a step-sequencer view of a file
    midi      export a file to a Standard MIDI File (General MIDI drum map, channel 10)

Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import math
import pathlib
import re
import sys
from dataclasses import dataclass

# Symbol -> (General MIDI note number, velocity)
INSTRUMENTS: dict[str, tuple[int, int]] = {
    # Standard drum kit
    "BD": (35, 110),   # Acoustic bass drum
    "SD": (38, 105),   # Acoustic snare
    "T1": (48, 100),   # Hi-mid tom
    "T2": (47, 100),   # Low-mid tom
    "FT": (43, 100),   # High floor tom
    "HH": (42, 85),    # Closed hi-hat
    "OHH": (46, 90),   # Open hi-hat
    "PHH": (44, 80),   # Pedal hi-hat
    "RD": (51, 85),    # Ride cymbal 1
    "CC": (49, 110),   # Crash cymbal 1
    # Additional drum kit elements
    "GN": (38, 35),    # Ghost note (snare, low velocity)
    "BD1": (36, 110),  # Bass drum 1
    "LFT": (41, 100),  # Low floor tom
    "LTT": (45, 100),  # Low tom
    "TB": (54, 80),    # Tambourine
    "AS": (38, 105),   # Acoustic snare
    "ES": (40, 105),   # Electric snare
    "LWB": (77, 90),   # Low wood block
    "SS": (37, 90),    # Side stick
    "HWB": (76, 90),   # High wood block
    "COW": (56, 90),   # Cowbell
    "HT": (50, 100),   # High tom
    "OT": (81, 80),    # Open triangle
}

RESTS: set[str] = {"LR", "DWR", "WR", "HR", "QR", "ER", "SR", "TSR", "SFR"}

# Rest symbol by exponent e of the note value 1/2^e (WR = 1, HR = 1/2, ...).
REST_BY_EXPONENT: dict[int, str] = {-2: "LR", -1: "DWR", 0: "WR", 1: "HR", 2: "QR",
                                    3: "ER", 4: "SR", 5: "TSR", 6: "SFR"}


def expected_rest(beat_unit: int, items: int) -> str | None:
    """Rest symbol for one of `items` equal parts of a beat whose value is 1/beat_unit.

    The written value is the largest power-of-two value not longer than the part,
    which is the usual convention for tuplets: e = log2(beat_unit) + floor(log2(items)).
    """
    e = int(math.log2(beat_unit)) + (items.bit_length() - 1)
    return REST_BY_EXPONENT.get(e)

BPM_RE = re.compile(r"BPM([1-9][0-9]*)")
BAR_RE = re.compile(r"BAR([1-9][0-9]*)/(1|2|4|8|16|32|64)")

Item = tuple[str, ...]          # symbols struck together (or a single rest)
Beat = list[Item]               # consecutive, equally long items within one beat
Bar = list[Beat]


class DfdError(Exception):
    def __init__(self, source: str, line: int, message: str):
        super().__init__(f"{source}:{line}: {message}")
        self.source, self.line, self.message = source, line, message


@dataclass
class Score:
    bpm: int
    beats_per_bar: int
    beat_unit: int
    bars: list[Bar]

    @property
    def symbols(self) -> list[str]:
        seen: list[str] = []
        for bar in self.bars:
            for beat in bar:
                for item in beat:
                    for sym in item:
                        if sym not in RESTS and sym not in seen:
                            seen.append(sym)
        return seen

    def duration_seconds(self) -> float:
        return len(self.bars) * self.beats_per_bar * 60.0 / self.bpm


def parse(text: str, source: str = "<string>") -> Score:
    lines = text.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    if len(lines) < 3:
        raise DfdError(source, len(lines) or 1,
                       "a file needs a tempo line, a time signature line and at least one bar")

    m = BPM_RE.fullmatch(lines[0].strip())
    if not m:
        raise DfdError(source, 1, f"expected tempo such as 'BPM120', got '{lines[0].strip()}'")
    bpm = int(m.group(1))

    m = BAR_RE.fullmatch(lines[1].strip())
    if not m:
        raise DfdError(source, 2, f"expected time signature such as 'BAR4/4', got '{lines[1].strip()}'")
    beats_per_bar, beat_unit = int(m.group(1)), int(m.group(2))

    bars: list[Bar] = []
    for lineno, raw in enumerate(lines[2:], start=3):
        text_line = raw.strip()
        if not text_line:
            raise DfdError(source, lineno, "empty line inside the notation")
        beats_raw = text_line.split("|")
        if len(beats_raw) != beats_per_bar:
            raise DfdError(source, lineno,
                           f"bar has {len(beats_raw)} beats, BAR{beats_per_bar}/{beat_unit} requires {beats_per_bar}")
        bar: Bar = []
        for b, beat_raw in enumerate(beats_raw, start=1):
            beat: Beat = []
            parts = beat_raw.split(":")
            rest_symbol = expected_rest(beat_unit, len(parts))
            for item_raw in parts:
                symbols = tuple(item_raw.split("+"))
                for sym in symbols:
                    if not sym:
                        raise DfdError(source, lineno, f"beat {b}: empty symbol (check '|', ':' and '+')")
                    if sym != sym.strip():
                        raise DfdError(source, lineno, f"beat {b}: whitespace inside '{item_raw}'")
                    if sym not in INSTRUMENTS and sym not in RESTS:
                        raise DfdError(source, lineno, f"beat {b}: unknown symbol '{sym}'")
                if len(symbols) > 1 and any(s in RESTS for s in symbols):
                    raise DfdError(source, lineno, f"beat {b}: a rest cannot be combined with '+'")
                if symbols[0] in RESTS and symbols[0] != rest_symbol:
                    raise DfdError(source, lineno,
                                   f"beat {b}: '{symbols[0]}' does not match its length; "
                                   f"one of {len(parts)} parts of a 1/{beat_unit} beat is written "
                                   f"'{rest_symbol or 'not representable'}'")
                if len(set(symbols)) != len(symbols):
                    raise DfdError(source, lineno, f"beat {b}: symbol repeated in '{item_raw}'")
                beat.append(symbols)
            bar.append(beat)
        bars.append(bar)
    return Score(bpm, beats_per_bar, beat_unit, bars)


def parse_file(path: pathlib.Path) -> Score:
    return parse(path.read_text(encoding="utf-8"), str(path))


def iter_notation_files(paths: list[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for p in map(pathlib.Path, paths):
        if p.is_dir():
            files.extend(sorted(f for f in p.rglob("*")
                                if f.is_file() and f.suffix.lower() not in {".md", ".jpg", ".png", ".mid"}))
        else:
            files.append(p)
    return files


# ---------------------------------------------------------------- grid view

def grid(score: Score) -> str:
    out = [f"BPM {score.bpm}, BAR {score.beats_per_bar}/{score.beat_unit}, "
           f"{len(score.bars)} bars, ~{score.duration_seconds():.1f} s"]
    order = [s for s in INSTRUMENTS if s in score.symbols]
    for n, bar in enumerate(score.bars, start=1):
        steps = math.lcm(*(len(beat) for beat in bar))
        out.append(f"\nBar {n}")
        used = {s for beat in bar for item in beat for s in item}
        for sym in (s for s in order if s in used):
            row = []
            for beat in bar:
                cells = ["-"] * steps
                stride = steps // len(beat)
                for k, item in enumerate(beat):
                    if sym in item:
                        cells[k * stride] = "x"
                row.append("".join(cells))
            out.append(f"{sym:<4}|" + "|".join(row) + "|")
    return "\n".join(out)


# ---------------------------------------------------------------- MIDI export

PPQ = 480


def _vlq(value: int) -> bytes:
    buf = [value & 0x7F]
    value >>= 7
    while value:
        buf.append((value & 0x7F) | 0x80)
        value >>= 7
    return bytes(reversed(buf))


def to_midi(score: Score, repeat: int = 1) -> bytes:
    beat_ticks = PPQ * 4 // score.beat_unit
    us_per_quarter = round(60_000_000 / score.bpm * score.beat_unit / 4)
    events: list[tuple[int, int, bytes]] = []   # (tick, priority, data); note-off before note-on
    tick = 0
    for _ in range(repeat):
        for bar in score.bars:
            for beat in bar:
                step = beat_ticks / len(beat)
                for k, item in enumerate(beat):
                    start = tick + round(k * step)
                    length = max(1, min(PPQ // 8, round(step)))
                    for sym in item:
                        if sym in RESTS:
                            continue
                        note, vel = INSTRUMENTS[sym]
                        events.append((start, 1, bytes([0x99, note, vel])))
                        events.append((start + length, 0, bytes([0x89, note, 0])))
                tick += beat_ticks
    events.sort(key=lambda e: (e[0], e[1]))

    track = bytearray()
    track += b"\x00\xff\x51\x03" + us_per_quarter.to_bytes(3, "big")
    track += b"\x00\xff\x58\x04" + bytes([score.beats_per_bar, int(math.log2(score.beat_unit)), 24, 8])
    last = 0
    for t, _, data in events:
        track += _vlq(t - last) + data
        last = t
    track += _vlq(max(0, tick - last)) + b"\xff\x2f\x00"

    header = b"MThd" + (6).to_bytes(4, "big") + (0).to_bytes(2, "big") + (1).to_bytes(2, "big") + PPQ.to_bytes(2, "big")
    return header + b"MTrk" + len(track).to_bytes(4, "big") + bytes(track)


# ---------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="dfd", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="validate files or directories")
    v.add_argument("paths", nargs="+")
    g = sub.add_parser("grid", help="print a step-sequencer view")
    g.add_argument("path")
    m = sub.add_parser("midi", help="export to a .mid file")
    m.add_argument("path")
    m.add_argument("-o", "--output", help="output file (default: input name with .mid)")
    m.add_argument("-r", "--repeat", type=int, default=1, help="play the notation N times")
    args = ap.parse_args(argv)

    if args.cmd == "validate":
        failed = 0
        files = iter_notation_files(args.paths)
        for f in files:
            try:
                s = parse_file(f)
                print(f"OK    {f}  (BPM{s.bpm}, BAR{s.beats_per_bar}/{s.beat_unit}, {len(s.bars)} bars)")
            except DfdError as e:
                failed += 1
                print(f"FAIL  {e}")
        print(f"\n{len(files) - failed}/{len(files)} files valid")
        return 1 if failed else 0

    try:
        score = parse_file(pathlib.Path(args.path))
    except DfdError as e:
        print(f"FAIL  {e}", file=sys.stderr)
        return 1
    if args.cmd == "grid":
        print(grid(score))
    else:
        out = pathlib.Path(args.output) if args.output else pathlib.Path(args.path).with_suffix(".mid")
        out.write_bytes(to_midi(score, max(1, args.repeat)))
        print(f"written {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
