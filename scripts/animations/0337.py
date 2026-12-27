#!/usr/bin/env python3
"""#337 House Robber III: each house reports two numbers to its parent, from the bottom up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 2, 3, None, 3, None, 1]                               # LeetCode example 1
SAMPLES = [(MAIN, 7), ([3, 4, 5, 1, 3, None, 1], 9)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place in the list), or by the kind alone, and hold the frame.
# 1) Taking every second level.
HARD_LEVELS = [9, 1, 4, 2, 3, None, 6, 8, None, None, None, None, 5]
NOTES_LEVELS = {
    'start': "Watch the 1 and the 2 on the left. There's a 9 above them, and an 8 below.",
    ('report', 3): "The 2 is worth more if it's left alone. So the 1 can be left alone too, and still get the 8 from below.",
    'pick': "The 1 and the 2 are both left alone. Two in a row is allowed.",
    'done': "Taking every second level would give 20 at best.",
}
# 2) Robbing the richest house first, then the next one that's still possible, and so on.
HARD_RICHEST = [3, 9, 2, 6, 7, None, 8, None, None, 1]
NOTES_RICHEST = {
    'start': "The 9 is the richest house. Watch whether it's worth robbing.",
    ('report', 1): "Robbed, the 9 brings 10 with everything below it. Left alone, it brings 13, because then the 6 and the 7 are free.",
    'pick': "The richest house of all is left alone.",
    'done': "Always robbing the richest house first would give 18.",
}


class TreeNode:
    def __init__(self, val, place):
        self.val, self.place, self.left, self.right = val, place, None, None


def grow(level):
    """LeetCode's list -> linked nodes that remember their place in the list."""
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def parents(level):
    return {c: p for p, pair in TreeView.structure(level).items() for c in pair if c is not None}


def by_trying(level):
    """The slow, certain answer: every set of houses without a parent and its child."""
    up, ids = parents(level), sorted(TreeView.structure(level))
    sets = ({i for b, i in enumerate(ids) if m >> b & 1} for m in range(1 << len(ids)))
    return max(sum(level[i] for i in s) for s in sets if not any(up.get(i) in s for i in s))


def every_second_level(level):
    """First attempt 1: all the even levels, or all the odd ones."""
    up, depth, sums = parents(level), {0: 0}, [0, 0]
    for i in sorted(TreeView.structure(level)):
        depth[i] = depth[up[i]] + 1 if i else 0
        sums[depth[i] % 2] += level[i]
    return max(sums)


def richest_first(level):
    """First attempt 2: go through the houses from rich to poor, and rob each one that's still possible."""
    up, robbed = parents(level), set()
    for i in sorted(TreeView.structure(level), key=lambda i: -level[i]):
        if up.get(i) not in robbed and not any(up.get(c) == i for c in robbed):
            robbed.add(i)
    return sum(level[i] for i in robbed)


def trace(level):
    events = []
    st = dict(order=[], take=[], skip=[], gone=0)

    def rec(kind, i=None, **kw):
        places = [n.place for n, _ in st['order']]
        events.append(dict(kind=kind, i=i, places=places, take=list(st['take']), skip=list(st['skip']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def rob(self, root) -> int:
            order = [(root, -1)]
            for i, (node, _) in enumerate(order):
                for child in (node.left, node.right):
                    if child:
                        order.append((child, i))
            st['order'] = order                                  # display only
            rec('start')

            take = [node.val for node, _ in order]
            skip = [0] * len(order)
            st['take'], st['skip'] = take, skip                  # display only
            rec('first')

            for i in range(len(order) - 1, 0, -1):
                up = order[i][1]
                old = take[up], skip[up]                         # display only
                take[up] += skip[i]
                skip[up] += max(take[i], skip[i])
                rec('report', i, up=up, old=old)
            rec('pick')                                          # display only
            try:                                                 # so the last step is tied to the return line
                return max(take[0], skip[0])
            finally:
                rec('done')

    answer = Solution().rob(grow(level))
    assert answer == by_trying(level)
    return events


def robbed(level, take, skip):
    """From the root down: which houses belong to the best choice? take and skip are keyed by place."""
    kids, out, todo = TreeView.structure(level), set(), [(0, True)]
    while todo:
        i, free = todo.pop()
        mine = free and take[i] > skip[i]
        out |= {i} if mine else set()
        todo += [(c, not mine) for c in kids[i] if c is not None]
    return out


def words(level, e, note, seen):
    k = e['kind']
    if k == 'start':
        return "List all the houses, parents before their children.", note or "Then we go through the list from the back. That way, every house comes after its children.", KEY
    if k == 'first':
        return "Each house gets two numbers: the money if it's robbed, and if it's left alone.", "So far, each one only knows about itself: its own money, or 0.", KEY
    if k == 'report':
        i, up = e['i'], e['up']
        a, b = level[e['places'][i]], level[e['places'][up]]
        t, s = e['take'][i], e['skip'][i]
        cap = f"The {a} reports to its parent, the {b}: {s} if that's robbed, {max(t, s)} if it's left alone."
        sub = note
        if not sub and k not in seen:
            sub = f"If the {b} is robbed, the {a} can't be. If the {b} is left alone, the {a} may take the larger of {t} and {s}."
        elif not sub:
            sub = f"The {b} now has {e['old'][0]} + {s} = {e['take'][up]} and {e['old'][1]} + {max(t, s)} = {e['skip'][up]}."
        return cap, sub, KEY if note or k not in seen else STEP
    t, s = e['take'][0], e['skip'][0]
    if k == 'pick':
        return (f"Everybody has reported. The root has {t} if it's robbed, and {s} if it's left alone.",
                note or "Go back down from the larger number, and you see which houses were robbed.", KEY)
    return f"Finished. The most money is the larger of {t} and {s}: {max(t, s)}.", note or "Each house reported exactly once.", END


def build(level, subtitle, notes=None):
    sc = Scene('#337 House Robber III: two numbers per house', subtitle, side_width=220, height=650 if level is MAIN else 700)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'reports'), (style('window')[1], 'its parent'), (style('muted')[1], 'has reported'), (style('good')[1], 'robbed')]
    for e in trace(level):
        k, i, places = e['kind'], e['i'], e['places']
        note = notes.get((k, places[i]) if i is not None else k, notes.get(k, ''))
        two = {p: (t, s) for p, t, s in zip(places, e['take'], e['skip'])}
        looks, edges = {}, {}
        if k == 'report':
            looks = {p: 'muted' for p in places[i + 1:]}
            looks.update({places[i]: 'active', places[e['up']]: 'window'})
            edges = {(places[e['up']], places[i]): 'active'}
        if k in ('pick', 'done'):
            best = robbed(level, {p: t for p, (t, _) in two.items()}, {p: s for p, (_, s) in two.items()})
            assert sum(level[p] for p in best) == max(two[0])
            looks = {p: 'good' if p in best else 'muted' for p in places}
        rows = []
        for n, p in enumerate(places):
            if p in two:
                rows.append((str(level[p]), f'{two[p][0]:>2}   {two[p][1]:>2}', looks.get(p, 'plain')))
            else:
                rows.append((str(level[p]), '', 'plain'))
        cap, sub, hold = words(level, e, note, seen)
        seen.add(k)
        sc.frame(TreeView(level, styles=looks, labels={p: f'{t} | {s}' for p, (t, s) in two.items()}, edges=edges),
                 cap, sub, hold, legend=legend, counters={'best': max(two[0]) if k in ('pick', 'done') else '?'},
                 side=MapView(rows, 'All houses', headers=('house', 'robbed | not')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_trying(level) == every_second_level(level) == richest_first(level) == want
    assert (by_trying(HARD_LEVELS), every_second_level(HARD_LEVELS)) == (26, 20)
    assert (by_trying(HARD_RICHEST), richest_first(HARD_RICHEST)) == (24, 18)
    return [
        (build(HARD_LEVELS, 'Hard example: a 9 at the top, an 8 at the bottom, little in between. Answer: 26.', NOTES_LEVELS),
         "Take every second level, and use the better half. That passes both of LeetCode's examples. But here, two poor houses in a row lie between two rich ones. "
         "Every second level gives you 20, and the best is 26."),
        (build(HARD_RICHEST, 'Hard example: the 9 is the richest house. Answer: 24.', NOTES_RICHEST),
         "Rob the richest house, cross out its neighbours, and go on with the richest one that's left. That passes both of LeetCode's examples too. "
         "But here, the 9 blocks the 3, the 6 and the 7. You'd get 18, and the best is 24."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: root = [3,2,3,null,3,null,1]')
    finish(sc, 337, "Watch the two numbers under each house. The left one is the money if it's robbed, the right one if it's left alone.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
