#!/usr/bin/env python3
"""#328 Odd Even Linked List: every arrow skips its neighbour, and the list comes apart like a zip.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Every frame is drawn from the real `next` pointers.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3, 4, 5]                                           # LeetCode example 1
SAMPLES = [(MAIN, [1, 3, 5, 2, 4]), ([2, 1, 3, 5, 6, 4, 7], [2, 3, 6, 7, 1, 5, 4])]

# The hard example (interactive page only): an even length, and values that disagree with their
# places. `while odd.next` passes both of LeetCode's examples and crashes here. Sorting by value
# gives another order. Notes are keyed by (kind of step, how many of that kind) and hold the frame.
HARD = [2, 4, 6, 1, 3, 5]
HARD_NOTES = {
    ('start', 1): "Six nodes, an even length. And the first one holds a 2, but it's the first, so its place is odd.",
    ('odd', 1): "The 6 is an even number in an odd place, the third one. Only the place counts.",
    ('even', 2): "The 5 is the last node of the list, and it belongs to the even chain. So there's no odd node left.",
    ('stop', 1): "The 3 still points at the 5. A loop that only asks if odd has a next node would go on here, and crash.",
    ('done', 1): "With the odd values in front, you'd get 1, 3, 5, 2, 4, 6. That's a different question.",
}


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def linked(values):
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


def by_place(values):
    """The slow, certain answer: an array, first the odd places, then the even ones."""
    return values[0::2] + values[1::2]


def while_odd_next(values):
    """First attempt 1: ask if `odd` has a next node, not if there's another odd node."""
    head = linked(values)[0]
    odd, even = head, head.next
    even_head = even
    while odd.next:
        odd.next = even.next
        odd = odd.next
        even.next = odd.next
        even = even.next
    odd.next = even_head
    return read(head)


def by_value(values):
    """First attempt 2: odd numbers first, then even numbers."""
    return [v for v in values if v % 2] + [v for v in values if v % 2 == 0]


def trace(values):
    nodes = linked(values)
    ids = {id(n): i for i, n in enumerate(nodes)}
    events = []

    def rec(kind, odd, even):
        events.append(dict(kind=kind, nxt=[ids[id(n.next)] if n.next else None for n in nodes],
                           odd=ids[id(odd)], even=ids[id(even)] if even else None))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def oddEvenList(self, head: ListNode | None) -> ListNode | None:
            if not head:
                return head

            odd = head
            even = head.next
            rec('start', odd, even)
            even_head = even
            rec('save', odd, even)

            while even and even.next:
                odd.next = even.next
                rec('odd', odd, even)
                odd = odd.next
                rec('step odd', odd, even)
                even.next = odd.next
                rec('even', odd, even)
                even = even.next
                rec('step even', odd, even)

            rec('stop', odd, even)
            odd.next = even_head
            rec('join', odd, even)
            try:                                                 # so the last step is tied to the return line
                return head
            finally:
                rec('done', odd, even)

    assert read(Solution().oddEvenList(nodes[0])) == by_place(values)
    return events


def walk(nxt, i):
    out = []
    while i is not None:
        out.append(i)
        i = nxt[i]
    return out


def words(e, V, count, note):
    kind, nxt, odd, even = e['kind'], e['nxt'], e['odd'], e['even']
    target = lambda i: 'null' if nxt[i] is None else V[nxt[i]]
    hold = KEY if note or count == 1 else STEP
    if kind == 'start':
        return ("The nodes take turns: odd place, even place, odd place, and so on.",
                note or "So every node can find the next one of its own kind by looking past its neighbour.", KEY)
    if kind == 'save':
        return (f"Remember the first even node, the {V[1]}, as even_head.", note or "In a moment, no other arrow will lead to it.", KEY)
    if kind == 'odd':
        return (f"The {V[odd]} skips the {V[even]}, and points at the {target(odd)}.",
                note or ("That's the arrow of the even node, copied. The next odd node is always right behind it." if count == 1 else ''), hold)
    if kind == 'step odd':
        return f"Move odd to the {V[odd]}. It's the new end of the odd chain.", note, KEY if note else 1.4
    if kind == 'even':
        if nxt[even] is None:
            return f"The {V[even]} takes over the arrow of the {V[odd]}, which is null. The even chain ends here.", note, KEY
        return (f"Now the {V[even]} skips the {V[odd]}, and points at the {target(even)}.",
                note or ("It takes the arrow of the new odd node. That's why odd had to move first." if count == 1 else ''), hold)
    if kind == 'step even':
        if even is None:
            return "Move even along, too. It's null now, because there's no even node left.", note, STEP
        return f"Move even to the {V[even]}. It's the new end of the even chain.", note, KEY if note else 1.4
    if kind == 'stop':
        why = "even is null" if even is None else f"nothing comes behind the {V[even]}"
        return f"Is there another odd node? No, because {why}. So the loop stops.", note or "We have two complete chains now.", KEY
    if kind == 'join':
        return f"The last odd node, the {V[odd]}, now points at even_head, the {V[1]}.", note or "Without the saved start, we couldn't get back to the even chain.", KEY
    return (f"Done: {', '.join(str(V[i]) for i in walk(nxt, 0))}.", note or "One pass, four pointers, and no node was copied.", END)


def build(values, subtitle, notes=None):
    sc = Scene('#328 Odd Even Linked List: skip your neighbour', subtitle, side_width=230, height=590)
    notes, counts = notes or {}, {}
    n = len(values)
    legend = [(style('window')[1], 'odd place'), (style('gold')[1], 'even place'), (ACTIVE, 'arrow just changed')]
    for e in trace(values):
        kind, nxt = e['kind'], e['nxt']
        counts[kind] = counts.get(kind, 0) + 1
        styles = {i: 'gold' if i % 2 else 'window' for i in range(n)}
        changed = {'odd': e['odd'], 'even': e['even'], 'join': e['odd']}.get(kind)
        if changed is not None:
            styles[changed] = 'active'
        ptrs = {'odd': e['odd'], 'even': e['even']}
        if kind == 'done':
            ptrs = {}
        views = [ListView(values, nxt, styles, ptrs, room=60)]
        if kind in ('join', 'done'):
            order = walk(nxt, 0)
            views += [TextView([], title='The same nodes, in the order of the arrows'),
                      ListView([values[i] for i in order], None, {k: 'gold' if i % 2 else 'window' for k, i in enumerate(order)}, room=8)]
        else:
            chain = lambda last, start: ' -> '.join(str(values[i]) for i in range(start, last + 1, 2))
            last_even = e['even'] if e['even'] is not None else n - 1 - (n % 2)
            views.append(TextView([f"odd:   {chain(e['odd'], 0)}", f"even:  {chain(last_even, 1)}"], title='The two chains so far', size=17))
        rows = [('odd', values[e['odd']], 'window'), ('even', 'null' if e['even'] is None else values[e['even']], 'gold')]
        if kind != 'start':
            rows.append(('even_head', values[1], 'gold'))
        cap, sub, hold = words(e, values, counts[kind], notes.get((kind, counts[kind]), ''))
        sc.frame(views, cap, sub, hold, legend=legend, side=MapView([(k, str(v), s) for k, v, s in rows], 'Pointers', headers=('name', 'node')))
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for values, want in SAMPLES:                                 # the first attempt passes both of LeetCode's examples
        assert by_place(values) == while_odd_next(values) == want
    assert by_value(MAIN) == by_place(MAIN)                      # and so does the second one, for the first example
    assert by_place(HARD) == [2, 6, 3, 4, 1, 5] and by_value(HARD) == [1, 3, 5, 2, 4, 6]
    try:
        while_odd_next(HARD)
        raise SystemExit('it should have crashed')
    except AttributeError:
        pass
    return (build(HARD, 'Hard example: head = [2,4,6,1,3,5]. An even length, and misleading values. Answer: [2,6,3,4,1,5].', HARD_NOTES),
            "Loop while odd has a next node, and both of LeetCode's examples pass, because both have an odd length. Here, there are six nodes, and that loop "
            "crashes. The values are a trap as well: put the odd numbers first, and you'd get 1, 3, 5, 2, 4, 6. The right answer is 2, 6, 3, 4, 1, 5.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: head = [1,2,3,4,5]')
    finish(sc, 328, "Watch the 1 skip the 2. From then on, no arrow leads to the 2 any more, so it's good that we saved it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
