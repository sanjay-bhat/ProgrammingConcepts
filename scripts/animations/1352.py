#!/usr/bin/env python3
"""#1352 Product of the Last K Numbers: keep running products, and start again at a zero.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. An input is a list of calls: ('add', num) or ('get', k).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def adds(*nums):
    return [('add', x) for x in nums]


# LeetCode's example
MAIN = adds(3, 0, 2, 5, 4) + [('get', 2), ('get', 3), ('get', 4)] + adds(8) + [('get', 2)]
MAIN_WANT = [20, 40, 0, 32]
NOTES_MAIN = {5: "The numbers before the last two are in both products. Divide, and they're gone."}

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by the position of the call, or by 'start' / 'done', and hold the frame.
# 1) Keep all products, count a zero as 1, and look for the zero with index(0).
HARD_INDEX = adds(3, 0, 2, 0, 5, 4) + [('get', 2), ('get', 3)]
NOTES_INDEX = {
    'start': "This time there are two zeros. Only the last one matters.",
    3: "The second zero. The first one is thrown away now, together with the 2.",
    7: "There's a zero right in front of the 5. But the first zero in the list is further back. If that's the one you look at, all seems fine.",
    'done': "Look at the first zero instead of the last one, and the second answer would be 20.",
}
# 2) Keep all products, count a zero as 1, and remember the last zero. The product outgrows 64 bits.
HARD_LARGE = adds(*[100, 100, 0] * 4, 100, 100) + [('get', 2)]
NOTES_LARGE = {
    'start': "All the numbers are 100 or 0. Neighbours never have a large product here, because a zero is always close.",
    5: "Without starting again, the product would be 100 million by now. It'd get larger with every 100, zero or not.",
    11: "The fourth zero. Without starting again, we'd be at 10 to the power of 16.",
    13: "Without starting again, this product would be 10 to the power of 20. That doesn't fit into 64 bits.",
    'done': "One long product would've overflowed in C#, Go and Rust. In C#, for example, you'd get 776 here.",
}


class Multiply:
    """The slow, certain answer: multiply the last k numbers."""

    def __init__(self):
        self.nums = []

    def add(self, num):
        self.nums.append(num)

    def getProduct(self, k):
        out = 1
        for x in self.nums[-k:]:
            out *= x
        return out


class FirstZero:
    """First attempt 1: one long list of products, zeros count as 1, and index(0) says where the zero is."""

    def __init__(self):
        self.nums, self.prefix = [], [1]

    def add(self, num):
        self.nums.append(num)
        self.prefix.append(self.prefix[-1] * (num or 1))

    def getProduct(self, k):
        if 0 in self.nums and self.nums.index(0) >= len(self.nums) - k:
            return 0
        return self.prefix[-1] // self.prefix[-1 - k]


class OneLongProduct:
    """First attempt 2: the same with the last zero, and with 64-bit numbers, as C#, Go and Rust have them."""

    def __init__(self):
        self.prefix, self.zero = [1], -1

    def add(self, num):
        if num == 0:
            self.zero = len(self.prefix) - 1
        product = self.prefix[-1] * (num or 1) % 2 ** 64
        self.prefix.append(product - 2 ** 64 if product >= 2 ** 63 else product)

    def getProduct(self, k):
        if self.zero >= len(self.prefix) - 1 - k:
            return 0
        new, old = self.prefix[-1], self.prefix[-1 - k]
        return abs(new) // abs(old) * (1 if (new < 0) == (old < 0) else -1)      # C-style division


def answers(cls, calls):
    obj, out = cls(), []
    for name, x in calls:
        if name == 'add':
            obj.add(x)
        else:
            out.append(obj.getProduct(x))
    return out


def trace(calls):
    events = []
    st = dict(nums=[], since=0, answers=[], at=None, x=None)

    def rec(kind, prefix, **kw):
        events.append(dict(kind=kind, prefix=list(prefix), nums=list(st['nums']), since=st['since'],
                           answers=list(st['answers']), at=st['at'], x=st['x'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class ProductOfNumbers:
        def __init__(self):
            self.prefix = [1]
            rec('start', self.prefix)

        def add(self, num: int) -> None:
            st['nums'].append(num)                              # display only
            if num == 0:
                self.prefix = [1]
                st['since'] = len(st['nums'])                   # display only
                rec('zero', self.prefix)
            else:
                self.prefix.append(self.prefix[-1] * num)
                rec('add', self.prefix)

        def getProduct(self, k: int) -> int:
            if k >= len(self.prefix):
                st['answers'].append((k, 0))                    # display only
                rec('reaches', self.prefix)
                return 0
            st['answers'].append((k, '?'))                      # display only
            rec('ask', self.prefix)
            try:                                                # so the step is tied to the return line
                return self.prefix[-1] // self.prefix[-1 - k]
            finally:
                st['answers'][-1] = (k, self.prefix[-1] // self.prefix[-1 - k])     # display only
                rec('answer', self.prefix)

    obj, got = ProductOfNumbers(), []
    for st['at'], (name, st['x']) in enumerate(calls):
        if name == 'add':
            obj.add(st['x'])
        else:
            got.append(obj.getProduct(st['x']))
    assert got == answers(Multiply, calls)
    rec('done', obj.prefix)
    return events


def spoken(x):
    return f'{x:,}' if x >= 10000 else str(x)


def words(e, note, seen):
    k, x, p = e['kind'], e['x'], e['prefix']
    first = k not in seen
    seen.add(k)
    count = len(p) - 1                                          # numbers since the last zero
    if k == 'start':
        return "The list of products starts with a 1. That's the product of no numbers at all.", note or "It gives the first number something to be multiplied with.", KEY
    if k == 'zero':
        return ("A zero. Throw all the products away, and start again with a 1.",
                note or ("From here on, every product with the old numbers would be 0." if first else ''), KEY if note or first else 1.0)
    if k == 'add':
        return f"Add {x}. The last product was {spoken(p[-2])}, so the new one is {spoken(p[-1])}.", note, KEY if note else STEP if len(e['nums']) < 6 else 1.0
    if k == 'reaches':
        many = 'is only 1 number' if count == 1 else f'are only {count} numbers'
        return f"The last {x}? There {many} since the zero. So the zero is one of them, and the answer is 0.", note or 'No product is needed for that.', KEY
    if k == 'ask':
        have = 'is 1 number' if count == 1 else f'are {count} numbers'
        return f"The product of the last {x}? There {have} since the {'zero' if e['since'] else 'start'}, so that's fine.", note and '', STEP
    if k == 'answer':
        new, old = p[-1], p[-1 - x]
        return f"The newest product is {spoken(new)}. {x} steps earlier it was {spoken(old)}. Divide them, and you get {spoken(new // old)}.", note, KEY if note else 2.0
    got = [str(a) if a < 10000 else spoken(a) for _, a in e['answers']]
    told = ', '.join(got[:-1]) + f' and {got[-1]}' if len(got) > 1 else got[0]
    return f"That's all. The answer{'s are' if len(got) > 1 else ' is'} {told}.", note or 'Each question was one division or none, no matter how many numbers there were.', END


def build(calls, subtitle, notes=None):
    sc = Scene('#1352 Product of the Last K Numbers', subtitle, side_width=230)
    legend = [(ACTIVE, 'newest product'), (style('window')[1], 'product before the last k'), (style('good')[1], 'the last k numbers')]
    seen, total = set(), sum(name == 'add' for name, _ in calls)
    for e in trace(calls):
        k, x, p, nums = e['kind'], e['x'], e['prefix'], e['nums']
        note = (notes or {}).get(k if k in ('start', 'done') else e['at'], '')
        if k == 'ask':
            note = ''                                           # the note belongs to the answer
        cells = {i: 'muted' for i in range(e['since'])}
        looks = {}
        if k in ('add', 'zero'):
            cells[len(nums) - 1] = 'active' if k == 'add' else 'bad'
            looks = {len(p) - 1: 'active'}
        if k in ('ask', 'answer', 'reaches'):
            cells.update({i: 'bad' if nums[i] == 0 else 'good' for i in range(len(nums) - x, len(nums))})
        if k == 'answer':
            looks = {len(p) - 1: 'active', len(p) - 1 - x: 'window'}
        shown = nums + [None] * (total - len(nums))             # the row keeps its length, so nothing jumps
        rows = [(f'last {a}', spoken(b) if isinstance(b, int) else b, *(['good'] if i == len(e['answers']) - 1 and k in ('answer', 'reaches') or k == 'done' else []))
                for i, (a, b) in enumerate(e['answers'])]
        cap, sub, hold = words(e, note, seen)
        cell = 68 if total < 8 else 34
        sc.frame([ArrayView(shown, cells, title='numbers', indices=False, cell=cell),
                  ArrayView(p, looks, title='products', indices=False, cell=68)],
                 cap, sub, hold, side=MapView(rows, 'Questions', headers=('product of', 'answer'), empty='(none yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for cls in (Multiply, FirstZero, OneLongProduct):           # both first attempts pass LeetCode's example
        assert answers(cls, MAIN) == MAIN_WANT
    assert answers(Multiply, HARD_INDEX) == [20, 0] and answers(FirstZero, HARD_INDEX) == [20, 20]
    assert answers(Multiply, HARD_LARGE) == [10000] and answers(OneLongProduct, HARD_LARGE) == [776]
    return [
        (build(HARD_INDEX, 'Hard example: add 3, 0, 2, 0, 5, 4, then ask for the last 2 and the last 3. Answers: 20 and 0.', NOTES_INDEX),
         "Keep one long list of products, count a zero as 1, and look up where the zero is with index(0). That passes LeetCode's example, because it has "
         "only one zero. Here there are two, and index(0) finds the first one. You'd say 20 for the last three numbers, although one of them is 0."),
        (build(HARD_LARGE, 'Hard example: add 100, 100, 0 four times, then 100, 100. Ask for the last 2. Answer: 10,000.', NOTES_LARGE),
         "Now count a zero as 1, and remember the last one correctly. That passes LeetCode's example too. But the product never gets smaller. "
         "After ten numbers of 100, it doesn't fit into 64 bits any more, and in C#, Go or Rust you'd get nonsense. Python has no such limit. "
         "If you start again at every zero, the products stay small in every language."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: add 3, 0, 2, 5, 4, ask for the last 2, 3 and 4, add 8, ask for the last 2", NOTES_MAIN)
    finish(sc, 1352, "Watch the zero: all products are thrown away. Later, a question that reaches back to it can be answered without them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
