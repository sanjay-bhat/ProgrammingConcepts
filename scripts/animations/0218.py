#!/usr/bin/env python3
"""#218 The Skyline Problem: stop at every edge and ask the heap how tall it is there.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

LIMIT = 2 ** 31 - 1
CITY = [[2, 9, 10], [3, 7, 15], [5, 12, 12], [15, 20, 10], [19, 24, 8]]    # LeetCode example 1
SAMPLES = [(CITY, [[2, 10], [3, 15], [7, 12], [12, 0], [15, 10], [20, 8], [24, 0]]),
           ([[0, 2, 3], [2, 5, 3]], [[0, 3], [5, 0]])]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, x, height), replace the second caption line and hold the frame.
# 1) Buildings that start at the same x, handled shortest first: a point for every one of them.
HARD_CAKE = [[1, 9, 3], [1, 6, 5], [1, 3, 8]]
NOTES_CAKE = {
    ('push', 1, 8): "It was given last, but the sort puts it first: at the same x, the tallest start comes first.",
    ('same', 1, 5): "Start with the shortest and you'd write down 3, then 5, then 8, all at x = 1.",
    'done': "Shortest first gives six points, and the first two of them, [1, 3] and [1, 5], don't belong.",
}
# 2) A ground that ends at 2^31 - 1: the last building can end there too, and the heap runs empty.
HARD_LIMIT = [[0, LIMIT, 5], [3, 7, 9]]
NOTES_LIMIT = {
    'start': "The last edge is the largest 32-bit number there is.",
    ('pop', LIMIT, 5): "Only the ground is left. If it ended at 2147483647 as well, it would be popped right here too.",
    'done': "End the ground at the 32-bit limit and the heap is empty at the last edge. The code crashes there.",
}


def sweep(buildings, order=None, ground_end=float('inf')):
    """The notebook's solution. The order of events and the ground's end can be changed."""
    events = []
    for l, r, h in buildings:
        events.append((l, -h, r))
        events.append((r, 0, 0))
    events.sort(key=order)
    result, heap = [[0, 0]], [(0, ground_end)]
    for x, neg_h, r in events:
        if neg_h < 0:
            heapq.heappush(heap, (neg_h, r))
        while heap[0][1] <= x:
            heapq.heappop(heap)
        if -heap[0][0] != result[-1][1]:
            result.append([x, -heap[0][0]])
    return result[1:]


def shortest_first(buildings):
    """First attempt 1: at the same x starts still come before ends, but in order of height."""
    return sweep(buildings, order=lambda e: (e[0], e[1] == 0, -e[1]))


def ground_ends(buildings):
    """First attempt 2: the largest 32-bit number as 'never'. None means it crashed."""
    try:
        return sweep(buildings, ground_end=LIMIT)
    except IndexError:
        return None


def brute(buildings):
    """At every edge, look at all the buildings."""
    out, last = [], 0
    for x in sorted({v for b in buildings for v in b[:2]}):
        tall = max((h for l, r, h in buildings if l <= x < r), default=0)
        if tall != last:
            out.append([x, tall])
            last = tall
    return out


def trace(buildings):
    steps = []

    def rec(kind, x=None, **kw):
        steps.append(dict(kind=kind, x=x, heap=sorted(heap) if kind != 'start' else [(0, float('inf'))],
                          result=[p[:] for p in result[1:]] if kind != 'start' else [], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def getSkyline(self, buildings: list[list[int]]) -> list[list[int]]:
            nonlocal result, heap
            events = []
            for l, r, h in buildings:
                events.append((l, -h, r))
                events.append((r, 0, 0))
            events.sort()
            rec('start')

            result = [[0, 0]]
            heap = [(0, float('inf'))]  # (-height, end_x)

            for x, neg_h, r in events:
                if neg_h < 0:
                    heapq.heappush(heap, (neg_h, r))
                    rec('push', x, h=-neg_h, end=r)
                first = True                                   # display only
                while heap[0][1] <= x:
                    gone = heap[0]                             # display only
                    heapq.heappop(heap)
                    rec('pop', x, h=-gone[0], end=gone[1], first=first)
                    first = False                              # display only
                max_h = -heap[0][0]
                if max_h != result[-1][1]:
                    result.append([x, max_h])
                    rec('point', x, h=max_h, last=result[-2][1])
                else:
                    rec('same', x, h=max_h, start=-neg_h)
            try:                                               # so the step is tied to the return line
                return result[1:]
            finally:
                rec('done')

    result, heap = [], []
    assert Solution().getSkyline(buildings) == sweep(buildings) == brute(buildings)
    return steps


def words(e, buildings, notes, seen):
    k, x, own = e['kind'], e['x'], notes is None
    h = e.get('h')
    note = (notes or {}).get(k if k in ('start', 'done') else (k, x, e['start'] if k == 'same' and e['start'] else h))
    if k == 'start':
        return ("Walk from left to right, and stop only where a building starts or ends.",
                note or "At every stop there's one question: how tall is the tallest building still standing here?", KEY)
    if k == 'push':
        return f"At {x}, a building of height {h} starts. It ends at {e['end']}. Add it to the heap.", note or '', KEY if note else STEP
    if k == 'pop':
        if e['first'] or e['end'] == x:
            return f"The building on top, height {h}, ends here at {x}. Remove it.", note or '', KEY if note else STEP
        return (f"Now height {h} is on top, but it ended back at {e['end']}. Remove it too.",
                note or "That's why it's a while loop: one finished building can be hiding another.", KEY)
    if k == 'point':
        if h == 0:
            return f"Nothing is standing here any more. The height drops to 0, so write down [{x}, 0].", note or '', KEY if note else STEP
        way = 'up' if h > e['last'] else 'down'
        return f"The tallest here is now {h}. The outline goes {way} from {e['last']}, so write down [{x}, {h}].", note or '', KEY if note else STEP
    if k == 'same':
        if e['start']:
            return f"The tallest here is still {h}, so there's nothing to write down.", note or '', KEY if note else STEP
        ended = [b[2] for b in buildings if b[1] == x and any((-b[2], b[1]) == it for it in e['heap'])]
        if ended:
            first = own and 'lazy' not in seen
            seen.add('lazy')
            return (f"Height {ended[0]} ends here, but {h} is taller and still standing. The outline doesn't change.",
                    note or ("So we leave it in the heap. It can't matter until it reaches the top." if first else ''), KEY if note or first else STEP)
        return f"Something ends here, but the tallest is still {h}.", note or '', STEP
    n = len(e['result'])
    return f"That was the last edge. The skyline has {n} points.", note or "Every building went in once and came out once: O(n log n) time.", END


def skyline(e, buildings, cuts, top):
    """One column per slice of ground, one row per unit of height. cuts = the slices' left ends."""
    x, k, rows = e['x'], e['kind'], []
    tall = -e['heap'][0][0]
    here = lambda a: [b for b in buildings if b[0] <= a < b[1]]
    for y in range(top, 0, -1):
        row = []
        for a in cuts:
            high = max((b[2] for b in here(a)), default=0)
            if y > high:
                st = 'muted'                                       # sky
            elif k == 'done' or (x is not None and a < x):
                st = 'good'                                        # behind us: under the finished outline
            elif x is not None and any(b[2] >= y and b[0] <= x and (-b[2], b[1]) in e['heap'] and b[1] > x for b in here(a)):
                st = 'active' if -e['heap'][0][0] >= y and any((-b[2], b[1]) == e['heap'][0] for b in here(a)) else 'window'
            else:
                st = 'land'                                        # not reached yet
            row.append({'style': st})
        rows.append(row)
    return rows


def build(buildings, subtitle, notes=None, widen=1, cell=12, xcell=32):
    sc = Scene('#218 The Skyline Problem: how tall is it at every edge?', subtitle, side_width=270)
    legend = [(ACTIVE, 'tallest standing'), (style('window')[1], 'also standing'), (style('land')[1], 'still ahead'), (style('good')[1], 'behind us')]
    edges = sorted({v for b in buildings for v in b[:2]})
    if widen == 1:
        cuts = list(range(min(edges), max(edges)))                 # to scale
    else:
        cuts = [a for a in edges[:-1] for _ in range(widen)]       # not to scale: every gap gets the same width
    top, seen = max(b[2] for b in buildings), set()
    for e in trace(buildings):
        rows = []
        for neg, end in e['heap']:
            st = 'active' if (neg, end) == e['heap'][0] else 'muted' if e['x'] is not None and end <= e['x'] else None
            rows.append((-neg if neg else '0 (ground)', 'never' if end == float('inf') else end, *([st] if st else [])))
        cur = edges.index(e['x']) if e['x'] is not None else None
        views = [GridView(skyline(e, buildings, cuts, top), bridges=False, indices=False, cell=cell),
                 ArrayView(edges, {i: ('active' if i == cur else 'muted' if (cur is not None and i < cur) or e['kind'] == 'done' else 'plain')
                                   for i in range(len(edges))}, title='edges', indices=False, cell=xcell),
                 ChipsView([(f'{a},{b}', 'good') for a, b in e['result']], 'Skyline points', empty='(none yet)', max_rows=2)]
        cap, sub, hold = words(e, buildings, notes, seen)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Heap, tallest on top', headers=('height', 'ends at')),
                 counters={'tallest here': -e['heap'][0][0]}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for city, want in SAMPLES:                                 # both shortcuts pass both samples
        assert sweep(city) == shortest_first(city) == ground_ends(city) == want
    assert sweep(HARD_CAKE) == [[1, 8], [3, 5], [6, 3], [9, 0]]
    assert shortest_first(HARD_CAKE) == [[1, 3], [1, 5], [1, 8], [3, 5], [6, 3], [9, 0]]
    assert sweep(HARD_LIMIT) == [[0, 5], [3, 9], [7, 5], [LIMIT, 0]] and ground_ends(HARD_LIMIT) is None
    return [
        (build(HARD_CAKE, 'Hard example: [[1,9,3], [1,6,5], [1,3,8]]. All start at 1. Answer [[1,8],[3,5],[6,3],[9,0]].', NOTES_CAKE, cell=20, xcell=36),
         "All three buildings start at the same place. Handle the shortest first, and both samples still pass, but here you write "
         "two extra points at x = 1, for heights 3 and 5. The answer starts with [1, 8]."),
        (build(HARD_LIMIT, 'Hard example: [[0,2147483647,5], [3,7,9]]. Not drawn to scale. Answer [[0,5],[3,9],[7,5],[2147483647,0]].',
               NOTES_LIMIT, widen=6, cell=17, xcell=88),
         "One building ends at the largest 32-bit number. Use that same number to mean never for the ground, and both samples pass, "
         "but here the ground is popped as well, the heap is empty, and the code crashes. The skyline has 4 points."),
    ]


def main():
    args = cli()
    sc = build(CITY, 'buildings = [[2,9,10], [3,7,15], [5,12,12], [15,20,10], [19,24,8]], each one [left, right, height].')
    finish(sc, 218, "Watch the building of height 10 that ends at 9: it stays in the heap, hidden under the 12, and only goes when "
                    "it reaches the top at 12.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
