#!/usr/bin/env python3
"""#148 Sort List: cut the list in half, sort each half, merge the sorted halves.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Chains are read off the real `next`
pointers.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

VALUES = [4, 2, 1, 3]                            # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, values involved) and
# replace that frame's second caption line (held as a KEY moment).
# 1) Repeated values. A merge that moves both lists forward on a tie passes all three LeetCode
#    samples (no value repeats there) and throws nodes away here: [1, 2, 3].
HARD1 = ([3, 1, 3, 2, 1, 3], {
    ('split', (3, 1, 3, 2, 1, 3)): "Six nodes go in. Count them again at the end: that's the check that catches this mistake.",
    ('tie', (3,), (3,)): "A tie. Take the left 3 and leave the right one where it is. Moving both forward would drop a node.",
    ('tie', (1, 3, 3), (1, 2, 3)): "Another tie. The left 1 goes now and the right 1 goes in the next round.",
    ('tie', (3, 3), (3,)): "Two 3s on the left and one on the right. All three have to come out.",
    ('done',): "Moving both lists forward on a tie would return 1, 2, 3 and lose half the nodes.",
})
# 2) Already sorted. Quicksort with the first node as the divider passes all three LeetCode
#    samples, but here one side is always empty: 28 comparisons against 12, and at 1,000 sorted
#    nodes it runs past Python's recursion limit.
HARD2 = ([1, 2, 3, 4, 5, 6, 7, 8], {
    ('split', (1, 2, 3, 4, 5, 6, 7, 8)): "It's sorted already. Merge sort doesn't notice, and halves it like any other list.",
    ('split', (1, 2, 3, 4)): "Quicksort using the first node as the divider would have 1 on its own here and seven nodes still to split.",
    ('rest', (3, 4)): "The left side ran out first, so 3 and 4 are attached in one go, with no more comparing.",
    ('rest', (5, 6, 7, 8)): "Four comparisons joined eight nodes. A sorted list is close to the best case for merging.",
    ('done',): "12 comparisons, four levels deep. Quicksort dividing on the first node needs 28, and crashes on 1,000 sorted nodes.",
})


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def linked(values):
    dummy = cur = ListNode()
    for v in values:
        cur.next = ListNode(v)
        cur = cur.next
    return dummy.next


def read(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def trace(values):
    events, stack, st = [], [], {'compared': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, stack=[dict(f) for f in stack], compared=st['compared'], **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def sortList(self, head: 'Optional[ListNode]') -> 'Optional[ListNode]':
            whole = read(head)                                   # recorder only
            stack.append(dict(list=whole, left=None))            # recorder only
            if not head or not head.next:
                rec('base', list=whole)
                stack.pop()                                      # recorder only
                return head
            slow, fast = head, head.next
            s, f = 0, 1                                          # recorder only: positions
            rec('find', list=whole, slow=s, fast=f)
            while fast and fast.next:
                slow = slow.next
                fast = fast.next.next
                s, f = s + 1, f + 2
                rec('walk', list=whole, slow=s, fast=f)
            mid = slow.next
            slow.next = None
            rec('split', list=whole, a=read(head), b=read(mid))
            left = self.sortList(head)
            stack[-1]['left'] = read(left)                       # recorder only
            right = self.sortList(mid)
            try:
                return self._merge(left, right)
            finally:                                             # recorder only
                stack.pop()
                if not stack:
                    rec('done', out=events[-1]['out'])

        def _merge(self, l1, l2):
            dummy = cur = ListNode(0)
            out = []                                             # recorder only
            rec('merge', a=read(l1), b=read(l2), out=[])
            while l1 and l2:
                before = (read(l1), read(l2))
                st['compared'] += 1
                if l1.val <= l2.val:
                    cur.next, l1 = l1, l1.next
                    out.append(before[0][0])
                    rec('pick', a=read(l1), b=read(l2), out=out[:], was=before, side='left')
                else:
                    cur.next, l2 = l2, l2.next
                    out.append(before[1][0])
                    rec('pick', a=read(l1), b=read(l2), out=out[:], was=before, side='right')
                cur = cur.next
            cur.next = l1 or l2
            rest = read(cur.next)
            rec('rest', a=[], b=[], out=out + rest, rest=rest, side='left' if l1 else 'right')
            return dummy.next

    answer = read(Solution().sortList(linked(values)))
    if len(values) < 2:
        rec('done', out=answer)
    assert events[-1]['out'] == answer
    return events


def words(vals):
    return ', '.join(map(str, vals))


def build(values, notes=None):
    sc = Scene('#148 Sort List: cut in half, sort each half, merge', f'head = {values}')
    legend = [(style('window')[1], 'left half'), (style('gold')[1], 'right half'), (style('good')[1], 'merged, in order')]
    evs = trace(values)
    finals = [i for i, e in enumerate(evs) if e['kind'] == 'merge'][-1:]
    for n, e in enumerate(evs):
        k = e['kind']
        final = bool(finals) and n >= finals[0]
        sub, hold, key = '', STEP, (k,)
        chain = lambda vals, st, ptrs=None, title=None: ListView(
            [str(v) for v in vals], None, {i: st for i in range(len(vals))}, ptrs or {}, room=4, title=title, null=len(vals) < 8)
        if k == 'base':
            v = e['list'][0] if e['list'] else None
            views = [TextView([], title='One node on its own'), chain(e['list'], 'good')]
            cap = f"A single node, {v}, is already sorted. Hand it straight back."
            hold = 0.8
        elif k in ('find', 'walk'):
            vals, s, f = e['list'], e['slow'], e['fast']
            stop = f >= len(vals) - 1
            views = [TextView([], title='Find the middle'),
                     chain(vals, 'plain', {'slow': s, 'fast': f if f < len(vals) else None})]
            cap = (f"Find the middle: slow starts on {vals[s]}, fast one node ahead on {vals[f]}." if k == 'find'
                   else f"slow moves one node, to {vals[s]}. fast moves two" + (
                       f", to {vals[f]}." if f < len(vals) else " and runs off the end."))
            if k == 'find' and stop:
                sub = "fast can't move two more nodes, so slow stays on the first one."
            elif stop:
                sub = "fast can't go any further, so slow marks the end of the first half."
            elif k == 'find' and len(e['stack']) == 1:
                sub = "fast moves twice as fast, so when it runs out, slow is halfway."
                hold = KEY if notes is None else STEP
            if not (stop and k == 'find') and not notes and not sub:
                hold = 1.0
        elif k == 'split':
            key = (k, tuple(e['list']))
            views = [chain(e['a'], 'window', title='first '), chain(e['b'], 'gold', title='second')]
            cap = f"Cut after {e['a'][-1]}: {words(e['a'])} and {words(e['b'])}. Sort each half the same way."
            if notes is None and len(e['stack']) == 1:
                sub = "Without the cut, the first half would still run on into the second."
                hold = KEY
        elif k in ('merge', 'pick', 'rest'):
            views = [chain(vals, st, title=name) if vals else TextView([f'{name}  {none}'], size=15)
                     for name, vals, st, none in (('left  ', e['a'], 'window', '(used up)'), ('right ', e['b'], 'gold', '(used up)'),
                                                  ('merged', e['out'], 'good', '(nothing yet)'))]
            if k == 'merge':
                cap = f"Merge {words(e['a'])} with {words(e['b'])}."
                hold = 1.0
                if final and notes is None:
                    sub = "Both are sorted, so only the two front nodes ever need comparing. The smallest one left is always there."
                    hold = KEY
            elif k == 'pick':
                (a, b), took = e['was'], e['out'][-1]
                tie = a[0] == b[0]
                key = ('tie', tuple(a), tuple(b)) if tie else (k, tuple(a), tuple(b))
                cap = f"Compare {a[0]} and {b[0]}. " + (f"They're equal, so take the left {took}." if tie
                                                       else f"{took} is smaller, so take it from the {e['side']}.")
                hold = 1.1
            else:
                key = (k, tuple(e['rest']))
                many = len(e['rest']) > 1
                other = 'right' if e['side'] == 'left' else 'left'
                cap = f"The {other} side is used up. Hang on the rest of the {e['side']}, {words(e['rest'])}, in one go."
                hold = 1.1
        else:
            views = [TextView([], title='Sorted'), chain(e['out'], 'good')]
            cap = f"Sorted: {words(e['out'])}."
            sub = f"{e['compared']} comparisons, the original nodes, and only a few calls open at any time."
            hold = END
        if notes and key in notes:
            sub, hold = notes[key], (END if k == 'done' else KEY)
        calls = []
        for f in e['stack']:
            calls.append(f"sort [{','.join(map(str, f['list']))}]" + (', left done' if f['left'] else ''))
        sc.frame(views, cap, sub, hold,
                 side=StackView(calls, 'Open calls', 'the one running is on top', empty='(all finished)'),
                 counters={'comparisons': e['compared']}, legend=legend)
    return sc


def drop_ties(values):
    """First attempt: a merge that moves both lists forward when the two front values are equal."""
    if len(values) < 2:
        return values
    k = (len(values) + 1) // 2
    a, b, out = drop_ties(values[:k]), drop_ties(values[k:]), []
    i = j = 0
    while i < len(a) and j < len(b):
        out.append(min(a[i], b[j]))
        if a[i] == b[j]:
            i, j = i + 1, j + 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    return out + a[i:] + b[j:]


def quicksort(values, count):
    """First attempt: quicksort with the first node as the divider. count[0] adds up comparisons."""
    if len(values) < 2:
        return values
    pivot, rest = values[0], values[1:]
    count[0] += len(rest)
    return (quicksort([v for v in rest if v < pivot], count) + [pivot] +
            quicksort([v for v in rest if v >= pivot], count))


def prove():
    """The first attempts pass all three LeetCode samples and go wrong on the hard examples."""
    answer = lambda vals: trace(vals)[-1]['out']
    for v in (VALUES, [-1, 5, 3, 4, 0], []):
        assert answer(v) == drop_ties(v) == quicksort(v, [0]) == sorted(v)
    assert answer(HARD1[0]) == [1, 1, 2, 3, 3, 3] and drop_ties(HARD1[0]) == [1, 2, 3]
    count = [0]
    assert answer(HARD2[0]) == quicksort(HARD2[0], count) == HARD2[0]
    assert count[0] == 28 and trace(HARD2[0])[-1]['compared'] == 12
    try:
        quicksort(list(range(sys.getrecursionlimit())), [0])
        raise AssertionError('expected quicksort to run out of recursion')
    except RecursionError:
        pass


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1),
             "Repeated values. A merge that moves both lists forward on a tie passes every LeetCode sample, then returns "
             "[1,2,3] here and loses three nodes. The answer is [1,1,2,3,3,3]."),
            (build(*HARD2),
             "Already sorted. Quicksort with the first node as the divider passes every LeetCode sample, but here it "
             "splits off one node at a time: 28 comparisons instead of 12, and a crash at 1,000 sorted nodes.")]


def main():
    args = cli()
    sc = build(VALUES)
    finish(sc, 148, "Watch the last merge: 2, 4 and 1, 3 are each sorted, so comparing just the two front nodes is "
                    "enough every time.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
