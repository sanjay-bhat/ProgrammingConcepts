#!/usr/bin/env python3
"""#452 Minimum Number of Arrows to Burst Balloons: shoot at the end of the balloon that ends first.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[10, 16], [2, 8], [1, 6], [7, 12]]                       # LeetCode example 1
SAMPLES = [(MAIN, 2), ([[1, 2], [3, 4], [5, 6], [7, 8]], 4), ([[1, 2], [2, 3], [3, 4], [4, 5]], 2)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, balloon), or by the kind alone, and hold the frame.
# 1) Sorting by start, and shooting at the end of the first balloon.
HARD_LONG = [[1, 12], [2, 4], [4, 7], [6, 9], [10, 11]]
NOTES_LONG = {
    'start': "The first balloon starts before all the others. But it's also the last one to end.",
    'sorted': "The long balloon is at the bottom now. By start, it would've been at the top, with an arrow at 12.",
    ('hit', (4, 7)): "Ask for greater or equal in place of greater, and we'd waste a second arrow here.",
    ('hit', (1, 12)): "It starts before the arrow, and it ends after it. The sorting makes sure of that, so we only look at the start.",
    'done': "Sort by start, and the first arrow would fly at 12. All five balloons start before that, so you'd return 1. But it hits only one of them.",
}
# 2) Letting 0 stand for "no arrow yet".
HARD_NEGATIVE = [[-3, 2], [-9, -6], [-7, -4], [3, 5]]
NOTES_NEGATIVE = {
    'start': "Three of these balloons start left of 0.",
    ('ask', (-9, -6)): "If 'no arrow yet' were a 0, this balloon would start before it, and look as if it were burst.",
    ('shoot', (-3, 2)): "The same trap again: it starts at -3. With a 0 for 'no arrow yet', we still wouldn't have shot at all.",
    'done': "Start with 0 for the last arrow, and only the balloon on the right would get one. You'd return 1.",
}


def by_every_set(points):
    """The slow, certain answer: every set of arrows at the ends of the balloons."""
    ends = sorted({end for _, end in points})
    for k in range(1, len(points) + 1):
        for arrows in itertools.combinations(ends, k):
            if all(any(s <= x <= t for x in arrows) for s, t in points):
                return k


def by_start(points):
    """First attempt 1: sort by start, and shoot at the end of the first balloon that's left."""
    arrows, last_arrow = 0, float('-inf')
    for start, end in sorted(points):
        if start > last_arrow:
            arrows += 1
            last_arrow = end
    return arrows


def from_zero(points):
    """First attempt 2: 0 stands for 'no arrow yet'."""
    arrows = last_arrow = 0
    for start, end in sorted(points, key=lambda balloon: balloon[1]):
        if start > last_arrow:
            arrows += 1
            last_arrow = end
    return arrows


def trace(given):
    points = [list(balloon) for balloon in given]
    events = []
    st = dict(arrows=0, last=None, fate=[])

    def rec(kind, b=None):
        events.append(dict(kind=kind, b=b, bars=[tuple(x) for x in points], arrows=st['arrows'], last=st['last'], fate=list(st['fate'])))

    rec('start')

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMinArrowShots(self, points: List[List[int]]) -> int:
            points.sort(key=lambda balloon: balloon[1])
            rec('sorted')

            arrows = 0
            last_arrow = float('-inf')

            for start, end in points:
                rec('ask', (start, end))
                if start > last_arrow:
                    arrows += 1
                    last_arrow = end
                    st.update(arrows=arrows, last=end)           # display only
                    st['fate'].append(arrows)                    # display only
                    rec('shoot', (start, end))
                else:
                    st['fate'].append(arrows)                    # display only
                    rec('hit', (start, end))
            try:                                                 # so the last step is tied to the return line
                return arrows
            finally:
                rec('done')

    assert Solution().findMinArrowShots(points) == by_every_set(given)
    return events


def words(e, note, seen):
    kind, last = e['kind'], e['last']
    if kind == 'start':
        return ("An arrow flies straight up, and bursts every balloon that it touches. How few are enough?",
                note or "The heights don't matter. Each balloon is just a stretch from left to right.", KEY)
    if kind == 'sorted':
        return ("Sort the balloons by where they end. The earliest end is at the top.",
                note or "Some arrow has to hit the top one, and all the others end further right, or at the same place.", KEY)
    if kind == 'done':
        n = e['arrows']
        return (f"All the balloons are burst. The answer is {n} arrow{'s' if n != 1 else ''}.",
                note or "Balloons of the same colour share an arrow.", END)
    s, t = e['b']
    name = f'[{s}, {t}]'
    if kind == 'ask':
        if last is None:
            return f"{name} is the first one. No arrow has flown yet.", note, KEY if note else 1.4
        return f"{name} starts at {s}. The last arrow flew at {last}.", note, KEY if note else 1.6
    if kind == 'shoot':
        cap = f"So it needs an arrow. Shoot at its end, {t}." if last is None or e['arrows'] == 1 else f"That's after the last arrow, so it's still whole. Shoot a new one at its end, {t}."
        return cap, note or ("That's as far right as we can go without missing it, and it reaches the most others there." if 'shoot' not in seen else ''), KEY
    if s == last:
        return "The arrow touches its edge, and that bursts it, too.", note, KEY
    return ("It had started already when the arrow flew by, so it's burst. No new arrow.",
            note or ("And it can't have ended before the arrow, because the ends are sorted." if 'hit' not in seen else ''), KEY if note or 'hit' not in seen else STEP)


def build(given, subtitle, notes=None):
    sc = Scene('#452 Burst Balloons: shoot at the earliest end', subtitle, height=340 + 34 * len(given))
    notes, seen = notes or {}, set()
    lo, hi = min(s for s, _ in given), max(t for _, t in given)
    legend = [(ACTIVE, 'last arrow, or the balloon we look at'), (style('region0')[1], 'burst by arrow 1'), (style('region1')[1], 'arrow 2')]
    if by_every_set(given) > 2:
        legend.append((style('region2')[1], 'arrow 3'))
    for e in trace(given):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e['b']), '')
        looks = [f'region{k - 1}' for k in e['fate']]
        if kind == 'ask':
            looks.append('active')
        looks += ['plain'] * (len(given) - len(looks))
        bars = [(s, t, f'[{s},{t}]', look) for (s, t), look in zip(e['bars'], looks)]
        cap, sub, hold = words(e, note, seen)
        seen.add(kind)
        sc.frame(IntervalView(bars, lo=lo, hi=hi, title='In the given order' if kind == 'start' else 'Sorted by end', marker=e['last']),
                 cap, sub, hold, legend=legend, counters={'arrows': e['arrows']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for given, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_every_set(given) == by_start(given) == from_zero(given) == want
    assert by_every_set(HARD_LONG) == 3 and by_start(HARD_LONG) == 1
    assert by_every_set(HARD_NEGATIVE) == 3 and from_zero(HARD_NEGATIVE) == 1
    return [
        (build(HARD_LONG, 'Hard example: points = [[1,12],[2,4],[4,7],[6,9],[10,11]]. One is very long. Answer: 3.', NOTES_LONG),
         "Sort by start, and shoot at the end of the first balloon. That passes all of LeetCode's examples. Here, the first balloon lasts until 12. "
         "The others start before that, so they look burst, and you'd return 1. The right answer is 3."),
        (build(HARD_NEGATIVE, 'Hard example: points = [[-3,2],[-9,-6],[-7,-4],[3,5]]. Left of zero. Answer: 3.', NOTES_NEGATIVE),
         "Let 0 stand for no arrow yet, and all of LeetCode's examples pass, because every balloon there is right of 0. Here, three of them start "
         "left of it, and look as if they were burst. You'd return 1. The right answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: points = [[10,16],[2,8],[1,6],[7,12]]')
    finish(sc, 452, "Watch the first arrow. It flies at 6, the last position where it still hits the top balloon, and it takes the next one along.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
