#!/usr/bin/env python3
"""#1130 Minimum Cost Tree From Leaf Values: a small leaf joins the smaller of its two neighbors.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The tree grows while the stack works: a node appears when it's paid for.
"""
import os
import sys
from functools import cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [6, 2, 4]                                                 # LeetCode example 1
SAMPLES = [(MAIN, 32), ([4, 11], 44)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by the leaf that's joined, or by 'start' / 'done', and hold the frame.
# 1) Joining the two smallest numbers, wherever they are.
HARD_ORDER = [3, 2, 7, 4, 5]
NOTES_ORDER = {
    'start': "The smallest numbers are 2, 3 and 4. But the 7 stands between them, and the order can't change.",
    3: "The next smallest one would be the 4. But that's on the other side of the 7, out of reach.",
    'done': "Always join the two smallest numbers, wherever they are, and you'd get 73. No tree with this order is that cheap.",
}
# 2) Popping with the new value instead of the smaller neighbor.
HARD_LEFT = [5, 2, 3, 7]
NOTES_LEFT = {
    'start': "Watch the 3. It'll lie between the 5 and the 7.",
    3: "The 7 is what makes us join the 3, but the 5 on the other side is smaller. So it's 15 and not 21.",
    'done': "Always join with the new leaf, the one that caused it, and you'd pay 21 for the 3. That makes 62.",
}


def by_splitting(arr):
    """The slow, certain answer: every place for the last join, for every part of the row."""
    @cache
    def best(i, j):
        if j - i == 1:
            return 0
        return min(best(i, k) + best(k, j) + max(arr[i:k]) * max(arr[k:j]) for k in range(i + 1, j))
    return best(0, len(arr))


def smallest_two(arr):
    """First attempt 1: ignore the order, and always join the two smallest."""
    left, total = sorted(arr), 0
    while len(left) > 1:
        total += left.pop(0) * left[0]
    return total


def with_the_new_one(arr):
    """First attempt 2: the stack, but every pop is paid with the new leaf."""
    stack, total = [], 0
    for v in arr:
        while stack and stack[-1] <= v:
            total += stack.pop() * v
        stack.append(v)
    while len(stack) > 1:
        x = stack.pop()
        total += x * stack[-1]
    return total


def from_the_back(arr):
    """Joining one after the other, from the last leaf to the first. It passes the examples too."""
    total, big = 0, arr[-1]
    for v in arr[-2::-1]:
        total, big = total + v * big, max(v, big)
    return total


def trace(arr):
    events = []

    def rec(kind, stack, cost, val=None, mid=None, other=None):
        events.append(dict(kind=kind, stack=list(stack), cost=cost, val=val, mid=mid, other=other))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def mctFromLeafValues(self, arr: list[int]) -> int:
            stack = [float('inf')]
            cost = 0
            rec('start', stack, cost)
            for val in arr:
                while stack[-1] <= val:
                    mid = stack.pop()
                    cost += mid * min(stack[-1], val)
                    rec('pop', stack, cost, val, mid, stack[-1])
                stack.append(val)
                rec('push', stack, cost, val)
            while len(stack) > 2:
                mid = stack.pop()
                cost += mid * stack[-1]
                rec('drain', stack, cost, None, mid, stack[-1])
            try:                                                 # so the step is tied to the return line
                return cost
            finally:
                rec('done', stack, cost)

    assert Solution().mctFromLeafValues(arr) == by_splitting(arr)
    return events


def grow(arr, events):
    """The groups behind the stack: which subtree each entry stands for, and the node that every join adds."""
    n, kids, val = len(arr), {}, {i: v for i, v in enumerate(arr)}
    groups, i, joins = [], 0, []                                 # groups: the root of the subtree for each stack entry
    fresh = 0                                                    # the root that the current leaf stands for
    for e in events:
        node = None
        if e['kind'] in ('pop', 'drain'):
            mid = groups.pop()
            node = n + len(kids)
            if e['kind'] == 'drain' or e['other'] <= e['val']:
                kids[node] = (groups[-1], mid)
                groups[-1] = node
                price = e['mid'] * e['other']
            else:
                kids[node] = (mid, fresh)
                fresh = node
                price = e['mid'] * e['val']
            val[node] = price
        elif e['kind'] == 'push':
            groups.append(fresh)
            i += 1
            fresh = i
        joins.append(node)
    assert sum(val[k] for k in kids) == events[-1]['cost']
    return kids, val, joins


def words(e, arr, prices, notes, seen):
    k, val, mid, other = e['kind'], e['val'], e['mid'], e['other']
    note = (notes or {}).get(k if mid is None else mid, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"Join the leaves {', '.join(map(str, arr[:-1]))} and {arr[-1]} into one tree. How cheap can it get?",
                note or "Each join costs the largest leaf on its left times the largest on its right.", KEY if note else 3.0)
    if k == 'done':
        return f"The sum is {' plus '.join(map(str, prices))}, so {e['cost']}.", note or "Every leaf but the largest was joined once, with the smaller neighbor it had left.", END
    if k == 'push':
        if len(e['stack']) == 2:
            return f"The {val} goes on the stack.", note or ("Below it is only the infinity. It's never taken off, so the stack can't run empty." if first else ''), 2.4 if first else STEP
        return (f"The {val} is smaller than the {e['stack'][-2]}, so it goes on top.", note or ("It has to wait, because we don't know its right neighbor yet." if 'wait' not in seen and not seen.add('wait') else ''), 2.2 if first or not note else STEP)
    if k == 'drain':
        return (f"No more leaves come. The {mid} only has a left neighbor, the {other}. {mid} times {other} is {mid * other}.", note, KEY if note else 2.4)
    cheap = min(other, val)
    if other == float('inf'):
        return f"The {val} isn't smaller than the {mid}, and there's nothing on the left. {mid} times {val} is {mid * val}.", note, KEY if note else 2.2
    return (f"The {mid} lies between {other} and {val}. It joins the smaller one: {mid} times {cheap} is {mid * cheap}.",
            note or (f"From now on, the {mid} never counts again. The {cheap} is the largest leaf there." if first else ''), KEY if note or first else 2.2)


def build(arr, subtitle, notes=None):
    sc = Scene('#1130 Minimum Cost Tree From Leaf Values', subtitle, side_width=230)
    legend = [(style('window')[1], 'on the stack'), (ACTIVE, 'new leaf'), (style('gold')[1], 'being joined'), (style('good')[1], 'join, with its cost')]
    events = trace(arr)
    kids, val, joins = grow(arr, events)
    n, x, level = len(arr), {}, {}
    for i in range(n):
        x[i], level[i] = 0.06 + 0.88 * i / (n - 1), 0
    for node, (a, b) in kids.items():
        x[node], level[node] = (x[a] + x[b]) / 2, 1 + max(level[a], level[b])
    top = max(level.values())
    place = {v: (x[v], 0.96 - 0.92 * level[v] / top) for v in x}
    big = lambda v: arr[v] if v < n else max(big(c) for c in kids[v])
    seen, shown, rows, prices, i = set(), list(range(n)), [], [], 0
    for e, node in zip(events, joins):
        k = e['kind']
        nst = {v: 'plain' if v < n else 'good' for v in shown}
        if node is not None:
            shown.append(node)
            other = min(e['other'], e['val'] if e['val'] is not None else e['other'])
            rows.append((f"{e['mid']} x {other}", str(val[node]), 'good'))
            prices.append(val[node])
            nst = {v: 'plain' if v < n else 'muted' for v in shown}
            nst[node] = 'good'
            for leaf in range(n):                                # the two leaves whose values are multiplied
                for side in kids[node]:
                    span = [side]
                    while any(s >= n for s in span):
                        span = [c for s in span for c in (kids[s] if s >= n else (s,))]
                    if leaf in span and arr[leaf] == big(side):
                        nst[leaf] = 'gold'
        if k in ('push', 'pop'):
            nst[i] = 'active' if nst[i] != 'gold' else 'gold'
        if k == 'push':
            i += 1
        if k == 'done':
            nst = {v: 'plain' if v < n else 'good' for v in shown}
        edges = [(v, c) for v in shown if v >= n for c in kids[v]]
        est = {(node, c): 'good' for c in kids[node]} if node is not None else {}
        line = [('∞' if v == float('inf') else v) for v in e['stack']]
        sst = {q: 'muted' if q == 0 else 'window' for q in range(len(line))}
        if k == 'push':
            sst[len(line) - 1] = 'active'
        cap, sub, hold = words(e, arr, prices, notes, seen)
        sc.frame([GraphView({v: place[v] for v in shown}, edges, styles=nst, edge_styles=est, text={v: str(val[v]) for v in shown}, height=200),
                  ArrayView(line + [None] * (n + 1 - len(line)), sst, title='stack', indices=False, cell=46)],
                 cap, sub, hold, side=MapView(rows, 'Joins', headers=('join', 'cost'), empty='(none yet)'), counters={'sum': e['cost']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for arr, want in SAMPLES:                                   # the first attempts pass LeetCode's examples
        assert by_splitting(arr) == smallest_two(arr) == with_the_new_one(arr) == from_the_back(arr) == want
    assert by_splitting(HARD_ORDER) == 82 and smallest_two(HARD_ORDER) == 73 and from_the_back(HARD_ORDER) == 90
    assert by_splitting(HARD_LEFT) == 56 and with_the_new_one(HARD_LEFT) == 62
    return [
        (build(HARD_ORDER, 'Hard example: arr = [3,2,7,4,5]. Answer: 82.', NOTES_ORDER),
         "Take the two smallest numbers, join them, and repeat. That passes both of LeetCode's examples. But only neighbors can be joined. Here, that idea "
         "takes the 3 and the 4 together, although the 7 is between them, and it gives 73. That's too low."),
        (build(HARD_LEFT, 'Hard example: arr = [5,2,3,7]. Answer: 56.', NOTES_LEFT),
         "Use the stack, and join each popped leaf with the new one that pushed it out. That passes both of LeetCode's examples too. Here, the 3 has a smaller "
         "neighbor on its other side. Always taking the new one gives 62."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [6,2,4]')
    finish(sc, 1130, "Watch the 2, the smallest leaf. It lies between 6 and 4, so it joins the 4, and after that, only the 4 counts.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
