#!/usr/bin/env python3
"""#630 Course Schedule III: take every course, and drop the longest one when it gets too late.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
from itertools import permutations
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[100, 200], [200, 1300], [1000, 1250], [2000, 3200]]     # LeetCode example 1
SAMPLES = [(MAIN, 3), ([[1, 2]], 1), ([[3, 2], [4, 3]], 0)]
# Notes are keyed by (kind of step, number of the course in sorted order), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    'start': "In this order, we only have to think about which courses to take, and never about when.",
    ('fits', 2): "It ends exactly on its last day, and that's still in time.",
    ('drop', 3): "The longest one is the new course itself. We have three courses, as before, and it's day 1300, as before.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Shortest course first.
HARD_SHORT = [[2, 20], [4, 15], [5, 5]]
NOTES_SHORT = {
    'start': "The course with 2 days is the shortest, but it's in no hurry. It has time until day 20.",
    ('fits', 0): "This one can't wait. It only works if it's the very first course.",
    'done': "If you take the shortest first, you spend days 1 to 6 on courses that could wait. The one with 5 days is lost, and you'd return 2.",
}
# 2) Skipping a course that doesn't fit.
HARD_SKIP = [[6, 6], [4, 15], [3, 7], [3, 6]]
NOTES_SKIP = {
    ('late', 1): "The easy way out would be to skip this course and keep the first one.",
    ('drop', 1): "One course, as before. But now it's day 3 and not day 6, so there's more time for the next one.",
    ('fits', 2): "With the first course still there, it would be day 9, and too late for this one as well.",
    'done': "If you skip what doesn't fit, the course with 6 days blocks two others, and you'd return 2.",
}


def by_every_order(courses):
    """The slow, certain answer: try the courses in every order, and skip those that end too late."""
    best = 0
    for order in permutations(courses):
        day = count = 0
        for length, last in order:
            if day + length <= last:
                day, count = day + length, count + 1
        best = max(best, count)
    return best


def shortest_first(courses):
    """First attempt 1: sort by length, and take what fits."""
    day = count = 0
    for length, last in sorted(courses):
        if day + length <= last:
            day, count = day + length, count + 1
    return count


def skip_what_does_not_fit(courses):
    """First attempt 2: sort by last day, take what fits, and never change your mind."""
    day = count = 0
    for length, last in sorted(courses, key=lambda course: course[1]):
        if day + length <= last:
            day, count = day + length, count + 1
    return count


def trace(courses):
    events = []
    st = dict(taken=[], day=0, i=None, have=(), gone=())         # have, gone: places in the sorted list

    def rec(kind, **kw):
        events.append({**st, 'taken': sorted(-x for x in st['taken'])[::-1], 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def scheduleCourse(self, courses: List[List[int]]) -> int:
            taken = []
            day = 0
            st['taken'] = taken                                  # display only
            rec('start')

            for length, last_day in sorted(courses, key=lambda course: course[1]):
                i = 0 if st['i'] is None else st['i'] + 1        # display only
                before = day                                     # display only
                day += length
                heapq.heappush(taken, -length)
                st.update(i=i, day=day, have=st['have'] + (i,))  # display only
                rec('late' if day > last_day else 'fits', before=before)
                if day > last_day:
                    longest = -taken[0]                          # display only
                    day += heapq.heappop(taken)
                    out = max(st['have'], key=lambda j: (order[j][0], j))   # display only
                    assert order[out][0] == longest              # display only
                    st.update(day=day, have=tuple(j for j in st['have'] if j != out), gone=st['gone'] + (out,))   # display only
                    rec('drop', out=out, before=before)
            try:                                                 # so the last step is tied to the return line
                return len(taken)
            finally:
                rec('done')

    order = sorted(courses, key=lambda course: course[1])
    assert Solution().scheduleCourse([list(c) for c in courses]) == by_every_order(courses)
    return events, order


def words(e, order, note, seen):
    kind, i = e['kind'], e['i']
    if kind == 'start':
        return "The courses are sorted by their last day. The one that has to be finished first comes first.", note, KEY
    if kind == 'done':
        n = len(e['have'])
        return f"All the courses have had their turn. We can finish {n} of them.", note or "The number never went down on the way. We only exchanged long courses for shorter ones.", END
    length, last = order[i]
    if kind == 'fits':
        return f"Take the course with {length} days. We finish it on day {e['day']}, and its last day is {last}. That's in time.", note, KEY if note else STEP + .5
    if kind == 'late':
        return f"Take the course with {length} days. We'd finish it on day {e['day']}, but its last day is {last}. That's too late.", note or "One course has to go. They all count the same.", KEY
    gone = order[e['out']][0]
    return (f"Drop the longest course, the one with {gone} days. That takes us back to day {e['day']}.",
            note or ('' if 'drop' in seen else "It frees the most days, and we still have as many courses as before."), KEY)


def build(courses, subtitle, notes=None):
    sc = Scene('#630 Course Schedule III: drop the longest', subtitle, height=600)
    notes, seen = notes or {}, set()
    legend = [(style('active')[1], 'new course'), (style('good')[1], 'taken'), (style('bad')[1], 'too late, or dropped'), (ACTIVE, 'line: its last day')]
    events, order = trace(courses)
    hi = max(max(e['day'] for e in events), max(last for _, last in order))
    for e in events:
        kind, i = e['kind'], e['i']
        note = notes.get(kind) or notes.get((kind, i), '')
        cols = [f'by day {last}' for _, last in order]
        marks = {}
        for j in range(len(order)):
            marks[0, j] = 'good' if j in e['have'] else 'bad' if j in e['gone'] else 'plain'
        if kind in ('fits', 'late'):
            marks[0, i] = 'active' if kind == 'fits' else 'bad'
        table = DPTableView([[str(length) for length, _ in order]], row_labels=['days'], col_labels=cols, styles=marks, max_cell=84, font=21, gap=14)
        bars, day = [], 0
        for j in e['have']:
            length = order[j][0]
            bars.append((day, day + length, f'{length} days' if length > hi / 9 else str(length) if length > hi / 20 else '', marks[0, j]))
            day += length
        views = [table]
        if bars:
            views.append(IntervalView(bars, lo=0, hi=hi, title='One after the other', marker=order[i][1] if kind in ('fits', 'late', 'drop') else None))
        else:
            views.append(QueueView([], title='Taken', empty='(nothing yet)'))
        cap, sub, hold = words(e, order, note, seen)
        seen.add(kind)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'day': e['day'], 'courses': len(e['have'])})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for courses, want in SAMPLES:                                # both first attempts pass LeetCode's examples
        assert by_every_order(courses) == shortest_first(courses) == skip_what_does_not_fit(courses) == want
    assert by_every_order(HARD_SHORT) == 3 and shortest_first(HARD_SHORT) == 2
    assert by_every_order(HARD_SKIP) == 3 and skip_what_does_not_fit(HARD_SKIP) == 2
    return [
        (build(HARD_SHORT, 'Hard example: courses = [[2,20],[4,15],[5,5]]. The longest one is the most urgent. Answer: 3.', NOTES_SHORT),
         "Take the shortest courses first. That passes all three of LeetCode's examples. Here, the short ones could wait, and the long one can't. You'd return 2. "
         "The right answer is 3."),
        (build(HARD_SKIP, 'Hard example: courses = [[6,6],[4,15],[3,7],[3,6]]. A long course blocks two short ones. Answer: 3.', NOTES_SKIP),
         "Go by the last day, take what fits, and skip what doesn't. That passes all three examples, too. Here, the first course fits, and then keeps two others "
         "out. You'd return 2. The right answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: courses = [[100,200],[200,1300],[1000,1250],[2000,3200]]', NOTES_MAIN)
    finish(sc, 630, "Watch the last course: it's taken like all the others, ends too late, and is the longest. So it goes right out again.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
