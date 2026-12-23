#!/usr/bin/env python3
"""#1035 Uncrossed Lines: a table of beginnings, and the drawing that belongs to each box.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([2, 5, 1, 2, 5], [10, 5, 2, 1, 5, 2])                    # LeetCode example 2
SAMPLES = [([1, 4, 2], [1, 2, 4], 2), (*MAIN, 3), ([1, 3, 7, 1, 7, 5], [1, 9, 2, 5, 1], 2)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (i, j) or 'start' / 'done', and hold the frame.
# 1) Connecting each number with the next equal one, as soon as there is one.
HARD_GREEDY = ([9, 1, 2, 3, 8], [8, 1, 2, 3, 9])
NOTES_GREEDY = {
    'start': "The 9 and the 8 have changed places. Connect one of them, and its line runs across everything else.",
    (1, 5): "That's the long line of the 9. If you draw it at once and never look back, nothing fits after it.",
    (2, 2): "The table doesn't have to decide. This box ignores the 9 and goes its own way.",
    (4, 5): "The line of the 9 would be worth 1. The three short lines are worth 3, so they win.",
    'done': "Connect each number as soon as you can, and you'd end up with 1 line, from above or from below.",
}
# 2) Adding 1 to the box on the left, so that a number keeps its line and gets another one.
HARD_REUSE = ([3, 7, 5], [7, 7, 7, 5])
NOTES_REUSE = {
    'start': "There's one 7 above and three of them below. How many lines can the upper 7 have?",
    (2, 2): "The box on the left says 1 already, with the same upper 7. Add 1 to that, and the 7 would have two lines.",
    (2, 3): "And here it would have three. The box up and to the left is the one where this 7 isn't used yet.",
    'done': "Add 1 to the box on the left instead, and you'd count 4 lines, three of them from the same 7.",
}


def by_search(a, b):
    """The slow, certain answer: every number of a takes a partner further right, or none."""
    @lru_cache(None)
    def most(i, start):
        if i == len(a):
            return 0
        return max([most(i + 1, start)] + [1 + most(i + 1, j + 1) for j in range(start, len(b)) if b[j] == a[i]])
    return most(0, 0)


def connect_at_once(a, b):
    """First attempt 1: connect each number of a with the next free equal one in b."""
    start = count = 0
    for v in a:
        if v in b[start:]:
            start, count = b.index(v, start) + 1, count + 1
    return count


def add_to_the_left(a, b):
    """First attempt 2: on a match, 1 more than the box on the left."""
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            dp[i][j] = dp[i][j-1] + 1 if a[i-1] == b[j-1] else max(dp[i-1][j], dp[i][j-1])
    return dp[-1][-1]


def trace(nums1, nums2):
    events = []
    lines = {}                                                   # recorder only: the drawing for each box

    def rec(kind, dp, i=0, j=0, done=()):
        events.append(dict(kind=kind, dp=[r[:] for r in dp], i=i, j=j, lines=lines.get((i, j), []), done=set(done)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxUncrossedLines(self, nums1, nums2):
            m, n = len(nums1), len(nums2)
            dp = [[0] * (n + 1) for _ in range(m + 1)]
            done = {(r, 0) for r in range(m + 1)} | {(0, c) for c in range(n + 1)}
            rec('start', dp, done=done)
            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    done.add((i, j))
                    if nums1[i-1] == nums2[j-1]:
                        dp[i][j] = dp[i-1][j-1] + 1
                        lines[i, j] = lines.get((i-1, j-1), []) + [(i-1, j-1)]
                        rec('equal', dp, i, j, done)
                    else:
                        dp[i][j] = max(dp[i-1][j], dp[i][j-1])
                        lines[i, j] = lines.get((i-1, j) if dp[i-1][j] >= dp[i][j-1] else (i, j-1), [])
                        rec('other', dp, i, j, done)
            try:                                               # so the step is tied to the return line
                return dp[m][n]
            finally:
                rec('done', dp, m, n, done)

    assert Solution().maxUncrossedLines(nums1, nums2) == by_search(tuple(nums1), tuple(nums2))
    return events


def n_lines(k):
    return 'no line' if k == 0 else 'one line' if k == 1 else f'{k} lines'


def words(e, nums1, nums2, note, seen):
    k, i, j, dp = e['kind'], e['i'], e['j'], e['dp']
    if k == 'start':
        return ("Each box answers one question: how many lines fit between two beginnings of the rows?",
                note or "The first row and column stand for an empty beginning. There's nothing to connect, so they're 0.", KEY)
    if k == 'done':
        return (f"The last box stands for both full rows. The answer is {dp[-1][-1]}.",
                note or "These lines go from left to right in both rows, so none of them cross.", END)
    a, b = nums1[i-1], nums2[j-1]
    first = k not in seen
    seen.add(k)
    if k == 'equal':
        before = dp[i-1][j-1]
        return (f"{a} and {b} are equal. Connect them: {n_lines(before)} before, plus 1, makes {dp[i][j]}.",
                note or ("We count on from the box up and to the left. There, neither of the two is used yet." if first
                         else "The new line is at the very end, so it can't cross the others." if before == 1 else ''),
                KEY if note or first or before == 1 else 1.8)
    up, left = dp[i-1][j], dp[i][j-1]
    if up == left:
        cap = f"{a} and {b} are different. Above and on the left, it's {up}. So it stays at {up}."
    else:
        cap = f"{a} and {b} are different. The larger of {up} above and {left} on the left is {max(up, left)}."
    return cap, note or ("They can't both have a line, so one of them is left out. We take the better way." if first else ''), KEY if note or first else 0.9


def drawing(e, nums1, nums2):
    """The two rows with the lines of the current box."""
    k, i, j = e['kind'], e['i'], e['j']
    wide = max(len(nums1), len(nums2)) - 1
    nodes, text, styles = {}, {}, {}
    for side, row, y, upto in (('a', nums1, 0.0, i), ('b', nums2, 1.0, j)):
        for x, v in enumerate(row):
            node = f'{side}{x}'
            nodes[node], text[node] = (x / wide, y), v
            styles[node] = 'plain' if k == 'start' else 'window' if x < upto else 'muted'
    for a, b in e['lines']:
        styles[f'a{a}'] = styles[f'b{b}'] = 'good'
    if k in ('equal', 'other'):
        styles[f'a{i-1}'] = styles[f'b{j-1}'] = 'active'
    edges = [(f'a{a}', f'b{b}') for a, b in e['lines']]
    looks = {x: 'good' for x in edges}
    if k == 'equal':
        looks[edges[-1]] = 'active'
    return GraphView(nodes, edges, styles=styles, edge_styles=looks, text=text, height=210)


def build(nums1, nums2, subtitle, notes=None):
    sc = Scene('#1035 Uncrossed Lines: the best drawing for each beginning', subtitle, side_width=390)
    legend = [(ACTIVE, 'compared now'), (style('window')[1], 'in play'), (style('good')[1], 'connected')]
    seen = set()
    for e in trace(nums1, nums2):
        k, i, j, dp = e['kind'], e['i'], e['j'], e['dp']
        note = (notes or {}).get((i, j) if k in ('equal', 'other') else k, '')
        shown = [[v if (r, c) in e['done'] else None for c, v in enumerate(row)] for r, row in enumerate(dp)]
        styles = {(r, c): 'muted' for r in range(len(dp)) for c in range(len(dp[0])) if r == 0 or c == 0}
        lines = [TextView([], title='The two rows')]
        if k == 'equal':
            styles.update({(i, j): 'active', (i-1, j-1): 'good'})
            rule = f'{dp[i-1][j-1]} + 1 = {dp[i][j]}'
        elif k == 'other':
            styles.update({(i, j): 'active', (i-1, j): 'window', (i, j-1): 'window'})
            rule = f'larger of {dp[i-1][j]} and {dp[i][j-1]} = {dp[i][j]}'
        else:
            rule = 'every box starts at 0' if k == 'start' else f'{dp[-1][-1]} lines'
            if k == 'done':
                styles[(i, j)] = 'good'
        table = DPTableView(shown, row_labels=['-'] + list(nums1), col_labels=['-'] + list(nums2), styles=styles,
                            title='Most lines (upper row down, lower row across)', max_cell=50, font=17)
        cap, sub, hold = words(e, nums1, nums2, note, seen)
        sc.frame(lines + [drawing(e, nums1, nums2), TextView([rule], title='This box', size=18)],
                 cap, sub, hold, side=table, counters={'lines': dp[i][j]}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, b, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_search(tuple(a), tuple(b)) == connect_at_once(a, b) == add_to_the_left(a, b) == want
    a, b = HARD_GREEDY
    assert by_search(tuple(a), tuple(b)) == 3 and connect_at_once(a, b) == connect_at_once(b, a) == 1
    a, b = HARD_REUSE
    assert by_search(tuple(a), tuple(b)) == 2 and add_to_the_left(a, b) == 4
    return [
        (build(*HARD_GREEDY, 'Hard example: nums1 = [9,1,2,3,8], nums2 = [8,1,2,3,9]. The ends have changed places. Answer: 3.', NOTES_GREEDY),
         "Go through one row and connect each number with the next equal one. That passes all three of LeetCode's examples. Here the first number "
         "takes the last place in the other row, and nothing fits after it: 1 line. Starting from the other row doesn't help. The answer is 3."),
        (build(*HARD_REUSE, 'Hard example: nums1 = [3,7,5], nums2 = [7,7,7,5]. One 7 meets three. Answer: 2.', NOTES_REUSE),
         "When two numbers are equal, it's easy to add 1 to the box on the left. All three examples still come out right. But then the same 7 gets "
         "a line to each 7 below, and you'd count 4 lines. The box up and to the left is the one that hasn't used the 7 yet."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 2: nums1 = [2,5,1,2,5], nums2 = [10,5,2,1,5,2]')
    finish(sc, 1035, "Watch what happens when two numbers are equal: the count goes on from the box up and to the left, where neither of them is used yet.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
