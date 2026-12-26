#!/usr/bin/env python3
"""#435 Non-overlapping Intervals: the interval that ends first leaves the most room.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 2], [2, 3], [3, 4], [1, 3]]                          # LeetCode example 1
SAMPLES = [(MAIN, 1), ([[1, 2], [1, 2], [1, 2]], 2), ([[1, 2], [2, 3]], 0)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, interval), or by the kind alone, and hold the frame.
# 1) Sorting by start, and keeping whatever comes first.
HARD_LONG = [[1, 12], [2, 4], [5, 7], [6, 9], [9, 11]]
NOTES_LONG = {
    'start': "The first interval starts before all the others. But it also lasts until 12.",
    'sorted': "Now the long one is at the very bottom. By start, it would've been at the top.",
    ('keep', (2, 4)): "After this one, we're free again at 4. After the long one, we'd have been free at 12.",
    ('remove', (1, 12)): "The long one is looked at last, when three others already have their place.",
    'done': "Sort by start and keep the first one, and the long interval pushes out all the others. You'd return 4.",
}
# 2) Comparing with the neighbour in the sorted list, even if that one was removed.
HARD_CHAIN = [[-4, -1], [-2, 2], [1, 5], [4, 8], [7, 10]]
NOTES_CHAIN = {
    'start': "Each interval overlaps the next one. How many of them have to go?",
    ('remove', (-2, 2)): "Look at the orange line. It doesn't move, because this interval doesn't count any more.",
    ('keep', (1, 5)): "It overlaps its neighbour, which ended at 2. But that one was removed, so it's in nobody's way.",
    ('keep', (7, 10)): "The same again: the neighbour ended at 8, but it's gone. What counts is the 5.",
    'done': "Compare each interval with its neighbour, and you'd find four overlaps and return 4.",
}


def by_every_selection(intervals):
    """The slow, certain answer: the largest selection without an overlap."""
    n = len(intervals)
    for size in range(n, -1, -1):
        for kept in itertools.combinations(intervals, size):
            if all(a[1] <= b[0] or b[1] <= a[0] for a, b in itertools.combinations(kept, 2)):
                return n - size


def by_start(intervals):
    """First attempt 1: sort by start, and keep the one that comes first."""
    last_end, removed = float('-inf'), 0
    for start, end in sorted(intervals, key=lambda interval: interval[0]):
        if start >= last_end:
            last_end = end
        else:
            removed += 1
    return removed


def with_neighbour(intervals):
    """First attempt 2: sort by end, but compare with the one before, whether it was kept or not."""
    order = sorted(intervals, key=lambda interval: interval[1])
    return sum(b[0] < a[1] for a, b in zip(order, order[1:]))


def trace(given):
    intervals = [list(interval) for interval in given]
    events = []
    st = dict(last=None, removed=0, fate=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, bars=[tuple(b) for b in intervals], last=st['last'], removed=st['removed'],
                           fate=list(st['fate']), **kw))

    rec('start', iv=None)

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
            intervals.sort(key=lambda interval: interval[1])
            rec('sorted', iv=None)

            last_end = float('-inf')
            removed = 0
            for start, end in intervals:
                if start >= last_end:
                    before = st['last']                          # display only
                    last_end = end
                    st.update(last=end, fate=st['fate'] + ['good'])              # display only
                    rec('keep', iv=(start, end), before=before)
                else:
                    removed += 1
                    st.update(removed=removed, fate=st['fate'] + ['bad'])        # display only
                    rec('remove', iv=(start, end), before=last_end)
            try:                                                 # so the last step is tied to the return line
                return removed
            finally:
                rec('done', iv=None)

    assert Solution().eraseOverlapIntervals(intervals) == by_every_selection(given)
    return events


def name(iv):
    return f'[{iv[0]}, {iv[1]}]'


def words(e, note, seen):
    kind = e['kind']
    if kind == 'start':
        return ("Which of these can stay, if no two may overlap?",
                note or "Removing as few as possible is the same as keeping as many as possible.", KEY)
    if kind == 'sorted':
        return ("Sort them by where they end. The earliest end is at the top.",
                note or "Whoever ends first leaves the most room for all the others.", KEY)
    if kind == 'done':
        n = e['removed']
        return (f"The green ones stay, and {n} had to go. The answer is {n}.",
                note or "Each interval was compared with one number only: the end of the last one we kept.", END)
    s, t = e['iv']
    if kind == 'keep' and e['before'] is None:
        return f"{name(e['iv'])} ends first, so keep it. The orange line marks its end, {t}.", note, KEY if note else STEP + .4
    if kind == 'keep':
        touch = s == e['before']
        how = f"right at {s}, where the last one ended" if touch else f"at {s}, after the last kept end, {e['before']}"
        return (f"{name(e['iv'])} starts {how}. Keep it.",
                note or ("Touching is allowed. The line moves on to its end." if touch and 'touch' not in seen else ''),
                KEY if note or (touch and 'touch' not in seen) else STEP)
    return (f"{name(e['iv'])} starts at {s}, but we're only free again at {e['before']}. Remove it.",
            note or "The line stays where it is, because this interval is gone.", KEY)


def build(given, subtitle, notes=None):
    sc = Scene('#435 Non-overlapping Intervals: who leaves the most room?', subtitle, height=340 + 34 * len(given))
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'last kept end'), (style('good')[1], 'kept'), (style('bad')[1], 'removed')]
    lo, hi = min(s for s, _ in given), max(t for _, t in given)
    for e in trace(given):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e['iv']), '')
        looks = e['fate'] + ['plain'] * (len(given) - len(e['fate']))
        bars = [(s, t, f'[{s},{t}]', look) for (s, t), look in zip(e['bars'], looks)]
        cap, sub, hold = words(e, note, seen)
        seen.add(kind)
        if kind == 'keep' and e['iv'][0] == e['before']:
            seen.add('touch')
        sc.frame(IntervalView(bars, lo=lo, hi=hi, title='In the given order' if kind == 'start' else 'Sorted by end', marker=e['last']),
                 cap, sub, hold, legend=legend, counters={'removed': e['removed']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for given, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_every_selection(given) == by_start(given) == with_neighbour(given) == want
    assert by_every_selection(HARD_LONG) == 2 and by_start(HARD_LONG) == 4
    assert by_every_selection(HARD_CHAIN) == 2 and with_neighbour(HARD_CHAIN) == 4
    return [
        (build(HARD_LONG, 'Hard example: intervals = [[1,12],[2,4],[5,7],[6,9],[9,11]]. One is very long. Answer: 2.', NOTES_LONG),
         "Sort by start, and keep whatever comes first. That passes all of LeetCode's examples. Here, the interval that starts first lasts almost "
         "the whole time, and pushes out the four others. You'd return 4. The right answer is 2."),
        (build(HARD_CHAIN, 'Hard example: intervals = [[-4,-1],[-2,2],[1,5],[4,8],[7,10]]. A chain. Answer: 2.', NOTES_CHAIN),
         "Sort by end, and count how often an interval overlaps the one before it. That also passes all of LeetCode's examples. Here, every "
         "interval overlaps its neighbour, and you'd return 4. But a removed neighbour doesn't count any more. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: intervals = [[1,2],[2,3],[3,4],[1,3]]')
    finish(sc, 435, "Watch the orange line, the end of the last interval that was kept. It decides about every interval, and it doesn't move when one is removed.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
