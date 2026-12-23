#!/usr/bin/env python3
"""#95 Unique BSTs II: pick a root, then join every left tree with every right tree.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from itertools import zip_longest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N = 3          # LeetCode example 1

# The hard example (interactive page only): n = 5. Pairing the first left tree
# with the first right tree, the second with the second, and so on, gives the
# right trees for n = 1 and n = 3, because whenever one list is longer there the
# other side is empty anyway. With n = 5 it drops node 1 from four trees (root
# 2) and finds only 2 of the 2 x 2 = 4 trees with root 3.
# Only the outermost call is shown, one frame per tree it builds.
HARD_N = 5
HARD_NOTES = {                      # keyed by (kind, root, trees built so far)
    ('root', 1, 0): "Nothing goes on the left, so there's nothing to get wrong yet: 1 × 14 trees.",
    ('root', 2, 14): "The one left tree has to be used in all five. Pairing the lists one to one uses it once and then runs out.",
    ('root', 3, 19): "Two options on each side for the first time: 2 × 2 = 4 trees.",
    ('combine', 3, 21): "The same left tree again, with the other right tree. Pairing one to one never builds this one.",
    ('combine', 3, 23): "All four combinations are in. One-to-one pairing would have stopped at two.",
    ('done', None, 42): "14 + 5 + 4 + 5 + 14 = 42. One-to-one pairing returns 40, and twelve of those have lost a number.",
}
WAYS = [1, 1, 2, 5, 14, 42]         # how many trees 0, 1, 2 ... numbers can make


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


class Row(View):
    """Views side by side, each with a small title, in a fixed height."""

    def __init__(self, views, titles, height):
        self.views, self.titles, self.height = views, titles, height

    def draw(self, p, box):
        x0, y0, x1, _ = box
        gap = 26
        w = (x1 - x0 - gap * (len(self.views) - 1)) / len(self.views)
        for k, (v, t) in enumerate(zip(self.views, self.titles)):
            bx = x0 + k * (w + gap)
            if t:
                p.text((bx + w / 2, y0 + 8), t, 'bold', p.fit(t, 'bold', 14, w), MUTED, 'mm')
            v.draw(p, (bx, y0 + (22 if t else 0), bx + w, y0 + self.height))
        self.used = self.height


def flat(node, tag='gold'):
    """(level-order values, {index: style}): the root gold, its left side blue, its right side pink."""
    vals, styles, q = [], {}, [(node, tag)]
    while q:
        n, t = q.pop(0)
        if n:
            styles[len(vals)] = t
            q += [(n.left, 'window' if t == 'gold' else t), (n.right, 'region2' if t == 'gold' else t)]
        vals.append(n.val if n else None)
    while vals and vals[-1] is None:
        vals.pop()
    return vals, styles


def one_to_one(n):
    """First attempt: walk the left list and the right list side by side."""
    def generate(lo, hi):
        if lo > hi:
            return [None]
        return [TreeNode(i, a, b) for i in range(lo, hi + 1)
                for a, b in zip_longest(generate(lo, i - 1), generate(i + 1, hi))]
    return generate(1, n)


def trace(n, depth=99):
    events, calls, outer = [], [], []

    def rec(kind, **kw):
        single = any(a == b for a, b, _ in calls)
        if len(calls) > depth or (single and kind != 'return') or (kind == 'return' and len(calls) == 1):
            return                                   # one number, one tree: shown as a single step
        kw = {k: flat(v) if k in ('left', 'right', 'node') else v for k, v in kw.items()}
        if 'result' in kw:
            kw['result'] = [flat(t) for t in kw['result']]
        events.append(dict(kind=kind, calls=[tuple(c) for c in calls], total=len(outer[0]) if outer else 0, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def generateTrees(self, n: int):
            def generate(lo, hi):
                calls.append([lo, hi, None])
                if lo > hi:
                    rec('empty', lo=lo, hi=hi, i=calls[-2][2], result=outer[-1])
                    calls.pop()
                    return [None]
                result = []
                outer.append(result)
                rec('call', lo=lo, hi=hi, result=result)
                for i in range(lo, hi + 1):
                    calls[-1][2] = i
                    rec('root', lo=lo, hi=hi, i=i, result=result)
                    for left in generate(lo, i - 1):
                        for right in generate(i + 1, hi):
                            node = TreeNode(i)
                            node.left = left
                            node.right = right
                            result.append(node)
                            rec('combine', lo=lo, hi=hi, i=i, left=left, right=right, node=node, result=result)
                rec('return', lo=lo, hi=hi, result=result)
                calls.pop()
                outer.pop() if calls else None
                return result

            return generate(1, n)

    ans = Solution().generateTrees(n)
    rec('done', lo=1, hi=n, result=ans)
    return events


def nums(a, b):
    return 'nothing' if a > b else (str(a) if a == b else f'{a} to {b}' if b - a > 1 else f'{a} and {b}')


def n_trees(k):
    return f"{k} tree{'' if k == 1 else 's'}"


def words(e, first, notes=None):
    cap, sub, hold = _words(e, first)
    if notes is not None:
        key = (e['kind'], e.get('i'), len(e['result']))
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        hold = min(hold, STEP) if e['kind'] != 'combine' else QUICK * 1.8
    return cap, sub, hold


def _words(e, first):
    k, lo, hi, i = e['kind'], e['lo'], e['hi'], e.get('i')
    new = first.get(k) == id(e)
    if k == 'call':
        if new:
            return (f"generate({lo},{hi}): give me every search tree made of the numbers {lo} to {hi}.",
                    "In a search tree, smaller numbers go left and bigger ones go right. So the root decides both sides.", KEY)
        return (f"generate({lo},{hi}): the same question for {nums(lo, hi)} only.", "", STEP)
    if k == 'root':
        L, R = WAYS[i - lo], WAYS[hi - i]
        return (f"Root {i}: the left side is made of {nums(lo, i - 1)}, the right side of {nums(i + 1, hi)}.",
                f"{L} way{'s' if L != 1 else ''} on the left × {R} on the right = {n_trees(L * R)} with this root."
                if len(e['calls']) == 1 else "", STEP)
    if k == 'empty':
        return (f"generate({lo},{hi}): no numbers left. Return one option: an empty side.",
                "Zero options would mean zero ways to join, and no tree would ever be built. 'Nothing' has to count as one."
                if new else "", KEY if new else QUICK)
    if k == 'combine':
        c = len(e['result'])
        big = first.get('two') == id(e)
        return (f"Join them under {i}: that's tree {c} for generate({lo},{hi}).",
                "Same left side, next right side. Every left goes with every right." if big else "", KEY if big else STEP)
    if k == 'return':
        c = len(e['result'])
        if lo == hi:
            return (f"generate({lo},{hi}): only {lo} is left, so {lo} is the root with nothing on either side. One tree.",
                    "", STEP)
        return (f"generate({lo},{hi}) hands back {n_trees(c)}.", "", STEP)
    c = len(e['result'])
    return (f"{n_trees(c)}, and no two have the same shape.",
            "Each tree was built exactly once: a different root, left or right always makes a different tree.", END)


def build(n, notes=None, depth=99, show=5):
    events = trace(n, depth)
    first = {}
    for a, e in enumerate(events):
        first.setdefault(e['kind'], id(e))
        if (e['kind'] == 'combine' and 'two' not in first and events[a - 1]['kind'] != 'root' and e['lo'] < e['hi']
                and any(b['kind'] == 'combine' and b['lo'] == e['lo'] and b['hi'] == e['hi'] and b['i'] == e['i']
                        for b in events[:a])):
            first['two'] = id(e)
    sc = Scene('#95 Unique BSTs II: pick a root, join every left with every right',
               f'n = {n}. Gold = root, blue = numbers for its left side, pink = numbers for its right side.', height=740)
    legend = [(style('gold')[1], 'root'), (style('window')[1], 'left side'), (style('region2')[1], 'right side')]
    for e in events:
        k, lo, hi, i = e['kind'], e['lo'], e['hi'], e.get('i')
        if k == 'empty':                             # draw the call that asked: its root and its two sides
            lo, hi = e['calls'][-2][:2]
        styles = {j: 'muted' for j in range(n)}
        for j in range(lo, hi + 1):
            styles[j - 1] = 'plain' if i is None else ('gold' if j == i else 'window' if j < i else 'region2')
        if k == 'done':
            styles = {j: 'good' for j in range(n)}
        row = ArrayView(list(range(1, n + 1)), styles, title='numbers', indices=False, cell=44,
                        window=(lo - 1, hi - 1) if k != 'done' else None)
        mains = [row]
        if k == 'combine':
            L, R, T = e['left'], e['right'], e['node']
            mains.append(Row([TreeView(L[0], {j: 'window' for j in L[1]}), TreeView(R[0], {j: 'region2' for j in R[1]}),
                              TreeView(*T)], ['a left side', 'a right side', 'joined'], 190))
        got = e['result']
        shown = got[-show:]
        extra = f', newest {len(shown)}' if len(got) > len(shown) else ''
        head = 'All the trees' if k == 'done' else f'Trees built by generate({lo},{hi})'
        if k == 'empty':
            mains.append(TextView([f"generate({e['lo']},{e['hi']}) returns [None]:", 'one option, and that option is "nothing here"']))
        mains.append(TextView([] if got else ['(none yet)'], title=f'{head}: {len(got)}{extra}'))
        if got:
            slots = max(3, len(shown))
            small = [TreeView(*t) for t in shown]
            mains.append(Row(small + [TextView([])] * (slots - len(small)), [''] * slots, 230 if k == 'done' else 130))
        stack = [f'generate({a},{b})' + (f'  root {r}' if r else '') for a, b, r in e['calls']]
        cap, sub, hold = words(e, first, notes)
        sc.frame(mains, cap, sub, hold, side=StackView(stack, 'Call stack', base='generateTrees', empty='(finished)'),
                 counters={'trees': e['total']},
                 legend=legend)
    return sc


def shapes(trees):
    return sorted(str(flat(t)[0]) for t in trees)


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    def right(n):
        return sorted(str(t[0]) for t in trace(n, 1)[-1]['result'])
    assert all(shapes(one_to_one(n)) == right(n) for n in (1, 3))        # LeetCode's samples pass
    assert len(right(HARD_N)) == len(set(right(HARD_N))) == 42 and len(one_to_one(HARD_N)) == 40
    assert sum(len([v for v in flat(t)[0] if v]) < HARD_N for t in one_to_one(HARD_N)) == 12
    return build(HARD_N, HARD_NOTES, depth=1, show=4), (
        "n = 5, showing only the outermost call. With root 3 there are two possible trees on each side, so there "
        "are 2 × 2 = 4 ways to join them. Pairing them one to one passes n = 1 and n = 3, then returns 40 trees, not 42.")


def main():
    args = cli()
    sc = build(N)
    finish(sc, 95, "Watch what an empty side returns: one option called 'nothing', not zero options. "
                   "That's what lets a root with no left side still be joined with every right side.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
