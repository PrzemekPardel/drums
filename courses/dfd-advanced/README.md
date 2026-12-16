## Title: Drums for Developers - Advanced
#### Level: Advanced
#### Course author: Drums for Developers project

Scope: Double bass drum, blast beats, tuplets (5, 7, 8), odd meters, polyrhythms, rhythmic groupings, Latin and jazz styles.

Every lesson is a `.dfd` file in the notation described in the main [README](../../README.md). The tempo in each file is the target tempo; start 20 to 30 BPM slower with a metronome and increase only when the exercise is played without errors four times in a row. Listen to a lesson with `python tools/dfd.py midi <file> --repeat 4` and inspect it with `python tools/dfd.py grid <file>`.

| # | Lesson | BPM | Bar | Objective | Practice notes |
|---|---|---|---|---|---|
| 01 | [Double bass drum sixteenths](01-double-bass-sixteenths.dfd) | 100 | 4/4 | Continuous sixteenth notes with two bass drums or a double pedal. | Lead with the right foot on every beat (R L R L). Start at 80 BPM and increase by 5 BPM. |
| 02 | [Gallops and reverse gallops](02-gallops.dfd) | 140 | 4/4 | Gallop (eighth + two sixteenths) and reverse gallop (two sixteenths + eighth) on the bass drum. | Positions in a four-part beat: gallop 1, 3, 4; reverse gallop 1, 2, 4. |
| 03 | [Blast beats](03-blast-beats.dfd) | 160 | 4/4 | Traditional blast (bass drum and snare alternating) and hammer blast (unison). | Practise at 120 BPM before the written tempo; relax the shoulders. |
| 04 | [Thirty-second-note fills](04-thirty-second-fills.dfd) | 70 | 4/4 | Eight equal notes per beat. | Play with the fingers rather than the wrists; keep the sticks low. |
| 05 | [Quintuplets](05-quintuplets.dfd) | 70 | 4/4 | Five equal notes per beat, and switching between four and five. | Count 1-2-3-4-5 per beat; the downbeat must land exactly with the metronome click. |
| 06 | [Septuplets](06-septuplets.dfd) | 60 | 4/4 | Seven notes per beat and the sequence 6, 7, 8, 7 notes per beat. | A septuplet is notated with sixteenth notes and sixteenth rests (seven in the time of four). |
| 07 | [Groove in 5/4](07-five-four.dfd) | 160 | 5/4 | Five beats per bar, grouped 3 + 2. | Count 1 2 3 1 2 at first, then 1 2 3 4 5. |
| 08 | [Groove in 7/8](08-seven-eight.dfd) | 220 | 7/8 | Seven eighth-note beats grouped 2 + 2 + 3. | The tempo counts eighth notes. Count 1 2 1 2 1 2 3. |
| 09 | [Groove in 9/8](09-nine-eight.dfd) | 220 | 9/8 | Nine eighth-note beats grouped 2 + 2 + 2 + 3. | Unlike 9/8 in compound meter (3 + 3 + 3), this grouping is irregular. |
| 10 | [Half-time shuffle with ghost notes](10-purdie-shuffle.dfd) | 172 | 4/4 | Ghost notes on the middle triplet with the backbeat on beat 3. | Right hand on the first and third triplet, left hand on the middle one and on the backbeat. |
| 11 | [Linear funk](11-linear-funk.dfd) | 90 | 4/4 | A linear sixteenth-note pattern with ghost notes and an open hi-hat. | Exactly one sound per sixteenth except beat 1, where the hi-hat and bass drum coincide. |
| 12 | [Polyrhythm 3 over 4](12-three-over-four.dfd) | 80 | 4/4 | Three equally spaced ride notes against four bass drum beats. | Ride onsets at 0, 4/3 and 8/3 beats. Bars 1-2 write them on a triplet grid, bars 3-4 as one group spanning four beats in a separate voice; both forms give the same onsets. |
| 13 | [Hemiola in 6/8](13-hemiola.dfd) | 150 | 6/8 | Alternation of three groups of two (3 x 2) and two groups of three (2 x 3) in the same bar length. | Count the eighths aloud; only the accent pattern changes. |
| 14 | [Polyrhythm 4 over 3](14-four-over-three.dfd) | 70 | 3/4 | Four equally spaced ride notes against three bass drum beats. | Ride onsets at 0, 3/4, 6/4 and 9/4 beats: first on a sixteenth-note grid, then as (RD:RD:RD:RD)*3 against the bass drum voice. |
| 15 | [Groupings of three sixteenths](15-dotted-eighth-groupings.dfd) | 90 | 4/4 | Accents every three sixteenths (positions 0, 3, 6, 9, 12, 15) over a 4/4 bar. | This is the rhythmic basis of implied metric modulation to a dotted-eighth pulse. |
| 16 | [Groupings of five sixteenths](16-groupings-of-five.dfd) | 90 | 4/4 | Accents every five sixteenths (positions 0, 5, 10, 15) restarting each bar. | The accent moves one sixteenth later in each beat. |
| 17 | [Bossa nova](17-bossa-nova.dfd) | 140 | 4/4 | Two-bar bossa nova with the clave on the side stick. | Side-stick onsets on eighth positions 0, 3, 6, 10 and 13 of the two-bar cycle. |
| 18 | [Samba](18-samba.dfd) | 100 | 4/4 | Samba bass drum (1, a, 2, a ...) with a side-stick pattern. | The bass drum imitates the surdo; keep the sixteenths on the hi-hat light. |
| 19 | [Jazz ride pattern](19-jazz-ride.dfd) | 140 | 4/4 | Swing ride pattern with the hi-hat pedal on 2 and 4 and the bass drum feathered on every beat. | Two voices: cymbals in the first, feet in the second. The bass drum is written pp (feathering). |
| 20 | [Jazz comping](20-jazz-comping.dfd) | 140 | 4/4 | Independent snare and bass drum figures against the ride pattern. | Three voices: ride, hi-hat pedal (written on every beat here as an independence exercise) and the comping voice of snare and bass drum. |
| 21 | [Son clave and cowbell](21-son-clave.dfd) | 110 | 4/4 | 3-2 son clave on the wood block over a cowbell pulse. | Clave onsets on eighth positions 0, 3, 6, 10 and 12 of the two-bar cycle. |
| 22 | [Solo etude in 7/8](22-solo-etude-seven-eight.dfd) | 200 | 7/8 | An eight-bar etude in 7/8 combining subdivisions 1 to 4, ghost notes, gallops and fills. | The tempo counts eighth notes: two parts of a beat are sixteenths, three are sixteenth triplets, four are thirty-seconds (rest TSR). |
| 23 | [Flams, drags and buzz rolls](23-rudiments-flams-drags-rolls.dfd) | 70 | 4/4 | Flam (~), flam accent, drag (~~), buzz roll (*) and a choked crash (!). | The grace note of a flam or drag is played pp, 1/32 of a beat before the main note. The buzz roll is written as 1/32-note strokes in the MIDI export. |
| 24 | [Tempo ramp and meter changes](24-tempo-and-meter-changes.dfd) | 100 | 4/4 | Linear accelerando from 100 to 140 BPM over four bars, then 7/8 with two different groupings, 5/8 and a return to 4/4. | At BPM280 the eighth note of 7/8 lasts as long as the eighth note of 4/4 at BPM140, so the pulse of the subdivision stays constant. |
