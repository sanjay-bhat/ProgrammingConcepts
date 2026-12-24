#!/usr/bin/env python3
"""#1215 Stepping Numbers: don't look for them, build them digit by digit.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 0, 21                                                     # LeetCode example 1
SAMPLES = [(MAIN, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 21]), ((10, 15), [10, 12])]

# Hard example (interactive page only). The first attempt passes both of LeetCode's examples.
# Notes are keyed by the number being looked at, or by the kind of step, and hold the frame.
# Adding and subtracting 1 without checking that the result is still a digit.
HARD = 90, 110
NOTES = {
    'start': "Keep an eye on the numbers that end in 9 or in 0. They only have one neighbor.",
    9: "If you'd just calculate 90 plus 10, you'd get 100. That has the digits 1, 0, 0, and it isn't a stepping number.",
    10: "Here, 100 minus 1 would be 99. That's not a stepping number either, and it's shorter than it should be.",
    'done': "Without the two checks, you'd return 98, 99, 100 and 101.",
}


def by_checking(low, high):
    """The slow, certain answer: look at every number and compare all its neighboring digits."""
    return [v for v in range(low, high + 1) if all(abs(int(a) - int(b)) == 1 for a, b in zip(str(v), str(v)[1:]))]


def first_attempt(low, high):
    """The notebook's search without the two checks for 0 and 9."""
    result, queue = [0] if low == 0 else [], deque(range(1, 10))
    while queue:
        num = queue.popleft()
        if num <= high:
            if num >= low:
                result.append(num)
            queue += [num * 10 + num % 10 - 1, num * 10 + num % 10 + 1]
    return sorted(result)


def trace(low, high):
    events = []
    want = by_checking(low, high)
    st = dict(queue=(), result=())

    def rec(kind, **kw):
        events.append(dict(kind=kind, queue=list(st['queue']), result=list(st['result']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countSteppingNumbers(self, low, high):
            result = [0] if low == 0 else []
            queue = deque(range(1, 10))
            st.update(queue=queue, result=result)               # display only
            rec('start')
            while queue:
                num = queue.popleft()
                if num > high:
                    rec('big', num=num)
                    continue  # Prune: no need to expand beyond range
                if num >= low:
                    result.append(num)
                last = num % 10
                if last > 0:
                    queue.append(num * 10 + last - 1)
                if last < 9:
                    queue.append(num * 10 + last + 1)
                rec('look', num=num, last=last, taken=num >= low)
            try:                                                # so the step is tied to the return line
                return sorted(result)
            finally:
                rec('done')

    assert Solution().countSteppingNumbers(low, high) == want
    return events


def shorten(events):
    """All the numbers that are too large come one after the other, so they share one step."""
    out = []
    for e in events:
        if e['kind'] == 'big' and out[-1]['kind'] == 'big':
            e['nums'] = out.pop()['nums'] + [e['num']]
        elif e['kind'] == 'big':
            e['nums'] = [e['num']]
        out.append(e)
    return out


class Column(View):
    """Views stacked top to bottom."""

    def __init__(self, items, gap=22):
        self.items, self.gap = items, gap

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.items:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + self.gap
        self.used = y - y0 - self.gap


def words(e, low, high, note):
    k = e['kind']
    if k == 'start':
        zero = '0 is in the range, and nothing can grow from it. So we write it down first.' if low == 0 else ''
        return ('Every other stepping number starts with one of the digits 1 to 9. So put those into the queue.' if low == 0 else
                'Every stepping number except 0 starts with one of the digits 1 to 9. So put those into the queue.', note or zero, KEY)
    if k == 'done':
        return (f"The queue is empty. We found {len(e['result'])} stepping numbers from {low} to {high}.",
                note or 'They came up in order, because short numbers come before long ones.', END)
    if k == 'big':
        return (f"{e['nums'][0]} is larger than {high}, and so are the {len(e['nums']) - 1} others in the queue. Drop them.",
                'Another digit would only make them larger. So nothing gets lost.', KEY)
    num, last = e['num'], e['last']
    cap = f"Take {num}. " + (f"It's from {low} to {high}, so write it down." if e['taken'] else f"It's below {low}, so we don't write it down.")
    if not last:
        grow = f"It ends in 0, and there's no digit below that. So only {num * 10 + 1} can grow from it."
    elif last == 9:
        grow = f"It ends in 9, and there's no digit above that. So only {num * 10 + 8} can grow from it."
    else:
        grow = f"It ends in {last}, so the next digit is {last - 1} or {last + 1}."
        if not e['taken'] and num == 1:
            return cap, 'But larger numbers can still grow from it: 10 and 12.', KEY
    edge = last in (0, 9)
    return cap, note or grow, KEY if note or edge and (num == 9 or num == 10) or num == 1 else 1.4 if num < 4 or num > 9 else 0.9


def build(limits, subtitle, notes=None):
    low, high = limits
    sc = Scene('#1215 Stepping Numbers: grow them digit by digit', subtitle, side_width=290)
    legend = [(ACTIVE, 'looking at'), (style('gold')[1], 'grows from it'), (REJECT, 'not a digit')]
    for e in shorten(trace(low, high)):
        k = e['kind']
        note = (notes or {}).get(e['num'] if k == 'look' else k, '')
        fresh = 0
        if k == 'look':
            num, last = e['num'], e['last']
            kids = {'a': num * 10 + last - 1 if last else None, 'b': num * 10 + last + 1 if last < 9 else None}
            fresh = sum(v is not None for v in kids.values())
            styles = {'n': 'good' if e['taken'] else 'active', **{x: 'gold' if v is not None else 'bad' for x, v in kids.items()}}
            text = {'n': str(num), **{x: str(v) if v is not None else 'x' for x, v in kids.items()}}
            view = GraphView({'n': (0.5, 0.0), 'a': (0.2, 1.0), 'b': (0.8, 1.0)}, [('n', 'a', f'{last} - 1'), ('n', 'b', f'{last} + 1')],
                             styles=styles, text=text, rings=[('n', ACTIVE)], height=200,
                             labels={x: 'no digit' for x, v in kids.items() if v is None})
        elif k == 'big':
            view = ChipsView([(str(v), 'bad') for v in e['nums'][:18]] + (['...'] if len(e['nums']) > 18 else []), f'Larger than {high}')
        else:
            view = ChipsView([(str(v), 'good') for v in e['result']], 'The answer')
        q = [str(v) for v in e['queue']]
        chips = [(v, 'gold') if i >= len(q) - fresh else v for i, v in enumerate(q)]
        if len(chips) > 9:                                      # the front and the back are what matters
            chips = chips[:5] + ['...'] + chips[-3:]
        found = [(str(v), 'good') for v in e['result']]
        if k == 'look' and e['taken']:
            found[-1] = (found[-1][0], 'active')
        cap, sub, hold = words(e, low, high, note)
        queue = QueueView(chips, f'Queue, {len(q)} waiting')
        main = [queue] if k == 'start' else [view] if k == 'done' else [view, queue]
        sc.frame(main, cap, sub, hold, legend=legend, counters={'range': f'{low} to {high}'},
                 side=None if k == 'done' else Column([ChipsView(found, 'Written down')]))
    return sc


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # the first attempt passes LeetCode's examples
        assert by_checking(*a) == first_attempt(*a) == want
    assert by_checking(*HARD) == [98, 101] and first_attempt(*HARD) == [98, 99, 100, 101]
    return (build(HARD, 'Hard example: low = 90, high = 110. What comes after 9, and before 0? Answer: [98, 101].', NOTES),
            "Always append the last digit minus 1 and the last digit plus 1, without a check. That passes both of LeetCode's examples, because the mistakes "
            "are too large to show up there. Here, 9 turns into 100 and 10 turns into 99, and you'd return both of them. The answer is only 98 and 101.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: low = 0, high = 21')
    finish(sc, 1215, "Watch what grows from 9 and from 10: at the ends of the digits, there's only one way to go on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
