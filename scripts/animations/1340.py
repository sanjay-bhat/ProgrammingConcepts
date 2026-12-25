#!/usr/bin/env python3
"""#1340 Jump Game V: give every bar its number, from the lowest to the highest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([6, 4, 14, 6, 8, 13, 9, 7, 10, 6, 12], 2)                # LeetCode example 1
SAMPLES = [(MAIN, 4), (([3, 3, 3, 3, 3], 3), 1), (([7, 6, 5, 4, 3, 2, 1], 1), 7)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the index of a bar (when its number is final), or by 'start' / 'done', and hold the frame.
# 1) Always jumping to the highest bar in reach.
HARD_TALLEST = ([9, 7, 8, 5, 6, 1, 2, 3], 3)
NOTES_TALLEST = {
    'start': "From the 8, both the 7 and the 6 are in reach. Would you take the higher one?",
    1: "The 7 is boxed in, by the 9 on one side and the 8 on the other. So it's a dead end, although it's high.",
    2: "There it is: the 6 leads to four bars, and the 7 only to itself. The number decides, and not the height.",
    'done': "Always jump to the highest bar in reach, and you'd go 9, 8, 7. You'd return 3.",
}
# 2) On each side, only the highest bar, and the nearest one if there are two.
HARD_TIES = ([2, 3, 3, 4, 4, 7], 2)
NOTES_TIES = {
    'start': "Try the highest bar on each side, and that solves the last example. But here, some bars are equally high.",
    2: "The second 3 can't get past the first one. So it's stuck.",
    4: "Two neighbors with the same height, and their numbers are 1 and 3.",
    'done': "Check only the nearest of two equal bars, and the 7 would go to the wrong 4. You'd return 2.",
}


def reach(arr, d, i):
    """The bars that i can jump to, on the right and on the left."""
    sides = []
    for step in (1, -1):
        side, j = [], i + step
        while 0 <= j < len(arr) and abs(j - i) <= d and arr[j] < arr[i]:
            side.append(j)
            j += step
        sides.append(side)
    return sides


def every_path(arr, d):
    """The slow, certain answer: follow all the paths. Returns the best one."""
    def go(i):
        return [i] + max([go(j) for side in reach(arr, d, i) for j in side], key=len, default=[])
    return max((go(i) for i in range(len(arr))), key=len)


def tallest(arr, d):
    """First attempt 1: always jump to the highest bar in reach."""
    def go(i):
        near = sum(reach(arr, d, i), [])
        return 1 + (go(max(near, key=lambda j: arr[j])) if near else 0)
    return max(go(i) for i in range(len(arr)))


def one_per_side(arr, d):
    """First attempt 2: try the highest bar on each side, the nearest one if there are several."""
    def go(i):
        return 1 + max([go(max(side, key=lambda j: arr[j])) for side in reach(arr, d, i) if side], default=0)
    return max(go(i) for i in range(len(arr)))


def trace(arr, d):
    events = []
    st = dict(dp=[], known=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=list(st['dp']), known=list(st['known']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxJumps(self, arr: List[int], d: int) -> int:
            n = len(arr)
            dp = [1] * n
            st['dp'] = dp                                       # display only
            rec('start')

            for i in sorted(range(n), key=lambda x: arr[x]):
                right, left = reach(arr, d, i)                  # display only
                for j in range(i + 1, min(i + d + 1, n)):
                    if arr[j] >= arr[i]:
                        break
                    dp[i] = max(dp[i], 1 + dp[j])
                    if j == right[-1]:                          # display only
                        rec('right', i=i)
                for j in range(i - 1, max(i - d - 1, -1), -1):
                    if arr[j] >= arr[i]:
                        break
                    dp[i] = max(dp[i], 1 + dp[j])
                    if j == left[-1]:                           # display only
                        st['known'].append(i)
                        rec('final', i=i)
                if not left:                                    # display only
                    st['known'].append(i)
                    rec('final', i=i)

            try:                                                # so the step is tied to the return line
                return max(dp)
            finally:
                rec('done')

    assert Solution().maxJumps(arr, d) == len(every_path(arr, d))
    return events


def names(arr, js):
    """'the 7 and the 9': bars by their height."""
    if len(js) == 2 and arr[js[0]] == arr[js[1]]:
        return f'both {arr[js[0]]}s'
    parts = [f'the {arr[j]}' for j in js]
    return parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + ' and ' + parts[-1]


def words(e, arr, d, note):
    k, dp = e['kind'], e['dp']
    if k == 'start':
        return (f"Jump up to {d} places, and only over and onto lower bars. How many bars can you visit?",
                note or "The bars are drawn in order of height, with the real height on top. Go from the lowest to the highest.", KEY)
    if k == 'done':
        path = every_path(arr, d)
        return (f"The best trip is {', '.join(str(arr[j]) for j in path)}. That's {len(path)} bars.",
                note or "It starts on the third-highest bar. The 14 is higher, but it only gets 3.", END)
    i = e['i']
    right, left = reach(arr, d, i)
    bar = f"The {arr[i]} at index {i}"
    if k == 'right':
        return f"{bar} looks right. It can jump to {names(arr, right)}.", '', 1.5
    near = right + left
    if not near:
        first = not e['known'][:-1]
        return (f"{bar} can't jump anywhere, so it gets a 1.",
                note or ("The row under the bars has the numbers: how many bars you visit if you start there." if first else ''), KEY if note else 1.9 if first else 1.3)
    best = max(near, key=lambda j: dp[j])
    head = f"On the left, it can jump to {names(arr, left)}." if left and right else f"{bar} can jump to {names(arr, left)}, on the left." if left else "It can't jump to the left."
    last = len(e['known']) == len(arr)
    return (f"{head} The best number in reach is {dp[best]}, so it gets {dp[i]}.",
            note or ("All bars have their number now. Did you expect the highest one to win?" if last and dp[i] < max(dp) else ''),
            KEY if note or last else 2.0)


def build(case, subtitle, notes=None):
    arr, d = case
    n = len(arr)
    level = {h: r for r, h in enumerate(sorted(set(arr)), 1)}
    top = len(level)
    sc = Scene('#1340 Jump Game V', subtitle, side_width=270)
    legend = [(ACTIVE, 'this bar'), (style('window')[1], 'can jump here'), (style('good')[1], 'best jump'), (style('bad')[1], 'wall')]
    for e in trace(*case):
        k, dp = e['kind'], e['dp']
        i = e.get('i')
        looks, rows = {}, []
        if i is not None:
            looks[i] = 'active'
            right, left = reach(arr, d, i)
            near = right + (left if k == 'final' else [])
            for j in near:
                looks[j] = 'window'
            best = max(near, key=lambda j: dp[j], default=None) if k == 'final' else None
            if best is not None:
                looks[best] = 'good'
            for step, side in ((1, right),) + (((-1, left),) if k == 'final' else ()):
                for j in side:
                    rows.append((f'{arr[j]} at {j}', f'number {dp[j]}', looks[j]))
                wall = i + step * (len(side) + 1)
                if 0 <= wall < n and abs(wall - i) <= d:
                    looks[wall] = 'bad'
                    rows.append((f'{arr[wall]} at {wall}', 'wall', 'bad'))
        if k == 'done':
            path = every_path(arr, d)
            for t, j in enumerate(path):
                looks[j] = 'good'
                rows.append((f'stop {t + 1}', f'{arr[j]} at {j}', 'good'))
        cells = [[({'style': looks.get(j, 'land'), 'label': str(arr[j]) if level[arr[j]] == h else ''} if level[arr[j]] >= h else {'style': 'muted'}) for j in range(n)] for h in range(top, 0, -1)]
        done = set(e['known'])
        cells.append([{'style': 'active' if j == i and k == 'final' else 'good' if k == 'done' and dp[j] == max(dp) else 'plain', 'label': str(dp[j]) if j in done else ''} for j in range(n)])
        cells.append([{'style': 'muted', 'label': str(j)} for j in range(n)])
        cap, sub, hold = words(e, arr, d, (notes or {}).get(i if k == 'final' else k, ''))
        sc.frame(GridView(cells, bridges=False, indices=False, cell=min(46, (372 - 5 * (top + 1)) // (top + 2))), cap, sub, hold,
                 side=MapView(rows, 'The best trip' if k == 'done' else 'In reach' if i is None else f'From the {arr[i]} at {i}', headers=('', ''), empty='(nothing yet)' if i is None else '(nothing in reach)'),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert len(every_path(*case)) == tallest(*case) == one_per_side(*case) == want
    assert len(every_path(*HARD_TALLEST)) == 6 and tallest(*HARD_TALLEST) == 3
    assert len(every_path(*HARD_TIES)) == 4 and one_per_side(*HARD_TIES) == 2
    return [
        (build(HARD_TALLEST, 'Hard example: arr = [9,7,8,5,6,1,2,3], d = 3. Answer: 6.', NOTES_TALLEST),
         "Always jump to the highest bar you can reach, so that more is left below you. That passes all three of LeetCode's examples. Here it leads from the 8 "
         "to the 7, between two higher bars, and the trip ends after 3. If you take the 6 instead, you get to 6 bars."),
        (build(HARD_TIES, 'Hard example: arr = [2,3,3,4,4,7], d = 2. Answer: 4.', NOTES_TIES),
         "A better try: check the highest bar on each side, and the nearest one if two are equal. That passes all three examples, and the last one here too. But in this row, "
         "the nearest 4 is a dead end, and the one behind it isn't. You'd return 2, and the answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [6,4,14,6,8,13,9,7,10,6,12], d = 2')
    finish(sc, 1340, "Bars get their numbers from the lowest to the highest. Watch the row under the bars: a bar only ever needs numbers that are there already.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
