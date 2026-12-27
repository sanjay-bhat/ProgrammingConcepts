#!/usr/bin/env python3
"""#986 Interval List Intersections: compare two intervals, then drop the one that ends first.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[0, 2], [5, 10], [13, 23], [24, 25]], [[1, 5], [8, 12], [15, 24], [25, 26]])     # LeetCode example 1
SAMPLES = [(MAIN, [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]]), (([[1, 3], [5, 9]], []), [])]

# Notes are keyed by (kind of step, i, j), or by 'start' / 'done', and hold the frame.
MAIN_NOTES = {
    ('common', 1, 0): "One stops at 5 and the other begins at 5. Both ends belong to the intervals, so that point counts.",
}
# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Dropping the interval that starts first.
HARD_LONG = ([[0, 14], [16, 17]], [[1, 3], [5, 9], [12, 20]])
NOTES_LONG = {
    'start': "The first interval, from 0 to 14, starts before all the others. But it's long.",
    ('drop', 0, 0): "Drop the one that starts first, and it would be the long one. It still has two partners to meet.",
    ('drop', 0, 2): "Now the long one is finished, and the last interval of the other list is the one that stays.",
    'done': "Always drop the one that starts first, and you'd only find the common parts from 1 to 3 and from 16 to 17.",
}
# 2) Throwing everything into one list, and comparing neighbours only.
HARD_NEIGHBOUR = ([[2, 4], [6, 8], [11, 13]], [[1, 11], [12, 15]])
NOTES_NEIGHBOUR = {
    'start': "This time, the long one is in the second list. It starts first, and touches three intervals of the first list.",
    ('common', 1, 0): "In one list sorted by start, the interval before this one would be 2 to 4. They have nothing in common, and this part would be lost.",
    ('common', 2, 0): "And this single point would be lost in the same way.",
    'done': "Compare only neighbours in one sorted list, and you'd find 2 of the 4 parts.",
}


def by_covering(first, second):
    """The slow, certain answer: walk along the line in half steps, and join what both lists cover."""
    if not first or not second:
        return []
    hi = 2 * max(end for _, end in first + second)
    both = [all(any(2 * s <= x <= 2 * t for s, t in part) for part in (first, second)) for x in range(hi + 1)] + [False]
    out, begin = [], None
    for x, on in enumerate(both):
        if on and begin is None:
            begin = x
        if not on and begin is not None:
            out.append([begin // 2, (x - 1) // 2])
            begin = None
    return out


def drop_first_start(first, second):
    """First attempt 1: move on in the list whose interval starts first."""
    out, i, j = [], 0, 0
    while i < len(first) and j < len(second):
        start, end = max(first[i][0], second[j][0]), min(first[i][1], second[j][1])
        if start <= end:
            out.append([start, end])
        if first[i][0] < second[j][0]:
            i += 1
        else:
            j += 1
    return out


def neighbours_only(first, second):
    """First attempt 2: one list sorted by start, each interval compared with the one before it."""
    all_of_them, out = sorted(first + second), []
    for a, b in zip(all_of_them, all_of_them[1:]):
        if b[0] <= min(a[1], b[1]):
            out.append([b[0], min(a[1], b[1])])
    return out


def trace(first, second):
    events, shown = [], []

    def rec(kind, i, j, **kw):
        events.append(dict(kind=kind, i=i, j=j, result=list(shown), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def intervalIntersection(self, firstList: List[List[int]], secondList: List[List[int]]) -> List[List[int]]:
            result = []
            i = j = 0
            rec('start', i, j)

            while i < len(firstList) and j < len(secondList):
                start = max(firstList[i][0], secondList[j][0])
                end = min(firstList[i][1], secondList[j][1])
                rec('look', i, j, start=start, end=end)

                if start <= end:
                    result.append([start, end])
                    shown.append((start, end))                  # display only
                    rec('common', i, j, start=start, end=end)

                if firstList[i][1] < secondList[j][1]:
                    i += 1
                    rec('drop', i - 1, j, one=firstList[i - 1], other=secondList[j], ni=i, nj=j)
                else:
                    j += 1
                    rec('drop', i, j - 1, one=secondList[j - 1], other=firstList[i], ni=i, nj=j)
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done', i, j)

    assert Solution().intervalIntersection(first, second) == by_covering(first, second)
    return events


def words(e, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("Which stretches are covered by both lists? Begin with the first interval of each.",
                note or "The first list is on top, in blue. The second one is below, in pink.", KEY)
    if kind == 'done':
        n = len(e['result'])
        return f"One list is used up, so nothing can overlap any more. We've found {n} common parts.", note or "Each round finished one interval for good.", END
    if kind == 'look':
        s, t = e['start'], e['end']
        if s <= t:
            return f"The later start is {s}, and the earlier end is {t}.", note, KEY if note else 1.6
        return f"The later start is {s}, but the earlier end is {t}. So they have nothing in common.", note, KEY if note else 2.0
    if kind == 'common':
        s, t = e['start'], e['end']
        what = f"the single point {s}" if s == t else f"everything from {s} to {t}"
        return f"So both of them cover {what}. Note it down.", note, KEY if note or first_time else 1.5
    (s, t), (_, u) = e['one'], e['other']
    if t == u:
        return f"Both end at {t}. Drop the one from {s} to {t}. The next round drops the other one.", note, KEY if note else STEP
    return (f"The one from {s} to {t} ends first, so it's finished. Drop it.",
            note or ("The rest of the other list starts even later. The one that goes on may still meet others, so it stays." if first_time else ''), KEY if note or first_time else 1.4)


def build(case, subtitle, notes=None):
    first, second = case
    rows = len(first) + len(second) + 1
    sc = Scene('#986 Interval List Intersections: drop the one that ends first', subtitle, height=412 + 34 * rows)
    legend = [(style('region1')[1], 'first list'), (style('region2')[1], 'second list'), (style('good')[1], 'covered by both'), (REJECT, 'gap')]
    hi = max(t for _, t in first + second)
    seen, shared = set(), (0, 0, 'what they share')
    for e in trace(first, second):
        kind = e['kind']
        note = (notes or {}).get(kind if kind in ('start', 'done') else (kind, e['i'], e['j']), '')
        ni, nj = e.get('ni', e['i']), e.get('nj', e['j'])
        bars = []
        for part, at, hue in ((first, ni, 'region1'), (second, nj, 'region2')):
            for k, (s, t) in enumerate(part):
                bars.append((s, t, f'[{s},{t}]', 'muted' if k < at or kind == 'done' else hue if k == at else 'plain'))
        if kind in ('look', 'common'):                           # the bottom row: what they share, or the gap between them
            s, t = e['start'], e['end']
            shared = (s, t, f'[{s},{t}]', 'good') if s <= t else (t, s, 'gap', 'bad')
        else:
            shared = shared[:3] + ('muted',)
        bars.append(shared)
        cap, sub, hold = words(e, note, seen)
        parts = [(f'[{s},{t}]', 'good' if kind == 'common' and k == len(e['result']) - 1 else None) for k, (s, t) in enumerate(e['result'])]
        sc.frame([IntervalView(bars, lo=0, hi=hi + 2), ChipsView(parts, 'Common parts')], cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (one, two), want in SAMPLES:                            # both first attempts pass LeetCode's examples
        assert by_covering(one, two) == drop_first_start(one, two) == want
    assert neighbours_only(*MAIN) == SAMPLES[0][1]
    assert by_covering(*HARD_LONG) == [[1, 3], [5, 9], [12, 14], [16, 17]] and drop_first_start(*HARD_LONG) == [[1, 3], [16, 17]]
    assert by_covering(*HARD_NEIGHBOUR) == [[2, 4], [6, 8], [11, 11], [12, 13]] and neighbours_only(*HARD_NEIGHBOUR) == [[2, 4], [12, 13]]
    return [
        (build(HARD_LONG, 'Hard example: [[0,14],[16,17]] and [[1,3],[5,9],[12,20]]. One is very long. Answer: 4 parts.', NOTES_LONG),
         "Move on in the list whose interval starts first. That passes both of LeetCode's examples. Here, the interval from 0 to 14 starts first, "
         "but it has three partners. You'd drop it after the first one, and find 2 parts. The right answer has 4."),
        (build(HARD_NEIGHBOUR, 'Hard example: [[2,4],[6,8],[11,13]] and [[1,11],[12,15]]. Answer: 4 parts.', NOTES_NEIGHBOUR),
         "Put everything into one list, sort it by start, and compare each interval with the one before it. That gets LeetCode's first example "
         "right. Here, a long interval lies under several short ones, and you'd find 2 parts. The right answer has 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: [[0,2],[5,10],[13,23],[24,25]] and [[1,5],[8,12],[15,24],[25,26]]', MAIN_NOTES)
    finish(sc, 986, "Watch the interval from 1 to 5. It ends later than its first partner, so it stays, and that's how it meets a second one at the point 5.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
