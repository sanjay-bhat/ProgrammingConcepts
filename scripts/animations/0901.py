#!/usr/bin/env python3
"""#901 Online Stock Span: today's price swallows the earlier days that aren't more expensive.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from bisect import bisect_left, insort
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [100, 80, 60, 70, 60, 75, 85]                             # LeetCode's example
MAIN_SPANS = [1, 1, 1, 2, 1, 4, 6]
# Notes are keyed by (kind of step, day, price swallowed), (kind, day) or the kind alone, and hold the frame. Days count from 1.
NOTES_MAIN = {
    ('take', 4, 60): "Whatever comes later, it'll meet the 70 first. So nobody will ever have to look at this 60 again.",
    ('take', 6, 70): "The 70 already covers two days. Its span saves us from looking at both of them again.",
}

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# 1) `<` in place of `<=`: an equal price stops today.
HARD_EQUAL = [7, 2, 1, 2, 2]
NOTES_EQUAL = {
    'start': "The price is 2 on three of the days. Does an equal price count, or does it stop you?",
    ('take', 4, 2): "It's the same price, and that counts. Only a higher one stops us.",
    ('take', 5, 2): "Again, it's the same price. With 'lower' in place of 'not higher', this day would've stopped here with a span of 1.",
    'done': "Leave out the equal prices, and you'd answer 1, 1, 1, 2, 1.",
}
# 2) A sorted list of all prices, counting those that are lower.
HARD_WALL = [30, 10, 20, 50, 20, 40]
NOTES_WALL = {
    ('keep', 4): "All the days so far are in this one entry. They're behind the 50 now, and no lower price can reach them.",
    ('keep', 6): "The 30, the 10 and the first 20 are lower than 40 as well. But the 50 stands in between, so they don't count.",
    'done': "Count all the lower prices, wherever they are, and you'd answer 5 on the last day, and 2 on the day before.",
}


def by_looking_back(prices):
    """The slow, certain answer: walk back day by day."""
    return [next((d for d in range(1, i + 1) if prices[i - d] > prices[i]), i + 1) for i in range(len(prices))]


def equal_stops(prices):
    """First attempt 1: only lower prices get swallowed."""
    stack, spans = [], []
    for price in prices:
        span = 1
        while stack and stack[-1][0] < price:
            span += stack.pop()[1]
        stack.append((price, span))
        spans.append(span)
    return spans


def count_lower(prices):
    """First attempt 2: keep all prices sorted, and count the lower ones."""
    known, spans = [], []
    for price in prices:
        spans.append(bisect_left(known, price) + 1)
        insort(known, price)
    return spans


def trace(prices):
    events = []
    st = dict(day=0, spans=[])

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, day=st['day'], stack=list(obj.stack), spans=list(st['spans']), **kw))

    # ---- the notebook's class, with rec() calls added ----
    class StockSpanner:
        def __init__(self):
            self.stack = []
            rec('start', self)

        def next(self, price: int) -> int:
            span = 1
            rec('look', self, span=span)
            while self.stack and self.stack[-1][0] <= price:
                gone = self.stack[-1]                            # display only
                span += self.stack.pop()[1]
                rec('take', self, span=span, gone=gone)
            self.stack.append((price, span))
            st['spans'].append(span)                             # display only
            rec('keep', self, span=span)
            return span

    obj = StockSpanner()
    out = []
    for i, price in enumerate(prices):
        st['day'] = i + 1
        out.append(obj.next(price))
    assert out == by_looking_back(prices)
    rec('done', obj)
    return events


def days(n):
    return f"{n} day{'s' if n != 1 else ''}"


def words(e, prices, note):
    kind, day, stack = e['kind'], e['day'], e['stack']
    if kind == 'start':
        return "Each day, we get a price. How many days in a row, counting back from today, was it no higher?", note or "We'll keep a stack of prices, and next to each price the number of days it covers.", KEY
    if kind == 'done':
        return f"That's all the prices. The spans are {', '.join(map(str, e['spans']))}.", note or "Each day went on the stack once, and left it at most once.", END
    price = prices[day - 1]
    if kind == 'look':
        if not stack:
            return f"Day {day}: the price is {price}. There's no day before it, and today counts as 1.", note, STEP
        return f"Day {day}: the price is {price}. The last entry has a price of {stack[-1][0]}.", note, 1.2
    if kind == 'take':
        p, s = e['gone']
        return f"{p} isn't higher than {price}. So today swallows that entry, with its {days(s)}. That makes {e['span']}.", note, KEY if note else 1.8
    if len(stack) == 1:
        why = "Nobody is left to stop us." if day > 1 else "We put it on the stack."
    else:
        why = f"The {stack[-2][0]} is higher, and stops us."
    return f"{why} The span of day {day} is {e['span']}.", note, KEY if note else STEP


def build(prices, subtitle, notes=None):
    n = len(prices)
    sc = Scene('#901 Online Stock Span: today swallows the days before', subtitle, height=560, side_width=270)
    notes = notes or {}
    legend = [(ACTIVE, 'today'), (style('good')[1], 'covered by today'), (style('window')[1], 'has its own entry')]
    size = min(66, 440 // n - 6)
    for e in trace(prices):
        kind, day = e['kind'], e['day']
        note = notes.get((kind, day, e['gone'][0])) if kind == 'take' else notes.get(kind) or notes.get((kind, day))
        cells, at = {j: 'muted' for j in range(day)}, 0
        for _, span in e['stack']:                               # an entry stands at the last day it covers
            at += span
            cells[at - 1] = 'window'
        if kind in ('look', 'take', 'keep'):
            cells.update({j: 'good' for j in range(day - e['span'], day - 1)})
            cells[day - 1] = 'active'
        shown = [p if j < day else '' for j, p in enumerate(prices)]
        spans = e['spans'] + [None] * (n - len(e['spans']))
        marks = {j: 'muted' for j in range(len(e['spans']), n)}
        if kind == 'take' or kind == 'look':
            spans[day - 1], marks[day - 1] = e['span'], 'active'
        if kind == 'keep':
            marks[day - 1] = 'active'
        if kind == 'done':
            marks = {j: 'good' for j in range(n)}
        items = [(f'{p}: {days(s)}', 'active' if kind == 'keep' and j == len(e['stack']) - 1 else 'window') for j, (p, s) in enumerate(e['stack'])]
        cap, sub, hold = words(e, prices, note or '')
        sc.frame([ArrayView(shown, cells, title='price', cell=size, indices=False),
                  ArrayView(spans, marks, title='span ', cell=size, indices=False)], cap, sub, hold, legend=legend,
                 side=StackView(items, 'Stack', note='newest on top', empty='(no days yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_looking_back(MAIN) == equal_stops(MAIN) == count_lower(MAIN) == MAIN_SPANS   # both first attempts pass LeetCode's example
    assert by_looking_back(HARD_EQUAL) == [1, 1, 1, 3, 4] and equal_stops(HARD_EQUAL) == [1, 1, 1, 2, 1]
    assert by_looking_back(HARD_WALL) == [1, 1, 2, 4, 1, 2] and count_lower(HARD_WALL) == [1, 1, 2, 4, 2, 5]
    return [
        (build(HARD_EQUAL, 'Hard example: prices 7, 2, 1, 2, 2. Equal prices. Answer: 1, 1, 1, 3, 4.', NOTES_EQUAL),
         "Swallow only the lower prices, and stop at an equal one. That passes LeetCode's example. Here, the price is the same on several days, and "
         "you'd answer 1, 1, 1, 2, 1. The right answer is 1, 1, 1, 3, 4."),
        (build(HARD_WALL, 'Hard example: prices 30, 10, 20, 50, 20, 40. Lower prices behind a higher one. Answer: 1, 1, 2, 4, 1, 2.', NOTES_WALL),
         "Keep all the prices in a sorted list, and count the lower ones. That passes LeetCode's example. Here, some of them stand behind a higher price, "
         "so they aren't in a row with today. You'd answer 5 on the last day. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: prices 100, 80, 60, 70, 60, 75, 85", NOTES_MAIN)
    finish(sc, 901, "Watch day 6: the 75 swallows two entries, and one of them already stands for two days.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
