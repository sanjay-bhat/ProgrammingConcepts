#!/usr/bin/env python3
"""#549 Binary Tree Longest Consecutive Sequence II: a falling run and a rising run meet at a node.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = [2, 1, 3]                                              # LeetCode example 2
SAMPLE1 = [1, 2, 3]                                             # LeetCode example 1
# Notes are keyed by (kind, position in the level-order list) or 'done', and hold the frame.
SAMPLE_NOTES = {
    ('runs', 0): "The left child is one smaller, and the right child is one bigger.",
    ('best', 0): "Read the falling run backwards, and the rising one fits right behind it.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes both of LeetCode's examples.
# 1) Adding the longest run on the left to the longest run on the right.
HARD_SIDES = [4, 5, 5, 6, None, 6, 4, 7, None, 7, None, None, 3]
NOTES_SIDES = {
    ('best', 2): "Down one side it falls to 3, and down the other it rises to 7. Those two fit together.",
    ('runs', 0): "Both children are one bigger than the 4. That gives two rising runs, and no falling one.",
    ('best', 0): "Join both sides, and you'd read 7, 6, 5, 4, 5, 6, 7. That goes down and then up again, so it doesn't count.",
    'done': "Adding the longest run on the left to the longest one on the right gives 7.",
}
# 2) Passing up a single number, "how long the chain is".
HARD_ZIGZAG = [3, 2, 4, 3, None, None, 5, 2]
NOTES_ZIGZAG = {
    ('runs', 3): "A falling run: 3, 2.",
    ('runs', 1): "The 3 is one bigger than the 2, so only its rising run counts. That's just the 3, and the 2 below it is out.",
    ('best', 0): "Two numbers are needed here. The left child gives its falling run, and the right child gives its rising run.",
    'done': "With one number for \"the length of the chain\", 2, 3, 2, 3, 4, 5 would look like a path of 6.",
}
FALL, RISE = 'region1', 'region2'


class TreeNode:
    def __init__(self, val, idx):
        self.val, self.idx, self.left, self.right = val, idx, None, None


def make(level):
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def by_trying_all(level):
    """The slow, certain answer: from every node, follow the numbers upwards as far as they go."""
    links = {i: [] for i in TreeView.structure(level)}
    for i, cs in TreeView.structure(level).items():
        for c in cs:
            if c is not None:
                links[i].append(c)
                links[c].append(i)

    def go(i, came_from):
        return 1 + max((go(j, i) for j in links[i] if j != came_from and level[j] == level[i] + 1), default=0)
    return max(go(i, None) for i in links)


def longest_of_both_sides(node):
    """First attempt 1: (rising, falling, best), but the best adds the two sides whatever their direction."""
    if node is None:
        return 0, 0, 0
    inc = dec = total = 1
    best = 0
    for child in (node.left, node.right):
        i, d, b = longest_of_both_sides(child)
        best = max(best, b)
        if child and child.val == node.val + 1:
            inc, total = max(inc, i + 1), total + i
        if child and child.val == node.val - 1:
            dec, total = max(dec, d + 1), total + d
    return inc, dec, max(best, total)


def one_number(node):
    """First attempt 2: (length of the chain, best), where neighbors only have to differ by one."""
    if node is None:
        return 0, 0
    sides, best = [0, 0], 0
    for k, child in enumerate((node.left, node.right)):
        n, b = one_number(child)
        best = max(best, b)
        if child and abs(child.val - node.val) == 1:
            sides[k] = n
    return 1 + max(sides), max(best, 1 + sum(sides))


def trace(level):
    events, calls, runs = [], [], {}
    fall_to, rise_to = {}, {}                                   # display only: which child each run goes on to

    def path(i, to):
        out = [i]
        while to.get(out[-1]) is not None:
            out.append(to[out[-1]])
        return out

    def rec(kind, node, best, **kw):
        i = node.idx
        events.append(dict(kind=kind, node=i, calls=list(calls), runs=dict(runs), best=best,
                           fall=path(i, fall_to), rise=path(i, rise_to), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestConsecutive(self, root) -> int:
            self.max_len = 0

            def dfs(node):
                if not node:
                    return 0, 0
                calls.append(node.idx)
                leaf = not node.left and not node.right
                if not leaf:
                    rec('enter', node, self.max_len)
                li, ld = dfs(node.left)
                ri, rd = dfs(node.right)
                inc = dec = 1
                if node.left:
                    if node.val == node.left.val + 1:
                        dec = max(dec, ld + 1)
                        fall_to[node.idx] = node.left.idx
                    if node.val == node.left.val - 1:
                        inc = max(inc, li + 1)
                        rise_to[node.idx] = node.left.idx
                if node.right:
                    if node.val == node.right.val + 1:
                        if rd + 1 > dec:
                            fall_to[node.idx] = node.right.idx
                        dec = max(dec, rd + 1)
                    if node.val == node.right.val - 1:
                        if ri + 1 > inc:
                            rise_to[node.idx] = node.right.idx
                        inc = max(inc, ri + 1)
                runs[node.idx] = (dec, inc)
                said = {'left child': (node.left, ld, li), 'right child': (node.right, rd, ri)}
                said = {k: (c.val, d, i) for k, (c, d, i) in said.items() if c}
                if not leaf:
                    rec('runs', node, self.max_len, said=said, inc=inc, dec=dec)
                before = self.max_len
                self.max_len = max(self.max_len, inc + dec - 1)
                rec('leaf' if leaf else 'best', node, self.max_len, before=before, said=said, inc=inc, dec=dec)
                calls.pop()
                return inc, dec

            dfs(root)
            try:                                                # so the step is tied to the return line
                return self.max_len
            finally:
                rec('done', root, self.max_len)

    assert Solution().longestConsecutive(make(level)) == by_trying_all(level)
    return events


def words(e, level, notes, seen, top):
    k, v = e['kind'], level[e['node']]
    note = notes.get(k if k == 'done' else (k, e['node']))
    first = k not in seen
    seen.add(k)
    if k == 'enter':
        return f"We're at {v}. Ask its children first.", "Its own runs are made from theirs." if first else '', STEP if first else 0.8
    if k == 'leaf':
        return f"{v} has no children. Both of its runs have length 1.", "A single node counts as a path, so the best is 1." if first else '', STEP if first else 1.0
    if k == 'runs':
        parts = []
        for name, (cv, d, i) in e['said'].items():
            what = 'its falling run gets longer' if cv == v - 1 else 'its rising run gets longer' if cv == v + 1 else "it doesn't fit"
            parts.append(f"{cv} is {'one smaller' if cv == v - 1 else 'one bigger' if cv == v + 1 else 'too far away'}: {what}")
        return f"At {v}: falling {e['dec']}, rising {e['inc']}.", note or '. '.join(parts) + '.', KEY if note else 1.8
    if k == 'best':
        n = e['inc'] + e['dec'] - 1
        tail = f"New best: {n}." if n > e['before'] else f"The best stays {e['best']}."
        return f"The path over {v}: {e['dec']} + {e['inc']} - 1 = {n}. {tail}", note or ("The node itself is in both runs, so take away one." if first else ''), KEY if note else 1.5
    p = [level[i] for i in top]
    return f"The longest path has {e['best']} nodes: {', '.join(map(str, p))}.", notes.get('done') or "We visited every node once.", END


def build(level, subtitle, notes):
    sc = Scene('#549 Longest Consecutive Sequence II: a falling run meets a rising run', subtitle, side_width=290)
    legend = [(ACTIVE, 'we are here'), (style('gold')[1], 'waiting for its children'), (style(FALL)[1], 'falling run'), (style(RISE)[1], 'rising run'), (style('muted')[1], 'finished')]
    seen, top = set(), []
    for e in trace(level):
        k, cur = e['kind'], e['node']
        path = e['fall'][::-1] + e['rise'][1:]
        if k in ('best', 'leaf') and e['best'] > e['before']:
            top = path
        show = top if k == 'done' else [] if k == 'enter' else path
        styles = {i: 'muted' for i in e['runs']}
        styles.update({i: 'gold' for i in e['calls']})
        edges = {}
        if k in ('runs', 'best'):
            for run, look in ((e['fall'], FALL), (e['rise'], RISE)):
                styles.update({i: look for i in run[1:]})
                edges.update({(a, b): look for a, b in zip(run, run[1:])})
        if k == 'done':
            styles.update({i: 'good' for i in top})
        else:
            styles[cur] = 'active'
        strip = {j: ('good' if k == 'done' else 'active' if i == cur else FALL if i in e['fall'] else RISE) for j, i in enumerate(show)}
        rows = []
        for name, (cv, d, i) in e.get('said', {}).items():
            rows.append((name, f'↓{d} ↑{i}'))
        if k in ('runs', 'best', 'leaf'):
            rows += [('falling ↓', ' '.join(str(level[i]) for i in e['fall']), FALL), ('rising ↑', ' '.join(str(level[i]) for i in e['rise']), RISE)]
        cap, sub, hold = words(e, level, notes, seen, top)
        tree = TreeView(level, styles=styles, edges=edges, labels={i: f'↓{d} ↑{r}' for i, (d, r) in e['runs'].items()},
                        rings=[(cur, ACTIVE)] if k != 'done' else ())
        strip_view = ArrayView([level[i] for i in show], styles=strip, title='path', indices=False, cell=42) if show else TextView(['path: not known yet'])
        sc.frame([tree, strip_view], cap, sub, hold,
                 side=MapView(rows, f'At node {level[cur]}' if k != 'done' else 'Finished', headers=('', ''), empty='(waiting for the children)' if k == 'enter' else ''),
                 counters={'best': e['best']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for lv in (SAMPLE1, SAMPLE):                                # both first attempts pass LeetCode's examples
        assert longest_of_both_sides(make(lv))[2] == one_number(make(lv))[1] == by_trying_all(lv)
    assert by_trying_all(HARD_SIDES) == 5 and longest_of_both_sides(make(HARD_SIDES))[2] == 7
    assert by_trying_all(HARD_ZIGZAG) == 4 and one_number(make(HARD_ZIGZAG))[1] == 6
    return [(build(HARD_SIDES, 'Hard example: long runs on both sides of the root, and both of them rise.', NOTES_SIDES),
             "It's tempting to add the longest run on the left to the longest run on the right. That passes both of LeetCode's examples. Here it says 7, "
             "for 7, 6, 5, 4, 5, 6, 7. The answer is 5, and that path doesn't even touch the root."),
            (build(HARD_ZIGZAG, 'Hard example: the numbers on the left go back and forth.', NOTES_ZIGZAG),
             "If each node only reports how long its chain is, the parent can't see which way it runs. That passes both of LeetCode's examples too. Here "
             "it says 6. The answer is 4.")]


def main():
    args = cli()
    sc = build(SAMPLE, 'Under each finished node: the length of its falling run ↓ and of its rising run ↑.', SAMPLE_NOTES)
    finish(sc, 549, "Watch the 2: the falling run on its left and the rising run on its right turn into one path, 1, 2, 3.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
