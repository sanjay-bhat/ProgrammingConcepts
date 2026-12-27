#!/usr/bin/env python3
"""#313 Super Ugly Number: one row of products per prime, and a heap that shows the smallest front.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (12, [2, 7, 13, 19])                            # LeetCode example 1
SAMPLES = [(12, [2, 7, 13, 19], 32), (1, [2, 3, 5], 1)]
# Notes are keyed by (kind of step, value, prime of the row) or by the kind, and hold the frame.
NOTES_MAIN = {
    'start': "The first number is 1. Each row starts with 1 times its prime.",
    ('take', 2, 2): "Any other number would have to be at the front of a row, or behind one. So nothing smaller can come later.",
    ('again', 14, 7): "Two times 7 and 7 times 2 are the same number. So the list stays as it is.",
    ('next', 14, 7): "The row has to move on in any case. If it didn't, the 14 would stay on top forever.",
    'done': "Each number was built from an earlier one. We never tested a number that doesn't belong here.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) On a tie, move two rows.
HARD_TIE = (19, [2, 3, 5])
NOTES_TIE = {
    ('take', 30, 2): "2 times 15, 3 times 10 and 5 times 6: the 30 is at the front of all three rows.",
    ('again', 30, 5): "This is the third time. If you only expected pairs, this row would stay here, and 30 would be added again.",
    'done': "If you only moved two rows on a tie, the 19th number would be 30.",
}
# 2) Calculate with 32 bits, because the answer fits.
HARD_BITS = (10, [991, 997])
NOTES_BITS = {
    ('next', 985062919, 991): "Now there's a product with 12 digits in the heap. With 32 bits, it would turn into minus 1,884,551,039.",
    ('take', 991026973, 997): "With 32 bits, the negative number would be on top now.",
    'done': "The answer fits into 32 bits. But a number that only waits in the heap doesn't, and it would have come out first.",
}


def by_testing(n, primes):
    """The slow, certain answer, without a heap: all products up to a limit, sorted."""
    limit = max(primes) ** 2
    while True:
        found, todo = {1}, [1]
        while todo:
            x = todo.pop()
            for p in primes:
                if x * p <= limit and x * p not in found:
                    found.add(x * p)
                    todo.append(x * p)
        if len(found) >= n:
            return sorted(found)[n - 1]
        limit *= 4


def move_two(n, primes):
    """First attempt 1: a tie is always between two rows."""
    ugly, rows = [1], [(p, p, 0) for p in primes]
    while len(ugly) < n:
        top = rows[0][0]
        ugly.append(top)
        for _ in range(2):
            if rows[0][0] == top:
                _, p, i = rows[0]
                heapq.heapreplace(rows, (ugly[i + 1] * p, p, i + 1))
    return ugly[-1]


def in_32_bits(n, primes):
    """First attempt 2: every product is a 32-bit number."""
    ugly, rows = [1], [(p, p, 0) for p in primes]
    while len(ugly) < n:
        value, p, i = rows[0]
        if value != ugly[-1]:
            ugly.append(value)
        heapq.heapreplace(rows, ((ugly[i + 1] * p + 2 ** 31) % 2 ** 32 - 2 ** 31, p, i + 1))
    return ugly[-1]


def trace(n, primes):
    events = []

    def rec(kind, ugly, rows, **kw):
        events.append(dict(kind=kind, ugly=list(ugly), rows=list(rows), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def nthSuperUglyNumber(self, n: int, primes: list[int]) -> int:
            ugly = [1]
            rows = [(p, p, 0) for p in primes]
            rec('start', ugly, rows)

            while len(ugly) < n:
                value, p, i = rows[0]
                if value != ugly[-1]:
                    ugly.append(value)
                    rec('take', ugly, rows, value=value, p=p, i=i)
                else:                                                   # display only
                    rec('again', ugly, rows, value=value, p=p, i=i)
                heapq.heapreplace(rows, (ugly[i + 1] * p, p, i + 1))
                rec('next', ugly, rows, value=value, p=p, i=i)
            try:                                                        # so this step is tied to the return line
                return ugly[-1]
            finally:
                rec('done', ugly, rows)

    assert Solution().nthSuperUglyNumber(n, primes) == by_testing(n, primes)
    return events


def nth(n):
    return f"{n}{'th' if n % 100 in (11, 12, 13) else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def words(e, note):
    kind, ugly = e['kind'], e['ugly']
    if kind == 'start':
        return "Every super ugly number is an earlier one times a prime. So each prime gets a row of products.", note or "The heap shows the next product of each row, and the smallest one is on top.", KEY
    if kind == 'done':
        return f"The list has {len(ugly)} numbers now. So the {nth(len(ugly))} one is {ugly[-1]:,}.", note, END
    v, p, i = e['value'], e['p'], e['i']
    if kind == 'take':
        return f"{v:,} is the smallest front, so it's the next number. Add it to the list.", note, KEY if note else STEP
    if kind == 'again':
        return f"{v:,} is on top again, from the row for {p}. It's in the list already, so we don't add it.", note, KEY if note else STEP
    return f"The row for {p} moves on. Its next product is {ugly[i + 1]:,} times {p}, so {ugly[i + 1] * p:,}.", note, KEY if note else STEP - .2


def build(n, primes, subtitle, notes=None):
    sc = Scene('#313 Super Ugly Number: the smallest front is next', subtitle, height=600)
    notes, wide = notes or {}, max(primes) > 100
    legend = [(ACTIVE, 'smallest front'), (style('good')[1], 'just added'), (style('window')[1], 'new front of a row')]
    for e in trace(n, primes):
        kind, ugly, rows = e['kind'], e['ugly'], e['rows']
        look = {}
        if kind in ('take', 'done'):
            look[len(ugly) - 1] = 'good'
        if kind == 'again':
            look[len(ugly) - 1] = 'gold'
        if kind == 'next':
            look[e['i'] + 1] = 'window'
        cells = ChipsView([(f'{v:,}', look.get(k)) for k, v in enumerate(ugly)], f'The list, up to number {n}', size=18)
        marks = {0: 'active'} if kind in ('take', 'again') else {}
        if kind == 'next':
            marks[next(k for k, r in enumerate(rows) if r[1] == e['p'])] = 'window'
        tree = TreeView([f'x{r[1]}' if wide else str(r[0]) for r in rows], marks, {k: f'{r[0]:,}' if wide and r[0] < 10 ** 10 else '12 digits' if wide else f'{ugly[r[2]]} x {r[1]}' for k, r in enumerate(rows)})
        table = MapView([(f'times {p}', f'{v:,}', 'active' if k == 0 and kind in ('take', 'again') else 'window' if kind == 'next' and p == e['p'] else None)
                         for k, (v, p, i) in sorted(enumerate(rows), key=lambda x: x[1][1])], 'Front of each row', ('row', 'next product'))
        key = (kind, e['value'], e['p']) if 'value' in e else kind
        cap, sub, hold = words(e, notes.get(key, ''))
        sc.frame([cells, TextView([], 'The heap, smallest on top'), tree], cap, sub, hold, legend=legend, side=table, counters={'numbers': f'{len(ugly)} of {n}'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, primes, want in SAMPLES:                              # both first attempts pass LeetCode's examples
        assert move_two(n, primes) == in_32_bits(n, primes) == by_testing(n, primes) == want
    assert move_two(*HARD_TIE) == 30 and by_testing(*HARD_TIE) == 32
    assert in_32_bits(*HARD_BITS) == -1884551039 and by_testing(*HARD_BITS) == 991026973
    return [
        (build(*HARD_TIE, 'Hard example: a number in three rows. n = 19, primes = [2,3,5]. Answer: 32.', NOTES_TIE),
         "When two rows show the same number, move both. That passes both of LeetCode's examples. But 30 is in three rows here. The third one stays, 30 is added twice, and you'd return 30."),
        (build(*HARD_BITS, 'Hard example: a waiting product is too large. n = 10, primes = [991,997]. Answer: 991026973.', NOTES_BITS),
         "The answer fits into 32 bits, so use 32 bits for everything. That passes both of LeetCode's examples. Here, 991 to the power of 4 turns negative while it's waiting. You'd return -1884551039."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'n = 12, primes = [2,7,13,19]', NOTES_MAIN)
    finish(sc, 313, "Watch the 14: it's at the front of two rows, but it's only added once. Both rows have to move on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
