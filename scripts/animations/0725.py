#!/usr/bin/env python3
"""#725 Split Linked List in Parts: count the nodes, divide, and cut the list on the second walk.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Every arrow is drawn from the real `next` pointers.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = (list(range(1, 11)), 3)                                   # LeetCode example 2
SAMPLES = [(([1, 2, 3], 5), [[1], [2], [3], [], []]), (MAIN, [[1, 2, 3, 4], [5, 6, 7], [8, 9, 10]])]

# The hard example (interactive page only): three nodes are left over. A first attempt that gives
# all of them to the first part passes both of LeetCode's examples, because example 2 has only
# one left over, and example 1 has a branch of its own. Notes: (kind, how many of that kind).
HARD = (list(range(1, 12)), 4)
HARD_NOTES = {
    ('sizes', 1): "Three nodes are left over. All of them in the first part would make the sizes 5, 2, 2, 2. That's a difference of three.",
    ('first', 1): "One extra node, and no more. The other two belong to the next parts.",
    ('first', 3): "This is the last part with an extra node.",
    ('first', 4): "No extra node this time. The sizes are 3, 3, 3 and 2, so they differ by one at most.",
}


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def linked(values):
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes


def dealt(values, k):
    """The slow, certain answer: deal the nodes out like cards to get the sizes."""
    sizes = [0] * k
    for i in range(len(values)):
        sizes[i % k] += 1
    rest = iter(values)
    return [[next(rest) for _ in range(s)] for s in sizes]


def all_to_first(values, k):
    """First attempt: one node each if there are too few, otherwise everything extra goes to the first part."""
    n = len(values)
    sizes = [1] * n + [0] * (k - n) if n < k else [n // k + n % k] + [n // k] * (k - 1)
    rest = iter(values)
    return [[next(rest) for _ in range(s)] for s in sizes]


def trace(values, k):
    nodes = linked(values)
    ids = {id(x): i for i, x in enumerate(nodes)}
    events = []
    index = lambda x: ids[id(x)] if x else None

    def rec(kind, node, parts=(), **kw):
        events.append(dict(kind=kind, nxt=[index(x.next) for x in nodes], node=index(node),
                           parts=[index(p) for p in parts], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def splitListToParts(self, head: ListNode | None, k: int) -> list[ListNode | None]:
            n = 0
            node = head
            rec('start', node)
            while node:
                n += 1
                node = node.next
            rec('count', node, n=n)

            size, extra = divmod(n, k)
            rec('sizes', head, n=n, size=size, extra=extra)

            parts = [None] * k
            node = head
            for i in range(k):
                if not node:
                    break
                parts[i] = node
                length = size + (1 if i < extra else 0)
                rec('first', node, parts, i=i, length=length, n=n, size=size, extra=extra)
                for step in range(length - 1):
                    node = node.next
                    rec('walk', node, parts, i=i, step=step + 1, length=length, n=n, size=size, extra=extra)

                rest = node.next
                node.next = None
                rec('cut', node, parts, i=i, rest=index(rest), n=n, size=size, extra=extra)
                node = rest
            try:                                                 # so the last step is tied to the return line
                return parts
            finally:
                rec('done', None, parts, n=n, size=size, extra=extra)

    got = []
    for p in Solution().splitListToParts(nodes[0] if nodes else None, k):
        got.append([])
        while p:
            got[-1].append(p.val)
            p = p.next
    assert got == dealt(values, k)
    return events


def words(e, V, k, count, note):
    kind = e['kind']
    hold = KEY if note or count == 1 else STEP
    if kind == 'start':
        return (f"We need {k} parts. But where does the first one end?",
                "We can't tell, because we don't know how long the list is.", KEY)
    if kind == 'count':
        return f"So walk to the end once, and count. There are {e['n']} nodes.", note, STEP
    if kind == 'sizes':
        left = f"{e['extra']} is left over" if e['extra'] == 1 else f"{e['extra']} are left over"
        who = "The first part gets it." if e['extra'] == 1 else f"The first {e['extra']} parts get one each."
        return f"{e['n']} divided by {k} is {e['size']}, and {left}. {who}", note or "Now we know the size of every part before we cut anything.", KEY
    if kind == 'first':
        more = f"{e['size']} plus one extra" if e['i'] < e['extra'] else f"{e['size']}, and nothing extra"
        return (f"Part {e['i']} starts at the {V[e['node']]}. It gets {e['length']} nodes: {more}.",
                note or (f"We're on the first one already, so {e['length'] - 1} steps bring us to the last one." if count == 1 else ''), hold)
    if kind == 'walk':
        return f"Step {e['step']} of {e['length'] - 1}: now we're on the {V[e['node']]}.", note, QUICK
    if kind == 'cut':
        if e['rest'] is None:
            return f"The {V[e['node']]} is the end of the list anyway. This part is complete.", note, STEP
        return (f"Remember the {V[e['rest']]}, then cut behind the {V[e['node']]}.",
                note or ("If we cut first, there'd be no way to get to the rest." if count == 1 else f"The {V[e['rest']]} starts the next part."), hold)
    return f"All {k} parts are ready, and in the right order.", note or "Two walks over the list, and no node was copied.", END


def build(example, subtitle, notes=None):
    V, k = example
    sc = Scene('#725 Split Linked List in Parts: count, divide, cut', subtitle, side_width=190, height=560)
    legend = [(ACTIVE, 'node'), (style('region0')[1], 'each color is one part')]
    notes, counts = notes or {}, {}
    for e in trace(V, k):
        kind = e['kind']
        counts[kind] = counts.get(kind, 0) + 1
        cap, sub, hold = words(e, V, k, counts[kind], notes.get((kind, counts[kind]), ''))
        styles, lines = {}, []
        for i, p in enumerate(e['parts']):
            here, x = [], p
            stop = e['node'] if kind in ('first', 'walk') and i == e['i'] else None
            while x is not None:
                styles[x] = f'region{i}'
                here.append(str(V[x]))
                if x == stop:
                    break
                x = e['nxt'][x]
            if p is not None:
                lines.append(f"part {i}:  {' '.join(here)}")
            elif kind == 'done':
                lines.append(f'part {i}:  null')
        if e['node'] is not None:
            styles[e['node']] = 'active'
        views = [ListView(V, e['nxt'], styles, {'node': e['node']} if e['node'] is not None else {}, null=False, room=14)]
        views.append(TextView(lines or ['none yet'], title='The parts so far', size=17))
        rows = [('k', str(k))] + [(name, str(e[name])) for name in ('n', 'size', 'extra') if name in e]
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Numbers', headers=('name', 'value')), legend=legend)
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for (values, k), want in SAMPLES:
        assert dealt(values, k) == all_to_first(values, k) == want
    assert [len(p) for p in dealt(*HARD)] == [3, 3, 3, 2] and [len(p) for p in all_to_first(*HARD)] == [5, 2, 2, 2]
    return (build(HARD, 'Hard example: 11 nodes, k = 4. Three nodes are left over. Answer: sizes 3, 3, 3, 2.', HARD_NOTES),
            "In LeetCode's second example, one node is left over, and the first part gets it. So it looks as if the first part gets whatever is left. "
            "With 11 nodes and 4 parts, three are left over, and that would give the sizes 5, 2, 2, 2. The right ones are 3, 3, 3, 2.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: head = [1,2,3,4,5,6,7,8,9,10], k = 3')
    finish(sc, 725, "Watch the first cut: we have to remember the 5 before the arrow behind the 4 disappears.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
