#!/usr/bin/env python3
"""#364 Nested List Weight Sum II: level by level, and the outer integers are added again each time.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, [4, [6]]]                                             # LeetCode example 2
SAMPLES = [([[1, 1], 2, [1, 1]], 8), (MAIN, 17)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, number of the level), or by the kind alone, and hold the frame.
# 1) The weight is counted within each list: 1 + the depth of what's inside this list.
HARD_BRANCHES = [[3, 3], [2, [1, [4]]], 5]
NOTES_BRANCHES = {
    'start': "Only one branch goes down to the bottom. The list with the two 3s has nothing below it.",
    ('level', 2): "The 5 has been added twice now. All integers of level 2 have been added once, no matter how deep their own list goes.",
    ('level', 3): "The two 3s are added again. Their own list has ended, but the input goes deeper, and that's what counts.",
    'done': "Count the weight within each list, and the 3s would have weight 1. You'd get 38.",
}
# 2) A level without integers is skipped.
HARD_GAP = [7, [[4, -4], [[5]]]]
NOTES_GAP = {
    'start': "Look at the second level: there are only lists, and not a single integer.",
    ('level', 2): "Nothing new was found, but the level exists. So the 7 has to be added again.",
    ('level', 3): "4 and -4 cancel each other out, so the running sum is still 7. We add it all the same.",
    'done': "Skip the level without integers, and the 7 would be added only three times. You'd get 26.",
}


class NestedInteger:
    """What LeetCode hands over. `node` is only for the picture."""
    def __init__(self, x, node='r'):
        self.raw, self.node = x, node
        self.x = x if isinstance(x, int) else [NestedInteger(y, f'{node}.{i}') for i, y in enumerate(x)]

    def isInteger(self):
        return isinstance(self.x, int)

    def getInteger(self):
        return self.x

    def getList(self):
        return self.x


def with_depths(nested, depth=1):
    """[(integer, its depth)]"""
    return [p for x in nested for p in ([(x, depth)] if isinstance(x, int) else with_depths(x, depth + 1))]


def by_weights(nested):
    """The slow, certain answer: find the maximum depth first, then multiply."""
    found = with_depths(nested)
    deepest = max(d for _, d in found)
    return sum(v * (deepest - d + 1) for v, d in found)


def weight_in_its_list(nested):
    """First attempt 1: each list counts its own weight from its own deepest level."""
    def visit(items):
        inner = [visit(x) for x in items if not isinstance(x, int)]
        height = 1 + max((h for h, _ in inner), default=0)
        return height, height * sum(x for x in items if isinstance(x, int)) + sum(s for _, s in inner)
    return visit(nested)[1]


def skip_empty_levels(nested):
    """First attempt 2: one sum per level, but only for the levels where an integer was found."""
    sums = {}
    for v, d in with_depths(nested):
        sums[d] = sums.get(d, 0) + v
    return sum(weight * sums[d] for weight, d in enumerate(sorted(sums, reverse=True), 1))


def trace(nested):
    events, added = [], {}
    st = dict(depth=1, running=0, total=0, table=[], level=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{**st, 'table': list(st['table']), 'added': dict(added)}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def depthSumInverse(self, nestedList: list[NestedInteger]) -> int:
            running = 0
            total = 0
            level = nestedList
            st['level'] = [x.node for x in level]                # display only
            rec('start')

            while level:
                deeper = []
                for item in level:
                    if item.isInteger():
                        running += item.getInteger()
                        st['running'] = running                  # display only
                        added[item.node] = 0                     # display only
                        rec('int', node=item.node, value=item.x)
                    else:
                        deeper.extend(item.getList())
                        rec('list', node=item.node, raw=item.raw, kids=[x.node for x in item.x])

                before = total                                   # display only
                total += running
                st['total'] = total                              # display only
                for k in added:                                  # display only
                    added[k] += 1                                # display only
                st['table'].append((st['depth'], running, total))   # display only
                rec('level', before=before)
                level = deeper
                st['depth'] += 1                                 # display only
                st['level'] = [x.node for x in level]            # display only
            try:                                                 # so the last step is tied to the return line
                return total
            finally:
                rec('done')

    assert Solution().depthSumInverse(NestedInteger(nested).getList()) == by_weights(nested)
    return events


def layout(nested):
    """{node: (x, y)}, edges, {node: raw value}: a tree with the outer list on top."""
    leaves, pos, edges, raw = [0], {}, [], {}

    def place(x, node, depth):
        raw[node] = x
        if isinstance(x, int):
            at = leaves[0]
            leaves[0] += 1
        else:
            kids = [place(y, f'{node}.{i}', depth + 1) for i, y in enumerate(x)]
            edges.extend((node, f'{node}.{i}') for i in range(len(x)))
            at = sum(kids) / len(kids)
        pos[node] = (at, depth)
        return at

    place(nested, 'r', 0)
    wide, deep = max(1, leaves[0] - 1), max(d for _, d in pos.values())
    return {k: (.12 + .76 * (0.5 if leaves[0] == 1 else x / wide), y / deep) for k, (x, y) in pos.items()}, edges, raw


def show(x):
    return str(x).replace(' ', '')


def words(e, notes, seen):
    kind, d = e['kind'], e['depth']
    note = notes.get((kind, d)) or (notes.get(kind, '') if kind in ('start', 'done') else '')
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("The deeper an integer sits, the less it counts. At the deepest level, its weight is 1.", note or
                "We don't know yet how deep it goes. So we go down level by level, and add as we go.", KEY)
    if kind == 'int':
        return (f"Level {d}: here's an integer, {e['value']}. The running sum is now {e['running']}.", note or
                ("The running sum holds all integers we've seen so far." if first else ''), KEY if first or note else STEP)
    if kind == 'list':
        return (f"Level {d}: here's a list, {show(e['raw'])}. We keep what's inside for the next level.", note, KEY if first or note else STEP)
    if kind == 'level':
        return (f"Level {d} is finished. Add the running sum to the total: {e['before']} + {e['running']} = {e['total']}.", note or
                ("The integers from further out are still in the running sum, so they're added once more." if d == 2 else ''), KEY)
    return (f"There's no deeper level. The answer is {e['total']}.", note or
            "The 1 was added three times, the 4 twice and the 6 once. Those are exactly their weights.", END)


def build(nested, subtitle, notes=None):
    pos, edges, raw = layout(nested)
    deep = max(n.count('.') for n in raw)
    tall = 40 + 78 * deep
    sc = Scene('#364 Nested List Weight Sum II: add the outer ones again', subtitle, side_width=270, height=max(600, 300 + tall))
    text = {n: str(x) if isinstance(x, int) else '[ ]' for n, x in raw.items()}
    legend = [(ACTIVE, 'happening now'), (style('window')[1], 'this level'), (style('good')[1], 'in the running sum'), (style('muted')[1], 'opened')]
    seen = set()
    for e in trace(nested):
        kind = e['kind']
        looks = {n: 'window' for n in e['level']}
        looks |= {n: 'muted' for n, x in raw.items() if not isinstance(x, int) and (n == 'r' or n.count('.') < e['depth'])}
        if kind in ('level', 'done'):
            looks |= {n: 'muted' for n in e['level']}
        looks |= {n: 'good' for n in e['added']}
        if 'node' in e:
            looks[e['node']] = 'active'
        times = {n: f'added {k}×' for n, k in e['added'].items() if k}
        rows = [(str(a), f'{b:<4} {c}', 'good' if kind == 'level' and a == e['depth'] else 'plain') for a, b, c in e['table']]
        cap, sub, hold = words(e, notes or {}, seen)
        path = {(e['node'], k): 'active' for k in e.get('kids', ())}
        sc.frame(GraphView(pos, edges, styles=looks, text=text, labels=times, edge_styles=path, height=tall), cap, sub, hold, legend=legend,
                 counters={'running sum': e['running'], 'total': e['total']}, side=MapView(rows, 'After each level', headers=('level', 'running, total')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nested, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert by_weights(nested) == weight_in_its_list(nested) == skip_empty_levels(nested) == want
    assert by_weights(HARD_BRANCHES) == 50 and weight_in_its_list(HARD_BRANCHES) == 38
    assert by_weights(HARD_GAP) == 33 and skip_empty_levels(HARD_GAP) == 26
    return [
        (build(HARD_BRANCHES, 'Hard example: [[3,3],[2,[1,[4]]],5]. The branches have different depths. Answer: 50.', NOTES_BRANCHES),
         "Let each list count its weight from its own deepest level. In LeetCode's examples, all branches go down equally far, so that passes. Here, the "
         "two 3s sit in a short branch. They'd get weight 1 and not 3, and you'd return 38. The right answer is 50."),
        (build(HARD_GAP, 'Hard example: [7,[[4,-4],[[5]]]]. A level without integers. Answer: 33.', NOTES_GAP),
         "Make one sum for each level where you find an integer, and give the sums the weights 1, 2, 3 from the inside out. In LeetCode's examples, every level "
         "has an integer. Here, level 2 has none, so it would be left out, and you'd get 26. The right answer is 33."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: nestedList = [1,[4,[6]]]. A circle with [ ] is a list, and its content hangs below it.')
    finish(sc, 364, "Watch the 1: it's added again after every level. In the end, it has been added as often as its weight says.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
