# Drums for Developers (DfD)
Drums for Developers (DfD) repository includes notation explanations, samples, lessons, reference material, songs, and more for all drum-loving developers. Feel free to contribute or support this project if you like our mission.

# Percussion notation
Drum legend recommended by the Percussive Arts Society
![Drums notation](https://upload.wikimedia.org/wikipedia/commons/6/65/Sibelius_drum_legend.png) Source `Hyacinth at the English Wikipedia, CC BY-SA 3.0, via Wikimedia Commons`

# Drums for Developers tablature

## Standard drum kit

- `BD`  - Bass drum (Acoustic bass drum)
- `SD`  - Snare drum
- `T1`  - High-mid tom-tom
- `T2`  - Low-mid tom-tom
- `FT`  - Floor tom (high floor tom-tom)
- `HH`  - Hi-hat (closed hi-hat)
- `OHH` - Open hi-hat
- `PHH` - Pedal hi-hat
- `RD`  - Ride cymbal 1
- `CC`  - Crash cymbal 1

## Additional drum kit elements
- `GN`  - Ghost note
- `BD1` - Bass drum 1
- `LFT` - Low floor tom-tom
- `LTT` - Low tom-tom
- `TB`  - Tambourine
- `AS`  - Acoustic snare
- `ES`  - Electric snare
- `LWB` - Low wood block
- `SS`  - Side stick
- `HWB` - High wood block
- `COW` - Cowbell
- `HT`  - High tom-tom
- `OT`  - Open triangle

## Tempo
While tempo is described or indicated in many different ways, including with a range of words (e.g., "Slowly", "Adagio" and so on), it is typically measured in beats per minute (bpm or BPM) [(Wikipedia)](https://en.wikipedia.org/wiki/Tempo).
- `BPM80` - 80 beats per minute
- `BPM120` - 120 beats per minute

## Bar - Time signature
In musical notation, a bar (or measure) is a segment of time corresponding to a specific number of beats in which each beat is represented by a particular note value and the boundaries of the bar are indicated by vertical bar lines. Dividing music into bars provides regular reference points to pinpoint locations within a musical composition. It also makes written music easier to follow, since each bar of staff symbols can be read and played as a batch.

Typically, a piece consists of several bars of the same length, and in modern musical notation the number of beats in each bar is specified at the beginning of the score by the time signature. In simple time, (such as 3/4), the top figure indicates the number of beats per bar, while the bottom number indicates the note value of the beat (the beat has a quarter note value in the 3/4 example) [(Wikipedia)](https://en.wikipedia.org/wiki/Bar_(music)).
- `BAR3/4` - 3/4 time indicates that there are three beats per bar and each beat has the duration of a quarter note. 
- `BAR6/8` - 6/8 time indicates that there are six beats per measure and each beat has the duration of an eighth-note.
- `BAR4/4` - 4/4 time indicates that there are four beats per measure and each beat has the duration of a quarter-note.

## Rest
A rest is a musical notation sign that indicates the absence of a sound. Each rest symbol and name corresponds with a particular note value for length, indicating how long the silence should last [(Wikipedia)](https://en.wikipedia.org/wiki/Rest_(music)).
- `LR` - Longa (rest)
- `DWR` - Double whole rest
- `WR` - Whole rest
- `HR` - Half rest
- `QR` - Quarter rest
- `ER` - Eighth rest
- `SR` - Sixteenth rest
- `TSR` - Thirty-second rest
- `SFR` - Sixty-fourth rest

![Rest notation](https://upload.wikimedia.org/wikipedia/commons/f/f0/Music_rests.png) 

Source `From Wikimedia Commons, the free media repository`

# Drums for Developers Notation
## Example 1
> Line 1 - Tempo
1. `BPM80` 
> Line 2 - Time signature
2. `BAR4/4` 
> Line 3+ Music Notation - Each line represents one bar (measure)
> Symbol `|` connecting all notes in bar
3. `HH`|`HH`|`HH`|`HH`
> Symbol `+` enabling notes for drum elements
4. `HH`+`BD`|`HH`+`SD`|`HH`+`BD`|`HH`+`BD`
> ![Line 3 and 4 - Notation](/images/2.jpg)
> Line 3 and 4 - Notation

> Symbol `:` connect multiple consecutive notes
5. `HH`+`BD`:`HH`|`HH`+`SD`|`HH`+`BD`:`HH`|`HH`+`BD`
> ![Line 5 - Notation](/images/3.jpg)
> Line 5 - Notation

### RAW File
```
BPM80
BAR4/4
HH|HH|HH|HH
HH+BD|HH+SD|HH+BD|HH+BD
HH+BD:HH|HH+SD|HH+BD:HH|HH+BD
```

## Notation rules
1. The first line is the tempo (`BPM<number>`), the second line is the time signature (`BAR<beats>/<unit>`), every following line is one bar. Empty lines and comments (section *Notation version 2*) are ignored when counting lines.
2. The tempo refers to the beat unit of the time signature. In `BAR4/4` it counts quarter notes, in `BAR6/8` it counts eighth notes (e.g. 46 dotted quarters per minute is written `BPM138` in `BAR6/8`).
3. The symbol `|` separates beats. A bar must contain exactly as many beats as the upper number of the time signature (4 in `BAR4/4`, 6 in `BAR6/8`).
4. The symbol `:` divides one beat into equal parts. The number of parts defines the note value:

| Items in a beat (`BAR x/4`) | Note value | Example |
|---|---|---|
| 1 | quarter note | `HH` |
| 2 | eighth notes | `HH:HH` |
| 3 | eighth-note triplet | `HH:GN:HH` |
| 4 | sixteenth notes | `SD:SD:SD:SD` |
| 6 | sixteenth-note triplets | `SD:SD:SD:SD:SD:SD` |
| 8 | thirty-second notes | `SD:SD:SD:SD:SD:SD:SD:SD` |

5. The symbol `+` joins elements played at the same time. Each element may appear only once in a group.
6. A rest fills an empty position and is never joined with `+`. Its position defines its length, and the symbol must match it. For a beat of value 1/U divided into n parts the rest has the value 1/2^e with e = log2(U) + floor(log2 n), which is the usual convention for tuplets:

| Parts n | 1 | 2-3 | 4-7 | 8-15 | 16-31 |
|---|---|---|---|---|---|
| `BAR x/4` | `QR` | `ER` | `SR` | `TSR` | `SFR` |
| `BAR x/8` | `ER` | `SR` | `TSR` | `SFR` | - |

7. `GN` is a ghost note played on the snare drum (an alias of `SD@pp`, see below).

## Example 2 - subdivisions and rests
> Gallop: eighth note followed by two sixteenth notes on the bass drum (positions 1, 3 and 4 of a sixteenth-note beat)
1. `RD`+`BD`:`SR`:`BD`:`BD`|`RD`+`SD`+`BD`:`SR`:`BD`:`BD`|`RD`+`BD`:`SR`:`BD`:`BD`|`RD`+`SD`+`BD`:`SR`:`BD`:`BD`
> Half-time shuffle: hi-hat on the first and third triplet, ghost note in the middle, snare on beat 3
2. `HH`+`BD`:`GN`:`HH`|`HH`:`GN`:`HH`+`BD`|`HH`+`SD`:`GN`:`HH`|`HH`:`GN`:`HH`+`BD`
> Fill finishing with a crash and three beats of rest
3. `CC`+`BD`|`QR`|`QR`|`QR`

### RAW File
```
BPM160
BAR4/4
RD+BD:SR:BD:BD|RD+SD+BD:SR:BD:BD|RD+BD:SR:BD:BD|RD+SD+BD:SR:BD:BD
HH+BD:GN:HH|HH:GN:HH+BD|HH+SD:GN:HH|HH:GN:HH+BD
CC+BD|QR|QR|QR
```

# Notation version 2
Version 2 extends the notation without changing the meaning of any version 1 file. All constructs are defined by the onsets and durations they produce: an item that occupies the time interval [t, t + d) divided into n equal parts gives parts [t + k·d/n, t + (k+1)·d/n), k = 0 … n−1. The formal grammar and semantics are in [docs/notation-spec.md](docs/notation-spec.md).

| Construct | Syntax | Example | Meaning |
|---|---|---|---|
| Universal rest | `R` | `BD:R:BD:BD` | rest whose length is given by its position (the symbols `QR`, `ER`, ... remain valid) |
| Nested group | `( … )` | `BD:(SD:SD)` | onsets 0, 1/2, 3/4 of the beat |
| Group over m beats | `( … )*m` | `(SD:SD:SD)*2` | quarter-note triplet: 3 notes in 2 beats, onsets 0, 2/3, 4/3 |
| Dynamics | `@pp` `@p` `@mp` `@mf` `@f` `@ff` `@1-127` | `SD@pp` | velocity 33, 49, 64, 80, 96, 112 or the given value; default `mf` |
| Accent | `>` | `SD>` | same as `@f` |
| Flam, drag | `~`, `~~` | `~SD` | grace notes (pp) 1/32 beat and 2/32 beat before the note |
| Buzz roll | `*` | `SD*` | strokes every 1/32 whole note across the item |
| Choke | `!` | `CC!` | the sound stops at the end of the item; otherwise it rings until the next stroke on the same instrument |
| Rim shot | `^` | `SD^` | rim shot (velocity 127 unless a level is given) |
| Sticking | `.R` `.L` `.RF` `.LF` | `SD.R:SD.L` | right/left hand, right/left foot; no effect on sound |
| Voices | `;` | `RD:RD\|RD:RD\|RD:RD\|RD:RD ; BD\|SD\|BD\|SD` | simultaneous layers; each voice must fill the bar |
| Comment | `#` | `# verse groove` | ignored to the end of the line |
| Section | `[Name]` | `[Chorus]` | names the following bars |
| Repeat | `xK` | `HH:HH\|HH:HH\|HH:HH\|HH:HH x4` | the bar is played K times |
| Bar repeat | `%` | `% x3` | the previous bar again (K times) |
| Tempo change | `BPMn` | `BPM140` | from the next bar |
| Tempo ramp | `BPMa>b` | `BPM100>140` | linear change per beat, first beat a, last beat before the next `BPM` line b |
| Meter change, grouping | `BARn/u`, `BARn/u=g1+g2+…` | `BAR7/8=2+2+3` | from the next bar; the groups must sum to n |
| Swing | `SWINGs` (50-99) | `SWING67` | each beat is mapped [0, 1/2] → [0, s], [1/2, 1] → [s, 1]; `SWING50` is straight |

Order of modifiers on one element: `~`/`~~`, symbol, `^`, `.R`/`.L`/`.RF`/`.LF`, `@level` or `>`, `!` or `*`, for example `~SD^.L@ff`. Swing applies to every onset of the beat, tuplets included; write `SWING50` before a passage that must stay even.

## Example 3 - version 2
```
# Polyrhythm and swing study
BPM120
BAR4/4
[Swing]
SWING67
RD:RD|RD:RD|RD:RD|RD:RD ; BD@pp|BD@pp+PHH|BD@pp|BD@pp+PHH x3
RD:RD|RD:RD|~SD.L|SD.R> ; BD@pp|BD@pp+PHH|QR|QR
[Three over four]
SWING50
(RD:RD:RD)*4 ; BD|SD|BD|SD x2
%
[Ending]
BPM120>90
SD.R:SD.L:SD.R:SD.L|SD*|SD*|CC!+BD
```

# Files
- Notation files use the extension `.dfd` (plain UTF-8 text).
- [songs/](songs/README.md) - example grooves of popular rock, pop-rock, pop and metal songs
- [courses/](courses/README.md) - courses and lessons for drummers (beginner 22, intermediate 23 and advanced 24 lessons)
- [docs/notation-spec.md](docs/notation-spec.md) - formal grammar and timing semantics of the notation
- [tools/](tools/README.md) - validator, grid view and MIDI export (`python tools/dfd.py --help`)
- [CONTRIBUTING.md](CONTRIBUTING.md) - how to add songs, lessons and notation changes

# Quick start
```
python tools/dfd.py validate songs courses
python tools/dfd.py grid songs/rock/acdc-back-in-black.dfd
python tools/dfd.py midi songs/rock/acdc-back-in-black.dfd --repeat 4
```

# License
The repository uses two licenses:

| Part | License |
|---|---|
| Source code: `tools/`, `.github/` | [MIT](LICENSE) |
| Content: notation specification (`README.md`, `docs/`), courses `courses/dfd-*`, songs `songs/`, images `images/` | [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE-CONTENT) |
| Course `courses/snp-ostrowski/` | material of its author, Paweł Ostrowski; not covered by the licenses above (see its README) |

Attribution for reuse of the content: *Drums for Developers, Przemek Pardel, https://github.com/PrzemekPardel/drums, CC BY 4.0*.

The song files contain simplified drum patterns written for this project. The licenses apply to these notations only, not to the songs, recordings, titles or trademarks they refer to.
