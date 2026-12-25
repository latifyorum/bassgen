"""Role-based pitch selection: root / fifth / octave / tension / approach, folded into the style's range."""
import random
from .core import Note


def _fit(p, low, high):
    while p > high and p - 12 >= low:
        p -= 12
    while p < low and p + 12 <= high:
        p += 12
    return p


def _segment_index(segs, step):
    for i, s in enumerate(segs):
        if s.start_step <= step < s.end_step:
            return i
    return None


def _slots_with_segments(slots, segs):
    """Keep only rhythm slots whose onsets fall inside a chord."""
    for step, length in slots:
        si = _segment_index(segs, step)
        if si is not None:
            yield step, length, si


def assign_pitches(slots, segs, rng: random.Random, style):
    low, high = style.low, style.high
    roles, w = zip(*style.role_weights)
    active_slots = list(_slots_with_segments(slots, segs))
    last_in_seg = {si: i for i, (_, _, si) in enumerate(active_slots)}
    first_in_seg = {}                                      # index of each segment's first slot
    for i, (_, _, si) in enumerate(active_slots):
        first_in_seg.setdefault(si, i)
    pitch_of = lambda pc: _fit(low + ((pc - low) % 12), low, high)
    root_of = lambda s: pitch_of(s.root)
    # what a chord's first hit plays: the root, or the bass note of a slash chord (C/E -> E)
    lead_of = lambda s: pitch_of(s.root if s.bass is None else s.bass)

    notes = []
    for i, (step, length, si) in enumerate(active_slots):
        seg = segs[si]
        # clip to the chord's end so notes don't bleed into the next chord, then apply gate
        length = max(1, min(length, seg.end_step - step))
        if length > 1:
            length = max(1, round(length * style.gate))
        root = root_of(seg)
        first = step == seg.start_step
        role = "root" if first else rng.choices(roles, w)[0]

        # slash chord: its first hit is always the bass note (beats a random role or an approach)
        bass_hit = seg.bass is not None and i == first_in_seg[si]

        nxt = segs[(si + 1) % len(segs)]
        if (not first and not bass_hit and last_in_seg[si] == i and style.approach_prob
                and nxt.root != seg.root and rng.random() < style.approach_prob):
            role = "approach"

        if role == "fifth":
            p = _fit(root + 7, low, high)
        elif role == "octave":
            p = _fit(root + 12, low, high)
            if p == root:       # no room above -> octave below if possible
                p = _fit(root - 12, low, high)
        elif role == "tension":  # b2 above the root
            p = _fit(root + 1, low, high)
        elif role == "approach":  # half step into the next chord's root, mostly from below
            nr = lead_of(nxt)   # the note the next chord opens with
            p = nr - 1 if rng.random() < 0.65 else nr + 1
            if p < low:
                p = nr + 1
            elif p > high:
                p = nr - 1
        else:
            p = root
        if bass_hit:
            p, role = lead_of(seg), "root"
        vel = style.vel_first if first else rng.randint(*style.vel_range)
        notes.append(Note(step, length, p, vel, role))
    return notes
