#!/usr/bin/env python3
"""#973 K Closest Points to Origin: keep the best k, and throw out the farthest one.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import math
import os
import sys
from itertools import combinations
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[3, 3], [4, -3], [-2, 4], [1, -3], [-2, -1], [4, 0]], 2)
MAIN_TAB = 'Main example'
SAMPLES = [(([[1, 3], [-2, 2]], 1), [[-2, 2]]), (([[3, 3], [5, -1], [-2, 4]], 2), [[-2, 4], [3, 3]])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, point), or by the kind alone, and hold the frame.
# 1) Taking the square root and turning it into a whole number.
HARD_ROUND = ([[3, 2], [-4, 0], [0, 3], [-1, 3]], 2)
NOTES_ROUND = {
    'start': "Some of these points are nearly at the same distance. So the numbers must be exact.",
    ('add', (3, 2)): "The real distance is the root of 13, about 3.6. We don't need it, and we don't round it.",
    ('add', (-1, 3)): "The root of 10 is about 3.2. Cut off what's behind the point, and 3.6, 3.2 and 3 are all the same: 3.",
    ('drop', (3, 2)): "13 is larger than 10 and 9, so there's no doubt that this one has to go.",
    'done': "With whole-number distances, [3,2] would look just as good as the others, and it came first. You'd return [3,2] and [0,3].",
}
# 2) Using the distance as the key of a dictionary.
HARD_KEY = ([[2, 1], [-4, 3], [-1, 2], [1, -2], [4, 4]], 3)
NOTES_KEY = {
    'start': "Several points can be at exactly the same distance.",
    ('add', (-1, 2)): "5 again, the same as [2,1]. But it's a different point, so both of them stay.",
    ('add', (1, -2)): "And a third one with 5. The heap doesn't mind equal entries.",
    'done': "In a dictionary with the distance as its key, only one of the three would be left. You'd return [1,-2], [-4,3] and [4,4].",
}


def square(p):
    return p[0] ** 2 + p[1] ** 2


def by_every_choice(points, k):
    """The slow, certain answer: try every group of k points, and take the one with the smallest sum of squares."""
    return sorted(min(combinations(points, k), key=lambda group: sum(map(square, group))))


def rounded(points, k):
    """First attempt 1: sort by the distance, cut down to a whole number."""
    return sorted(sorted(points, key=lambda p: int(math.sqrt(square(p))))[:k])


def keyed_by_distance(points, k):
    """First attempt 2: a dictionary from distance to point, then the k smallest distances."""
    at = {square(p): p for p in points}
    return sorted(at[d] for d in sorted(at)[:k])


def trace(points, k):
    events = []
    st = dict(heap=[], seen=[], gone=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, heap=[(-d, x, y) for d, x, y in sorted(st['heap'])], gone=list(st['gone']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
            heap = []
            st['heap'] = heap                                    # display only
            rec('start', p=None)
            for x, y in points:
                distance = x * x + y * y
                heapq.heappush(heap, (-distance, x, y))
                rec('add', p=(x, y), d=distance)
                if len(heap) > k:
                    top = heap[0]                                # display only
                    heapq.heappop(heap)
                    st['gone'].append(top[1:])                   # display only
                    rec('drop', p=top[1:], d=-top[0], new=(x, y))
            try:                                                 # so the last step is tied to the return line
                return [[x, y] for _, x, y in heap]
            finally:
                rec('done', p=None)

    assert sorted(Solution().kClosest(points, k)) == by_every_choice(points, k)
    return events


def name(p):
    return f'[{p[0]},{p[1]}]'


def words(e, k, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        return (f"The origin is marked with an O. We want the {k} points that are closest to it.",
                note or f"So we keep only the best {k} so far, and always know which of them is the farthest.", KEY)
    if kind == 'add':
        (x, y), d = e['p'], e['d']
        return (f"{name(e['p'])}: {abs(x)} times {abs(x)} plus {abs(y)} times {abs(y)} is {d}. Put it in.",
                note or ("That's the square of the distance. For comparing, we don't need the root." if first else ''), KEY if note or first else STEP + .3)
    if kind == 'drop':
        many = f"That's {k + 1} points, one too many. "
        if e['p'] == e['new']:
            return (many + f"{name(e['p'])} itself is the farthest, so it goes right out again.",
                    note or "It's put in and thrown out like all the others. No special case is needed.", KEY)
        return (many + f"The farthest is {name(e['p'])} with {e['d']}, so it goes.",
                note or (f"{k} others are closer. Whatever comes later, this one can't get back into the best {k}." if first else ''), KEY if note or first else STEP + .3)
    left = [name(p[1:]) for p in e['heap']]
    return (f"All points are done. The answer is {', '.join(left[:-1])} and {left[-1]}.", note or "They're in no special order, and that's allowed.", END)


def build(case, subtitle, notes=None):
    points, k = case
    sc = Scene('#973 K Closest Points: throw out the farthest', subtitle, side_width=250)
    notes, seen = notes or {}, set()
    xs, ys = [0] + [p[0] for p in points], [0] + [p[1] for p in points]
    cols, rows = range(min(xs), max(xs) + 1), range(max(ys), min(ys) - 1, -1)
    legend = [(ACTIVE, 'this step'), (style('good')[1], f'the best {k} so far'), (style('bad')[1], 'thrown out')]
    for e in trace(points, k):
        kind, p = e['kind'], e['p']
        note = notes.get(kind) or notes.get((kind, p), '')
        kept = {q[1:] for q in e['heap']}
        values, styles, rings = [], {}, []
        for r, y in enumerate(rows):
            values.append([])
            for c, x in enumerate(cols):
                here = (x, y)
                if here == (0, 0):
                    values[r].append('O')
                    styles[r, c] = 'gold'
                elif [x, y] in points:
                    values[r].append(str(square(here)))
                    styles[r, c] = 'good' if here in kept else 'bad' if here in e['gone'] else 'plain'
                else:
                    values[r].append('')
                    styles[r, c] = 'muted'
                if here == p:
                    rings.append(((r, c), ACTIVE if kind == 'add' else REJECT))
        entries = [(name(q[1:]), str(q[0]), 'active' if kind == 'add' and q[1:] == p else 'good') for q in e['heap']]
        cap, sub, hold = words(e, k, note, seen)
        seen.add(kind)
        sc.frame(TableView(values, row_labels=[str(y) for y in rows], col_labels=[str(x) for x in cols], styles=styles, rings=rings),
                 cap, sub, hold, legend=legend, counters={'k': k, 'kept': len(e['heap'])},
                 side=MapView(entries, 'Heap, farthest on top', headers=('point', 'square'), empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_choice(*case) == rounded(*case) == keyed_by_distance(*case) == want
    assert by_every_choice(*HARD_ROUND) == [[-1, 3], [0, 3]] and rounded(*HARD_ROUND) == [[0, 3], [3, 2]]
    assert by_every_choice(*HARD_KEY) == [[-1, 2], [1, -2], [2, 1]] and keyed_by_distance(*HARD_KEY) == [[-4, 3], [1, -2], [4, 4]]
    return [
        (build(HARD_ROUND, 'Hard example: points = [[3,2],[-4,0],[0,3],[-1,3]], k = 2. Answer: [0,3] and [-1,3].', NOTES_ROUND),
         "Calculate the real distance with a square root, and store it as a whole number. That passes both of LeetCode's examples. Here, 3.6, 3.2 and 3 all "
         "become 3. You'd return [3,2] and [0,3]. The right answer is [0,3] and [-1,3]."),
        (build(HARD_KEY, 'Hard example: points = [[2,1],[-4,3],[-1,2],[1,-2],[4,4]], k = 3. Answer: the three points with 5.', NOTES_KEY),
         "Use a dictionary with the distance as its key. That also passes both of LeetCode's examples. Here, three points have the same distance, and they'd "
         "overwrite each other. You'd return [1,-2], [-4,3] and [4,4]. The right answer is [2,1], [-1,2] and [1,-2]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'points = [[3,3],[4,-3],[-2,4],[1,-3],[-2,-1],[4,0]], k = 2. The number at a point is its squared distance.')
    finish(sc, 973, "Watch the top of the heap. It's always the farthest of the points we've kept, and it's the next one that has to go.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
