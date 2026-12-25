# bassgen

Chord progression in, bassline MIDI out. bassgen takes a chord progression (typed or as a MIDI file) and writes many bassline variants for it, so you can audition them, pick one and edit it in your DAW. It is a block-breaker, not a replacement for writing the part yourself.

Türkçe: [README.tr.md](README.tr.md)

## Features

- Input: typed chords (`Am F7 C/E Gsus4 Dm:2 G:0.5`) or a chord MIDI file
- Genre presets: **trap (808)**, **rock**, **metal**, and a trap-rhythm + rock-notes **hybrid**
- Role-labelled notes (root, fifth, octave, approach, tension), folded into each style's register
- Local web UI: piano-roll preview, in-browser playback, MIDI download
- Seeded and reproducible: same seed, same result
- Dependencies: [mido](https://github.com/mido/mido) and [musiccore](https://github.com/latifyorum/musiccore)

## Quick start

```bash
git clone https://github.com/latifyorum/bassgen.git
cd bassgen
python -m pip install -r requirements.txt

bassgen-web                       # opens http://127.0.0.1:8765
```

![BassGen web UI](docs/screenshots/bassgen.png)

Command line:

```bash
bassgen --text "Am F C G" --style rock --n 8 --out out
bassgen --chords examples/am_f_c_g.mid --style metal --template gallop --bars 8 --seed 7
```

The install command installs BassGen and pulls its pinned Musiccore revision from GitHub. Git must be available during installation.

## Web playback and export

**Preview sound** switches between Swagbass electric bass and Meatbass acoustic double bass. **Play chords** adds piano accompaniment. Press **Space** or **Play** to start or stop the selected bassline. Hover over **ⓘ** or focus it for a setting explanation.

Mark variations with **☆** in the transport and click **Starred MIDI** to download one ZIP containing the selected MIDI files. In the [Musiccore workspace](https://github.com/latifyorum/musiccore#musiccore-workspace), select a variation in each app and check **Play together** next to **Play** to hear the three parts start together.

## Typed chords

`Am F7 C/E Gsus4 Dm:2 G:0.5`: separated by spaces, commas or `|`. The grammar is the shared one from `musiccore` (see its README for every quality and alias):

- A chord type bassgen does not know is an error. It is never read as a plain major chord.
- `:N` is the length in bars (default 1). N is a positive multiple of 0.25, with a dot: `C:0.5`, `Am:1.5`.
- **Slash chords**: in `C/E` the first hit of the chord plays the bass note (E) instead of the root. Later notes of that chord still use the root, fifth, octave and so on. A half-step approach into a slash chord leads into its bass note. The piano roll label shows `C/E`.
- The chord's family (maj / min / dim / sus) comes from its intervals: a minor third plus a flat fifth is dim, a minor third is min, a major third (aug included) is maj, no third (`5`, `sus2`, `sus4`, `7sus4`) is sus.

## Styles

| Style | Rhythm | Notes | Register |
|---|---|---|---|
| `trap` | long 808-style notes with gaps, small fill every 4th bar | root, fifth, octave | E1-G2 |
| `rock` | 8th-note drive, pushes, syncopation | root, fifth, octave, half-step approach into the next chord | E1-D#3 |
| `metal` | pedal 8ths/16ths, gallops, chugs, short staccato notes | mostly root, rare b2 tension | C1-F2 |
| `hybrid` | trap rhythms | rock-style note choices | E1-C3 |

Styles are plain data in `bassgen/styles.py`; add your own by adding a `Style(...)` entry.

## How it works

```
chords -> parser -> rhythm (templates) -> pitch (roles) -> MIDI export
                          \_______ one Style preset drives every stage _______/
```

## Limitations and roadmap

- Root detection for chord MIDI files is a simple triad-template match; it does not detect slash chords (typed `C/E` works)
- A slash chord's bass note plays on the chord's first hit inside the rhythm template; if the template has no hit exactly where a chord starts (typically chords that start mid-bar, e.g. after a `:0.5`), the first hit that does fall inside the chord plays the bass
- Rhythm comes from templates only. Planned: lock the rhythm to a kick or guitar-riff MIDI
- Planned: variant scoring (kick collisions, consonance, density), slides and ghost notes for 808s

## Tests

```bash
pip install pytest
python -m pytest
```

## License

MIT, see [LICENSE](LICENSE).
