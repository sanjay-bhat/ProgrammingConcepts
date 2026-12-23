#!/usr/bin/env python3
"""#237 Delete Node in a Linked List: the node can't be unlinked, because the one
before it is out of reach. So it takes over the next node's value, and the next
node is unlinked instead.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

HEAD, NODE = [4, 5, 1, 9], 5               # LeetCode example 1: answer [4, 1, 9]

# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) The given node is the head. Moving the pointer BEFORE copying gives [8, 8, 2, 6],
#    and moving it without copying removes the wrong node, [7, 8, 2, 6]. Answer [3, 8, 2, 6].
HARD_HEAD = [7, 3, 8, 2, 6]
# 2) Delete two neighbours, 3 and then 8, one call each. The first call moves the 8 into
#    another node, so the second call changes a node that has left the list: [7, 8, 2].
#    From right to left it works: [7, 2].
HARD_TWO = [7, 3, 8, 2]


class ListNode:
    def __init__(self, x):
        self.val = x
        self.next = None


class Solution:
    """The notebook's solution (comments dropped), to cross-check the traced run."""
    def deleteNode(self, node: ListNode) -> None:
        node.val = node.next.val
        node.next = node.next.next


def pointer_first(node):
    """First attempt: the same two lines, the other way round."""
    node.next = node.next.next
    node.val = node.next.val


def pointer_only(node):
    """First attempt: skip a node, and forget the value."""
    node.next = node.next.next


def make(values):
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes


def read(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def run(fn, values, targets):
    """Delete `targets` (values of the original list) in that order; what the list says after."""
    nodes = make(values)
    for t in targets:
        fn(nodes[values.index(t)])
    return read(nodes[0])


def trace(values, targets):
    events = []
    nodes = make(values)
    where = {id(x): i for i, x in enumerate(nodes)}

    def rec(kind, **kw):
        live, x = [], nodes[0]
        while x:
            live.append(where[id(x)])
            x = x.next
        events.append(dict(kind=kind, vals=[x.val for x in nodes], live=live, at=where[id(node)],
                           nxt=[where[id(x.next)] if x.next else None for x in nodes], **kw))

    for call, target in enumerate(targets, 1):
        node = nodes[values.index(target)]
        rec('given', call=call, target=target)
        if call == 1:
            rec('stuck', call=call, target=target)
        # ---- the notebook's solution, with rec() calls added ----
        node.val = node.next.val
        rec('copy', call=call, target=target)
        gone = where[id(node.next)]                     # display only
        node.next = node.next.next
        rec('skip', call=call, target=target, gone=gone)
    rec('done', call=len(targets), target=target)
    assert read(nodes[0]) == run(Solution().deleteNode, values, targets)
    return events


def build(runs, subtitle, notes=None):
    """runs: [(values, targets, label)], played one after the other."""
    notes = notes or {}
    sc = Scene('#237 Delete Node: copy the next value, skip the next node', subtitle)
    legend = [(ACTIVE, 'the node you are given'), (style('good')[1], 'took over a value'),
              (style('muted')[1], 'no longer in the list')]
    for r, (values, targets, label) in enumerate(runs, 1):
        for e in trace(values, targets):
            k, at = e['kind'], e['at']
            n = len(values)
            out = [i for i in range(n) if i not in e['live']]
            styles = {i: 'muted' for i in out}
            for i, v in enumerate(e['vals']):
                if v != values[i] and i not in out:
                    styles[i] = 'good'
            if k in ('given', 'stuck'):
                styles[at] = 'active'
            if k == 'copy':
                styles[at] = 'active' if at in out else 'good'
                styles[at + 1] = 'window'
            if k == 'stuck' and at > 0:
                styles[at - 1] = 'bad'
            says = [e['vals'][i] for i in e['live']]
            cap, sub, hold = words(e, says, values)
            key = (r, k, e['call'])
            if key in notes:
                note = notes[key]
                (cap, sub) = note if isinstance(note, tuple) else (cap, note)
                hold = END if k == 'done' else KEY
            row = [ListView(e['vals'], e['nxt'], styles, {'head': 0, 'node': None if k == 'done' else at}
                            if k != 'done' else {'head': 0}, cut=out, room=56),
                   ListView(says, styles={i: 'good' for i in range(len(says))} if k == 'done' else {},
                            title='reads', room=6)]
            node_row = [('node.val', e['vals'][at], 'active'),
                        ('node.next', 'null' if e['nxt'][at] is None else f"the {e['vals'][e['nxt'][at]]}")]
            rows = ([('call', f"{e['call']} of {len(targets)}")] if len(targets) > 1 else []) + [
                ('delete', e['target'])] + ([] if k == 'done' else node_row) + [
                ('list reads', ' '.join(map(str, says)), 'good' if k == 'done' else None)]
            sc.frame(row, cap, sub, hold, side=MapView(rows, label, headers=('', '')), legend=legend)
    return sc


def words(e, says, values):
    k, at, vals = e['kind'], e['at'], e['vals']
    if k == 'given':
        return (f"You get one pointer, to the node with the {vals[at]}. Make the list read as if it weren't there.",
                "You don't get the head, and pointers only go forwards.", STEP * 1.5)
    if k == 'stuck':
        if at == 0:
            return ("Nothing comes before this node. It's the head, and the caller holds on to it.",
                    "So this node has to stay. What can change is the value in it.", KEY)
        return (f"To unlink it, the {vals[at - 1]} before it would have to point past it. You can't reach that one.",
                "So this node has to stay. What can change is the value in it.", KEY)
    if k == 'copy':
        return (f"Copy the next value, {vals[at]}, into this node.",
                f"Now the {vals[at]} is there twice, and the second one is right in front of you.", KEY)
    if k == 'skip':
        to = 'null' if e['nxt'][at] is None else f"the {vals[e['nxt'][at]]}"
        return (f"Point this node at {to}, past the second {vals[at]}.",
                "This one you can unlink, because you're standing right before it.", STEP * 1.5)
    return (f"From the head, the list reads {', '.join(map(str, says))}.",
            "Two assignments. It would be the same in a list of a thousand.", END)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    good = Solution().deleteNode
    assert run(good, HEAD, [5]) == [4, 1, 9] and run(good, HEAD, [1]) == [4, 5, 9]
    assert run(good, HARD_HEAD, [7]) == [3, 8, 2, 6]
    assert run(pointer_first, HARD_HEAD, [7]) == [8, 8, 2, 6] and run(pointer_only, HARD_HEAD, [7]) == [7, 8, 2, 6]
    assert run(good, HARD_TWO, [3, 8]) == [7, 8, 2] and run(good, HARD_TWO, [8, 3]) == [7, 2]
    head = build([(HARD_HEAD, [7], 'State')], 'head = [7, 3, 8, 2, 6], node = 7, which is the head. The answer is [3, 8, 2, 6].', {
        (1, 'copy', 1): "Copy first. If the pointer had moved first, the next value would be 8, and the 3 would be lost.",
        (1, 'done', 1): "Pointer first gives 8, 8, 2, 6. Pointer only gives 7, 8, 2, 6. And the head needed no special case.",
    })
    two = build([(HARD_TWO, [3, 8], 'Left to right'), (HARD_TWO, [8, 3], 'Right to left')],
                'A follow-up: delete 3 and 8 from [7, 3, 8, 2], one call for each node. It should end as [7, 2].', {
        (1, 'skip', 1): ("Point this node at the 2, past the second 8.",
                         "The node that left the list is the original 8, and that's the node the next call will get."),
        (1, 'given', 2): ("The second call gets the original 8. It isn't in the list any more.",
                          "The 8 you can still read is in the other node."),
        (1, 'copy', 2): ("Copy the 2 into it. That changes a node nobody can reach from the head.", ""),
        (1, 'skip', 2): ("Point it at null. The list itself hasn't changed at all.", ""),
        (1, 'done', 2): ("The list reads 7, 8, 2. The 8 is still there, and nothing crashed.",
                         "Each call did its job. The mistake is the order of the calls."),
        (2, 'given', 1): ("The same list again, and this time the 8 goes first.",
                          "Deleting from right to left never touches a node that's still waiting."),
        (2, 'done', 2): ("Now the list reads 7, 2, as it should.",
                         "The node that disappears is always the neighbour on the right, so do the right one first."),
    })
    return [
        (head, "Deleting the head, without being told that it's the head. The same two lines the other way round give "
               "8, 8, 2, 6, and skipping without copying gives 7, 8, 2, 6; the answer is 3, 8, 2, 6."),
        (two, "An interviewer's follow-up: two neighbours to delete, one call each. From left to right the second call gets "
              "a node that has already left the list, and 7, 8, 2 remains. From right to left it's 7, 2."),
    ]


def main():
    args = cli()
    sc = build([(HEAD, [NODE], 'State')], 'head = [4, 5, 1, 9], node = 5. You are given only the node, not the head.')
    finish(sc, 237, "Watch the 5 turn into a 1: the node itself stays, and the one that leaves the list is its neighbour.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
