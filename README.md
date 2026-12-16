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
1. Line 1 is the tempo (`BPM<number>`), line 2 is the time signature (`BAR<beats>/<unit>`), every following line is exactly one bar. Empty lines and comments are not allowed.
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

7. `GN` is a ghost note played on the snare drum.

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

# Files
- Notation files use the extension `.dfd` (plain UTF-8 text).
- [songs/](songs/README.md) - example grooves of popular rock, pop-rock, pop and metal songs
- [courses/](courses/README.md) - courses and lessons for drummers (beginner, intermediate and advanced, 22 lessons each)
- [docs/notation-rfc.md](docs/notation-rfc.md) - formal grammar, timing semantics and proposed extensions of the notation
- [tools/](tools/README.md) - validator, grid view and MIDI export (`python tools/dfd.py --help`)
- [CONTRIBUTING.md](CONTRIBUTING.md) - how to add songs, lessons and notation changes

# Quick start
```
python tools/dfd.py validate songs courses
python tools/dfd.py grid songs/rock/acdc-back-in-black.dfd
python tools/dfd.py midi songs/rock/acdc-back-in-black.dfd --repeat 4
```
