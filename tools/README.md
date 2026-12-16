# Tools

`dfd.py` is a command-line utility for the Drums for Developers notation, version 2 (see [docs/notation-spec.md](../docs/notation-spec.md)). It requires Python 3.9 or newer and no external packages. All times are computed as exact fractions; rounding happens only when time is converted to MIDI ticks.

## Validate

```
python tools/dfd.py validate songs courses
```

Checks every notation file in the given files or folders (README, image and `.mid` files are skipped). The command exits with status 1 if any file is invalid, so it can be used in CI. Reported errors include the file name and line number, for example:

```
FAIL  songs/rock/example.dfd:5: bar has 3 beats, BAR4/4 requires 4
```

## Grid view

```
python tools/dfd.py grid songs/metal/iron-maiden-the-trooper.dfd
```

Prints each bar as a step-sequencer grid with its section, meter, grouping, tempo and swing. The resolution of every beat is the least common denominator of the onset positions in that bar, so tuplets spanning several beats are shown exactly. Cell symbols: `x` normal, `X` accent (f and louder), `g` ghost (p and softer), `f` flam, `d` drag, `z` buzz roll, `r` rim shot.

```
Bar 1
BD  |x-xx|x-xx|x-xx|x-xx|
SD  |----|x---|----|x---|
RD  |----|x---|x---|x---|
CC  |x---|----|----|----|
```

## MIDI export

```
python tools/dfd.py midi songs/pop/michael-jackson-billie-jean.dfd --repeat 8 -o billie-jean.mid
```

Writes a Standard MIDI File (format 0, 480 ticks per quarter note) on channel 10 with the General MIDI drum map. The export includes tempo changes and ramps (one tempo event per beat), meter changes, section markers, swing, dynamics (pp 33 to ff 112, default mf 80), flams and drags (grace notes 1/32 beat earlier), buzz rolls (1/32-note strokes) and chokes. `GN` is exported as `SD@pp`.

| Symbol | GM note | Symbol | GM note |
|---|---|---|---|
| `BD` | 35 Acoustic Bass Drum | `BD1` | 36 Bass Drum 1 |
| `SD`, `AS` | 38 Acoustic Snare | `ES` | 40 Electric Snare |
| `SS` | 37 Side Stick | `GN` | 38 (velocity 33) |
| `HH` | 42 Closed Hi-Hat | `OHH` | 46 Open Hi-Hat |
| `PHH` | 44 Pedal Hi-Hat | `RD` | 51 Ride Cymbal 1 |
| `CC` | 49 Crash Cymbal 1 | `TB` | 54 Tambourine |
| `HT` | 50 High Tom | `T1` | 48 Hi-Mid Tom |
| `T2` | 47 Low-Mid Tom | `LTT` | 45 Low Tom |
| `FT` | 43 High Floor Tom | `LFT` | 41 Low Floor Tom |
| `COW` | 56 Cowbell | `OT` | 81 Open Triangle |
| `HWB` | 76 Hi Wood Block | `LWB` | 77 Low Wood Block |

## Tests

```
python -m unittest discover -s tools -p "test_*.py"
```

The test suite also parses every file in `songs/` and `courses/`.
