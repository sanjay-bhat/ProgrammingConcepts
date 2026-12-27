#!/usr/bin/env python3
"""#440 K-th Smallest in Lexicographical Order: count a block of numbers, then skip it or go in.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Each row of the table is one level: the numbers with the
same beginning and one more digit. Only the blocks that we go into get a row.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = (125, 27)                                                 # LeetCode's examples are (13, 2) and (1, 1)
SAMPLES = [((13, 2), 10), ((1, 1), 1)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's examples.
# Notes are keyed by (kind of step, number we're at), or by the kind alone.
# 1) Counting full blocks, as if n didn't cut any of them off.
HARD_CUT = (105, 21)
NOTES_CUT = {
    'start': "The numbers stop at 105. That cuts the block of the 1 off, long before 199.",
    ('count', 1): "A full block would have 1 plus 10 plus 100 numbers, so 111. But only 17 of them exist here.",
    ('skip', 1): "With 111, we'd have gone in here, and ended up at 19.",
    'done': "If you count full blocks, you get 19.",
}
# 2) Counting with 32-bit numbers.
BILLION = 10 ** 9
HARD_BITS = (BILLION, 555555559)
NOTES_BITS = {
    'start': "Now there are a billion numbers. The number that we're looking for has only three digits.",
    ('count', 3): "The next range would start at 3 billion. That's larger than n, so we stop. In 32 bits, it'd turn into a negative number, and the loop would go on.",
    ('skip', 5): "Five steps, and more than 555 million numbers are behind us.",
    'done': "With 32-bit numbers, the counts go wrong at the 3, and the answer would be 209491782.",
}


def fmt(x):
    return f'{x:,}'


def by_walking(n, k):
    """The slow, certain answer: sort as text."""
    return sorted(range(1, n + 1), key=str)[k - 1]


def place(n, x):
    """The place of x in 1..n, without the solution's counting: a check for inputs that are too large to sort."""
    s, total = str(x), 0
    for digits in range(1, len(str(n)) + 1):
        top = int(s[:digits]) if digits <= len(s) else int(s + '0' * (digits - len(s))) - 1
        total += max(0, min(top, n, 10 ** digits - 1) - 10 ** (digits - 1) + 1)
    return total


def solve(n, k, cut=True, wrap=lambda x: x):
    """The same method with a fault. First attempt 1: cut=False counts full blocks. First attempt 2: wrap keeps 32 bits."""
    cur, k = 1, k - 1
    while k > 0:
        count, first, last = 0, cur, wrap(cur + 1)
        while first <= n:
            count = wrap(count + wrap((min(last, n + 1) if cut else last) - first))
            first, last = wrap(first * 10), wrap(last * 10)
        if count <= k:
            k, cur = wrap(k - count), wrap(cur + 1)
        else:
            k, cur = k - 1, wrap(cur * 10)
    return cur


def bits_32(x):
    return (x + 2 ** 31) % 2 ** 32 - 2 ** 31


def trace(n, k):
    events, ranges, seen = [], [], {}
    st = dict(rows=[None])                                       # the block that each row of the table belongs to

    def rec(kind, cur, k, at=None, count=None):
        events.append(dict(kind=kind, cur=cur, k=k, at=at, count=count, ranges=list(ranges), rows=list(st['rows']), seen=dict(seen)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findKthNumber(self, n: int, k: int) -> int:
            cur = 1
            k -= 1
            rec('start', cur, k)

            while k > 0:
                ranges.clear()                                   # display only
                count = self.count_block(cur, n)
                rec('count', cur, k, count=count)
                at = cur                                         # display only
                if count <= k:
                    k -= count
                    cur += 1
                    seen[at] = 'muted'                           # display only
                    rec('skip', cur, k, at, count)
                else:
                    k -= 1
                    cur *= 10
                    seen[at] = 'window'                          # display only
                    st['rows'].append(at)                        # display only
                    rec('enter', cur, k, at, count)
            ranges.clear()                                       # display only
            try:                                                 # so the last step is tied to the return line
                return cur
            finally:
                rec('done', cur, k)

        def count_block(self, cur: int, n: int) -> int:
            count = 0
            first, last = cur, cur + 1
            while first <= n:
                count += min(last, n + 1) - first
                ranges.append((first, min(last, n + 1) - 1))     # display only
                first *= 10
                last *= 10
            return count

    answer = Solution().findKthNumber(n, k)
    assert place(n, answer) == k and (n > 10 ** 5 or answer == by_walking(n, k))
    return events


def words(e, n, note, first):
    kind, cur, k, at, count = e['kind'], e['cur'], e['k'], e['at'], e['count']
    hold = KEY if note or first else STEP
    if kind == 'start':
        return f"We're at the 1, the first number in dictionary order. We have {fmt(k)} more places to go.", note or "Walking them one by one works, but there's a faster way.", KEY
    if kind == 'count':
        spans = [fmt(a) if a == b else f'{fmt(a)} to {fmt(b)}' for a, b in e['ranges']]
        if len(spans) > 3:
            spans = spans[:2] + ['and so on']
        cap = (f"Only one number starts with {fmt(cur)}: the {fmt(cur)} itself." if count == 1 else
               f"How many numbers start with {fmt(cur)}? {', '.join(spans)}: that's {fmt(count)}.")
        cut = f"The last range stops at {fmt(n)}, because the numbers end there." if e['ranges'][-1][1] == n and count > 1 and n < 10 ** 5 else ''
        return cap, note or cut, KEY if note else 1.8
    if kind == 'skip':
        rest = 'nothing is left to go' if k == 0 else f'there {"is" if k == 1 else "are"} {fmt(k)} left to go'
        block = "it" if count == 1 else f"all {fmt(count)} numbers"
        return f"Our place comes later, so skip {block}. We're at {fmt(cur)}, and {rest}.", note or ("All of that in a single step." if first else ''), hold
    if kind == 'enter':
        rest = 'Nothing is left to go.' if k == 0 else f'Now {fmt(k)} to go.'
        return (f"That's more than the {fmt(k + 1)} we have to go, so our number is in this block. Go in, to {fmt(cur)}. {rest}",
                note or (f"The {fmt(at)} itself comes first in its block, so that's one place." if first else ''), hold)
    return f"No places are left to go, so this is it. The answer is {fmt(cur)}.", note or "We didn't have to look at every number on the way.", END


def build(case, subtitle, notes=None):
    n, k = case
    events, notes, met = trace(n, k), notes or {}, set()
    deep = max(len(e['rows']) for e in events)
    long = max(len(e['ranges']) for e in events)
    sc = Scene('#440 K-th Smallest in Dictionary Order: skip a block, or go in', subtitle, side_width=250, height=max(310 + 68 * deep, 420 + 36 * long))
    legend = [(ACTIVE, 'we are here'), (style('muted')[1], 'skipped with its block'), (style('window')[1], 'we went in'), (style('good')[1], 'the answer')]
    for e in events:
        kind, cur = e['kind'], e['cur']
        note = notes.get((kind, e['at'] if e['at'] is not None else cur), notes.get(kind, ''))
        cap, sub, hold = words(e, n, note, kind not in met)
        met.add(kind)
        values, looks, where = [], {}, {}
        for r, block in enumerate(e['rows']):
            row = [None if block is None and d == 0 else d if block is None else block * 10 + d for d in range(10)]
            values.append([v if v is not None and v <= n else None for v in row])
            for c, v in enumerate(values[-1]):
                looks[r, c] = 'muted' if v is None else e['seen'].get(v, 'plain')
                where[v] = (r, c)
        looks[where[cur]] = 'good' if kind == 'done' else 'active'
        links = [dict(src=where[a], dst=where[a * 10], color=style('window')[1]) for a in e['rows'][1:]]
        labels = ['1 digit' if r == 0 else f'{r + 1} digits' for r in range(len(values))]
        rows = [(fmt(a) if a == b else f'from {fmt(a)}', fmt(b - a + 1)) for a, b in e['ranges']]
        if rows:
            rows.append(('together', fmt(sum(b - a + 1 for a, b in e['ranges'])), 'good'))
        block = e['at'] if e['at'] is not None else cur
        sc.frame(DPTableView(values, row_labels=labels, styles=looks, rings=[(where[cur], ACTIVE)], links=links, max_cell=54, gap=13), cap, sub, hold, legend=legend,
                 side=MapView(rows, f'Starting with {fmt(block)}' if rows else 'The block', headers=('numbers', 'how many'), empty='(nothing to count)'),
                 counters={'places to go': fmt(e['k'])})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (n, k), want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert by_walking(n, k) == solve(n, k) == solve(n, k, cut=False) == solve(n, k, wrap=bits_32) == want
    assert by_walking(*HARD_CUT) == 22 and solve(*HARD_CUT, cut=False) == 19
    assert place(BILLION, 600) == HARD_BITS[1] and solve(*HARD_BITS, wrap=bits_32) == 209491782
    return [
        (build(HARD_CUT, 'Hard example: n = 105, k = 21. The numbers end in the middle of a block. Answer: 22.', NOTES_CUT),
         "If you count every block as if it were full, LeetCode's examples still come out right. But here, the numbers stop at 105, and the block of the 1 has "
         "17 numbers and not 111. You'd go in instead of skipping it, and get 19. The answer is 22."),
        (build(HARD_BITS, 'Hard example: n = 1,000,000,000, k = 555,555,559. Answer: 600.', NOTES_BITS),
         "The input and the answer fit into 32 bits, so it's easy to count in 32 bits, too. But the ranges are multiplied by ten until they're larger than n, and "
         "3 billion doesn't fit any more. The count becomes nonsense, and you'd get 209491782. The answer is 600."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'n = 125, k = 27. The order starts with 1, 10, 100, 101 and so on. Which number is at place 27?')
    finish(sc, 440, "Watch the 10: we count its 11 numbers without looking at them, and then skip them all in one step.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
