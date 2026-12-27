#!/usr/bin/env python3
"""#430 Flatten a Multilevel Doubly Linked List: hang the rest behind the child list, then pull the child list up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Every arrow is drawn from the real `next` and `child` pointers.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N = None
MAIN = [1, 2, 3, 4, 5, 6, N, N, N, 7, 8, 9, 10, N, N, 11, 12]    # LeetCode example 1
SAMPLES = [(MAIN, [1, 2, 3, 7, 8, 11, 12, 9, 10, 4, 5, 6]), ([1, 2, N, 3], [1, 3, 2]), ([], [])]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# 1) `cur.next.prev = tail` without a check: the last node of a list has a child, so there's
#    no cur.next, and it crashes.
LAST = [1, 2, 3, N, N, N, 4, 5, N, N, 6]
# 2) A recursion that returns the last node of its own level: the 4 has a child, so the end
#    of the flattened list is the 5, not the 4. The 5 is lost. Answer [1,2,3,4,5,6].
DEEPER = [1, 2, 6, N, N, 3, 4, N, N, 5]

LAST_NOTES = {
    ('rest', 1): "Nothing comes behind the 3. Without a check, setting prev on a node that isn't there crashes.",
    ('rest', 2): "The same again, one level deeper. The child sits on the last node.",
}
DEEPER_NOTES = {
    ('tail', 1): "The 4 has a child itself. That doesn't matter yet. It's the end of this level, and the 6 can go behind it.",
    ('rest', 2): "So the 6 moves on, behind the 5. A solution that still takes the 4 for the end would lose the 5 here.",
}


class Node:
    def __init__(self, val, prev=None, next=None, child=None):
        self.val, self.prev, self.next, self.child = val, prev, next, child


def parse(a):
    """LeetCode's form -> head, all nodes, {node index: (column, level)}."""
    nodes, at, above, i, level = [], [], [], 0, 0
    while i < len(a):
        skip = 0
        while above and a[i] is None:
            skip, i = skip + 1, i + 1
        row = []
        while i < len(a) and a[i] is not None:
            row.append(len(nodes))
            nodes.append(Node(a[i]))
            at.append(((at[above[skip]][0] if above else 0) + len(row) - 1, level))
            i += 1
        for x, y in zip(row, row[1:]):
            nodes[x].next, nodes[y].prev = nodes[y], nodes[x]
        if above:
            nodes[above[skip]].child = nodes[row[0]]
        above, i, level = row, i + 1, level + 1
    return (nodes[0] if nodes else None), nodes, at


def in_order(n):
    """The slow, certain answer: recursion that collects all the values."""
    return [] if n is None else [n.val] + in_order(n.child) + in_order(n.next)


def values(head):
    out = []
    while head:
        assert head.child is None and (head.next is None or head.next.prev is head)
        out.append(head.val)
        head = head.next
    return out


def no_check(head):
    """First attempt 1: takes it for granted that there's a node after cur."""
    cur = head
    while cur:
        if cur.child:
            tail = cur.child
            while tail.next:
                tail = tail.next
            tail.next = cur.next
            cur.next.prev = tail
            cur.next, cur.child.prev, cur.child = cur.child, cur, None
        cur = cur.next
    return head


def last_of_level(head):
    """First attempt 2: recursion that returns the last node of the level it walked over."""
    def level(cur):
        while cur:
            after, last = cur.next, cur
            if cur.child:
                tail = level(cur.child)
                cur.next, cur.child.prev, cur.child = cur.child, cur, None
                tail.next = after
                if after:
                    after.prev = tail
            cur = after
        return last
    if head:
        level(head)
    return head


def trace(a):
    head, nodes, at = parse(a)
    ids = {id(n): i for i, n in enumerate(nodes)}
    want = in_order(head)
    events = []
    index = lambda n: ids[id(n)] if n else None

    def rec(kind, cur, **kw):
        events.append(dict(kind=kind, next=[index(n.next) for n in nodes], child=[index(n.child) for n in nodes],
                           cur=index(cur), **{k: index(v) for k, v in kw.items()}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def flatten(self, head: 'Optional[Node]') -> 'Optional[Node]':
            cur = head
            rec('start', cur)
            while cur:
                if cur.child:
                    rec('child', cur, first=cur.child, after=cur.next)
                    tail = cur.child
                    while tail.next:
                        tail = tail.next
                    rec('tail', cur, tail=tail)

                    tail.next = cur.next
                    if cur.next:
                        cur.next.prev = tail
                    rec('rest', cur, tail=tail, after=cur.next)

                    first = cur.child                            # display only
                    cur.next = cur.child
                    cur.child.prev = cur
                    cur.child = None
                    rec('pull', cur, first=first)
                cur = cur.next
                if cur:
                    rec('step', cur)
            try:                                                 # so the last step is tied to the return line
                return head
            finally:
                rec('done', None)

    assert values(Solution().flatten(head)) == want
    return events, [n.val for n in nodes], at


def words(e, V, count, note):
    k, val = e['kind'], lambda name: V[e[name]]
    hold = KEY if note or count == 1 else STEP
    if k == 'start':
        return f"Start at the head, the {val('cur')}. Go along the list, and look for nodes with a child.", note, STEP
    if k == 'step':
        if e['child'][e['cur']] is not None:
            return f"On to the {val('cur')}.", note, QUICK
        return f"On to the {val('cur')}. It has no child, so there's nothing to do.", note, QUICK if not note else KEY
    if k == 'child':
        ahead = f"The {val('after')} also has to come, but later." if e['after'] is not None else f"And nothing comes behind the {val('cur')}."
        return (f"The {val('cur')} has a child list. It starts with the {val('first')}.", note or ahead, hold)
    if k == 'tail':
        return (f"Walk to the end of the child list. That's the {val('tail')}.",
                note or ("In the finished list, the rest of our list comes right behind it." if count == 1 else ''), hold)
    if k == 'rest':
        if e['after'] is None:
            return f"The {val('cur')} is the last node, so there's no rest to hang behind the {val('tail')}.", note, KEY
        return (f"Hang the rest behind it: the {val('tail')} points to the {val('after')}, and the {val('after')} points back.",
                note or ("Now the rest can't get lost, and we never have to come back for it." if count == 1 else ''), hold)
    if k == 'pull':
        return (f"Now the {val('first')} comes right behind the {val('cur')}, and the child pointer goes.",
                note or ("One level is gone. We walk on into those nodes as if they'd always been there." if count == 1 else ''), hold)
    return "We're at the end. It's one list now, and nobody has a child any more.", note or "Every node was passed at most twice, with two pointers.", END


def build(a, subtitle, notes=None):
    events, V, at = trace(a)
    wide, deep = max(x for x, _ in at) or 1, max(y for _, y in at) or 1
    sc = Scene('#430 Flatten a Multilevel List: splice the child list in', subtitle, side_width=200, height=610)
    legend = [(style('active')[1], 'cur'), (style('gold')[1], 'child list'), (style('good')[1], 'arrow just set'), (style('window')[1], 'finished')]
    pos = {str(i): (x / wide, y / deep) for i, (x, y) in enumerate(at)}
    text = {str(i): str(v) for i, v in enumerate(V)}
    notes, counts, passed = notes or {}, {}, set()
    for e in events:
        k = e['kind']
        counts[k] = counts.get(k, 0) + 1
        cap, sub, hold = words(e, V, counts[k], notes.get((k, counts[k]), ''))
        edges, edge_styles = [], {}
        for i, j in enumerate(e['next']):
            if j is not None:
                edges.append((str(i), str(j)))
                if k == 'rest' and i == e['cur']:                # cur is about to let go of it
                    edge_styles[str(i), str(j)] = 'muted'
        for i, j in enumerate(e['child']):
            if j is not None:
                edges.append((str(i), str(j), 'child'))
                edge_styles[str(i), str(j)] = 'gold'
        if k == 'rest' and e['after'] is not None:
            edge_styles[str(e['tail']), str(e['after'])] = 'good'
        if k == 'pull':
            edge_styles[str(e['cur']), str(e['first'])] = 'good'
        styles = {str(i): 'window' for i in passed}
        if k in ('child', 'tail'):
            i = e['child'][e['cur']]
            while i is not None:
                styles[str(i)] = 'gold'
                i = e['next'][i]
        if e['cur'] is not None:
            styles[str(e['cur'])] = 'active'
            passed.add(e['cur'])
        rows = [('cur', 'null' if e['cur'] is None else V[e['cur']], 'active')]
        labels = {}
        if e.get('tail') is not None:
            rows.append(('tail', V[e['tail']], 'gold'))
            if e['child'][e['tail']] is None:                    # the arrow to a child would cross the word
                labels[str(e['tail'])] = 'tail'
        order, i = [], 0
        while i is not None:
            order.append((str(V[i]), styles.get(str(i))))
            i = e['next'][i]
        sc.frame([GraphView(pos, edges, directed=True, styles=styles, edge_styles=edge_styles, text=text, labels=labels, height=88 * deep + 72),
                  ChipsView(order, title='From the head, along next')],
                 cap, sub, hold, side=MapView([(r[0], str(r[1]), r[2]) for r in rows], 'Pointers', headers=('name', 'node')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:
        assert in_order(parse(a)[0]) == values(no_check(parse(a)[0])) == values(last_of_level(parse(a)[0])) == want
    assert in_order(parse(LAST)[0]) == in_order(parse(DEEPER)[0]) == [1, 2, 3, 4, 5, 6]
    assert values(last_of_level(parse(DEEPER)[0])) == [1, 2, 3, 4, 6]
    try:
        no_check(parse(LAST)[0])
        raise SystemExit('it should have crashed')
    except AttributeError:
        pass
    return [
        (build(LAST, 'Hard example 1: the last node of a list has a child, twice. Answer: [1,2,3,4,5,6].', LAST_NOTES),
         "In LeetCode's examples, every node with a child also has a next node. So it's easy to write cur.next.prev without a check. "
         "Here, the 3 is the last node, and that line crashes. The answer is 1, 2, 3, 4, 5, 6."),
        (build(DEEPER, 'Hard example 2: the end of the child list has a child itself. Answer: [1,2,3,4,5,6].', DEEPER_NOTES),
         "A recursive first attempt often returns the last node of its own level as the end. Here, that's the 4, but the 5 hangs below it. "
         "So the 6 takes the place of the 5, and the 5 is lost: 1, 2, 3, 4, 6. The answer is 1, 2, 3, 4, 5, 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: three levels. The 3 has a child list, and in it, the 8 has one as well.')
    finish(sc, 430, "Watch the 10 take the 4 before anything else changes. After that, the rest of the list can't get lost.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
