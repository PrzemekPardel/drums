#!/usr/bin/env python3
"""Drums for Developers (DfD) notation tools, notation version 2.

Commands:
    validate  check files (or directories) against the DfD specification
    grid      print a step-sequencer view of a file
    midi      export a file to a Standard MIDI File (General MIDI drum map, channel 10)

Time is represented with exact rational numbers (fractions.Fraction); rounding happens
only when the MIDI export converts time to ticks. Only the standard library is used.
"""

from __future__ import annotations

import argparse
import math
import pathlib
import re
import sys
from dataclasses import dataclass, field
from fractions import Fraction as F

# ---------------------------------------------------------------- vocabulary

# Symbol -> General MIDI note number
INSTRUMENTS: dict[str, int] = {
    # Standard drum kit
    "BD": 35, "SD": 38, "T1": 48, "T2": 47, "FT": 43,
    "HH": 42, "OHH": 46, "PHH": 44, "RD": 51, "CC": 49,
    # Additional drum kit elements
    "GN": 38, "BD1": 36, "LFT": 41, "LTT": 45, "TB": 54, "AS": 38, "ES": 40,
    "LWB": 77, "SS": 37, "HWB": 76, "COW": 56, "HT": 50, "OT": 81,
}

# Dynamic levels: equal steps of 16 MIDI velocity units, default mf.
LEVELS: dict[str, int] = {"pp": 33, "p": 49, "mp": 64, "mf": 80, "f": 96, "ff": 112}
DEFAULT_VELOCITY = LEVELS["mf"]
ACCENT_VELOCITY = LEVELS["f"]
RIM_VELOCITY = 127
SYMBOL_DEFAULT_VELOCITY = {"GN": LEVELS["pp"]}     # GN is an alias of SD@pp

# Rest symbol by exponent e of the written value 1/2^e of a whole note.
REST_BY_EXPONENT: dict[int, str] = {-2: "LR", -1: "DWR", 0: "WR", 1: "HR", 2: "QR",
                                    3: "ER", 4: "SR", 5: "TSR", 6: "SFR"}
EXPONENT_BY_REST = {v: k for k, v in REST_BY_EXPONENT.items()}
UNIVERSAL_REST = "R"
RESTS: set[str] = set(EXPONENT_BY_REST) | {UNIVERSAL_REST}

STICKINGS = ("RF", "LF", "R", "L")
GRACE_OFFSET_BEATS = F(1, 32)      # flam / drag grace-note offset, in beats
BUZZ_STEP_WHOLE = F(1, 32)         # buzz roll stroke spacing, in whole notes

NOTE_RE = re.compile(
    r"(?P<grace>~{0,2})(?P<sym>[A-Z][A-Z0-9]*)(?P<rim>\^?)"
    r"(?:\.(?P<stick>RF|LF|R|L))?"
    r"(?:@(?P<level>pp|mp|mf|ff|p|f|[0-9]{1,3})|(?P<accent>>))?"
    r"(?P<tail>[!*]?)"
)
BPM_RE = re.compile(r"BPM([1-9][0-9]*)(?:>([1-9][0-9]*))?")
BAR_RE = re.compile(r"BAR([1-9][0-9]*)/(1|2|4|8|16|32|64)(?:=([1-9][0-9]*(?:\+[1-9][0-9]*)*))?")
SWING_RE = re.compile(r"SWING([0-9]{2})")
SECTION_RE = re.compile(r"\[([^\[\]]+)\]")
REPEAT_RE = re.compile(r"(.*?)\s+x([1-9][0-9]*)")
SPAN_RE = re.compile(r"\((.*)\)\*([1-9][0-9]*)")


class DfdError(Exception):
    def __init__(self, source: str, line: int, message: str):
        super().__init__(f"{source}:{line}: {message}")
        self.source, self.line, self.message = source, line, message


# ---------------------------------------------------------------- data model

@dataclass(frozen=True)
class Note:
    symbol: str
    velocity: int
    grace: int = 0          # 0 none, 1 flam, 2 drag
    rim: bool = False
    stick: str | None = None
    choke: bool = False
    buzz: bool = False


@dataclass(frozen=True)
class Leaf:
    start: F                # onset in beats from the start of the bar
    duration: F             # in beats
    notes: tuple[Note, ...]  # empty tuple = rest


@dataclass
class Bar:
    beats: int              # numerator of the time signature
    unit: int               # denominator of the time signature
    grouping: tuple[int, ...] | None
    swing: F                # 1/2 = straight
    section: str | None
    line: int
    leaves: list[Leaf]
    tempos: list[F] = field(default_factory=list)   # tempo of every beat (beats per minute)

    @property
    def length_whole(self) -> F:
        return F(self.beats, self.unit)



@dataclass
class Score:
    bars: list[Bar]
    source: str = "<string>"

    @property
    def bpm(self) -> int:
        return int(self.bars[0].tempos[0])

    @property
    def beats_per_bar(self) -> int:
        return self.bars[0].beats

    @property
    def beat_unit(self) -> int:
        return self.bars[0].unit

    @property
    def symbols(self) -> list[str]:
        used = {n.symbol for bar in self.bars for leaf in bar.leaves for n in leaf.notes}
        return [s for s in INSTRUMENTS if s in used]

    def duration_seconds(self) -> float:
        return float(sum(F(60) / t for bar in self.bars for t in bar.tempos))


# ---------------------------------------------------------------- parsing helpers

def expected_rest(beat_unit: int, items: int) -> str | None:
    """Rest symbol for one of `items` equal parts of a beat whose value is 1/beat_unit.

    The written value is beat / 2^floor(log2 items) (n notes in the time of 2^floor(log2 n)),
    so e = log2(beat_unit) + floor(log2 items).
    """
    return _rest_for_nominal(F(1, beat_unit) / (1 << (items.bit_length() - 1)))


def _rest_for_nominal(value: F) -> str | None:
    """Rest symbol for a written value given in whole notes, if it is a power of two."""
    num, den = value.numerator, value.denominator
    if num & (num - 1) or den & (den - 1):
        return None
    return REST_BY_EXPONENT.get((den.bit_length() - 1) - (num.bit_length() - 1))


def _floor_pow2(n: int) -> int:
    return 1 << (n.bit_length() - 1)


class _Ctx:
    def __init__(self, source: str, line: int):
        self.source, self.line = source, line

    def error(self, message: str) -> DfdError:
        return DfdError(self.source, self.line, message)


def _parse_note(token: str, ctx: _Ctx) -> Note:
    m = NOTE_RE.fullmatch(token)
    if not m:
        raise ctx.error(f"cannot read '{token}'")
    sym = m["sym"]
    if sym not in INSTRUMENTS:
        raise ctx.error(f"unknown symbol '{sym}'")
    velocity = SYMBOL_DEFAULT_VELOCITY.get(sym, DEFAULT_VELOCITY)
    if m["level"]:
        lv = m["level"]
        velocity = LEVELS[lv] if lv in LEVELS else int(lv)
        if not 1 <= velocity <= 127:
            raise ctx.error(f"velocity {velocity} outside 1-127 in '{token}'")
    elif m["accent"]:
        velocity = ACCENT_VELOCITY
    if m["rim"]:
        velocity = RIM_VELOCITY if not (m["level"] or m["accent"]) else velocity
    return Note(symbol=sym, velocity=velocity, grace=len(m["grace"]), rim=bool(m["rim"]),
                stick=m["stick"], choke=m["tail"] == "!", buzz=m["tail"] == "*")


def _parse_strike(token: str, ctx: _Ctx) -> tuple[Note, ...]:
    """A strike or a rest. Returns () for a rest."""
    if not token:
        raise ctx.error("empty item (check '|', ':', '+' and parentheses)")
    parts = token.split("+")
    if any(p in RESTS for p in parts):
        if len(parts) > 1:
            raise ctx.error(f"a rest cannot be combined with '+' in '{token}'")
        return ()
    notes = []
    for p in parts:
        if not p:
            raise ctx.error(f"empty symbol in '{token}'")
        notes.append(_parse_note(p, ctx))
    notes = tuple(notes)
    syms = [n.symbol for n in notes]
    if len(set(syms)) != len(syms):
        raise ctx.error(f"symbol repeated in '{token}'")
    return notes


def _split_top(text: str, sep: str, ctx: _Ctx) -> list[str]:
    """Split on `sep` outside parentheses."""
    parts, depth, cur = [], 0, []
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth < 0:
                raise ctx.error("unbalanced ')'")
        if ch == sep and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    if depth:
        raise ctx.error("unbalanced '('")
    parts.append("".join(cur))
    return parts


def _flatten(seq: str, start: F, length: F, nominal: F, ctx: _Ctx, out: list[Leaf]) -> None:
    """Divide [start, start+length) beats equally among the items of `seq`.

    `nominal` is the written value (whole notes) of the span before division; it is used
    only to check the legacy rest symbols.
    """
    items = _split_top(seq, ":", ctx)
    n = len(items)
    part = length / n
    child_nominal = nominal / _floor_pow2(n)
    for k, item in enumerate(items):
        s = start + k * part
        if item.startswith("(") and item.endswith(")") and _balanced_outer(item):
            _flatten(item[1:-1], s, part, child_nominal, ctx, out)
            continue
        if "(" in item or ")" in item:
            raise ctx.error(f"misplaced parenthesis in '{item}'")
        if re.search(r"\*[0-9]", item):
            raise ctx.error(f"'*m' may only follow a group spanning whole beats, e.g. '(SD:SD:SD)*2' ('{item}')")
        notes = _parse_strike(item, ctx)
        if not notes and item != UNIVERSAL_REST:
            want = _rest_for_nominal(child_nominal)
            if item != want:
                raise ctx.error(f"'{item}' does not match its length; this position is written "
                                f"'{want or 'R'}' (or 'R')")
        out.append(Leaf(s, part, notes))


def _balanced_outer(item: str) -> bool:
    """True if the first '(' closes at the last character."""
    depth = 0
    for i, ch in enumerate(item):
        depth += ch == "("
        depth -= ch == ")"
        if depth == 0 and i < len(item) - 1:
            return False
    return True


def _parse_voice(text: str, beats: int, unit: int, ctx: _Ctx) -> list[Leaf]:
    leaves: list[Leaf] = []
    pos = 0
    for slot in _split_top(text, "|", ctx):
        slot = slot.strip()
        if slot != slot.replace(" ", ""):
            raise ctx.error(f"whitespace inside '{slot}'")
        span = 1
        m = SPAN_RE.fullmatch(slot)
        if m and _balanced_outer(slot[: slot.rindex("*")]):
            inner, span = m.group(1), int(m.group(2))
            if span < 2:
                raise ctx.error("a group spanning beats needs '*m' with m >= 2")
            slot = inner
        nominal = F(span, unit)
        _flatten(slot, F(pos), F(span), nominal, ctx, leaves)
        pos += span
    if pos != beats:
        raise ctx.error(f"bar has {pos} beats, BAR{beats}/{unit} requires {beats}")
    return leaves


def _parse_bar(text: str, beats: int, unit: int, ctx: _Ctx) -> list[Leaf]:
    leaves: list[Leaf] = []
    for voice in text.split(";"):
        voice = voice.strip()
        if not voice:
            raise ctx.error("empty voice")
        leaves.extend(_parse_voice(voice, beats, unit, ctx))
    leaves.sort(key=lambda lf: lf.start)
    return leaves


# ---------------------------------------------------------------- file parser

def parse(text: str, source: str = "<string>") -> Score:
    lines: list[tuple[int, str]] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        content = raw.split("#", 1)[0].strip()
        if content:
            lines.append((lineno, content))
    if len(lines) < 3:
        raise DfdError(source, len(text.splitlines()) or 1,
                       "a file needs a tempo line, a time signature line and at least one bar")

    first_line, first = lines[0]
    m = BPM_RE.fullmatch(first)
    if not m or m.group(2):
        raise DfdError(source, first_line, f"expected tempo such as 'BPM120' first, got '{first}'")
    second_line, second = lines[1]
    if not BAR_RE.fullmatch(second):
        raise DfdError(source, second_line, f"expected time signature such as 'BAR4/4' second, got '{second}'")

    beats = unit = 0
    grouping: tuple[int, ...] | None = None
    swing = F(1, 2)
    section: str | None = None
    tempo_specs: list[tuple[int, int]] = []    # (start bpm, end bpm)
    bar_tempo: list[int] = []                  # tempo spec index of every bar
    bars: list[Bar] = []
    last_written: Bar | None = None

    def set_meter(match: re.Match, ctx: _Ctx):
        nonlocal beats, unit, grouping
        beats, unit = int(match.group(1)), int(match.group(2))
        grouping = None
        if match.group(3):
            grouping = tuple(int(x) for x in match.group(3).split("+"))
            if sum(grouping) != beats:
                raise ctx.error(f"grouping {'+'.join(map(str, grouping))} does not sum to {beats}")

    for lineno, content in lines:
        ctx = _Ctx(source, lineno)
        if (m := BPM_RE.fullmatch(content)):
            a = int(m.group(1))
            tempo_specs.append((a, int(m.group(2)) if m.group(2) else a))
            continue
        if (m := BAR_RE.fullmatch(content)):
            set_meter(m, ctx)
            continue
        if (m := SWING_RE.fullmatch(content)):
            s = int(m.group(1))
            if not 50 <= s <= 99:
                raise ctx.error("SWING must be between 50 and 99")
            swing = F(s, 100)
            continue
        if (m := SECTION_RE.fullmatch(content)):
            section = m.group(1).strip()
            continue
        if content.startswith(("BPM", "BAR", "SWING")):
            raise ctx.error(f"malformed directive '{content}'")

        repeat = 1
        if (m := REPEAT_RE.fullmatch(content)):
            content, repeat = m.group(1).strip(), int(m.group(2))
        if content == "%":
            if last_written is None:
                raise ctx.error("'%' needs a previous bar")
            if (last_written.beats, last_written.unit) != (beats, unit):
                raise ctx.error("'%' repeats a bar written in a different time signature")
            leaves = last_written.leaves
        else:
            leaves = _parse_bar(content, beats, unit, ctx)
        for r in range(repeat):
            bars.append(Bar(beats, unit, grouping, swing, section if r == 0 else None, lineno, leaves))
            bar_tempo.append(len(tempo_specs) - 1)
        last_written = bars[-1]
        section = None

    if not bars:
        raise DfdError(source, lines[-1][0], "no bars")

    # Tempo of every beat. A ramp BPMa>b covers all beats until the next BPM line and
    # moves linearly so that the first beat has tempo a and the last beat tempo b.
    for idx, (a, b) in enumerate(tempo_specs):
        covered = [bar for bar, t in zip(bars, bar_tempo) if t == idx]
        total = sum(bar.beats for bar in covered)
        i = 0
        for bar in covered:
            bar.tempos = []
            for _ in range(bar.beats):
                bar.tempos.append(F(a) if total <= 1 else F(a) + F(b - a) * i / (total - 1))
                i += 1
    return Score(bars, source)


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


# ---------------------------------------------------------------- swing and timing

def swing_warp(position: F, s: F) -> F:
    """Piecewise-linear map of each beat [j, j+1): [0, 1/2] -> [0, s], [1/2, 1] -> [s, 1]."""
    j = math.floor(position)
    x = position - j
    if x <= F(1, 2):
        return j + 2 * s * x
    return j + s + (x - F(1, 2)) * 2 * (1 - s)


# ---------------------------------------------------------------- grid view

def _cell(note: Note) -> str:
    if note.grace == 2:
        return "d"
    if note.grace == 1:
        return "f"
    if note.buzz:
        return "z"
    if note.rim:
        return "r"
    if note.velocity <= LEVELS["p"]:
        return "g"
    if note.velocity >= LEVELS["f"]:
        return "X"
    return "x"


def grid(score: Score) -> str:
    out = [f"{len(score.bars)} bars, ~{score.duration_seconds():.1f} s"]
    prev_meta = None
    for n, bar in enumerate(score.bars, start=1):
        steps = 1
        for leaf in bar.leaves:
            steps = math.lcm(steps, (leaf.start - math.floor(leaf.start)).denominator)
        tempo = f"BPM {bar.tempos[0]:.0f}" + (f">{bar.tempos[-1]:.0f}" if bar.tempos[-1] != bar.tempos[0] else "")
        meta = f"{bar.beats}/{bar.unit}" + (f" ({'+'.join(map(str, bar.grouping))})" if bar.grouping else "") \
            + f", {tempo}" + (f", swing {float(bar.swing) * 100:.0f}" if bar.swing != F(1, 2) else "")
        head = f"\nBar {n}" + (f" [{bar.section}]" if bar.section else "")
        if meta != prev_meta:
            head += f"  {meta}"
            prev_meta = meta
        out.append(head)
        rows: dict[str, list[str]] = {}
        for leaf in bar.leaves:
            idx = int(leaf.start * steps)
            for note in leaf.notes:
                row = rows.setdefault(note.symbol, ["-"] * (bar.beats * steps))
                row[idx] = _cell(note)
        for sym in INSTRUMENTS:
            if sym in rows:
                cells = rows[sym]
                beats = ["".join(cells[j * steps:(j + 1) * steps]) for j in range(bar.beats)]
                out.append(f"{sym:<4}|" + "|".join(beats) + "|")
    out.append("\nx normal, X accent (f and louder), g ghost (p and softer), "
               "f flam, d drag, z buzz roll, r rim shot")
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


def _ticks(whole: F) -> int:
    return round(whole * 4 * PPQ)


def to_midi(score: Score, repeat: int = 1) -> bytes:
    strikes: list[tuple[F, F, int, int, bool]] = []    # (start, item end, note, velocity, choke) in whole notes
    meta: list[tuple[F, int, bytes]] = []              # (time, order, data)
    t0 = F(0)
    last_tempo = last_meter = None
    for _ in range(repeat):
        for bar in score.bars:
            beat = F(1, bar.unit)
            meter = (bar.beats, bar.unit)
            if meter != last_meter:
                meta.append((t0, 1, b"\xff\x58\x04" + bytes([bar.beats, int(math.log2(bar.unit)), 24, 8])))
                last_meter = meter
            if bar.section:
                name = bar.section.encode("utf-8")
                meta.append((t0, 2, b"\xff\x06" + _vlq(len(name)) + name))
            for j, bpm in enumerate(bar.tempos):
                us = round(F(60_000_000) / (bpm * 4 / bar.unit))
                if us != last_tempo:
                    meta.append((t0 + j * beat, 0, b"\xff\x51\x03" + us.to_bytes(3, "big")))
                    last_tempo = us
            for leaf in bar.leaves:
                start = t0 + swing_warp(leaf.start, bar.swing) * beat
                end = t0 + swing_warp(leaf.start + leaf.duration, bar.swing) * beat
                for note in leaf.notes:
                    pitch = INSTRUMENTS[note.symbol]
                    for g in range(note.grace, 0, -1):
                        strikes.append((max(F(0), start - g * GRACE_OFFSET_BEATS * beat), end, pitch, LEVELS["pp"], False))
                    if note.buzz:
                        k, t = 0, start
                        while t < end:
                            vel = note.velocity if k == 0 else max(1, note.velocity - 16)
                            strikes.append((t, end, pitch, vel, False))
                            k += 1
                            t = start + k * BUZZ_STEP_WHOLE
                    else:
                        strikes.append((start, end, pitch, note.velocity, note.choke))
            t0 += bar.length_whole
    total = t0

    # Note-off: a choked note stops at the end of its item; any other note rings until the
    # next strike on the same pitch or the end of the piece.
    strikes.sort(key=lambda s: (s[0], s[2]))
    onsets: dict[int, list[F]] = {}
    for s in strikes:
        onsets.setdefault(s[2], []).append(s[0])
    events: list[tuple[int, int, bytes]] = []
    for t, order, data in meta:
        events.append((_ticks(t), order, data))
    for start, end, pitch, vel, choke in strikes:
        if choke:
            off = end
        else:
            later = [o for o in onsets[pitch] if o > start]
            off = later[0] if later else total
        on_tick = _ticks(start)
        off_tick = max(on_tick + 1, _ticks(off))
        events.append((on_tick, 4, bytes([0x99, pitch, vel])))
        events.append((off_tick, 3, bytes([0x89, pitch, 0])))
    events.sort(key=lambda e: (e[0], e[1]))

    track = bytearray()
    last = 0
    for tick, _, data in events:
        track += _vlq(tick - last) + data
        last = tick
    track += _vlq(max(0, _ticks(total) - last)) + b"\xff\x2f\x00"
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
                print(f"OK    {f}  ({len(s.bars)} bars, {s.duration_seconds():.1f} s)")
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
