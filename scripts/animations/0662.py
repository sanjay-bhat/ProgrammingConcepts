#!/usr/bin/env python3
"""#662 Maximum Width of Binary Tree: number the places, and don't fill the gaps.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 3, 2, 5, None, None, 9, 6, None, 7]                   # LeetCode example 2
SAMPLES = [([1, 3, 2, 5, 3, None, 9], 4), (MAIN, 7), ([1, 3, 2, 5], 2)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, level), or by the kind alone, and hold the frame.
# 1) Taking the last place plus 1, as if every level began at place 0.
HARD_RIGHT = [1, None, 2, 3, 4, None, 5, 6, None, 7, None, None, 8]
NOTES_RIGHT = {
    'start': "The root has no left child. So the levels below don't begin where you'd expect.",
    ('measure', 1): "The only node is at place 1. Place 0 is empty, and gaps at the side don't count.",
    ('measure', 3): "Measure from the first real node, and not from the edge.",
    'done': "Take the last place plus 1 without ever subtracting, and you'd get 14.",
}
# 2) Filling the gaps with empty nodes. Two arms, 31 levels: the drawing leaves the middle out.
ARM = 30                                                         # steps down in each arm
NOTES_ARMS = {
    'start': "Two arms, one always left, one always right. That's 61 nodes on 31 levels.",
    ('measure', 2): "Two real nodes, and two gaps. If you store the gaps as empty nodes, that's 4 entries.",
    'skip': "The list never has more than two entries. Only the place on the right doubles.",
    ('measure', ARM): "More than a billion places, and we've still stored only two nodes.",
    'done': "Fill the gaps with empty nodes, and you'd store more than 2 billion of them.",
}


class TreeNode:
    def __init__(self, val, spot):
        self.val, self.spot, self.left, self.right = val, spot, None, None


def grow(level):
    """LeetCode's list -> linked nodes that remember their spot in the drawing."""
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i], i) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return nodes[0]


def arms():
    """(root, the shortened drawing): levels 0-2 and the last two are drawn, and '…' stands for the rest."""
    drawing = [1, 2, 3, 4, None, None, 5, '…', None, None, '…', 6, None, None, 7, 8, None, None, 9]
    spots = {0: (0, 0), 1: (1, 2), 2: (3, 6), ARM - 1: (11, 14), ARM: (15, 18)}
    val = lambda i: drawing[i]
    root = left = right = TreeNode(1, 0)
    for d in range(1, ARM + 1):
        a, b = spots.get(d, (7, 10))
        left.left, right.right = TreeNode(val(a), a), TreeNode(val(b), b)
        left, right = left.left, right.right
    return root, drawing


def fill_gaps(root, limit=10**6):
    """First attempt 2: put an empty node into every gap. Returns (width or None if it gave up, levels it managed)."""
    best, row, levels = 0, [root], 0
    while any(row):
        real = [i for i, n in enumerate(row) if n]
        best, levels = max(best, real[-1] - real[0] + 1), levels + 1
        if len(row) > limit:
            return None, levels
        row = [c for n in row for c in ((n.left, n.right) if n else (None, None))]
    return best, levels


def last_plus_one(root):
    """First attempt 1: the right place numbers, but every level is measured from place 0."""
    best, level = 0, [(root, 0)]
    while level:
        best = max(best, level[-1][1] + 1)
        level = [(c, 2 * p + s) for n, p in level for s, c in enumerate((n.left, n.right)) if c]
    return best


def trace(root, quiet=()):
    """quiet: levels that aren't recorded, because the drawing leaves them out."""
    events = []
    st = dict(best=0, depth=0, below=[])

    def rec(kind, **kw):
        if st['depth'] in quiet and kind != 'done':
            if events[-1]['kind'] != 'skip':
                events.append(dict(events[-1], kind='skip'))
            return
        events.append(dict(kind=kind, best=st['best'], depth=st['depth'], below=[(n.spot, n.val, p) for n, p in st['below']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def widthOfBinaryTree(self, root) -> int:
            best = 0
            level = [(root, 0)]
            row = lambda: [(n.spot, n.val, p) for n, p in level]                      # display only
            rec('start', row=row(), first=0, last=0)

            while level:
                first, last = level[0][1], level[-1][1]
                best = max(best, last - first + 1)
                new, st['best'], st['below'] = best > st['best'], best, []            # display only
                rec('measure', row=row(), first=first, last=last, new=new)

                below = []
                st['below'] = below                                                   # display only
                for node, place in level:
                    p = place - first
                    if node.left:
                        below.append((node.left, 2 * p))
                        rec('left', row=row(), first=first, last=last, by=node.spot, up=node.val, p=p, place=place)
                    if node.right:
                        below.append((node.right, 2 * p + 1))
                        rec('right', row=row(), first=first, last=last, by=node.spot, up=node.val, p=p, place=place)
                level = below
                st['depth'] += 1                                                      # display only
            st['below'] = []                                                          # display only
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done', row=[], first=0, last=0)

    return events, Solution().widthOfBinaryTree(root)


def words(e, note, seen):
    k = e['kind']
    if k == 'start':
        return "The root is alone on its level. We give it place 0.", note or "Every node gets the number of the place it would have in a tree without gaps.", KEY
    if k == 'measure':
        a, b = e['first'], e['last']
        w = b - a + 1
        n = len(e['row'])
        span = f"This level goes from place {a:,} to place {b:,}. " if n > 1 else f"This level has one node, at place {a:,}. "
        why = ("It's the widest so far." if e['new'] else f"The widest one is still {e['best']:,}.")
        if w > n and n > 1 and e['new']:
            why = f"Only {n} nodes are there, but the gaps in between count too."
        return span + f"Its width is {w:,}.", note or why, KEY if note or (w > n > 1) else STEP
    if k in ('left', 'right'):
        spot, v, q = e['below'][-1]
        moved = f"First count from this level's first node: {e['place']:,} - {e['first']:,} = {e['p']:,}. " if e['first'] else ''
        rule = f"A right child gets twice its parent's place, plus 1: 2 × {e['p']:,} + 1." if k == 'right' else f"A left child gets twice its parent's place: 2 × {e['p']:,}."
        if v == '…':
            return f"The {k} arm goes on. Its next node is at place {q:,}.", '', QUICK
        return f"{v} is the {k} child of {e['up']}. It goes to place {q:,}.", moved + rule if moved or k not in seen else '', STEP if moved or k not in seen else QUICK
    if k == 'skip':
        return "It goes on like this for many levels. We skip them.", note, KEY
    return f"There's no level left. The largest width is {e['best']:,}.", note or "We never stored a gap. Two numbers per level were enough.", END


def build(root, drawing, subtitle, notes=None, quiet=()):
    sc = Scene('#662 Maximum Width: number the places, not the gaps', subtitle, side_width=210, height=650 if drawing == MAIN else 750)
    notes, seen = notes or {}, set()
    legend = [(style('window')[1], 'this level'), (style('good')[1], 'its two ends'), (ACTIVE, 'next level')]
    events, answer = trace(root, quiet)
    for e in events:
        k = e['kind']
        note = notes.get((k, e['depth']), notes.get(k, ''))
        looks = {s: 'window' for s, _, _ in e['row']}
        if k == 'measure':
            looks.update({e['row'][0][0]: 'good', e['row'][-1][0]: 'good'})
        tags = {s: f'{p:,}' for s, _, p in e['row']}
        side = [(str(v), f'{p:,}', looks[s]) for s, v, p in e['row']]
        views, edges, rings = [], {}, []
        if k in ('left', 'right'):
            for s, v, p in e['below']:
                looks[s], tags[s] = 'active', f'{p:,}'
            side += [(str(v), f'{p:,}', 'active') for _, v, p in e['below']]
            edges, rings = {(e['by'], e['below'][-1][0]): 'active'}, [(e['below'][-1][0], ACTIVE)]
        if k == 'skip':
            looks, tags, side = {i: 'active' for i, v in enumerate(drawing) if v == '…'}, {}, []
        views.append(TreeView(drawing, styles=looks, labels=tags, edges=edges, rings=rings))
        if k == 'measure' and not quiet:                      # the level as a row of seats, gaps included
            at = {p: v for _, v, p in e['row']}
            seats = [at.get(p) for p in range(e['last'] + 1)]
            views.append(GridView([[{'style': 'good' if p in (e['first'], e['last']) else 'window', 'label': str(v), 'sub': f'place {p}'} if v is not None
                                    else {'water': True} if p > e['first'] else None for p, v in enumerate(seats)]], indices=False, bridges=False, cell=54))
        cap, sub, hold = words(e, note, seen)
        seen.add(k)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'widest': f"{e['best']:,}"},
                 side=MapView(side, 'Node and place', headers=('node', 'place'), empty='(nothing)' if k == 'done' else '(two nodes per level)'))
    return sc, answer


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for level, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        root = grow(level)
        assert fill_gaps(root)[0] == last_plus_one(root) == trace(root)[1] == want
    one, answer = build(grow(HARD_RIGHT), HARD_RIGHT, 'Hard example: root = [1,null,2,3,4,null,5,6,null,7,null,null,8]. Answer: 4.', NOTES_RIGHT)
    assert answer == fill_gaps(grow(HARD_RIGHT))[0] == 4 and last_plus_one(grow(HARD_RIGHT)) == 14
    root, drawing = arms()
    two, answer = build(root, drawing, 'Hard example: two arms with 30 steps each, 61 nodes. The middle is left out.', NOTES_ARMS, quiet=range(3, ARM - 1))
    assert answer == 2 ** ARM and fill_gaps(root) == (None, 21)  # over a million entries on level 21, and 10 levels to go
    return [
        (one, "Take the last place on each level, and add 1. That passes all three of LeetCode's examples, because their levels all begin at place 0. "
              "Here they don't, and you'd get 14. The right answer is 4."),
        (two, "Put an empty node into every gap, and measure the list. That passes LeetCode's examples too. But here, level 21 alone would need more than a million entries, "
              "and there are 10 more levels, each twice as long. The numbered places need two."),
    ]


def main():
    args = cli()
    sc, _ = build(grow(MAIN), MAIN, 'LeetCode example 2: root = [1,3,2,5,null,null,9,6,null,7]')
    finish(sc, 662, "Watch the bottom level. Only two nodes are there, but their place numbers say how far apart they are.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
