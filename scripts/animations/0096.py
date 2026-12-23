#!/usr/bin/env python3
"""#96 Unique BSTs: for each root, ways to build the left side × ways to build the right side.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N = 3          # LeetCode example 1

# The hard example (interactive page only): n = 5, the first size where a root
# has more than one option on BOTH sides. Two first attempts pass n = 1 and
# n = 3: taking the bigger side instead of multiplying (right up to n = 4, then
# 40 instead of 42), and counting every middle root as one tree (27).
# Notes are keyed by (kind, i, k) and replace that frame's second caption line.
HARD_N = 5
HARD_NOTES = {
    ('add', 4, 2): "A root in the middle isn't always worth 1. Counting each middle root once gives 12 here, not 14.",
    ('filled', 4, 4): "Every row so far has a 1 in it, so 'take the bigger side' has given the right answer up to here.",
    ('add', 5, 3): "Two shapes on each side: any left goes with any right, so 2 × 2 = 4. The bigger side alone would add 2.",
    ('done', 5, None): "Taking the bigger side instead of multiplying returns 40. Counting middle roots once returns 27.",
}


def bigger_side(n):
    """First attempt 1: the bigger of the two counts, instead of their product."""
    dp = [1, 1] + [0] * (n - 1)
    for i in range(2, n + 1):
        dp[i] = sum(max(dp[k - 1], dp[i - k]) for k in range(1, i + 1))
    return dp[n]


def middle_roots_once(n):
    """First attempt 2: end roots use the smaller answer, every middle root adds 1."""
    dp = [1, 1] + [0] * (n - 1)
    for i in range(2, n + 1):
        dp[i] = 2 * dp[i - 1] + (i - 2)
    return dp[n]


def trace(n):
    events = []

    def rec(kind, dp, i=None, k=None, **kw):
        events.append(dict(kind=kind, dp=list(dp), i=i, k=k, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numTrees(self, n: int) -> int:
            dp = [0] * (n + 1)
            rec('start', dp)
            dp[0] = 1
            dp[1] = 1
            rec('base', dp)
            for i in range(2, n + 1):
                for k in range(1, i + 1):
                    dp[i] += dp[k - 1] * dp[i - k]
                    rec('add', dp, i, k)
                rec('filled', dp, i, i)
            rec('done', dp, n)
            return dp[n]

    Solution().numTrees(n)
    return events


class Row(View):
    """Views side by side, each with a small title, starting `pad` in from the edges."""

    def __init__(self, views, titles, height, pad=0):
        self.views, self.titles, self.height, self.pad = views, titles, height, pad

    def draw(self, p, box):
        x0, y0, x1 = box[0] + self.pad, box[1], box[2] - self.pad
        w = (x1 - x0 - 26 * (len(self.views) - 1)) / len(self.views)
        for k, (v, t) in enumerate(zip(self.views, self.titles)):
            bx = x0 + k * (w + 26)
            if t:
                p.text((bx + w / 2, y0 + 8), t, 'bold', 14, MUTED, 'mm')
            v.draw(p, (bx, y0 + (24 if t else 0), bx + w, y0 + self.height))
        self.used = self.height


def shapes(lo, hi):
    """Every tree on lo..hi as nested tuples: only to picture the small counts, never to compute them."""
    if lo > hi:
        return [None]
    return [(i, a, b) for i in range(lo, hi + 1) for a in shapes(lo, i - 1) for b in shapes(i + 1, hi)]


def level_order(t):
    out, q = [], [t]
    while q:
        n = q.pop(0)
        out.append(n[0] if n else None)
        q += [n[1], n[2]] if n else []
    while out and out[-1] is None:
        out.pop()
    return out


def count(k):
    return 'nothing' if k == 0 else f"{k} number{'' if k == 1 else 's'}"


def words(e, notes=None):
    cap, sub, hold = _words(e)
    if notes is not None:
        key = (e['kind'], e['i'], e['k'])
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY and e['kind'] != 'base':
            hold = STEP
    return cap, sub, hold


def _words(e):
    k, dp, i, r = e['kind'], e['dp'], e['i'], e['k']
    if k == 'start':
        return ("dp[i] will hold how many different search trees i numbers can make.",
                "Only HOW MANY numbers matters. 1,2,3 and 7,8,9 make the same shapes.", STEP)
    if k == 'base':
        return ("No numbers: 1 way, the empty tree. One number: 1 way.",
                "The empty tree has to count as 1. With 0 there, every product below that uses it would be 0.", KEY)
    if k == 'add':
        L, R = dp[r - 1], dp[i - r]
        return (f"{i} numbers, root {r}: {count(r - 1)} on the left, {count(i - r)} on the right. "
                f"{L} × {R} = {L * R}.",
                (f"Smaller numbers must go left and bigger ones right, so the root decides both sizes."
                 if (i, r) == (2, 1) else
                 f"Any left shape goes with any right shape, so multiply." if (i, r) == (3, 1) else
                 f"dp[{i}] is {dp[i]} so far."), KEY if (i, r) in ((2, 1), (3, 1)) else STEP)
    if k == 'filled':
        terms = ' + '.join(str(dp[a - 1] * dp[i - a]) for a in range(1, i + 1))
        return (f"Every root has been tried: dp[{i}] = {terms} = {dp[i]}.",
                "This box never changes again, so bigger sizes can use it straight away.", STEP)
    return (f"Answer: dp[{i}] = {dp[i]} different search trees.",
            f"No tree was ever built. It took {sum(range(2, i + 1))} multiplications, about n²/2 in general.", END)


def build(n, notes=None):
    sc = Scene('#96 Unique BSTs: left ways × right ways, added up over every root',
               f'n = {n}. Gold = root, blue = numbers on its left, pink = numbers on its right.')
    legend = [(style('gold')[1], 'root'), (style('window')[1], 'left side'), (style('region2')[1], 'right side'),
              (style('good')[1], 'finished')]
    for e in trace(n):
        k, dp, i, r = e['kind'], e['dp'], e['i'], e['k']
        styles, links, rings = {}, [], []
        done_upto = -1 if k == 'start' else 1 if k == 'base' else i if k in ('filled', 'done') else i - 1
        for c in range(n + 1):
            if c <= done_upto:
                styles[(0, c)] = 'good'
        vals = [[v if c <= done_upto or (c == i and k == 'add') else None for c, v in enumerate(dp)]]
        mains = []
        if k == 'add':
            styles[(0, i)] = 'active'
            rings = [((0, i), ACTIVE)]
            a, b = r - 1, i - r
            styles[(0, a)] = 'window'
            styles[(0, b)] = 'region2' if b != a else 'window'
            links = [dict(src=(0, a), dst=(0, i), lift=-34, color=style('window')[1], label=f'left {dp[a]}' if a != b else f'{dp[a]} × {dp[b]}')]
            if a != b:
                links = [dict(src=(0, c), dst=(0, i), lift=-(26 + 16 * (i - c)), color=style(s)[1], label=f'{t} {dp[c]}')
                         for c, s, t in ((a, 'window', 'left'), (b, 'region2', 'right'))]
            lab = lambda t: f"{t} way{'' if t == 1 else 's'}"
            row = ArrayView(list(range(1, i + 1)), {j: 'gold' if j == r - 1 else 'window' if j < r - 1 else 'region2'
                                                    for j in range(i)}, title=f'{i} numbers', indices=False, cell=40)
            tree = TreeView([str(r), str(a) if a else '-', str(b) if b else '-'],
                            styles={0: 'gold', 1: 'window' if a else 'muted', 2: 'region2' if b else 'muted'},
                            labels={0: f'root {r}', 1: f"{count(a)}: {lab(dp[a])}", 2: f"{count(b)}: {lab(dp[b])}"})
            mains += [row, Row([tree], [''], 150, pad=50)]
        elif k == 'base':
            mains.append(Row([TreeView([]), TreeView([1], {0: 'good'})], ['0 numbers: 1 way', '1 number: 1 way'], 110))
        elif k in ('filled', 'done'):
            mains.append(ArrayView(list(range(1, i + 1)), {j: 'good' for j in range(i)}, title=f'{i} numbers',
                                   indices=False, cell=40))
            if dp[i] <= 5:                           # small enough to picture; the code never builds them
                pics = [level_order(t) for t in shapes(1, i)]
                assert len(pics) == dp[i]
                mains.append(TextView([], title='What those trees look like (the code only counts them)'))
                mains.append(Row([TreeView(t, {0: 'gold'}) for t in pics], [''] * len(pics), 130, pad=0 if i > 2 else 90))
        table = DPTableView(vals, row_labels=['dp'], col_labels=[f'i={c}' for c in range(n + 1)], styles=styles,
                            rings=rings, links=links, max_cell=64, gap=14)
        rows = []
        if k in ('add', 'filled', 'done'):
            top = r if k == 'add' else i
            rows = [(f'root {a}', f'{dp[a - 1]} × {dp[i - a]} = {dp[a - 1] * dp[i - a]}', 'active' if k == 'add' and a == r else None)
                    for a in range(1, top + 1)] + [(f'dp[{i}]', str(dp[i]), 'good')]
        cap, sub, hold = words(e, notes)
        sc.frame([table] + mains, cap, sub, hold,
                 side=MapView(rows, f'Roots for {i} numbers' if i else 'Roots', headers=('root', 'left × right'), empty='(not started)'),
                 counters={'size i': i if i else '-'}, legend=legend)
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    assert all(f(n) == trace(n)[-1]['dp'][n] for f in (bigger_side, middle_roots_once) for n in (3,))
    assert trace(HARD_N)[-1]['dp'][HARD_N] == 42
    assert (bigger_side(HARD_N), middle_roots_once(HARD_N), bigger_side(4), middle_roots_once(4)) == (40, 27, 14, 12)
    return build(HARD_N, HARD_NOTES), (
        "n = 5. With root 3 there are two numbers on each side, and each side can take two shapes: 2 × 2 = 4 trees. "
        "Taking the bigger side instead of multiplying is right for every n up to 4, then returns 40 instead of 42.")


def main():
    args = cli()
    sc = build(N)
    finish(sc, 96, "Watch the box for no numbers: it holds 1, not 0, because an empty side is one way to fill "
                   "that side, and every root at either end multiplies by it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
