"""bassgen's typed-chord adapter (chordtext.py) and its use of musiccore."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from musiccore.chords import CHORD_QUALITIES  # noqa: E402

from bassgen.chordtext import parse_chord_text, segment_quality  # noqa: E402
from bassgen.core import STEPS_PER_BAR, ChordSegment, loop_segments, parse_chords  # noqa: E402


def one(text):
    (seg,) = parse_chord_text(text)
    return seg


# ------------------------------------------------------------------ the basics
def test_plain_progression():
    segs = parse_chord_text("Am F C G")
    assert [(s.root, s.quality) for s in segs] == [(9, "min"), (5, "maj"), (0, "maj"), (7, "maj")]
    assert [(s.start_step, s.end_step) for s in segs] == [(0, 16), (16, 32), (32, 48), (48, 64)]
    assert [s.pcs for s in segs] == [(0, 4, 9), (0, 5, 9), (0, 4, 7), (2, 7, 11)]  # sorted pitch classes
    assert all(s.bass is None for s in segs)


def test_separators_and_old_examples_still_parse():
    segs = parse_chord_text("Am F7 C Gsus Dm:2")
    assert [(s.root, s.quality) for s in segs] == [(9, "min"), (5, "maj"), (0, "maj"), (7, "sus"), (2, "min")]
    assert segs[1].pcs == (0, 3, 5, 9)          # F7 = F A C Eb
    assert segs[3].pcs == (0, 2, 7)             # Gsus = G C D
    assert (segs[4].start_step, segs[4].end_step) == (64, 96)
    assert len(parse_chord_text("Am, F | C  G")) == 4


# --------------------------------------------------------- quality is derived from intervals
EXPECTED_QUALITY = {
    "": "maj", "m": "min", "dim": "dim", "aug": "maj", "sus2": "sus", "sus4": "sus", "5": "sus",
    "6": "maj", "m6": "min", "69": "maj",
    "7": "maj", "maj7": "maj", "m7": "min", "m7b5": "dim", "dim7": "dim", "mmaj7": "min",
    "7sus4": "sus", "7b5": "maj", "7#5": "maj",
    "9": "maj", "m9": "min", "maj9": "maj", "add9": "maj", "madd9": "min",
    "7b9": "maj", "7#9": "maj", "maj7#11": "maj", "11": "maj", "m11": "min", "13": "maj",
}


def test_every_musiccore_quality_maps_to_one_of_four_families():
    assert set(EXPECTED_QUALITY) == set(CHORD_QUALITIES)  # a new musiccore quality must be classified here
    for name, family in EXPECTED_QUALITY.items():
        assert segment_quality(CHORD_QUALITIES[name]) == family, name


def test_family_ignores_octave_extensions():
    # 7#9 has a 15 (= minor third + octave) but its third is major: still maj, not min
    assert one("C7#9").quality == "maj"
    assert one("C7b9").quality == "maj"


def test_web_label_suffixes_exist_for_every_family():
    from bassgen.web import SUFFIX

    assert set(EXPECTED_QUALITY.values()) <= set(SUFFIX)


# -------- deliberate change 1: old silent misreads are now read correctly (or are errors)
@pytest.mark.parametrize("text,quality,pcs", [
    ("Cm7b5", "dim", (0, 3, 6, 10)),      # was Cm7
    ("Caug", "maj", (0, 4, 8)),           # was C
    ("Cm9", "min", (0, 2, 3, 7, 10)),     # was Cm
    ("Cmaj9", "maj", (0, 2, 4, 7, 11)),   # was C
    ("C9", "maj", (0, 2, 4, 7, 10)),      # was C (7th and 9th dropped)
    ("Csus2", "sus", (0, 2, 7)),          # was Csus4
    ("Cdim7", "dim", (0, 3, 6, 9)),       # was Cdim + b7
    ("CM7", "maj", (0, 4, 7, 11)),        # was Cm7 (the old parser lower-cased the M)
    ("C7sus4", "sus", (0, 5, 7, 10)),     # was C7 (sus4 dropped)
    ("Cadd9", "maj", (0, 2, 4, 7)),
    ("Cmadd9", "min", (0, 2, 3, 7)),
    ("C5", "sus", (0, 7)),                # was a major triad; a power chord has no third
    ("C6", "maj", (0, 4, 7, 9)),
    ("Cm6", "min", (0, 3, 7, 9)),
    ("Cmmaj7", "min", (0, 3, 7, 11)),
])
def test_old_silent_misreads_are_now_read_correctly(text, quality, pcs):
    seg = one(text)
    assert (seg.quality, seg.pcs) == (quality, pcs)


@pytest.mark.parametrize("bad", ["Cxyz", "Cm5", "Cmaj7b5", "Cm7b5x", "Caug9", "C7alt", "Cmajor", "H", "C(", "Am:2 X"])
def test_unknown_chord_is_an_error_never_a_major_triad(bad):
    with pytest.raises(ValueError, match="akor olarak okunamadı"):
        parse_chord_text(bad)


def test_empty_text_message_is_unchanged():
    with pytest.raises(ValueError, match="Akor listesi boş. Örnek: Am F C G"):
        parse_chord_text("  ")


def test_new_spellings_are_accepted():
    assert one("Cm7(b5)").quality == "dim"
    assert one("CMaj7").pcs == (0, 4, 7, 11)
    assert one("C6/9").pcs == (0, 2, 4, 7, 9)
    assert one("F♯m").root == 6 and one("B♭").root == 10


# ---------------------------------------------------------------------- durations
@pytest.mark.parametrize("text,steps", [("C", 16), ("C:1", 16), ("C:2", 32), ("C:0.5", 8), ("C:1.5", 24), ("C:0.25", 4)])
def test_durations_in_sixteenth_steps(text, steps):
    seg = one(text)
    assert seg.end_step - seg.start_step == steps


def test_mixed_durations_are_laid_end_to_end():
    segs = parse_chord_text("C:0.5 G:0.25 Am:1.5 F")
    assert [(s.start_step, s.end_step) for s in segs] == [(0, 8), (8, 12), (12, 36), (36, 52)]


@pytest.mark.parametrize("bad", ["C:0", "C:0.3", "C:-1", "C:", "C:abc", "C:1e1", "C:1,5", "C:2:3"])
def test_bad_durations_are_errors(bad):
    with pytest.raises(ValueError):
        parse_chord_text(bad)


def test_bad_duration_message_is_turkish():
    with pytest.raises(ValueError, match="süre geçersiz"):
        parse_chord_text("Am C:0.3")


# -------- deliberate change 2 (parser half): slash chords parse, bass is kept on the segment
def test_slash_chord_no_longer_errors():
    seg = one("C/E")
    assert (seg.root, seg.quality, seg.bass) == (0, "maj", 4)
    assert seg.pcs == (0, 4, 7)


def test_slash_chord_differs_from_plain_chord():
    assert one("C/E") != one("C")
    assert one("C").bass is None


def test_slash_bass_outside_the_chord_joins_pcs():
    seg = one("C/D")
    assert seg.bass == 2 and seg.pcs == (0, 2, 4, 7)
    seg = one("Am7/G")
    assert seg.bass == 7 and seg.pcs == (0, 4, 7, 9)


def test_slash_with_duration_and_flats():
    segs = parse_chord_text("Bb/D:2 Eb/Bb:0.5")
    assert [(s.root, s.bass) for s in segs] == [(10, 2), (3, 10)]
    assert [(s.start_step, s.end_step) for s in segs] == [(0, 32), (32, 40)]


def test_loop_segments_keeps_the_bass():
    segs = parse_chord_text("C/E Am")
    looped = loop_segments(segs, 6)
    assert [s.bass for s in looped] == [4, None] * 3
    assert looped[2].start_step == 2 * STEPS_PER_BAR  # second repeat of a 2-bar progression


# ------------------------------------------------------- the MIDI path is untouched
def test_midi_chords_still_have_no_bass_and_the_same_families():
    path = os.path.join(os.path.dirname(__file__), "..", "examples", "am_f_c_g.mid")
    segs, bpm = parse_chords(path)
    assert [(s.root, s.quality) for s in segs] == [(9, "min"), (5, "maj"), (0, "maj"), (7, "maj")]
    assert all(s.bass is None for s in segs)
    assert isinstance(segs[0], ChordSegment)
