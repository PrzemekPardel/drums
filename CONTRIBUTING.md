# Contributing

Contributions of songs, lessons, corrections and tooling are welcome.

## Adding a song

1. Choose the genre folder in `songs/` and name the file `artist-title.dfd` (lowercase, hyphen-separated, no spaces).
2. Line 1: tempo (`BPM120`). Line 2: time signature (`BAR4/4`). Every following line is one bar.
3. Use only the symbols and constructs defined in the main [README](README.md) and [docs/notation-spec.md](docs/notation-spec.md). Each bar (and each voice) must contain exactly as many beats as the time signature requires. Start the file with comment lines naming the artist and title, and use sections (`[Verse]`) and repeats (`xK`, `%`) instead of copying identical bars.
4. Write rhythmic patterns only. Do not add lyrics, chord charts or melodic material from copyrighted recordings.
5. Add a row to the catalogue in [songs/README.md](songs/README.md) with the tempo, meter and the techniques the file demonstrates.
6. Run the checks before opening a pull request:

```
python tools/dfd.py validate songs courses
python -m unittest discover -s tools -p "test_*.py"
```

## Adding a lesson

Lessons live in `courses/<course-name>/`. Each course has its own `README.md` with the title, author and source. Lesson files follow the same notation rules as songs.

## Changing the notation

Proposals that extend the notation (new symbols, new operators) should update, in one pull request, the specification in `docs/notation-spec.md` and `README.md`, the parser and MIDI map in `tools/dfd.py`, and the tests in `tools/test_dfd.py`.

## License of contributions
By opening a pull request you agree that your code is licensed under the MIT License ([LICENSE](LICENSE)) and your songs, lessons and documentation under CC BY 4.0 ([LICENSE-CONTENT](LICENSE-CONTENT)). Do not submit material you do not have the right to license on these terms, such as lessons copied from books or paid courses.
