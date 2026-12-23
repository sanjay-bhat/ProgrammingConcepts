#!/usr/bin/env python3
"""#92 Reverse Linked List II: keep moving the node after curr to the front of the stretch.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The dummy node is drawn as 'D'. The
top row keeps every node in its original place so you can see the arrows
change; the bottom row is the list as you'd read it from D at that moment.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

VALUES, LEFT, RIGHT = [1, 2, 3, 4, 5], 2, 4          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, move number)
# and replace that frame's second caption line (held as a KEY moment).
# 1) The stretch starts at the head. Returning head instead of dummy.next
#    passes both samples, then loses two nodes here: [6, 4].
HARD1 = ([6, 2, 9, 4], 1, 3)
HARD1_NOTES = {
    ('start', 0): "left = 1, so there's no real node before the stretch. D is the only reason this case isn't special.",
    ('curr', 0): "Zero steps: prev stays on D. curr is the head itself, and it's about to stop being first.",
    ('link', 1): "D now points at 2. The old head, 6, is already second.",
    ('link', 2): "9 is first now. The variable head still points at 6, near the end of the list.",
    ('done', 2): "Return D.next. `return head` starts reading at 6 and gives [6, 4]: 9 and 2 are lost.",
}
# 2) Positions aren't values. Walking until "the next node's value is left"
#    passes both samples (their values match their positions), then starts at
#    the wrong node here and returns [8, 6, 3, 1, 5].
HARD2 = ([3, 6, 8, 1, 5], 3, 5)
HARD2_NOTES = {
    ('start', 0): "left = 3 means the THIRD node, which holds 8. The node holding the value 3 is a decoy.",
    ('curr', 0): "Two steps from D, counted, without looking at a single value. Searching for the value 3 stops at the head.",
    ('link', 2): "The stretch ran to the end of the list, so 8 now points at null. No special case needed.",
    ('done', 2): "Searching for the value 3 would have reversed 3 6 8 instead: [8, 6, 3, 1, 5].",
}


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def make(values):
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes


def read(node):
    out = []
    while node:
        out.append(node.val)
        node = node.next
    return out


def move_to_front(prev, times):
    """The solution's loop, shared by both first attempts (they go wrong elsewhere)."""
    curr = prev.next
    for _ in range(times):
        nxt = curr.next
        curr.next = nxt.next
        nxt.next = prev.next
        prev.next = nxt


def returns_head(head, left, right):
    """First attempt 1: the right moves, then `return head`."""
    prev = ListNode(0, head)
    for _ in range(left - 1):
        prev = prev.next
    move_to_front(prev, right - left)
    return head


def finds_by_value(head, left, right):
    """First attempt 2: treat left as a value to look for."""
    if left == right:
        return head
    dummy = prev = ListNode(0, head)
    while prev.next.val != left:
        prev = prev.next
    move_to_front(prev, right - left)
    return dummy.next


def trace(values, left, right):
    nodes = make(values)
    everything, events = [], []
    st = {'move': 0}

    def rec(kind, **ptrs):
        ids = {id(x): i for i, x in enumerate(everything)}
        events.append(dict(kind=kind, move=st['move'],
                           nxt=[ids[id(x.next)] if x.next else None for x in everything],
                           ptrs={n: ids[id(v)] for n, v in ptrs.items()}))

    # ---- the notebook's solution, with rec() calls added ----
    def reverseBetween(head, left, right):
        dummy = ListNode(0, head)
        everything[:] = [dummy] + nodes
        prev = dummy
        rec('start', prev=prev)
        for _ in range(left - 1):
            prev = prev.next
            rec('walk', prev=prev)
        curr = prev.next
        rec('curr', prev=prev, curr=curr)
        for _ in range(right - left):
            st['move'] += 1
            nxt = curr.next
            rec('grab', prev=prev, curr=curr, nxt=nxt)
            curr.next = nxt.next
            rec('unhook', prev=prev, curr=curr, nxt=nxt)
            nxt.next = prev.next
            rec('point', prev=prev, curr=curr, nxt=nxt)
            prev.next = nxt
            rec('link', prev=prev, curr=curr, nxt=nxt)
        rec('done')
        events[-1]['ans'] = read(dummy.next)
        return dummy.next

    reverseBetween(nodes[0], left, right)
    return events


def words(e, values, left, right, notes=None):
    cap, sub, hold = _words(e, values, left, right)
    if notes is not None:
        if (e['kind'], e['move']) in notes:
            return cap, notes[(e['kind'], e['move'])], (END if e['kind'] == 'done' else KEY)
        if hold == KEY and e['kind'] != 'point':
            hold = STEP
    return cap, sub, hold


def order(e):
    """Node indices in the order you'd read them from D right now."""
    out, i = [], e['nxt'][0]
    while i is not None:
        out.append(i)
        i = e['nxt'][i]
    return out


def _words(e, values, left, right):
    k, p, moves = e['kind'], e['ptrs'], right - left
    lab = lambda i: 'D' if i == 0 else ('null' if i is None else str(values[i - 1]))
    if k == 'start':
        return (f"Turn around positions {left} to {right}. D is a dummy node placed before the head.",
                "It gives every position a node before it, even position 1. prev starts on it.", STEP)
    if k == 'walk':
        return (f"prev steps to {lab(p['prev'])}.", f"It should stop just BEFORE position {left}, and it takes {left - 1} "
                f"step{'s' if left > 2 else ''} to get there.", STEP)
    if k == 'curr':
        return (f"curr is {lab(p['curr'])}, the first node of the stretch. Neither pointer moves again.",
                f"The other {moves} nodes get put in front of it one at a time, so it ends up last.", KEY)
    pr, cu, nx = lab(p.get('prev')), lab(p.get('curr')), lab(p.get('nxt'))
    if k == 'grab':
        return (f"Move {e['move']} of {moves}: nxt is {nx}, the node right after curr.",
                "This is the one we'll put at the front of the stretch.", STEP)
    if k == 'unhook':
        return (f"curr.next = {lab(e['nxt'][p['curr']])}: {cu} now skips over {nx}.",
                f"{nx} is out of the list for a moment. Only the nxt pointer still holds on to it.", STEP)
    if k == 'point':
        front = lab(e['nxt'][p['nxt']])
        if front == cu:
            return (f"nxt.next = prev.next: point {nx} at {front}, the front of the stretch right now.",
                    f"The front happens to be curr this time. It won't be on the next move.", STEP)
        return (f"nxt.next = prev.next: point {nx} at {front}, the front of the stretch NOW, not at curr.",
                f"Pointing it at {cu} instead would leave nothing pointing at {front}, and {front} would be lost.", KEY)
    if k == 'link':
        return (f"prev.next = {nx}: {nx} is the new front of the stretch.",
                "The list is one unbroken chain again, so there's nothing to stitch up later.", STEP)
    out = ' '.join(lab(i) for i in order(e))
    return (f"{moves} moves for {moves + 1} nodes, and we're done: {out}.",
            "Return D.next, not head. Every step was one pointer change, so it's O(n) time and O(1) space.", END)


def build(values, left, right, notes=None):
    sc = Scene('#92 Reverse Linked List II: move the next node to the front',
               f'head = {values}, left = {left}, right = {right}. Blue nodes are the stretch being turned around.')
    legend = [(style('window')[1], 'the stretch'), (style('active')[1], 'being moved'), (style('muted')[1], 'dummy')]
    for e in trace(values, left, right):
        k, p = e['kind'], e['ptrs']
        styles = {0: 'muted', **{i: 'window' for i in range(left, right + 1)}}
        if k in ('grab', 'unhook', 'point', 'link'):
            styles[p['nxt']] = 'active'
        if k == 'done':
            styles.update({i: 'good' for i in range(left, right + 1)})
        lab = lambda i: 'D' if i == 0 else ('null' if i is None else str(values[i - 1]))
        now = [0] + order(e)
        top = ListView(['D'] + values, e['nxt'], styles, dict(p), room=60)
        bottom = ListView([lab(i) for i in now], styles={j: styles.get(i, 'plain') for j, i in enumerate(now)}, room=10)
        rows = [(n, lab(v)) for n, v in p.items()]
        if k in ('unhook', 'point'):
            rows.append(('not in the list', lab(p['nxt']), 'active'))
        cap, sub, hold = words(e, values, left, right, notes)
        sc.frame([top, TextView([], title='The list right now, read from D'), bottom], cap, sub, hold,
                 side=MapView(rows, 'Pointers', headers=('name', 'on'), empty='(finished)'),
                 counters={'moves': f"{e['move']}/{right - left}"}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (vals, l, r), wrong, right, bad in ((HARD1, returns_head, [9, 2, 6, 4], [6, 4]),
                                            (HARD2, finds_by_value, [3, 6, 5, 1, 8], [8, 6, 3, 1, 5])):
        assert trace(vals, l, r)[-1]['ans'] == right
        assert read(wrong(make(vals)[0], l, r)) == bad
        assert read(wrong(make([1, 2, 3, 4, 5])[0], 2, 4)) == [1, 4, 3, 2, 5]      # both samples pass
        assert read(wrong(make([5])[0], 1, 1)) == [5]
    return [(build(*HARD1, HARD1_NOTES),
             "The stretch starts at the head, so the first node of the answer is a different node. "
             "`return head` passes both samples and gives [6, 4] here; the answer is [9, 2, 6, 4]."),
            (build(*HARD2, HARD2_NOTES),
             "The values don't match the positions, and one of them equals left. Look for the value 3 and you "
             "reverse the wrong stretch; count three positions and you get [3, 6, 5, 1, 8].")]


def main():
    args = cli()
    sc = build(VALUES, LEFT, RIGHT)
    finish(sc, 92, "Watch the second move: 4 has to point at 3, the front of the stretch at that moment. "
                   "Pointing it at 2, where curr is, would drop 3 from the list.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
