# Songs

This folder contains example song notations written in the Drums for Developers (DfD) format described in the main [README](../README.md).

## Scope and accuracy

Each file is a simplified groove study of the main drum part, not a full transcription of the recording. The files reproduce the characteristic pattern of each song (tempo, meter, bass drum and snare placement, cymbal choice) in a few bars, usually: main groove, a fill, and the groove again after a crash. Tempos are approximate values of the studio recordings. The files contain only rhythmic patterns; no lyrics or melodic material are included. The notations are licensed under CC BY 4.0 (see [License](../README.md#license)); the songs and recordings themselves remain the property of their rights holders.

Corrections based on careful listening are welcome (see [CONTRIBUTING](../CONTRIBUTING.md)).

## Folder structure

```
songs/
├── rock/       classic and alternative rock
├── pop-rock/   pop-rock and punk-pop
├── pop/        pop, disco and soul-pop
└── metal/      heavy metal and industrial metal
```

File names follow the pattern `artist-title.dfd` (lowercase, words separated by hyphens).

## Catalogue

### Rock

| File | Artist | Title | BPM | Bar | Techniques |
|---|---|---|---|---|---|
| [acdc-back-in-black.dfd](rock/acdc-back-in-black.dfd) | AC/DC | Back in Black | 94 | 4/4 | hi-hat count-in, straight eighths rock beat |
| [acdc-highway-to-hell.dfd](rock/acdc-highway-to-hell.dfd) | AC/DC | Highway to Hell | 116 | 4/4 | rock beat, anticipated crash on "4 and", tom fill, rests |
| [queen-we-will-rock-you.dfd](rock/queen-we-will-rock-you.dfd) | Queen | We Will Rock You | 81 | 4/4 | stomp–stomp–clap figure (clap written as `SD`) |
| [deep-purple-smoke-on-the-water.dfd](rock/deep-purple-smoke-on-the-water.dfd) | Deep Purple | Smoke on the Water | 114 | 4/4 | layered entry: hi-hat, then snare, then full groove |
| [the-white-stripes-seven-nation-army.dfd](rock/the-white-stripes-seven-nation-army.dfd) | The White Stripes | Seven Nation Army | 124 | 4/4 | quarter-note bass drum, snare build-up |

### Pop-rock

| File | Artist | Title | BPM | Bar | Techniques |
|---|---|---|---|---|---|
| [bon-jovi-livin-on-a-prayer.dfd](pop-rock/bon-jovi-livin-on-a-prayer.dfd) | Bon Jovi | Livin' on a Prayer | 123 | 4/4 | verse on closed hi-hat, chorus with open hi-hat offbeats, sixteenth-note fill |
| [the-killers-mr-brightside.dfd](pop-rock/the-killers-mr-brightside.dfd) | The Killers | Mr. Brightside | 148 | 4/4 | driving eighths, open hi-hat chorus |
| [green-day-basket-case.dfd](pop-rock/green-day-basket-case.dfd) | Green Day | Basket Case | 172 | 4/4 | punk beat on open hi-hat |
| [toto-rosanna.dfd](pop-rock/toto-rosanna.dfd) | Toto | Rosanna | 172 | 4/4 | half-time shuffle, triplets, ghost notes (`GN`) |

### Pop

| File | Artist | Title | BPM | Bar | Techniques |
|---|---|---|---|---|---|
| [michael-jackson-billie-jean.dfd](pop/michael-jackson-billie-jean.dfd) | Michael Jackson | Billie Jean | 117 | 4/4 | basic eighth-note groove, consistency study |
| [queen-another-one-bites-the-dust.dfd](pop/queen-another-one-bites-the-dust.dfd) | Queen | Another One Bites the Dust | 110 | 4/4 | four-on-the-floor bass drum, open hi-hat accent |
| [abba-dancing-queen.dfd](pop/abba-dancing-queen.dfd) | ABBA | Dancing Queen | 101 | 4/4 | four-on-the-floor, tambourine layer (`TB`), disco open hi-hat |
| [the-police-every-breath-you-take.dfd](pop/the-police-every-breath-you-take.dfd) | The Police | Every Breath You Take | 117 | 4/4 | steady eighth-note groove, sixteenth-note snare fill |
| [adele-rolling-in-the-deep.dfd](pop/adele-rolling-in-the-deep.dfd) | Adele | Rolling in the Deep | 105 | 4/4 | quarter-note bass drum verse, four-on-the-floor chorus |

### Metal

| File | Artist | Title | BPM | Bar | Techniques |
|---|---|---|---|---|---|
| [metallica-enter-sandman.dfd](metal/metallica-enter-sandman.dfd) | Metallica | Enter Sandman | 123 | 4/4 | tom pickup, rock beat with double bass drum on "3 and" |
| [metallica-nothing-else-matters.dfd](metal/metallica-nothing-else-matters.dfd) | Metallica | Nothing Else Matters | 138 | 6/8 | compound meter, tempo counted in eighth notes |
| [iron-maiden-the-trooper.dfd](metal/iron-maiden-the-trooper.dfd) | Iron Maiden | The Trooper | 160 | 4/4 | gallop on bass drum (`BD:SR:BD:BD`), ride cymbal |
| [rammstein-du-hast.dfd](metal/rammstein-du-hast.dfd) | Rammstein | Du Hast | 125 | 4/4 | eighth-note bass drum, industrial backbeat |
| [black-sabbath-paranoid.dfd](metal/black-sabbath-paranoid.dfd) | Black Sabbath | Paranoid | 164 | 4/4 | fast eighth-note rock beat |

## Listening to a file

```
python tools/dfd.py grid songs/pop-rock/toto-rosanna.dfd
python tools/dfd.py midi songs/pop-rock/toto-rosanna.dfd --repeat 4
```

The `.mid` file can be opened in any DAW or General MIDI player (MuseScore, GarageBand, Reaper, VLC with a soundfont).
