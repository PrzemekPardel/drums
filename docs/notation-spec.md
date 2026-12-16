# DfD notation, version 2: formal specification

Status: implemented in `tools/dfd.py` (parser, grid view and MIDI export) and covered by `tools/test_dfd.py`. Every version 1 file is a valid version 2 file with the same meaning.

## 1. Grammar (EBNF)

A file is processed line by line. Everything from `#` to the end of a line is a comment; lines that are empty after removing comments are ignored. The first two remaining lines must be a plain tempo and a time signature.

```
file      = tempo NL meter NL { line NL } ;
line      = tempo | ramp | meter | swing | section | barline ;

tempo     = "BPM" posint ;
ramp      = "BPM" posint ">" posint ;
meter     = "BAR" posint "/" unit [ "=" posint { "+" posint } ] ;
unit      = "1" | "2" | "4" | "8" | "16" | "32" | "64" ;
swing     = "SWING" digit digit ;                      (* 50 ... 99 *)
section   = "[" name "]" ;

barline   = ( bar | "%" ) [ ws "x" posint ] ;
bar       = voice { ";" voice } ;
voice     = slot { "|" slot } ;
slot      = seq | "(" seq ")" "*" posint ;             (* the second form spans m >= 2 beats *)
seq       = elem { ":" elem } ;
elem      = "(" seq ")" | item ;
item      = rest | strike ;
rest      = "R" | "LR" | "DWR" | "WR" | "HR" | "QR" | "ER" | "SR" | "TSR" | "SFR" ;
strike    = note { "+" note } ;
note      = [ "~" | "~~" ] symbol [ "^" ] [ "." stick ] [ "@" level | ">" ] [ "!" | "*" ] ;
stick     = "R" | "L" | "RF" | "LF" ;
level     = "pp" | "p" | "mp" | "mf" | "f" | "ff" | integer ;   (* integer 1 ... 127 *)
symbol    = "BD" | "SD" | "T1" | "T2" | "FT" | "HH" | "OHH" | "PHH" | "RD" | "CC"
          | "GN" | "BD1" | "LFT" | "LTT" | "TB" | "AS" | "ES" | "LWB" | "SS"
          | "HWB" | "COW" | "HT" | "OT" ;
```

Whitespace is allowed only around `;` and before `xK`.

Static constraints:

- C1: in every voice, the sum of slot spans (1 for a plain slot, m for `( … )*m`) equals the numerator N of the current meter;
- C2: a symbol appears at most once in a strike;
- C3: a rest is never joined with `+` and takes no modifiers;
- C4: a legacy rest symbol must match the written value of its position (section 3); `R` matches any position;
- C5: a grouping `BARn/u=g1+…+gk` satisfies g1 + … + gk = n;
- C6: `%` refers to the previous bar line and requires the same meter.

## 2. Time

Time inside a bar is measured in beats, where one beat is 1/U of a whole note for `BARN/U`. All times are rational numbers.

Division rule. A sequence of n elements occupying the interval [a, a + d) assigns to element k (0 ≤ k < n) the interval

```
[a + k·d/n,  a + (k+1)·d/n)
```

A group `( … )` applies the rule recursively to its own interval. A plain slot j occupies [j, j+1); a slot `( … )*m` starting at beat j occupies [j, j+m). Voices of a bar are evaluated independently on the same interval [0, N) and their onsets are merged.

Consequences:

- every rhythm whose onsets are rational can be written, either on a common grid (`BD:R:BD:BD`) or as a tree (`BD:(BD:BD)`); both forms give identical onsets;
- n need not be a power of two, so triplets, quintuplets and septuplets need no special syntax;
- `HH` and `HH:R` give the same onsets; the shortest form is canonical.

Bars follow each other without gaps. A bar in `BARN/U` lasts N/U whole notes.

## 3. Written value of a rest

An element obtained by dividing a span whose written value is v (whole notes) into n parts has the written value v / 2^⌊log₂ n⌋ (n notes in the time of 2^⌊log₂ n⌋, the usual tuplet convention). A plain slot has v = 1/U, a slot `( … )*m` has v = m/U. A legacy rest symbol is valid only if this value is a power of two and the symbol names it:

| e in 1/2^e | −2 | −1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|---|---|
| symbol | `LR` | `DWR` | `WR` | `HR` | `QR` | `ER` | `SR` | `TSR` | `SFR` |

For a plain slot this gives e = log₂ U + ⌊log₂ n⌋. Positions whose written value is not a power of two (for example inside `( … )*3`) accept only `R`.

## 4. Tempo

A tempo counts beats of the current meter (in `BAR6/8`, eighth notes). A `BPMn` line sets the tempo of all following beats. A ramp `BPMa>b` covers the L beats up to the next `BPM` line or the end of the file; beat i (0 ≤ i < L) has tempo

```
T(i) = a + (b − a) · i / (L − 1)        (T(0) = a for L = 1)
```

The duration of beat i is 60 / T(i) seconds; the MIDI export writes one tempo event per beat in a ramp.

## 5. Swing

`SWINGs` sets s = S/100 for the following bars. Every onset at beat position p = j + x (j integer, 0 ≤ x < 1) is moved to j + φ(x):

```
φ(x) = 2s·x                     for 0 ≤ x ≤ 1/2
φ(x) = s + 2(1 − s)(x − 1/2)    for 1/2 ≤ x ≤ 1
```

φ is continuous, increasing, fixes the beat boundaries and is the identity for s = 1/2. Exact triplet swing corresponds to s = 2/3; `SWING67` is the nearest integer value. The map applies to all onsets in the beat, tuplets included.

## 6. Dynamics and articulations

| Construct | Definition |
|---|---|
| level | velocity pp 33, p 49, mp 64, mf 80, f 96, ff 112 (steps of 16); default mf; integer = explicit velocity |
| `>` | velocity of f |
| `GN` | alias of `SD@pp` |
| `~` flam | additional stroke at velocity pp, ε before the note, ε = 1/32 beat |
| `~~` drag | additional strokes at velocity pp, 2ε and ε before the note |
| `*` buzz roll | strokes at t, t + δ, t + 2δ, … while inside the element, δ = 1/32 whole note; strokes after the first are 16 velocity units softer |
| `!` choke | the sound ends at the end of its element |
| default duration | without `!` a sound lasts until the next stroke on the same MIDI note, or the end of the piece |
| `^` rim shot | velocity 127 unless a level or accent is given (General MIDI has no separate rim-shot sound) |
| `.R` `.L` `.RF` `.LF` | sticking; no effect on time or sound |

Grace notes that would start before time 0 start at 0.

## 7. Structure

- `[Name]` marks the first following bar; the MIDI export writes it as a marker event.
- `xK` plays the bar K times; `%` repeats the previous bar line once (or K times with `xK`).
- `BPM`, `BAR` and `SWING` lines take effect from the next bar; they cannot occur inside a bar.

## 8. Differences from the original proposal

- The rim shot is written `^` instead of `#`, because `#` starts a comment.
- `( … )*m` is allowed only as a whole slot, never inside a beat, so a slot always covers whole beats.
