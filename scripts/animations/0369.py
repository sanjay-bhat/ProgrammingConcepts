#!/usr/bin/env python3
"""#369 Plus One Linked List: the last digit that isn't a 9 goes up, and the 9s behind it turn into 0.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. LeetCode's examples don't have a 9 in them, so the main
example is a different one.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [1, 2, 9, 9]
SAMPLES = [([1, 2, 3], [1, 2, 4]), ([0], [1])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, position; the extra node is 0), and hold the frame.
HARD_FIRST = [8, 9, 3, 9, 9]                                    # 1) stopping at the first 9
NOTES_FIRST = {
    ('nine', 2): "If you stop here and raise the 8, you get 90000.",
    ('keep', 3): "The search went on, and that paid off. The 9 in front of the 3 isn't part of the group at the end.",
    ('add', 3): "The carry ends here. The 8 and the first 9 never notice anything.",
}
HARD_ALL = [9, 9, 9, 9]                                         # 2) no extra node
NOTES_ALL = {
    ('nine', 4): "We've reached the end, and last still points to the extra 0.",
    ('add', 0): "Without the extra node, there would be nothing to raise. Raising the first 9 gives 10, 0, 0, 0, and 10 isn't a digit.",
    ('done', 0): "The number has one more digit than before, and the node for it was there all the time.",
}


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def make(a):
    head = None
    for v in reversed(a):
        head = ListNode(v, head)
    return head


def values(node):
    out = []
    while node:
        out.append(node.val)
        node = node.next
    return out


def plus_one(a):
    """The certain answer, with Python's integers of any length."""
    return [int(c) for c in str(int(''.join(map(str, a))) + 1)]


def first_nine(a):
    """First attempt 1: raise the digit before the first 9, and set the rest to 0."""
    a = [0] + a
    at = a.index(9) if 9 in a else len(a)
    a = a[:at - 1] + [a[at - 1] + 1] + [0] * (len(a) - at)
    return a if a[0] else a[1:]


def no_extra(a):
    """First attempt 2: `last` starts at the head, and there's no node in front."""
    last = max((i for i, v in enumerate(a) if v != 9), default=0)
    return a[:last] + [a[last] + 1] + [0] * (len(a) - last - 1)


def trace(a):
    events = []
    chain, place = [], {}                                       # display only: the nodes and their positions

    def rec(kind, node, last, **kw):
        events.append(dict(kind=kind, node=place.get(id(node)), last=place.get(id(last)),
                           vals=[n.val for n in chain], **kw))

    def learn(node):
        while node:
            place[id(node)] = len(chain)
            chain.append(node)
            node = node.next

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def plusOne(self, head):
            extra = ListNode(0, head)
            learn(extra)
            rec('extra', None, None)
            last = extra
            node = head
            rec('start', node, last)
            while node:
                if node.val != 9:
                    last = node
                    rec('keep', node, last)
                else:                                           # display only
                    rec('nine', node, last)
                node = node.next
            last.val += 1
            rec('add', None, last)
            node = last.next
            while node:
                node.val = 0
                rec('zero', node, last)
                node = node.next
            rec('done', None, last)
            return extra if extra.val == 1 else head

    assert values(Solution().plusOne(make(a))) == plus_one(a)
    return events


def words(e, notes, seen):
    k, at = e['kind'], e['node'] if e['node'] is not None else e['last']
    note = notes.get((k, at), '')
    new = k not in seen
    seen.add(k)
    v = e['vals'][at] if at is not None else None
    if k == 'extra':
        return "Put an extra node with a 0 in front of the list.", "It isn't a 9, so there will always be a digit that can go up.", KEY
    if k == 'start':
        return "Start at the first digit. The pointer called last waits on the extra node.", "It will always stand on the last digit so far that isn't a 9.", STEP
    if k == 'keep':
        return f"{v} isn't a 9, so last moves here.", note or ("A carry from the right would stop at this digit." if new else ""), KEY if note else STEP
    if k == 'nine':
        return f"This is a 9. A carry would run through it, so last stays on the {e['vals'][e['last']]}.", note, KEY if note or new else STEP
    if k == 'add':
        return f"The walk is over. The digit under last goes up by one, to {v}.", note or "It was at most 8, so it can't turn into a 10.", KEY
    if k == 'zero':
        return "The 9 behind it turns into a 0.", "Every digit behind last is a 9. If one of them weren't, last would be there." if new else "", STEP
    out = [x for x in e['vals']]
    out = out if out[0] else out[1:]
    first = "The extra node is a 1 now, so it's part of the answer." if e['vals'][0] else "The extra node is still 0, so we return the list without it."
    return f"{first} The answer is {', '.join(map(str, out))}.", note or "One walk to the end, and a short one over the 9s.", END


def build(a, subtitle, notes=None):
    sc = Scene('#369 Plus One Linked List: where does the carry stop?', subtitle, height=440)
    legend = [(ACTIVE, 'this digit'), (style('window')[1], 'last digit that isn\'t a 9'), (style('good')[1], 'changed'), (style('muted')[1], 'extra node')]
    seen, changed = set(), set()
    for e in trace(a):
        k = e['kind']
        cap, sub, hold = words(e, notes or {}, seen)
        if k == 'add':
            changed.add(e['last'])
        elif k == 'zero':
            changed.add(e['node'])
        looks = {0: 'muted', **{i: 'good' for i in changed}}
        if e['last'] is not None and e['last'] not in changed:
            looks[e['last']] = 'window'
        if e['node'] is not None and k != 'zero':
            looks[e['node']] = 'active'
        if k == 'extra':
            looks[0] = 'active'
        ptr = {}
        if e['last'] is not None and k != 'done':
            ptr['last'] = e['last']
        if e['node'] is not None:
            ptr['node'] = e['node']
        sc.frame([ListView(e['vals'], styles=looks, pointers=ptr, room=20)], cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:
        assert first_nine(a) == no_extra(a) == plus_one(a) == want
    assert plus_one(HARD_FIRST) == [8, 9, 4, 0, 0] and first_nine(HARD_FIRST) == [9, 0, 0, 0, 0]
    assert plus_one(HARD_ALL) == [1, 0, 0, 0, 0] and no_extra(HARD_ALL) == [10, 0, 0, 0]
    return [
        (build(HARD_FIRST, 'Hard example: 89399. There\'s a 9 in the middle, too.', NOTES_FIRST),
         "It's tempting to stop at the first 9 and raise the digit in front of it. That works for a number like 1299. But here, it raises "
         "the 8 and gives 90000. The answer is 89400."),
        (build(HARD_ALL, 'Hard example: 9999. No digit can go up.', NOTES_ALL),
         "Neither of LeetCode's examples has a 9. Here there's nothing else, so without the extra node in front, the first 9 would become "
         "a 10. The answer needs one more digit: 10000."),
    ]


def main():
    args = cli()
    sc = build(MAIN, '1299 + 1. The arrows only go to the right.')
    finish(sc, 369, "Watch last: it stays on the 2 while we walk over the 9s, and that's exactly where the carry stops.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
