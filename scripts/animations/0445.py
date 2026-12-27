#!/usr/bin/env python3
"""#445 Add Two Numbers II: two stacks hand the digits back from right to left.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([7, 2, 4, 3], [5, 6, 4])                                 # LeetCode example 1
SAMPLES = [(MAIN, [7, 8, 0, 7]), (([2, 4, 3], [5, 6, 4]), [8, 0, 7]), (([0], [0]), [0])]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) The loop ends when both stacks are empty, and the last carry is lost: 95 + 7 = "02".
LONGER = ([9, 5], [7])
# 2) Add the columns first, then settle the carries from left to right in one pass. A carry
#    that comes late never gets further than one place: 1995 + 5 = "1 9 10 0". Answer 2000.
RUNS = ([1, 9, 9, 5], [5])

LONGER_NOTES = {
    ('add', 3): "A loop that only looks at the stacks has already stopped, and the answer is 0, 2.",
    ('node', 3): "The sum has three digits, although the numbers have two and one.",
}
RUNS_NOTES = {
    ('add', 2): "This 10 only exists because of the column on its right. From left to right, we'd have been here too early.",
    ('add', 3): "And once more. The carry runs through two nines, and each one has to be done before the next.",
    ('node', 4): "The first digit changed because of the last one. That's why we have to start on the right.",
}


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


def linked(values):
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def read(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def by_integers(a, b):
    """The certain answer: Python's own integers."""
    number = lambda v: int(''.join(map(str, v)))
    return [int(c) for c in str(number(a) + number(b))]


def no_last_carry(a, b):
    """First attempt 1: go on only as long as there's a digit on a stack."""
    a, b, out, carry = a[:], b[:], [], 0
    while a or b:
        total = carry + (a.pop() if a else 0) + (b.pop() if b else 0)
        carry = total // 10
        out.insert(0, total % 10)
    return out


def left_to_right(a, b):
    """First attempt 2: line the numbers up, add each column, then pass each carry one place to the left."""
    n = max(len(a), len(b))
    out = [x + y for x, y in zip([0] * (n - len(a)) + a, [0] * (n - len(b)) + b)]
    for i in range(n):
        if out[i] > 9 and i:
            out[i] -= 10
            out[i - 1] += 1
    return ([1] if out[0] > 9 else []) + [out[0] % 10] + out[1:]


def trace(a, b):
    events = []

    def rec(kind, first, second, head, carry, **kw):
        events.append(dict(kind=kind, first=first[:], second=second[:], out=read(head), carry=carry, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
            first, second = [], []
            rec('start', first, second, None, 0)
            while l1:
                first.append(l1.val)
                rec('push', first, second, None, 0, val=l1.val, which=1)
                l1 = l1.next
            while l2:
                second.append(l2.val)
                rec('push', first, second, None, 0, val=l2.val, which=2)
                l2 = l2.next

            head = None
            carry = 0
            while first or second or carry:
                total = carry
                before, x, y = carry, None, None                 # display only
                if first:
                    x = first[-1]                                # display only
                    total += first.pop()
                if second:
                    y = second[-1]                               # display only
                    total += second.pop()
                rec('add', first, second, head, carry, x=x, y=y, before=before, total=total)
                carry = total // 10
                head = ListNode(total % 10, head)
                rec('node', first, second, head, carry, digit=total % 10)
            try:                                                 # so the last step is tied to the return line
                return head
            finally:
                rec('done', first, second, head, carry)

    assert read(Solution().addTwoNumbers(linked(a), linked(b))) == by_integers(a, b)
    return events


def words(e, a, b, count, note):
    k = e['kind']
    hold = KEY if note or count == 1 else STEP
    if k == 'start':
        return ("We have to add from right to left. But a list can only be walked from left to right.",
                "So we need something that turns the order round.", KEY)
    if k == 'push':
        if count == len(a):
            return (f"Put the {e['val']} on the first stack. The last digit is on top now.", "That's the one we need first.", KEY)
        if count == len(a) + len(b):
            return (f"Put the {e['val']} on the second stack. Both last digits are on top.",
                    "They belong together, however long the two numbers are.", KEY)
        return f"Put the {e['val']} on the {'first' if e['which'] == 1 else 'second'} stack.", '', QUICK
    if k == 'add':
        parts = [str(v) for v in (e['x'], e['y']) if v is not None]
        if e['before']:
            parts.append(f"the carry {e['before']}" if parts else '')
        if e['x'] is None and e['y'] is None:
            return ("Both stacks are empty, but there's still a carry of 1. So there's one more round.", note, KEY)
        side = ("The first stack is empty, so only the second one gives a digit." if e['x'] is None else
                "The second stack is empty, so it counts as 0." if e['y'] is None else
                "Take the top digit off each stack." if count == 1 else '')
        text = f"{' plus '.join(parts)} is {e['total']}." if len(parts) > 1 else f"Only the {parts[0]} is left in this column."
        return text, note or side, hold
    if k == 'node':
        if e['carry']:
            return (f"The {e['digit']} goes in front of the answer, and the 1 is carried to the left.",
                    note or "It belongs to the next column.", hold)
        return (f"The {e['digit']} goes in front of the answer.",
                note or ("We're working from right to left, so every new digit goes in front." if count == 1 else 'There\'s no carry.'), hold)
    return (f"Both stacks are empty, and there's no carry. The answer is {', '.join(map(str, e['out']))}.",
            note or "The two lists are still as they were.", END)


class SideBySide(View):
    """Two stacks next to each other in the side panel."""

    def __init__(self, left, right):
        self.left, self.right = left, right

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = (x0 + x1) / 2
        self.left.draw(p, (x0, y0, mid - 6, y1))
        self.right.draw(p, (mid + 6, y0, x1, y1))
        self.used = y1 - y0


def build(example, subtitle, notes=None):
    a, b = example
    sc = Scene('#445 Add Two Numbers II: two stacks', subtitle, side_width=270, height=620)
    legend = [(ACTIVE, 'digits of this column'), (style('muted')[1], 'done'), (style('good')[1], 'new digit')]
    notes, counts = notes or {}, {}
    for e in trace(a, b):
        k = e['kind']
        counts[k] = counts.get(k, 0) + 1
        cap, sub, hold = words(e, a, b, counts[k], notes.get((k, counts[k]), ''))
        s1, s2 = {}, {}
        if k == 'push':
            (s1 if e['which'] == 1 else s2)[len(e['first' if e['which'] == 1 else 'second']) - 1] = 'active'
        if k in ('add', 'node', 'done'):
            for st, full, left, d in ((s1, a, e['first'], e.get('x')), (s2, b, e['second'], e.get('y'))):
                st.update({i: 'muted' for i in range(len(left), len(full))})
                if k == 'add' and d is not None:
                    st[len(left)] = 'active'
        out = e['out']
        views = [ListView(a, None, s1, title='l1  ', room=6), ListView(b, None, s2, title='l2  ', room=6)]
        if out:
            views.append(ListView(out, None, {0: 'good'} if k == 'node' else {i: 'good' for i in range(len(out))} if k == 'done' else {}, title='sum ', room=6))
        elif k == 'add':
            views.append(TextView(['sum:  no digit yet'], size=15))
        if k in ('add', 'node', 'done'):
            views.append(TextView([f"total: {e['total']}" if k == 'add' else f"carry: {e['carry']}"], size=17))
        sc.frame(views, cap, sub, hold, legend=legend,
                 side=SideBySide(StackView([str(v) for v in e['first']], title='first', note='from l1'),
                                 StackView([str(v) for v in e['second']], title='second', note='from l2')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (a, b), want in SAMPLES:
        assert by_integers(a, b) == no_last_carry(a, b) == left_to_right(a, b) == want
    assert by_integers(*LONGER) == [1, 0, 2] and no_last_carry(*LONGER) == [0, 2]
    assert by_integers(*RUNS) == [2, 0, 0, 0] and left_to_right(*RUNS) == [1, 9, 10, 0]
    return [
        (build(LONGER, 'Hard example 1: 95 + 7. The sum is longer than both numbers. Answer: [1,0,2].', LONGER_NOTES),
         "In all of LeetCode's examples, the last column has no carry. So a loop that stops when both stacks are empty passes them. "
         "Here, it gives 0, 2, and the 1 in front is missing. The answer is 1, 0, 2."),
        (build(RUNS, 'Hard example 2: 1995 + 5. One carry runs through the whole number. Answer: [2,0,0,0].', RUNS_NOTES),
         "You could add the columns first, and then walk from left to right and pass each carry on to the left. That works for LeetCode's examples. "
         "Here, it gives 1, 9, 10, 0, because a carry can set off another one behind your back. The answer is 2, 0, 0, 0."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: l1 = [7,2,4,3], l2 = [5,6,4]. That means 7243 + 564.')
    finish(sc, 445, "Watch the tops of the two stacks once all the digits are on them: the last digits of both numbers are ready first.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
