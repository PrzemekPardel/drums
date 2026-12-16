# DfD notation: formal model and proposed extensions

Status: proposal. Sections 1 and 2 describe the notation as implemented in `tools/dfd.py`. Sections 3 and 4 list problems found in the current notation and proposed extensions; none of the proposals is implemented yet.

## 1. Formal grammar (current version, EBNF)

```
file        = tempo NL meter NL bar { NL bar } [ NL ] ;
tempo       = "BPM" posint ;
meter       = "BAR" posint "/" unit ;
unit        = "1" | "2" | "4" | "8" | "16" | "32" | "64" ;
bar         = beat { "|" beat } ;
beat        = item { ":" item } ;
item        = rest | strike ;
strike      = symbol { "+" symbol } ;
symbol      = "BD" | "SD" | "T1" | "T2" | "FT" | "HH" | "OHH" | "PHH" | "RD" | "CC"
            | "GN" | "BD1" | "LFT" | "LTT" | "TB" | "AS" | "ES" | "LWB" | "SS"
            | "HWB" | "COW" | "HT" | "OT" ;
rest        = "LR" | "DWR" | "WR" | "HR" | "QR" | "ER" | "SR" | "TSR" | "SFR" ;
posint      = digit19 { digit } ;
```

Static constraints:

- C1: every bar has exactly N beats for `BARN/U`;
- C2: a symbol appears at most once in a strike;
- C3: a rest is never joined with `+`;
- C4 (added in this version): the rest symbol of item k in a beat of n items equals the value 1/2^e with e = log2(U) + floor(log2 n).

## 2. Timing semantics

Let the beat be the unit of time. For bar b (counted from 0), beat j (0 ≤ j < N) and item k of a beat with n items (0 ≤ k < n), the onset is

```
t(b, j, k) = b·N + j + k/n           [beats]
t_sec      = t · 60 / BPM            [seconds]
```

and the item lasts 1/n beat. The beat lasts 1/U of a whole note, so an item lasts 1/(U·n) of a whole note. A beat is therefore a partition of the interval [j, j+1) into n equal parts, and a bar is a sequence of N such intervals. Every onset is a rational number; every rhythm with rational onsets inside a beat can be written by choosing n as the least common denominator and filling unused positions with rests (for example the gallop 0, 1/2, 3/4 → n = 4, `BD:SR:BD:BD`).

Properties that follow:

- the representation of a beat is not unique: `HH` and `HH:ER` sound the same (refinement); the canonical form is the one with the smallest n;
- n need not be a power of two, so triplets (n = 3), quintuplets (5) and septuplets (7) need no extra syntax;
- an onset cannot cross a beat boundary, which is the main limitation (section 3.2).

## 3. Problems found in the current notation

### 3.1 Redundant rest symbols
The length of a rest is fully determined by its position (1/(U·n) of a whole note), so the symbol carries no information and can contradict its position. Constraint C4 now makes the symbol consistent, but writers still need a table to choose it.

### 3.2 No tuplets spanning several beats
Quarter-note triplets (3 notes in 2 beats), half-bar groupings and bar-level polyrhythms can be written only through a common grid (lesson `dfd-advanced/12-three-over-four` needs a triplet grid and seven rests). The notation has no way to say "n equal notes over m beats".

### 3.3 Instrument and dynamics are mixed
`GN` is a dynamic level (ghost) of the snare written as a separate instrument. Accents, ghost notes on toms or on the bass drum, and crescendos cannot be written.

### 3.4 No articulations
Flams, drags, rolls, cymbal chokes and rim shots cannot be written.

### 3.5 No structure
Files cannot contain comments, section names, repeats or changes of tempo and meter. Songs therefore repeat identical lines, and lessons cannot carry instructions inside the file.

### 3.6 Grouping of odd meters is implicit
`BAR7/8` does not say whether the bar is 2+2+3, 3+2+2 or 2+3+2, although this decides the accents and the felt pulse.

### 3.7 Sticking is not representable
Hand and foot assignment (R/L) is essential for rudiments and fills but can only be described outside the file.

## 4. Proposed extensions

All proposals keep every valid file of the current version valid (backward compatibility) and keep the timing semantics of section 2 as the core: every new construct is defined by the onsets and durations it produces.

### P1. Universal rest `R`
`R` is a rest whose length is given by its position. The existing rest symbols remain valid and are checked by C4.

```
BD:R:BD:BD        ≡  BD:SR:BD:BD
```

### P2. Nested subdivision with parentheses
An item may itself be a group: `( item { ":" item } )`. A group occupying a part of length d divides it into equal parts of length d/m. The beat becomes a rhythm tree whose leaf durations are products of fractions.

```
BD:(SD:SD)        onsets 0, 1/2, 3/4     ≡  BD:R:SD:SD
(HH:HH:HH):HH     onsets 0, 1/6, 1/3, 1/2
```

Canonical form: the flattening to one level with n = lcm of the denominators, which is what the validator and the MIDI export compute.

### P3. Tuplets over several beats
A group followed by `*m` occupies m consecutive beats; the bar must still contain N beats when each such group is counted as m.

```
BAR4/4
(SD:SD:SD)*2|(T1:T1:T1)*2          quarter-note triplets: 3 notes in 2 beats each
(RD:RD:RD)*4                       3 over 4 across the whole bar
```

Onset of item k of a group of n items spanning beats j … j+m-1: t = j + k·m/n.

### P4. Dynamics as a suffix
`symbol "@" level`, where level ∈ {`pp`, `p`, `mp`, `mf`, `f`, `ff`} or an integer 1–127 (MIDI velocity), and the shortcut `symbol ">"` for an accent. The default level is `mf`.

```
SD@pp     ghost note (GN remains an alias of SD@pp)
SD>       accented snare
BD@100    explicit velocity
```

This separates the two dimensions (instrument × dynamics) and removes the special case `GN`.

### P5. Articulations as a prefix or suffix
Defined by their onsets relative to the main note, with a grace offset ε that is not part of the grid (ε = 1/32 beat in the MIDI export):

| Syntax | Meaning | Onsets |
|---|---|---|
| `~SD` | flam | t − ε (soft), t |
| `~~SD` | drag | t − 2ε, t − ε (soft), t |
| `SD*` | buzz roll filling the item | continuous until the next item |
| `CC!` | choked cymbal | note-off at the end of the item |
| `SD#` | rim shot | instrument variant |

### P6. Comments, sections and repeats
- `#` starts a comment until the end of the line; a line containing only a comment is ignored.
- `[Name]` on its own line names the following section (e.g. `[Verse]`, `[Chorus]`).
- A bar line may end with `xK` (K ≥ 1) to play the bar K times: `HH+BD:HH|HH+SD:HH|HH+BD:HH|HH+SD:HH x4`.
- `%` as a bar repeats the previous bar.

These constructs change only the sequence of bars, so the semantics stays a function from the expanded bar sequence to onsets.

### P7. Directives in the body
`BPMx` and `BARn/u` may appear on any line and apply from the next bar. Optional grouping: `BAR7/8=2+2+3`, where the parts must sum to the numerator. A tempo ramp `BPM120>140` changes the tempo linearly over the following section.

### P8. Swing ratio
`SWING s` with 50 ≤ s < 100 moves the second of two equal parts of a beat to the position s/100 of the beat. `SWING50` is straight; `SWING67` approximates triplet swing (2/3). With the exact value 2/3, `HH:HH` is equivalent to `HH:R:HH`, so shuffles become readable without triplet rests.

### P9. Sticking annotation
Optional suffix `.R`, `.L` (hands) and `.RF`, `.LF` (feet), with no effect on timing or sound:

```
SD.R:SD.L:SD.R:SD.R|SD.L:SD.R:SD.L:SD.L      paradiddle
```

### P10. Voices
Optional separation of limbs into simultaneous voices with `;`, each voice having the same number of beats:

```
RD:RD|RD:RD|RD:RD|RD:RD ; BD|SD|BD|SD
```

The merged bar is the union of the onsets of the voices. This makes independence exercises and polyrhythms (different n per voice in the same beat) readable.

## 5. Suggested order of implementation

1. P1, P6 (rests and structure): small parser changes, large benefit for songs and courses.
2. P4 (dynamics), P9 (sticking): needed by rudiment lessons.
3. P2, P3 (nested and multi-beat tuplets): the main gain in expressiveness; both reduce to rational onsets.
4. P7, P8 (directives, swing).
5. P5, P10 (articulations, voices).

Each step should update the grammar in section 1, the parser, the MIDI export and the tests in one change.
