from random import Random

from bassgen.core import ChordSegment, loop_segments
from bassgen.pitch import _slots_with_segments, assign_pitches
from bassgen.styles import get_style


def test_slots_preserve_leading_silence_on_each_repeat():
    progression = [ChordSegment(0, "maj", 4, 12), ChordSegment(7, "maj", 12, 16)]
    segments = loop_segments(progression, 2)
    slots = [(step, 4) for step in range(0, 32, 4)]

    assert list(_slots_with_segments(slots, segments)) == [
        (4, 4, 0), (8, 4, 0), (12, 4, 1),
        (20, 4, 2), (24, 4, 2), (28, 4, 3),
    ]


def test_a_phrase_ending_before_the_first_chord_is_silent():
    segments = loop_segments([ChordSegment(0, "maj", 16, 32)], 1)
    assert assign_pitches([(0, 16)], segments, Random(1), get_style("trap")) == []
