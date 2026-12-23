#!/usr/bin/env python3
"""#147 Insertion Sort List: grow a sorted list behind a dummy node. Append if
the next node is at least as big as the tail, otherwise walk from the front.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Every chain drawn is read off the
real `next` pointers, including the tail's leftover one.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

VALUES = [4, 2, 1, 3]                            # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, value, how many times that
# pair has come up) and replace that frame's second caption line (held as a KEY moment).
# 1) Values below -1. A dummy holding -1 passes both LeetCode samples; here it crashes on the
#    first node, or silently loses it if the scan has a null check.
HARD1 = ([-3, 2, -5, 0, 2, -3], {
    ('start', None, 1): "The dummy's value is compared with real ones, so it's minus infinity. A dummy holding minus 1 is the trap here.",
    ('append', -3, 1): "With a dummy of minus 1 this test fails on the very first node, and there's nothing in the sorted part to walk through.",
    ('insert', -5, 1): "It belongs before everything. Thanks to the dummy, that's just another gap with a node in front of it.",
    ('append', 2, 2): "Equal to the tail counts as big enough, so the second 2 goes on the end with one comparison.",
    ('insert', -3, 1): "The walk goes past the equal minus 3, so the one that came first stays first.",
    ('done', None, 1): "A dummy of minus 1 crashes on this list. Add a null check to stop the crash, and the first minus 3 goes missing.",
})
# 2) Repeated values. Filing the nodes in a dictionary by value and reading it back in order
#    passes both LeetCode samples (all values differ) and keeps one node per value here.
HARD2 = ([2, 1, 2, 1, 2], {
    ('start', None, 1): "Only two different numbers, five nodes. A shortcut that files nodes by their value would keep one of each.",
    ('append', 2, 2): "Another 2, and it's a different node. It goes after the first one.",
    ('insert', 1, 2): "This 1 lands behind the first 1, not on top of it.",
    ('done', None, 1): "Filing the nodes by value gives back just 1 and 2. Three nodes would have disappeared.",
})


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def linked(values):
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes


def read(head, cap=50):
    out = []
    while head and len(out) < cap:
        out.append(head.val)
        head = head.next
    return 'never ends' if head else out


def trace(values):
    nodes = linked(values)
    ids = {id(x): i for i, x in enumerate(nodes)}
    ids[id(None)] = None
    events = []

    def rec(kind, dummy, tail, cur, rest, prev=None, leftover=None):
        ids[id(dummy)] = 'dummy'
        done, x = ['dummy'], dummy                    # the sorted part ends at tail, whatever tail.next says
        while x is not tail:
            x = x.next
            done.append(ids[id(x)])
        left, x = [], rest
        while x:
            left.append(ids[id(x)])
            x = x.next
        events.append(dict(kind=kind, sorted=done, left=left, cur=ids[id(cur)] if cur else None,
                           prev=ids[id(prev)] if prev else None, tail=ids[id(tail)],
                           stale=ids[id(leftover or tail.next)] if leftover or tail.next else None))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def insertionSortList(self, head: 'Optional[ListNode]') -> 'Optional[ListNode]':
            dummy = ListNode(float('-inf'))
            tail = dummy
            rec('start', dummy, tail, None, head)
            cur = head
            while cur:
                nxt = cur.next
                if cur.val >= tail.val:
                    rec('take', dummy, tail, cur, cur)
                    tail.next = cur
                    tail = cur
                    rec('append', dummy, tail, cur, nxt)
                else:
                    rec('take', dummy, tail, cur, cur)
                    prev = dummy
                    while prev.next.val <= cur.val:
                        rec('scan' if prev is dummy else 'pass', dummy, tail, cur, cur, prev)
                        prev = prev.next
                    rec('scan' if prev is dummy else 'pass', dummy, tail, cur, cur, prev)
                    cur.next = prev.next
                    prev.next = cur
                    rec('insert', dummy, tail, cur, nxt, prev)
                cur = nxt
            leftover = tail.next                          # recorder only
            tail.next = None
            if leftover:
                rec('stale', dummy, tail, None, None, leftover=leftover)
            rec('cut', dummy, tail, None, None)
            try:
                return dummy.next
            finally:                                      # recorder only
                rec('done', dummy, tail, None, None)

    Solution().insertionSortList(nodes[0])
    return events


def build(values, notes=None):
    sc = Scene('#147 Insertion Sort List: slide each node into place', f'head = {values}. Nodes are relinked, never copied.')
    legend = [(ACTIVE, 'node being placed'), (style('good')[1], 'sorted'), (style('window')[1], 'being compared')]
    seen, compared = {}, 0
    val = lambda i: 'dummy' if i == 'dummy' else ('null' if i is None else str(values[i]))
    for e in trace(values):
        k, cur, prev, tail = e['kind'], e['cur'], e['prev'], e['tail']
        key = (k, values[cur] if cur is not None else None)
        seen[key] = seen.get(key, 0) + 1
        order = e['sorted']
        spot = {i: p for p, i in enumerate(order)}
        ahead = order[spot[prev] + 1] if prev is not None and k in ('scan', 'pass') else None
        compared += k in ('take', 'scan', 'pass')
        styles = {p: 'good' if i != 'dummy' else 'muted' for p, i in enumerate(order)}
        if ahead is not None:
            styles[spot[ahead]] = 'window'
        if k == 'take' and tail != 'dummy':
            styles[spot[tail]] = 'window'
        if k in ('append', 'insert'):
            styles[spot[cur]] = 'active'
        sub, hold = '', STEP
        if k == 'start':
            cap = "The sorted part starts empty. A dummy node sits in front of it, smaller than any value."
            sub = "With a dummy there's always a node before the gap, even when the new node belongs first."
            hold = KEY
        elif k == 'take':
            if tail == 'dummy':
                cap = f"Take {val(cur)}. Anything is bigger than the dummy, so it goes on the end."
            else:
                big = values[cur] >= values[tail]
                cap = (f"Take {val(cur)} and compare it with the tail, {val(tail)}. It's " +
                       ('at least as big, so it goes on the end.' if big else 'smaller, so walk from the front.'))
            sub = "The rest of the list is saved first, because linking this node will overwrite its next." if cur == 0 else ''
        elif k == 'append':
            cap = f"Hang {val(cur)} on the end. It's the new tail."
            hold = 1.0
        elif k == 'scan':
            stop = values[ahead] > values[cur]
            cap = (f"Start at the dummy and look one node ahead: {val(ahead)}. " +
                   (f"That's bigger than {val(cur)}, so stop." if stop else f"That's not bigger than {val(cur)}, so move on."))
            if notes is None and seen[key] == 1 and compared < 5:
                sub = "Looking one ahead matters: to insert before a node, you need the node in front of it."
                hold = KEY
        elif k == 'pass':
            stop = values[ahead] > values[cur]
            cap = (f"prev is on {val(prev)}. Next is {val(ahead)}, " +
                   (f"bigger than {val(cur)}, so stop." if stop else f"not bigger than {val(cur)}, so move on."))
            hold = 1.0
        elif k == 'insert':
            after = order[spot[cur] + 1]
            cap = f"Link {val(cur)} in: first {val(cur)} points at {val(after)}, then " + (
                   "the dummy" if prev == 'dummy' else val(prev) if val(prev) != val(cur) else f"the {val(prev)} in front of it") + \
                   (f" points at {val(cur)}." if val(prev) != val(cur) else " points at it.")
            if notes is None and seen.get(('hint',), 0) == 0:
                seen[('hint',)] = 1
                sub = "The other way round, the link to the rest of the sorted part would already be gone."
        elif k == 'stale':
            cap = f"All sorted, but look at the tail: {val(tail)} still points at {val(e['stale'])}, its neighbour from the original list."
            sub = "Follow that arrow and the list never ends."
            hold = KEY
        elif k == 'cut':
            cap = f"Cut the tail: {val(tail)} now points at nothing."
            if not any(x[0] == 'stale' for x in seen):
                sub = "It was last in the original list too, so nothing changes here. The code can't count on that."
        else:
            cap = "Return the node after the dummy: " + ', '.join(val(i) for i in order[1:]) + '.'
            sub = f"{compared} comparisons, and no new nodes apart from the dummy."
            hold = END
        note = (notes or {}).get((*key, seen[key]))
        if note:
            sub, hold = note, (END if k == 'done' else KEY)
        nxt = [i + 1 for i in range(len(order) - 1)] + [None]
        ptrs = {'tail': spot[tail]}
        if prev is not None:
            ptrs['prev'] = spot[prev]
        if k == 'stale':
            nxt[-1] = spot[e['stale']]
        ended = k in ('cut', 'done')
        views = [ListView([val(i) for i in order], nxt, styles, ptrs, null=ended,
                          title=None)]
        if not ended and k != 'stale':
            left = e['left']
            views.append(TextView([], title='Still to do'))
            if left:
                views.append(ListView([val(i) for i in left], None, {0: 'active'} if k in ('take', 'scan', 'pass') else {},
                                      {'cur': 0} if k in ('take', 'scan', 'pass') else {}, room=4))
            else:
                views.append(TextView(['(nothing left)']))
        rows = [('cur', val(cur) if cur is not None else ('not set yet' if k == 'start' else 'null'), 'active' if cur is not None else None),
                ('tail', val(tail)), ('prev', val(prev) if prev is not None else 'not in use'),
                ('tail.next', val(e['stale']), 'bad' if k == 'stale' else None)]
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Pointers', headers=('name', 'node')),
                 counters={'comparisons': compared}, legend=legend)
    return sc


def dummy_minus_one(values, null_check):
    """First attempt: the notebook's code with ListNode(-1) as the dummy."""
    dummy = ListNode(-1)
    tail, cur = dummy, linked(values)[0]
    try:
        while cur:
            nxt = cur.next
            if cur.val >= tail.val:
                tail.next = cur
                tail = cur
            else:
                prev = dummy
                while (prev.next or not null_check) and prev.next.val <= cur.val:
                    prev = prev.next
                cur.next = prev.next
                prev.next = cur
            cur = nxt
    except AttributeError:
        return 'crash'
    tail.next = None
    return read(dummy.next)


def file_by_value(values):
    """First attempt: put the nodes in a dictionary by value, then link them up in order."""
    by = {n.val: n for n in linked(values)}
    dummy = tail = ListNode()
    for v in sorted(by):
        tail.next = by[v]
        tail = tail.next
    tail.next = None
    return read(dummy.next)


def answer(values):
    e = trace(values)[-1]
    return [values[i] for i in e['sorted'][1:]]


def prove():
    """The first attempts pass both LeetCode samples and fail on the hard examples."""
    for v in (VALUES, [-1, 5, 3, 4, 0]):
        assert answer(v) == dummy_minus_one(v, False) == dummy_minus_one(v, True) == file_by_value(v) == sorted(v)
    assert answer(HARD1[0]) == [-5, -3, -3, 0, 2, 2]
    assert dummy_minus_one(HARD1[0], False) == 'crash' and dummy_minus_one(HARD1[0], True) == [-5, -3, 0, 2, 2]
    assert answer(HARD2[0]) == [1, 1, 2, 2, 2] and file_by_value(HARD2[0]) == [1, 2]


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1),
             "Values below minus 1. A dummy node holding -1 passes both LeetCode samples, then crashes on the first node "
             "here, or loses it if you've added a null check: [-5,-3,0,2,2]. The answer is [-5,-3,-3,0,2,2]."),
            (build(*HARD2),
             "Repeated values. Filing the nodes in a dictionary by value passes both LeetCode samples and returns just "
             "[1,2] here. The answer is [1,1,2,2,2].")]


def main():
    args = cli()
    sc = build(VALUES)
    finish(sc, 147, "Watch the last few frames: everything is sorted, but 4 still points at 2, and one line stops the "
                    "list from going round for ever.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
