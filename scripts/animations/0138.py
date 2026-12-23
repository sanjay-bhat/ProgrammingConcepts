#!/usr/bin/env python3
"""#138 Copy List with Random Pointer: make every copy, then wire through the map.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Both rows are drawn from the real
next/random pointers of the original nodes and of the copies.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PAIRS = [[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]     # LeetCode example 1

# The hard example (interactive page only): only two different values, and four of the five
# random arrows point at a LATER node with a repeated value (one of them at itself).
# Finding a random's copy by value, taking the first match, passes all three of LeetCode's
# samples and gets four arrows wrong here. Notes are keyed by (kind, node index) or
# 'start' / 'done' and replace that frame's second caption line (held as a KEY moment).
HARD = [[1, 3], [2, 2], [1, 0], [2, 3], [1, 2]]
HARD_NOTES = {
    'start': "Only the values 1 and 2 appear, so a value can't tell you which node an arrow points at.",
    ('make', 2): "The map now holds two different nodes with value 1. Keyed by value, this one would overwrite the first.",
    ('wire', 0): "There are two nodes with value 2. Searching the copy for a 2 finds copy 1 first, and that's the wrong one.",
    ('wire', 2): "This is the only arrow a search by value gets right, because node 0 is the first node with a 1.",
    ('wire', 3): "It points at itself, so its copy must point at itself too. A search for the value 2 would pick copy 1.",
    ('wire', 4): "Three nodes hold a 1. Looking up the node itself picks the middle one without any searching.",
    'done': "Matching by value would have got four of the five random arrows wrong.",
}


class Node:
    def __init__(self, x, next=None, random=None):
        self.val = x
        self.next = next
        self.random = random


def trace(pairs):
    orig = [Node(v) for v, _ in pairs]
    for a, b in zip(orig, orig[1:]):
        a.next = b
    for nd, (_, r) in zip(orig, pairs):
        nd.random = orig[r] if r is not None else None
    oid = {id(n): i for i, n in enumerate(orig)}
    events = []

    def rec(kind, node_map, cur=None):
        cid = {id(c): oid[id(o)] for o, c in ((o, node_map[o]) for o in orig if o in node_map)}
        copies = {oid[id(o)]: c for o, c in node_map.items()}
        events.append(dict(
            kind=kind, cur=oid[id(cur)] if cur else None,
            made=sorted(copies),
            cnext={i: cid.get(id(c.next)) if c.next else None for i, c in copies.items()},
            crand={i: cid.get(id(c.random)) if c.random else None for i, c in copies.items()},
            stray=any(c.random is not None and id(c.random) in oid for c in copies.values())))

    # ---- the notebook's solution, with rec() calls added ----
    def copyRandomList(head):
        if not head: return None
        node_map = {}
        cur = head
        rec('start', node_map)
        while cur:
            node_map[cur] = Node(cur.val)
            rec('make', node_map, cur)
            cur = cur.next
        cur = head
        while cur:
            if cur.next: node_map[cur].next = node_map[cur.next]
            if cur.random: node_map[cur].random = node_map[cur.random]
            rec('wire', node_map, cur)
            cur = cur.next
        rec('done', node_map)
        return node_map[head]

    copyRandomList(orig[0])
    return events


def words(e, first_make, first_rand, PAIRS, notes=None):
    if notes is None:
        return _words(e, first_make, first_rand, PAIRS)
    k, c = e['kind'], e['cur']
    cap, sub, hold = _words(e, first_make, first_rand, PAIRS)
    if k == 'make' and e is not first_make:
        cap = f"Pass 1: copy node {c} (value {PAIRS[c][0]}) and write 'node {c} -> copy {c}' in the map."
    if k == 'wire':
        r = PAIRS[c][1]
        where = 'node %d itself' % r if r == c else f'node {r}'
        cap = f"Pass 2 at node {c}: its random is {where}. The map turns that into copy {r}."
        sub, hold = "", STEP
    key = k if c is None else (k, c)
    if key in notes:
        return cap, notes[key], (END if k == 'done' else KEY)
    return cap, sub, hold


def _words(e, first_make, first_rand, PAIRS):
    k, c = e['kind'], e['cur']
    V = [v for v, _ in PAIRS]
    if k == 'start':
        return ("Copy this list: values, next arrows, and the purple random arrows.",
                "Every arrow in the copy must point at a COPY, never back into the original.", KEY)
    if k == 'make':
        if e is first_make:
            return (f"Pass 1: make a bare copy of {V[c]} and write 'node {c} -> copy {c}' in the map.",
                    "No arrows yet. A random can point forward, so every copy must exist before wiring.", KEY)
        return (f"Pass 1: copy {V[c]}, record node {c} -> copy {c}.", "", QUICK * 1.6)
    if k == 'wire':
        r = PAIRS[c][1]
        if r is None:
            return (f"Pass 2 at {V[c]}: next goes through the map. Its random is null, so skip it.", "", STEP)
        if e is first_rand:
            return (f"{V[c]}'s random is node {r}. The map turns that into copy {r}.",
                    f"Writing copy.random = cur.random would point at the ORIGINAL {V[r]} instead.", KEY)
        if r > c:
            return (f"{V[c]}'s random points FORWARD to node {r}. Its copy already exists from pass 1.",
                    "That's why it takes two passes.", KEY)
        return (f"{V[c]}: next and random both translated through the map (random -> copy {r}).", "", STEP)
    return ("Done. Same values, same arrows, and not one of them points into the original.",
            "Two passes, one map entry per node: O(n) time, O(n) extra space.", END)


def build(PAIRS, subtitle, notes=None):
    events = trace(PAIRS)
    first_make = next(e for e in events if e['kind'] == 'make')
    first_rand = next(e for e in events if e['kind'] == 'wire' and PAIRS[e['cur']][1] is not None)
    V = [v for v, _ in PAIRS]
    n = len(PAIRS)
    sc = Scene('#138 Copy List with Random Pointer',
               subtitle)
    legend = [(style('window')[1], 'original'), (style('good')[1], 'copy'),
              (ListView.EXTRA, 'random pointer'), (ACTIVE, 'cur')]
    orig_extra = [(i, r) for i, (_, r) in enumerate(PAIRS) if r is not None]
    for e in events:
        c = e['cur']
        ostyles = {i: 'window' for i in range(n)}
        if c is not None:
            ostyles[c] = 'active'
        top = ListView(V, None, ostyles, {'cur': c} if c is not None else {}, extra=orig_extra)
        made = e['made']
        labels = [f"{v}'" if i in made else '' for i, v in enumerate(V)]
        cstyles = {i: ('good' if i in made else 'muted') for i in range(n)}
        if c is not None and e['kind'] == 'wire':
            cstyles[c] = 'active'
        nxt = [e['cnext'].get(i) for i in range(n)]
        cextra = [(i, r) for i, r in e['crand'].items() if r is not None]
        bottom = ListView(labels, nxt, cstyles, null=e['kind'] == 'done', extra=cextra)
        rows = [(f'node {i} ({V[i]})', f"copy {i} ({V[i]}')", 'good' if i == c else None) for i in made]
        rows = [r if r[2] else r[:2] for r in rows]
        cap, sub, hold = words(e, first_make, first_rand, PAIRS, notes)
        sc.frame([top, bottom], cap, sub, hold,
                 side=MapView(rows, 'The map', headers=('original', 'its copy'), empty='(empty)'),
                 counters={'copies': len(made)}, legend=legend)
    return sc


def by_value(pairs):
    """First attempt: point each copy's random at the first copy holding the right value."""
    values = [v for v, _ in pairs]
    return [values.index(values[r]) if r is not None else None for _, r in pairs]


def prove():
    """Matching by value passes LeetCode's samples and gets the hard example wrong."""
    copied = lambda pairs: [trace(pairs)[-1]['crand'][i] for i in range(len(pairs))]
    for pairs in (PAIRS, [[1, 1], [2, 1]], [[3, None], [3, 0], [3, None]]):
        assert copied(pairs) == by_value(pairs) == [r for _, r in pairs]
    assert copied(HARD) == [r for _, r in HARD] and not trace(HARD)[-1]['stray']
    assert sum(a != b for a, b in zip(copied(HARD), by_value(HARD))) == 4


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    prove()
    return build(HARD, 'Hard example: only two different values, and one random points at itself.', HARD_NOTES), (
        "Only the values 1 and 2 appear. Find each random's copy by looking for the right value and all three "
        "LeetCode samples pass, but here four of the five arrows land on the wrong node.")


def main():
    args = cli()
    sc = build(PAIRS, 'Top row: the original. Bottom row: the copy. Black arrows are next, purple arcs are random.')
    finish(sc, 138, "Watch pass 2 reach 11: its random points forward to the last node, and it works only "
                    "because pass 1 already made every copy and wrote it in the map.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
