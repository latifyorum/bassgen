"""Typed chords -> ChordSegments.  'Am F7 C/E Gsus4 Dm:2 C:0.5'  (:N = N bars, default 1)

A thin adapter: the chord grammar (qualities, aliases, slash bass, ":N" durations) lives in
musiccore.chords. This file only maps each ChordSpec onto bassgen's 16th-note ChordSegment grid.
Error messages stay Turkish, like the rest of bassgen.
"""
from musiccore.chords import ChordParseError, parse_chords
from .core import ChordSegment, STEPS_PER_BAR

_ERRORS = {
    "no_chord_text": "Akor listesi boş. Örnek: Am F C G",
    "bad_chord": "'{token}' akor olarak okunamadı. Örnek: Am, F#m7, Bb, C/E, Dm:2",
    "bad_duration": "'{token}' için süre geçersiz: :N biçiminde, N pozitif ve 0.25'in katı olmalı (örn. Dm:2, C:0.5)",
}


def segment_quality(intervals):
    """maj / min / dim / sus, the same four families chord-MIDI detection reports.

    Judged on the raw intervals (not reduced mod 12) so that an extension such as the #9 (15) of
    7#9 is not mistaken for a minor third. aug and the dominant/extended chords count as maj; a
    chord without a third (5, sus2, sus4, 7sus4) is sus.
    """
    iv = set(intervals)
    if 3 in iv and 6 in iv:
        return "dim"
    if 3 in iv:
        return "min"
    if 4 in iv:
        return "maj"
    return "sus"


def parse_chord_text(text):
    try:
        specs = parse_chords(text)
    except ChordParseError as e:
        raise ValueError(_ERRORS[e.code].format(**e.params)) from e
    segs, pos = [], 0
    for spec in specs:
        steps = spec.bars * STEPS_PER_BAR
        if not steps.is_integer():  # cannot happen for multiples of 0.25 bars; keeps the grid honest
            raise ValueError(f"{spec.bars} ölçü 16'lık adım ızgarasına oturmuyor")
        end = pos + int(steps)
        segs.append(ChordSegment(spec.root, segment_quality(spec.intervals), pos, end,
                                 tuple(sorted(set(spec.tones))), spec.bass))
        pos = end
    return segs
