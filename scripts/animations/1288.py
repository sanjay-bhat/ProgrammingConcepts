#!/usr/bin/env python3
"""#1288 Remove Covered Intervals: sort by start, longest first, and remember the furthest end.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 4], [3, 6], [2, 8]]                                  # LeetCode example 1
SAMPLES = [(MAIN, 2), ([[1, 4], [2, 3]], 1)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, interval), or by 'start' / 'sorted' / 'done', and hold the frame.
# 1) Sorting by start only, so that the shorter one of two equal starts can come first.
HARD_TIE = [[3, 5], [1, 2], [3, 8], [1, 6]]
NOTES_TIE = {
    'start': "Two of them start at 1, and two at 3. Which one should go first?",
    'sorted': "If the short one went first, we'd count it before we ever saw the long one that covers it.",
    ('covered', (1, 2)): "This is the one that a plain sort would put at the top. It would've been counted.",
    'done': "Sort by start only, with 1 to 2 before 1 to 6, and you'd return 3.",
}
# 2) Comparing only with the interval just before.
HARD_NEIGHBOUR = [[0, 10], [1, 3], [4, 6], [5, 12], [7, 9], [11, 12]]
NOTES_NEIGHBOUR = {
    'start': "Two long ones, with several short ones around them.",
    ('covered', (4, 6)): "The interval just before it, 1 to 3, doesn't cover it. The one that does is two places back.",
    ('covered', (11, 12)): "The same trap again. Its neighbour, 7 to 9, is far away. And ending at the same place is enough to be covered.",
    'done': "Compare each one only with the interval before it, and you'd return 4.",
}


def by_pairs(intervals):
    """The slow, certain answer: compare each interval with all the others."""
    return sum(not any(q != p and q[0] <= p[0] and p[1] <= q[1] for q in intervals) for p in intervals)


def plain_sort(intervals):
    """First attempt 1: sort by start, and by end from small to large, as a plain sort does."""
    remaining = furthest = 0
    for _, end in sorted(intervals):
        if end > furthest:
            remaining, furthest = remaining + 1, end
    return remaining


def neighbour_only(intervals):
    """First attempt 2: compare each interval only with the one before it."""
    order = sorted(intervals, key=lambda interval: (interval[0], -interval[1]))
    return 1 + sum(b[1] > a[1] for a, b in zip(order, order[1:]))


def trace(given):
    intervals = [list(x) for x in given]
    events = []
    st = dict(remaining=0, furthest=None, fate=[])

    def rec(kind, one=None, **kw):
        events.append(dict(kind=kind, one=one, bars=[tuple(x) for x in intervals], remaining=st['remaining'], furthest=st['furthest'], fate=list(st['fate']), **kw))

    rec('start')

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def removeCoveredIntervals(self, intervals: list[list[int]]) -> int:
            intervals.sort(key=lambda interval: (interval[0], -interval[1]))
            rec('sorted')

            remaining = 0
            furthest = 0

            for start, end in intervals:
                rec('ask', (start, end))
                if end > furthest:
                    remaining += 1
                    furthest = end
                    before = st['furthest']                      # display only
                    st.update(remaining=remaining, furthest=furthest)
                    st['fate'].append(True)                      # display only
                    rec('stays', (start, end), before=before)
                else:
                    st['fate'].append(False)                     # display only
                    rec('covered', (start, end))
            try:                                                 # so the last step is tied to the return line
                return remaining
            finally:
                rec('done')

    assert Solution().removeCoveredIntervals(intervals) == by_pairs(given)
    return events


def words(e, note, seen):
    kind, far = e['kind'], e['furthest']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("Throw away every interval that lies completely inside another one. How many are left?",
                note or "Overlapping is fine. Only the ones that are contained in a single other one have to go.", KEY)
    if kind == 'sorted':
        return ("Sort them by start. If two start together, the longer one goes first.",
                note or "Now everything that could cover an interval is above it.", KEY)
    if kind == 'done':
        n = e['remaining']
        return f"That was the last one. {n} interval{' is' if n == 1 else 's are'} left.", note or "After sorting, we only ever compared with one number, the furthest end.", END
    s, t = e['one']
    if kind == 'ask':
        if far is None:
            return f"Take the first one, [{s}, {t}]. There's nothing above it.", note, KEY if note else 1.4
        return f"The next one is [{s}, {t}]. The furthest end so far is {far}.", note, KEY if note else 1.6
    if kind == 'stays':
        if e['before'] is None:
            return f"So nothing can cover it, and it stays. The furthest end is {t} now.", note, KEY if note else 2.0
        return f"It ends at {t}, and nothing before it got that far. So it stays, and the furthest end moves to {t}.", note, KEY if note or first_time or e['remaining'] == 2 else 1.6
    return (f"It ends at {t}, but we've already been at {far}. So it's covered, and it goes.",
            note or ("The interval that reached that end started no later, so it contains this one." if first_time else ''), KEY if note or first_time else 1.8)


def build(given, subtitle, notes=None):
    sc = Scene('#1288 Remove Covered Intervals: the furthest end', subtitle, height=340 + 34 * len(given))
    notes, seen = notes or {}, set()
    lo, hi = min(s for s, _ in given), max(t for _, t in given) + 1
    legend = [(ACTIVE, 'now, and the furthest end'), (style('good')[1], 'stays'), (style('bad')[1], 'covered')]
    for e in trace(given):
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e['one']), '')
        looks = ['good' if stays else 'bad' for stays in e['fate']]
        if kind == 'ask':
            looks.append('active')
        looks += ['plain'] * (len(given) - len(looks))
        bars = [(s, t, f'[{s},{t}]', look) for (s, t), look in zip(e['bars'], looks)]
        cap, sub, hold = words(e, note, seen)
        sc.frame(IntervalView(bars, lo=lo, hi=hi, title='In the given order' if kind == 'start' else 'Sorted by start. Equal starts: the longer one first', marker=e['furthest']),
                 cap, sub, hold, legend=legend, counters={'stay': e['remaining']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for given, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_pairs(given) == plain_sort(given) == neighbour_only(given) == want
    assert by_pairs(HARD_TIE) == 2 and plain_sort(HARD_TIE) == 3
    assert by_pairs(HARD_NEIGHBOUR) == 2 and neighbour_only(HARD_NEIGHBOUR) == 4
    return [
        (build(HARD_TIE, 'Hard example: intervals = [[3,5],[1,2],[3,8],[1,6]]. Equal starts. Answer: 2.', NOTES_TIE),
         "Sort by start and don't think about ties. That passes both of LeetCode's examples, because no two intervals start together there. Here, "
         "a plain sort puts the short one first, and you'd return 3. The right answer is 2."),
        (build(HARD_NEIGHBOUR, 'Hard example: intervals = [[0,10],[1,3],[4,6],[5,12],[7,9],[11,12]]. Answer: 2.', NOTES_NEIGHBOUR),
         "Compare each interval only with the one before it. That passes both of LeetCode's examples. Here, two short ones stand between an "
         "interval and the long one that covers it, and you'd return 4. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: intervals = [[1,4],[3,6],[2,8]]')
    finish(sc, 1288, "Watch the last interval. It ends at 6, but the line of the furthest end is already at 8, and that alone shows that it's covered.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
