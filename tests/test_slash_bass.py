"""Slash chords: the first hit of a chord plays the bass note instead of the root (pitch.py)."""
import os
import random
import sys
from dataclasses import replace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bassgen import web  # noqa: E402
from bassgen.chordtext import parse_chord_text  # noqa: E402
from bassgen.core import loop_segments  # noqa: E402
from bassgen.pitch import assign_pitches  # noqa: E402
from bassgen.service import generate_variants  # noqa: E402
from bassgen.styles import STYLES  # noqa: E402

STYLE_IDS = list(STYLES)


def first_notes(segs, notes):
    """Per segment: the first note that starts inside it (None if there is none)."""
    out = []
    for seg in segs:
        inside = [n for n in notes if seg.start_step <= n.step < seg.end_step]
        out.append(inside[0] if inside else None)
    return out


def lowest(pc, style):
    """Lowest MIDI pitch of this pitch class inside the style's register."""
    return next(p for p in range(style.low, style.low + 12) if p % 12 == pc)


@pytest.mark.parametrize("style", STYLE_IDS)
@pytest.mark.parametrize("seed", [1, 2, 3, 42])
def test_first_hit_of_a_slash_chord_is_the_bass(style, seed):
    segs, variants = generate_variants(parse_chord_text("C/E Am/C F G/B"), 4, 4, seed, style)
    for _, notes in variants:
        got = first_notes(segs, notes)
        assert [n.pitch % 12 for n in got] == [4, 0, 5, 11]   # E, C (bass of Am/C), F (plain), B
        assert all(n.role == "root" for n in got)


@pytest.mark.parametrize("style", STYLE_IDS)
def test_plain_chords_still_open_on_the_root(style):
    segs, variants = generate_variants(parse_chord_text("C Am F G"), 4, 6, 7, style)
    for _, notes in variants:
        assert [n.pitch % 12 for n in first_notes(segs, notes)] == [0, 9, 5, 7]


@pytest.mark.parametrize("style", STYLE_IDS)
def test_only_the_first_hit_uses_the_bass(style):
    # C/E: every other note stays root / fifth / octave / b2 of C (C, G, C#), never E
    segs, variants = generate_variants(parse_chord_text("C/E:2"), 8, 8, 5, style)
    for _, notes in variants:
        firsts = first_notes(segs, notes)
        assert {n.pitch % 12 for n in firsts} == {4}
        rest = [n for n in notes if all(n is not f for f in firsts)]
        assert rest and {n.pitch % 12 for n in rest} <= {0, 7, 1}


def test_bass_is_folded_into_the_style_register():
    for style in STYLES.values():
        segs, variants = generate_variants(parse_chord_text("C/E G/B Am/G F/A"), 4, 4, 3, style)
        for _, notes in variants:
            assert all(style.low <= n.pitch <= style.high for n in notes)
            firsts = first_notes(segs, notes)
            assert [n.pitch for n in firsts] == [lowest(pc, style) for pc in (4, 11, 7, 9)]


def test_slash_chord_with_a_note_outside_the_chord():
    segs, variants = generate_variants(parse_chord_text("C/D Am"), 2, 3, 9, "rock")
    for _, notes in variants:
        assert first_notes(segs, notes)[0].pitch % 12 == 2


def test_bass_wins_over_the_approach_note():
    # G/B is 4 steps long (8-12); in trap_a its only slot is (10, 4): the chord's first AND last
    # hit, not on the chord's first step. With approach_prob = 1 a plain G gets an approach note
    # there; G/B must still play its bass.
    style = replace(STYLES["trap"], approach_prob=1.0)
    for chords, expect_bass in (("C:0.5 G/B:0.25 Am:0.25", True), ("C:0.5 G:0.25 Am:0.25", False)):
        _, variants = generate_variants(parse_chord_text(chords), 1, 1, 4, style, template="trap_a")
        (note,) = [n for n in variants[0][1] if n.step == 10]
        if expect_bass:
            assert (note.pitch % 12, note.role) == (11, "root")
        else:
            assert note.role == "approach"


def test_approach_leads_into_the_bass_of_the_next_chord():
    style = replace(STYLES["rock"], approach_prob=1.0, role_weights=(("root", 1.0),))
    segs = parse_chord_text("Am C/E")                      # Am -> C/E, which opens on E
    e = lowest(4, style)
    seen = 0
    for seed in range(30):
        _, variants = generate_variants(segs, 2, 2, seed, style)
        for _, notes in variants:
            last_am = [n for n in notes if n.step < 16][-1]
            if last_am.role == "approach":
                seen += 1
                assert abs(last_am.pitch - e) == 1         # a half step from E, not from C
    assert seen > 0


def test_mid_bar_slash_chord_plays_its_bass_on_its_first_hit():
    # G/B starts on step 8; trap_a has no slot there, so its first slot inside G/B (step 10) is the hit
    segs, variants = generate_variants(parse_chord_text("C:0.5 G/B:0.5"), 1, 1, 4, "trap", template="trap_a")
    inside = [n for n in variants[0][1] if 8 <= n.step < 16]
    assert [n.step for n in inside] == [10, 14]
    assert (inside[0].pitch % 12, inside[0].role) == (11, "root")
    assert inside[1].pitch % 12 in {7, 2}                  # later notes come from G (root/fifth/octave)


def test_assign_pitches_is_deterministic_with_slash_chords():
    segs = loop_segments(parse_chord_text("C/E Am/G"), 4)
    slots = [(0, 8), (8, 8), (16, 16), (32, 8), (40, 8), (48, 16)]
    a = assign_pitches(slots, segs, random.Random(3), STYLES["metal"])
    b = assign_pitches(slots, segs, random.Random(3), STYLES["metal"])
    assert a == b


# ------------------------------------------------------------------- web + CLI
def test_web_api_accepts_slash_chords_and_labels_them():
    out = web.api_generate({"chords": "C/E Am7/G Dm:2", "n": 2, "bars": 4, "seed": 1, "style": "rock"})
    assert [c["label"] for c in out["chords"]] == ["C/E", "Am/G", "Dm"]
    assert out["chords"][0]["pcs"] == [0, 4, 7]
    assert len(out["variants"]) == 2 and all(v["midi_b64"] for v in out["variants"])


def test_web_api_reports_bad_chords_as_value_errors():
    with pytest.raises(ValueError, match="akor olarak okunamadı"):
        web.api_generate({"chords": "Am Cm5"})


def test_cli_text_with_slash_and_durations(tmp_path, monkeypatch):
    from bassgen import cli

    out = tmp_path / "o"
    monkeypatch.setattr(sys, "argv", ["bassgen", "--text", "C/E Am7:2 G/B:0.5", "--n", "2", "--out", str(out)])
    cli.main()
    assert sorted(p.name for p in out.iterdir()) == ["bass_01.mid", "bass_02.mid"]
