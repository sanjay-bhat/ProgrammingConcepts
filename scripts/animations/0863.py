#!/usr/bin/env python3
"""#863 All Nodes Distance K: write down the neighbours, then spread out ring by ring.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 5, 1, 6, 2, 0, 8, None, None, 7, 4]                   # LeetCode example 1
SAMPLES = [(MAIN, 5, 2, {7, 4, 1}), ([1], 1, 3, set())]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, value or step number), or by the kind alone, and hold the frame.
# 1) Going up only once, to the parent and the sibling's side.
HARD_ONCE = [1, 2, 3, 4, 5, None, 6, 7, None, 8, 9]
NOTES_ONCE = {
    'target': "The 7 is at the very bottom. Everything else has to be reached by going up.",
    ('new', 2): "That's the second time up in a row. The parent wasn't the end of the way.",
    ('new', 1): "And a third time. Now the whole other side of the tree is within reach.",
    'done': "Go up only once, and you'd get an empty list.",
}
# 2) Climbing up and searching the other sides, but forgetting the ancestor itself.
HARD_SELF = [1, 2, 3, 4, 5, None, 6, 7, 8, None, None, None, None, 9]
NOTES_SELF = {
    'target': "Two steps from the 4, there's one node below, one across, and one straight above.",
    ('new', 1): "The 1 is two steps straight up. It isn't on any other side, it's on the way itself.",
    'done': "Look only into the other sides on the way up, and the 1 would be missing.",
}


class TreeNode:
    def __init__(self, val):
        self.val, self.left, self.right = val, None, None


def grow(level):
    """LeetCode's list -> {value: linked node}. All values are different."""
    kids = TreeView.structure(level)
    nodes = {i: TreeNode(level[i]) for i in kids}
    for i, (a, b) in kids.items():
        nodes[i].left, nodes[i].right = nodes.get(a), nodes.get(b)
    return {n.val: n for n in nodes.values()}


def way_to(node, val):
    """The values from this node down to `val`, or None."""
    if node is None:
        return None
    if node.val == val:
        return [val]
    rest = way_to(node.left, val) or way_to(node.right, val)
    return rest and [node.val] + rest


def by_measuring(root, values, target, k):
    """The slow, certain answer: for each node, count the steps up to the meeting point and down again."""
    def apart(a, b):
        shared = sum(x == y for x, y in zip(a, b))
        return len(a) + len(b) - 2 * shared
    goal = way_to(root, target)
    return {v for v in values if apart(way_to(root, v), goal) == k}


def below(node, steps):
    if node is None or steps < 0:
        return set()
    return {node.val} if steps == 0 else below(node.left, steps - 1) | below(node.right, steps - 1)


def climb(nodes, root, target, k, ups=None, ancestor=True):
    """First attempts: look below, then go up and look into the other side. ups=1 stops after the parent,
    ancestor=False forgets that the ancestor itself can be k steps away."""
    way = way_to(root, target)[::-1]
    found = below(nodes[target], k)
    for steps, (low, high) in enumerate(zip(way, way[1:]), 1):
        if ups is not None and steps > ups:
            break
        node = nodes[high]
        if steps == k and ancestor:
            found.add(high)
        found |= below(node.right if node.left and node.left.val == low else node.left, k - steps - 1)
    return found


def trace(level, target, k):
    events = []
    st = dict(near={}, dist={}, ring=[], wider=[], step=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, near={v: list(n) for v, n in st['near'].items()}, dist=dict(st['dist']),
                           ring=list(st['ring']), wider=list(st['wider']), step=st['step'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def distanceK(self, root, target, k: int):
            near = defaultdict(list)
            st['near'] = near                                    # display only
            stack = [root]
            rec('start')
            while stack:
                node = stack.pop()
                for child in (node.left, node.right):
                    if child:
                        near[node.val].append(child.val)
                        near[child.val].append(node.val)
                        rec('link', a=node.val, b=child.val)
                        stack.append(child)

            seen = {target.val}
            ring = [target.val]
            st['dist'], st['ring'] = {target.val: 0}, ring       # display only
            rec('target', v=target.val)
            for _ in range(k):
                wider = []
                st['wider'], st['step'] = wider, st['step'] + 1  # display only
                for val in ring:
                    for other in near[val]:
                        if other not in seen:
                            seen.add(other)
                            wider.append(other)
                            st['dist'][other] = st['step']       # display only
                            rec('new', a=val, b=other)
                        else:                                    # display only
                            rec('old', a=val, b=other)
                ring = wider
                st['ring'], st['wider'] = ring, []               # display only
                rec('ring')
            try:                                                 # so the last step is tied to the return line
                return ring
            finally:
                rec('done')

    nodes = grow(level)
    got = Solution().distanceK(nodes[level[0]], nodes[target], k)
    assert len(got) == len(set(got)) and set(got) == by_measuring(nodes[level[0]], nodes, target, k)
    return events


def listing(values):
    values = [str(v) for v in values]
    return values[0] if len(values) == 1 else ', '.join(values[:-1]) + ' and ' + values[-1] if values else 'nothing'


def words(e, k, note, seen):
    kind, step = e['kind'], e['step']
    if kind == 'start':
        return "First, write down for every node who is next to it.", "The tree only knows the way down. We need the way up as well.", KEY
    if kind == 'link':
        return (f"{e['b']} is a child of {e['a']}. Write it down on both sides.",
                f"Now the {e['b']} knows its parent, too. That's the way up." if 'link' not in seen else '', STEP if 'link' not in seen else QUICK)
    if kind == 'target':
        return f"The map is ready. Now stand on the target, the {e['v']}.", note or f"From here, spread out {k} times, one step at a time. Up and down are all the same now.", KEY
    if kind == 'new':
        return (f"From {e['a']}, there's a way to {e['b']}. It's new, so it's {step} {'step' if step == 1 else 'steps'} away.",
                note or ("Mark it right away, so that we never come back to it." if 'new' not in seen else ''), KEY if note else STEP)
    if kind == 'old':
        return (f"From {e['a']}, there's a way back to {e['b']}. We've been there, so skip it.",
                note or ("Without this check, we'd walk back and forth, and the target would be in its own answer." if 'old' not in seen else ''), KEY if note or 'old' not in seen else QUICK)
    if kind == 'ring':
        return (f"Ring {step} is complete: {listing(e['ring'])}.", f"One more step in every direction. {k - step} to go." if step < k else f"That was step {k} of {k}.", STEP)
    n = len(e['ring'])
    return f"Finished. {listing(e['ring'])} {'is' if n == 1 else 'are'} exactly {k} steps from the target.", note or "Each line was used twice at most, once from each end.", END


def build(level, target, k, subtitle, notes=None):
    sc = Scene('#863 Distance K: write down the neighbours, then spread out', subtitle, side_width=220, height=700)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('gold')[1], 'the ring we start from'), (style('good')[1], 'the next ring, or the answer'), (style('muted')[1], 'been there')]
    place = {v: i for i, v in enumerate(level) if v is not None}
    parent = {c: p for p, pair in TreeView.structure(level).items() for c in pair if c is not None}
    for e in trace(level, target, k):
        kind = e['kind']
        note = notes.get((kind, e.get('b')), notes.get(kind, ''))
        looks = {place[v]: 'muted' for v in e['dist']}
        looks.update({place[v]: 'gold' for v in e['ring']})
        looks.update({place[v]: 'good' for v in e['wider']})
        if kind == 'done' or (kind == 'ring' and e['step'] == k):
            looks.update({place[v]: 'good' for v in e['ring']})
        edges, rings = {}, []
        if 'a' in e:
            a, b = place[e['a']], place[e['b']]
            edges = {(a, b) if parent.get(b) == a else (b, a): 'bad' if kind == 'old' else 'active'}
            rings = [(b, REJECT if kind == 'old' else ACTIVE)]
        if kind == 'target':
            rings = [(place[target], ACTIVE)]
        at = e.get('a')
        rows = [(str(v), ' '.join(map(str, n)), 'active' if v == at or (kind == 'link' and v == e['b']) else 'plain') for v, n in e['near'].items()]
        cap, sub, hold = words(e, k, note, seen)
        seen.add(kind)
        sc.frame(TreeView(level, styles=looks, labels={place[v]: str(d) for v, d in e['dist'].items()}, edges=edges, rings=rings),
                 cap, sub, hold, legend=legend, counters={'target': target, 'k': k},
                 side=MapView(rows, 'Who is next to me', headers=('node', 'neighbours'), empty='(nothing yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    def answers(level, target, k):
        nodes = grow(level)
        root = nodes[level[0]]
        return by_measuring(root, nodes, target, k), climb(nodes, root, target, k, ups=1), climb(nodes, root, target, k, ancestor=False)
    for level, target, k, want in SAMPLES:                       # both first attempts pass LeetCode's examples
        assert answers(level, target, k) == (want, want, want)
    assert answers(HARD_ONCE, 7, 4)[:2] == ({3, 8, 9}, set())
    assert answers(HARD_SELF, 4, 2)[::2] == ({1, 5, 9}, {5, 9})
    return [
        (build(HARD_ONCE, 7, 4, 'Hard example: the target 7 is at the bottom, k is 4. Answer: 3, 8 and 9.', NOTES_ONCE),
         "Look below the target, and then below its parent. That passes both of LeetCode's examples. But the way can go up several times. "
         "Here, everything lies beyond the grandparent, and you'd return an empty list."),
        (build(HARD_SELF, 4, 2, 'Hard example: target 4, k is 2. Answer: 1, 5 and 9.', NOTES_SELF),
         "Climb up, and search the other side of each ancestor with the steps that are left. That passes both of LeetCode's examples too. "
         "But an ancestor can be exactly k steps away itself, and then you'd miss it. Here, that's the 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 5, 2, 'LeetCode example 1: root = [3,5,1,6,2,0,8,null,null,7,4], target 5, k 2')
    finish(sc, 863, "Watch the way from the 5 up to the 3. The tree has no pointer for it, but the map of neighbours does.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
