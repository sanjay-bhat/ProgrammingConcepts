#!/usr/bin/env python3
"""#436 Find Right Interval: sort the starts, then search for the first one that isn't before the end.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The search itself is Python's bisect,
so the list it searches reports every value it is asked for.
"""
import bisect
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = [[3, 4], [2, 3], [1, 2]]                       # LeetCode example 2
SAMPLES = [([[1, 2]], [-1]), (SAMPLE, [-1, 0, 1]), ([[1, 4], [2, 3], [3, 4]], [-1, 2, -1])]

# Hard examples (interactive page only), each breaking first attempts that pass all three samples.
# Notes are keyed by (kind, interval) or kind, replace the second caption line and hold the frame.
# 1) Looking for a start that's exactly the end, or only at the next interval in the sorted list.
GAPS = [[-2, 4], [6, 8], [0, 1], [3, 5], [9, 10]]
NOTES_GAPS = {
    ('take', 0): "No interval starts at 4. If you only look for an exact match, you'd write down -1.",
    ('answer', 0): "Two intervals start in between, at 0 and at 3. Looking only at the next one in the list would've failed here.",
    ('answer', 3): "Two intervals can have the same right interval. That's allowed.",
    'done': "Looking for an exact match gives -1 five times. In all three samples, every match happens to be exact.",
}
# 2) Never letting an interval be its own right interval.
POINTS = [[2, 2], [1, 5], [5, 5], [3, 3], [4, 6]]
NOTES_POINTS = {
    ('answer', 0): "It starts at 2 and ends at 2, so it's its own right interval. If you skip the interval itself, you'd say 3.",
    ('answer', 1): "This is another interval, but it's only a single point. It counts all the same.",
    ('answer', 2): "Its own start again. Skip it and nothing is left after 5, so you'd say -1.",
    'done': "Leave out the interval itself and you'd get [3, 2, -1, 4, -1]. The rules say it may be its own answer.",
}


def look_at_all(intervals):
    """The definition: of all starts that aren't before the end, the smallest."""
    return [min(((s, j) for j, (s, _) in enumerate(intervals) if s >= end), default=(0, -1))[1] for _, end in intervals]


def exact_match(intervals):
    """The first attempt that looks for a start equal to the end."""
    at = {s: j for j, (s, _) in enumerate(intervals)}
    return [at.get(end, -1) for _, end in intervals]


def next_in_line(intervals):
    """The first attempt that only looks at the next interval in the sorted list."""
    order = sorted(range(len(intervals)), key=lambda j: intervals[j][0])
    out = [-1] * len(intervals)
    for i, j in zip(order, order[1:]):
        if intervals[j][0] >= intervals[i][1]:
            out[i] = j
    return out


def never_itself(intervals):
    """The first attempt that leaves out the interval itself."""
    return [min(((s, j) for j, (s, _) in enumerate(intervals) if s >= end and j != i), default=(0, -1))[1]
            for i, (_, end) in enumerate(intervals)]


def trace(intervals):
    events = []
    now = dict(i=None, lo=0, hi=0, looks=0)             # display only: what the search has narrowed it down to

    def rec(kind, starts, result, mid=None):
        events.append(dict(kind=kind, starts=starts, result=list(result), mid=mid, **now))

    class Watched(list):
        """The list of starts. bisect asks it for one value per look, and that's one step."""
        def __getitem__(self, mid):
            value = list.__getitem__(self, mid)
            if now['i'] is not None:
                assert mid == (now['lo'] + now['hi']) // 2
                now['looks'] += 1
                rec('look', starts, result, mid)
                if value < intervals[now['i']][1]:
                    now['lo'] = mid + 1
                else:
                    now['hi'] = mid
            return value

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findRightInterval(self, intervals: list[list[int]]) -> list[int]:
            nonlocal starts, result                                   # display only
            n = len(intervals)
            starts = [(iv[0], i) for i, iv in enumerate(intervals)]   # display only: before sorting
            rec('start', starts, [])
            starts = sorted((iv[0], i) for i, iv in enumerate(intervals))
            rec('sorted', starts, [])
            start_vals = [s[0] for s in starts]
            start_vals = Watched(start_vals)                          # display only
            result = []
            for start, end in intervals:
                now.update(i=len(result), lo=0, hi=n, looks=0)        # display only
                rec('take', starts, result)
                pos = bisect.bisect_left(start_vals, end)
                assert pos == now['lo'] == now['hi']                  # display only
                result.append(starts[pos][1] if pos < n else -1)
                rec('answer', starts, result, pos)
            now.update(i=None)                                        # display only
            try:                                                      # so the step is tied to the return line
                return result
            finally:
                rec('done', starts, result)

    starts = result = None
    assert Solution().findRightInterval(intervals) == look_at_all(intervals)
    return events


def words(e, intervals, notes):
    k, i, mid, n = e['kind'], e['i'], e['mid'], len(intervals)
    note = (notes or {}).get((k, i)) or (notes or {}).get(k)
    if k == 'start':
        return ("For every interval, we want the one that starts next, at or after its end.",
                "Write down all the starts. The small number says which interval each one belongs to.", STEP)
    if k == 'sorted':
        return ("Sort the starts, and keep each interval's number with it.",
                "We'll search by start, but the answer has to be the interval's number.", KEY if notes is None else STEP)
    if k == 'take':
        s, end = intervals[i]
        return (f"Interval {i} ends at {end}. Which is the first start that's {end} or more?", note or "", KEY if note else STEP)
    if k == 'look':
        v, end = e['starts'][mid][0], intervals[i][1]
        if v < end:
            return (f"Look in the middle: {v} is before {end}. So it's too early, and so is everything to its left.", "", 1.2)
        return (f"Look in the middle: {v} isn't before {end}. It's possible.", "Nothing earlier is left, so this is the one." if mid == e['lo'] else
                "But there may be an earlier one, so keep looking to the left.", 1.2)
    if k == 'answer':
        j = e['result'][-1]
        looks = f"after {e['looks']} look{'s' if e['looks'] > 1 else ''}"
        if j == -1:
            return (f"Every start is before {intervals[i][1]}. There's no right interval, so write down -1.", note or "", KEY if note else STEP)
        return (f"The first one is {e['starts'][mid][0]}, {looks}. That's interval {j}.", note or "",
                KEY if note or (notes is None and i == 1) else STEP)
    return (f"The answer is {e['result']}.", note or "One sort, and then a short search for each interval.", END)


def build(intervals, subtitle, notes=None):
    n = len(intervals)
    lo_x, hi_x = min(s for s, _ in intervals), max(b for _, b in intervals)
    sc = Scene('#436 Find Right Interval', subtitle, side_width=230)
    legend = [(ACTIVE, 'this interval, and its end'), (style('good')[1], 'its right interval'), (style('window')[1], 'still possible')]
    for e in trace(intervals):
        k, i, mid = e['kind'], e['i'], e['mid']
        right = e['result'][-1] if k == 'answer' else None
        bars = [(s, b, f'{j}', 'good' if j == right else 'active' if j == i else 'plain') for j, (s, b) in enumerate(intervals)]
        st, ptr = {}, {}
        if k == 'look':
            st = {p: 'window' if e['lo'] <= p < e['hi'] else 'muted' for p in range(n)}
            st[mid], ptr = 'active', {'middle': mid}
        elif k == 'answer':
            st = {p: 'muted' for p in range(n)}
            if right != -1:
                st[mid] = 'good'
        elif k == 'take':
            st = {p: 'window' for p in range(n)}
        done = e['result']
        rows = [(f'{j}: {intervals[j]}', str(done[j]) if j < len(done) else '?', 'active' if j == i else None if j < len(done) else 'muted')
                for j in range(n)]
        cap, sub, hold = words(e, intervals, notes)
        sc.frame([IntervalView(bars, lo=lo_x, hi=hi_x, marker=intervals[i][1] if i is not None else None),
                  ArrayView([s for s, _ in e['starts']], styles=st, pointers=ptr, title='starts', indices=False, cell=50,
                            subs={p: f'#{j}' for p, (_, j) in enumerate(e['starts'])})],
                 cap, sub, hold, side=MapView(rows, 'Right intervals', headers=('interval', 'answer')),
                 counters={'looks': e['looks']} if i is not None else None, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for ivs, want in SAMPLES:                                   # all three slips pass all three samples
        assert look_at_all(ivs) == exact_match(ivs) == next_in_line(ivs) == never_itself(ivs) == want
    assert look_at_all(GAPS) == [1, 4, 3, 1, -1] and exact_match(GAPS) == [-1] * 5 and next_in_line(GAPS) == [-1, 4, 3, 1, -1]
    assert look_at_all(POINTS) == [0, 2, 2, 3, -1] and never_itself(POINTS) == [3, 2, -1, 4, -1]
    return [
        (build(GAPS, 'Hard example: there are gaps between the intervals, and some overlap.', NOTES_GAPS),
         "In LeetCode's examples, the right interval always starts exactly where the other one ends. Here there are gaps, so looking for "
         "an exact match gives -1 every time. The answer is [1, 4, 3, 1, -1]."),
        (build(POINTS, 'Hard example: some intervals are just a single point.', NOTES_POINTS),
         "Three intervals start and end at the same point, so each one is its own right interval. If you leave out the interval itself, "
         "all three come out wrong. The answer is [0, 2, 2, 3, -1]."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, 'Find the first interval that starts at or after the end of this one.')
    finish(sc, 436, "Watch the starts get sorted: each one keeps the number of its interval, because that number is what the answer needs.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
