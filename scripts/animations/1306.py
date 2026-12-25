#!/usr/bin/env python3
"""#1306 Jump Game III: every place in the array has two jumps, so search it like a graph.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([4, 2, 3, 0, 3, 1, 2], 5)                                # LeetCode example 1
SAMPLES = [(MAIN, True), (([4, 2, 3, 0, 3, 1, 2], 0), True), (([3, 0, 2, 1, 2], 2), False)]

# Hard examples (interactive page only). The first attempts below pass all three of LeetCode's examples.
# Notes are keyed by (kind, from, to) or by 'start' / 'zero' / 'empty', and hold the frame.
# 1) Following a single way: to the right if possible, otherwise to the left.
HARD_ONE_WAY = ([0, 1, 1, 3, 2, 3, 1, 4], 5)
NOTES_ONE_WAY = {
    ('new', 3, 0): "Both jumps are possible here. If you only take the one to the right, you never see index 0.",
    ('new', 6, 7): "Index 7 says 4, and that leads back to index 3. If you follow one way only, you've walked in a circle.",
    'zero': "The other jump from index 3 was still waiting in the queue. Following one way only, you'd say false.",
}
# 2) Forgetting that a jump can also leave the array on the left.
HARD_WRAP = ([2, 1, 3, 3, 2, 4, 0], 1)
NOTES_WRAP = {
    ('out', 2, -1): "In Python, arr[-1] is no error. It's the last element, and that's the 0. So this check is needed.",
    'empty': "Forget to check the left edge, and Python jumps from index 2 to the last element. You'd say true.",
}


def by_spreading(arr, start):
    """The slow, certain answer: grow the set of reachable places until nothing changes."""
    got = {start}
    while True:
        new = {j for i in got for j in (i + arr[i], i - arr[i]) if 0 <= j < len(arr)} - got
        if not new:
            return any(arr[i] == 0 for i in got)
        got |= new


def one_way(arr, start):
    """First attempt 1: jump to the right if possible, otherwise to the left, and stop when we've been there."""
    seen, i = set(), start
    while i not in seen:
        seen.add(i)
        if arr[i] == 0:
            return True
        i = i + arr[i] if i + arr[i] < len(arr) else i - arr[i]
        if i < 0:
            return False
    return False


def no_left_edge(arr, start):
    """First attempt 2: only the right edge is checked. A negative index counts from the end in Python."""
    n, visited, queue = len(arr), [False] * len(arr), deque([start])
    visited[start] = True
    while queue:
        i = queue.popleft()
        if arr[i] == 0:
            return True
        for j in (i + arr[i], i - arr[i]):
            if j < n and not visited[j]:
                visited[j] = True
                queue.append(j)
    return False


def trace(arr, start):
    events = []

    def rec(kind, at=None, to=None):
        events.append(dict(kind=kind, at=at, to=to, visited=list(st['visited']), queue=list(st['queue'])))
    st = {}

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def canReach(self, arr: List[int], start: int) -> bool:
            n = len(arr)
            visited = [False] * n
            queue = deque([start])
            visited[start] = True
            st.update(visited=visited, queue=queue)              # display only
            rec('start')

            while queue:
                idx = queue.popleft()
                rec('take', idx)
                if arr[idx] == 0:
                    try:                                         # so the step is tied to the return line
                        return True
                    finally:
                        rec('zero', idx)
                for next_idx in (idx + arr[idx], idx - arr[idx]):
                    known = 0 <= next_idx < n and visited[next_idx]     # display only
                    if 0 <= next_idx < n and not visited[next_idx]:
                        visited[next_idx] = True
                        queue.append(next_idx)
                        rec('new', idx, next_idx)
                    else:                                        # display only
                        rec('seen' if known else 'out', idx, next_idx)

            try:                                                 # so the step is tied to the return line
                return False
            finally:
                rec('empty')

    assert Solution().canReach(arr, start) == by_spreading(arr, start)
    return events


def words(e, arr, start, notes, seen):
    k, i, j = e['kind'], e['at'], e['to']
    note = (notes or {}).get(k if j is None else (k, i, j), '')
    first = k not in seen
    seen.add(k)
    way = 'right' if j is not None and j > i else 'left'
    if k == 'start':
        return (f"We stand at index {start}. The number there says how far we jump, to the right or to the left.",
                note or "Can we get to a 0? The queue holds the places where we can go, and haven't looked yet.", KEY)
    if k == 'take':
        return (f"Look at index {i}. It says {arr[i]}." if arr[i] else f"Look at index {i}. It says 0!", '', 1.3)
    if k == 'new':
        return f"{arr[i]} to the {way} is index {j}. It's new, so mark it and put it into the queue.", note or ("Mark it right now, and it can't get into the queue twice." if first else ''), KEY if note else 2.4 if first else 1.5
    if k == 'seen':
        return f"{arr[i]} to the {way} is index {j}. We know that one already, so skip it.", note or ("Without the marks, we'd jump in circles forever." if first else ''), KEY if note or first else 1.5
    if k == 'out':
        return f"{arr[i]} to the {way} would be index {j}, and that's outside of the array.", note, KEY if note else 1.4
    got = sum(e['visited'])
    if k == 'zero':
        return f"A 0 can be reached, so the answer is true.", note or f"We looked at each place at most once.", END
    zero = arr.index(0) if 0 in arr else None
    return f"The queue is empty, so the answer is false.", note or (f"There's a 0 at index {zero}, but no jump leads there." if zero is not None else ''), END


def build(case, subtitle, notes=None):
    arr, start = case
    n = len(arr)
    sc = Scene('#1306 Jump Game III: two jumps from every place', subtitle)
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'waiting in the queue'), (style('good')[1], 'looked at'), (REJECT, 'the 0 we want')]
    seen, ways = set(), []
    for e in trace(arr, start):
        k, i, j = e['kind'], e['at'], e['to']
        done = [x for x in range(n) if e['visited'][x] and x not in e['queue']]
        styles = {(0, x): 'good' if x in done else 'window' if e['visited'][x] else 'plain' for x in range(n)}
        for x in range(n):
            if arr[x] == 0 and not e['visited'][x]:
                styles[0, x] = 'bad'
        if i is not None:
            styles[0, i] = 'good' if k == 'zero' else 'active'
        links = [dict(src=(0, a), dst=(0, b), lift=-(30 + 14 * abs(a - b)), color='#a3abb8') for a, b in ways]
        if k == 'new':
            ways.append((i, j))
            links.append(dict(src=(0, i), dst=(0, j), lift=-(30 + 14 * abs(i - j)), color=ACTIVE))
        if k == 'seen' and i != j:
            links = [x for x in links if (x['src'][1], x['dst'][1]) != (i, j)]
            links.append(dict(src=(0, i), dst=(0, j), lift=-(30 + 14 * abs(i - j)), cross=True))
        cap, sub, hold = words(e, arr, start, notes, seen)
        rings = [((0, i), ACTIVE)] if k == 'zero' else []
        sc.frame([DPTableView([arr], col_labels=[f'{x}' for x in range(n)], styles=styles, links=links, rings=rings, max_cell=64, font=22, gap=16),
                  QueueView([f'index {x}' for x in e['queue']], 'Queue')],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_spreading(*case) == one_way(*case) == no_left_edge(*case) == want
    assert by_spreading(*HARD_ONE_WAY) is True and one_way(*HARD_ONE_WAY) is False
    assert by_spreading(*HARD_WRAP) is False and no_left_edge(*HARD_WRAP) is True
    return [
        (build(HARD_ONE_WAY, 'Hard example: arr = [0,1,1,3,2,3,1,4], start = 5. Answer: true.', NOTES_ONE_WAY),
         "Jump to the right if you can, otherwise to the left, and give up when you come to a place for the second time. That passes all three of LeetCode's examples. "
         "Here, you'd go in a circle, 3, 6, 7 and back to 3, and return false. The 0 is one jump to the left of index 3."),
        (build(HARD_WRAP, 'Hard example: arr = [2,1,3,3,2,4,0], start = 1. Answer: false.', NOTES_WRAP),
         "Check only the right edge of the array, and forget the left one. In Python, that passes all three examples, because a negative index is no error: it counts from the "
         "end. Here, index -1 is the last element, and that's the 0. You'd return true, although no jump leads there."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [4,2,3,0,3,1,2], start = 5')
    finish(sc, 1306, "Watch index 4. Its number takes us out of the array on the right, but the jump to the left leads on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
