#!/usr/bin/env python3
"""#142 Linked List Cycle II: two walkers meet inside the loop, then one restarts
at the head and both walk at the same speed to the node where the loop begins.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Nodes keep their index as an id, so
two nodes holding the same value stay two nodes.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

VALUES, POS = [3, 2, 0, -4], 1                   # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, how many of that kind so
# far) and replace that frame's second caption line (held as a KEY moment).
# 1) Repeated values, and a tail longer than the loop. Comparing values passes all three
#    LeetCode samples and picks a wrong node here.
HARD1 = ([7, 3, 7, 1, 5, 3, 1], 4, {
    ('start', 1): "Three of the numbers here appear twice. Two nodes holding a 7 are still two different nodes.",
    ('move', 3): "Both walkers are looking at a 1, but on two different nodes. Code that compares values stops here, wrongly.",
    ('move', 4): "fast is on its second time round already. A short loop after a long tail gives it time for extra laps.",
    ('meet', 1): "slow has taken 6 steps and the loop has 3 nodes, so 6 steps is exactly two laps.",
    ('step', 3): "Both are looking at a 1 again, and again it's two different nodes. One more step to go.",
    ('done', 1): "Code that compares values returns the wrong node here, and a set of values is fooled by the second 7.",
})
# 2) No loop and an even length, so fast lands on null itself. Checking only fast.next passes
#    all three LeetCode samples and crashes here.
HARD2 = ([5, 1, 5, 1, 2, 2], -1, {
    ('start', 1): "There's no loop here, though the values do repeat. The question is where fast ends up.",
    ('move', 3): "The list has an even length, so fast steps right off the end and lands on null.",
    ('none', 1): "Code that checks only fast.next asks null for its next node here, and crashes.",
})


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def linked(values, pos):
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes


def trace(values, pos):
    nodes = linked(values, pos)
    ids = {id(n): i for i, n in enumerate(nodes)}
    events, walked = [], {'slow': 0, 'fast': 0}

    def rec(kind, slow, fast, a=0, b=0):
        walked['slow'] += a
        walked['fast'] += b
        events.append(dict(kind=kind, slow=ids.get(id(slow)), fast=ids.get(id(fast)), **{
            'slow_steps': walked['slow'], 'fast_steps': walked['fast']}))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def detectCycle(self, head: 'Optional[ListNode]') -> 'Optional[ListNode]':
            slow = fast = head
            rec('start', slow, fast)
            while fast and fast.next:
                slow = slow.next
                fast = fast.next.next
                rec('move', slow, fast, 1, 2)
                if slow is fast:
                    rec('meet', slow, fast)
                    slow = head
                    walked.update(slow=0, fast=0)
                    rec('restart', slow, fast)
                    while slow is not fast:
                        slow = slow.next
                        fast = fast.next
                        rec('step', slow, fast, 1, 1)
                    try:
                        return slow
                    finally:                                      # recorder only
                        rec('done', slow, fast)
            try:
                return None
            finally:                                              # recorder only
                rec('none', slow, fast)

    Solution().detectCycle(nodes[0])
    return events


def layout(n, pos):
    """The tail runs left to right along the middle; the loop is a ring entered at its left side."""
    if pos < 0:
        return {i: (i / n, 0.45) for i in range(n)} | {'null': (1, 0.45)}
    k = n - pos
    r = 0.24 if pos <= 2 else 0.2
    cx = 1 - r
    left = cx - r
    at = {i: (i * left / pos, 0.5) for i in range(pos)}
    for j in range(k):
        a = math.pi + 2 * math.pi * j / k
        lean = 0.09 * math.sin(a)                         # so the label under the top node clears its arrow
        at[pos + j] = (min(1, cx + r * math.cos(a) - lean), 0.5 + 1.75 * r * math.sin(a))
    return at


ORD = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven']


def build(values, pos, subtitle, notes=None):
    n = len(values)
    at = layout(n, pos)
    edges = [(i, i + 1) for i in range(n - 1)] + [(n - 1, pos if pos >= 0 else 'null')]
    text = {i: str(v) for i, v in enumerate(values)} | {'null': 'null'}
    sc = Scene('#142 Linked List Cycle II: meet once, restart, meet again', subtitle, side_width=300)
    legend = [(style('window')[1], 'slow'), (ACTIVE, 'fast'), (style('good')[1], 'both on the same node')]
    count, meeting = {}, None
    for e in trace(values, pos):
        k = e['kind']
        count[k] = c = count.get(k, 0) + 1
        s, f = e['slow'], e['fast']
        f = 'null' if f is None else f
        name = lambda i: 'null' if i == 'null' else f'the {values[i]}'
        if k == 'meet':
            meeting = s
        same = s == f
        styles = {s: 'good'} if same else {s: 'window', f: 'active'}
        labels = {s: 'slow and fast'} if same else {s: 'slow', f: 'fast'}
        sub, hold = '', STEP
        phase = 'part 1' if k in ('start', 'move', 'meet', 'none') else 'part 2'
        if k == 'start':
            cap = "Part 1. Both walkers start at the head. slow takes one step at a time, fast takes two."
            sub = "If there's a loop, fast will come round and catch slow. If there isn't, fast runs off the end."
            hold = KEY
        elif k == 'move':
            cap = f"slow steps to {name(s)}. fast takes two steps, to {name(f)}."
            if notes is None and same:
                sub = "Same node."
        elif k == 'meet':
            steps, loop = e['slow_steps'], n - pos
            cap = f"They're on the same node, so there is a loop. slow took {ORD[steps]} step{'s' * (steps > 1)}, fast took {2 * steps}."
            sub = (f"fast's extra {ORD[steps]} steps brought it back to this node, so {ORD[steps]} steps is a whole number of laps."
                   if steps < 6 else '')
            hold = KEY
        elif k == 'restart':
            cap = "Part 2. slow goes back to the head. fast stays put, and from now on takes one step at a time."
            sub = "In as many steps as last time, both will reach the meeting node together. So they join up at the entrance."
        elif k == 'step':
            cap = f"One step each: slow is on {name(s)}, fast is on {name(f)}."
        elif k == 'done':
            cap = f"First shared node: {name(s)}. That's where the loop begins, so return it."
            sub = "They walk at the same speed, so from here on they'd stay together all the way round."
            hold = KEY if notes is None else END
        else:
            cap = "fast is on null, so the walk is over and there's no loop. Return null." if f == 'null' else \
                  "fast is on the last node, so there's no loop. Return null."
            hold = END
        if notes and (k, c) in notes:
            sub, hold = notes[(k, c)], (END if k in ('done', 'none') else KEY)
        if k == 'done':
            hold = END
        rows = [('slow on', f'{text[s]} (index {s})', 'window'),
                ('fast on', 'null' if f == 'null' else f'{text[f]} (index {f})', 'active'),
                ('slow steps', e['slow_steps']), ('fast steps', e['fast_steps'])]
        if meeting is not None:
            rows.append(('they met on', f'{text[meeting]} (index {meeting})', 'good'))
        rings = [(meeting, style('gold')[1])] if meeting is not None and k in ('restart', 'step') else []
        sc.frame(GraphView(at, edges, directed=True, styles=styles, labels=labels, text=text, rings=rings,
                           height=300),
                 cap, sub, hold,
                 side=MapView(rows, 'The two walkers', headers=('', '')),
                 counters={'now': phase}, legend=legend)
    return sc


def by_value(values, pos):
    """First attempt: the notebook's code, but comparing the numbers in the nodes. Returns an index."""
    nodes = linked(values, pos)
    slow = fast = nodes[0]
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if fast and slow.val == fast.val:
            slow = nodes[0]
            while slow.val != fast.val:
                slow, fast = slow.next, fast.next
            return next(i for i, x in enumerate(nodes) if x is slow)
    return None


def set_of_values(values, pos):
    """First attempt: remember values instead of nodes. Returns an index."""
    nodes = linked(values, pos)
    seen, cur = set(), nodes[0]
    while cur:
        if cur.val in seen:
            return next(i for i, x in enumerate(nodes) if x is cur)
        seen.add(cur.val)
        cur = cur.next
    return None


def only_fast_next(values, pos):
    """First attempt: `while fast.next`, without checking fast itself."""
    nodes = linked(values, pos)
    slow = fast = nodes[0]
    try:
        while fast.next:
            slow, fast = slow.next, fast.next.next
            if slow is fast:
                slow = nodes[0]
                while slow is not fast:
                    slow, fast = slow.next, fast.next
                return next(i for i, x in enumerate(nodes) if x is slow)
    except AttributeError:
        return 'crash'
    return None


def answer(values, pos):
    e = trace(values, pos)[-1]
    return e['slow'] if e['kind'] == 'done' else None


def prove():
    """The first attempts pass all three LeetCode samples and fail on the hard examples."""
    for v, p, want in ((VALUES, POS, 1), ([1, 2], 0, 0), ([1], -1, None)):
        assert answer(v, p) == by_value(v, p) == set_of_values(v, p) == only_fast_next(v, p) == want
    v, p, _ = HARD1
    assert answer(v, p) == 4 and by_value(v, p) == 3 and set_of_values(v, p) == 2
    v, p, _ = HARD2
    assert answer(v, p) is None and only_fast_next(v, p) == 'crash' and set_of_values(v, p) == 2


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1[0], HARD1[1], f'head = {HARD1[0]}, last node points back to index {HARD1[1]}. Values repeat.', HARD1[2]),
             "Repeated values, and a tail longer than the loop. Comparing values instead of nodes passes every LeetCode "
             "sample and returns the node at index 3 here. The loop really begins at index 4, the node holding 5."),
            (build(HARD2[0], HARD2[1], f'head = {HARD2[0]}, no loop, six nodes.', HARD2[2]),
             "No loop, and an even number of nodes. Checking only fast.next passes every LeetCode sample, then crashes "
             "here because fast itself is null. The answer is null.")]


def main():
    args = cli()
    sc = build(VALUES, POS, 'head = [3, 2, 0, -4], and the last node points back to the 2 (index 1).')
    finish(sc, 142, "Watch where they meet: it's not where the loop begins. Restarting one walker at the head is what "
                    "finds the entrance.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
