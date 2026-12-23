#!/usr/bin/env python3
"""#264 Ugly Number II: merge three sorted rows, 2x, 3x and 5x the list so far.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 10                                                       # LeetCode example 1
SAMPLES = [(10, 12), (1, 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, the number being added) or by 'start' / 'done', and hold the frame.
# 1) "Ugly means divisible by 2, 3 or 5."
HARD_DIV = 11
NOTES_DIV = {
    'start': "Numbers are only ever built from ugly numbers, so nothing with a 7 in it can get in.",
    ('pick', 8): "7 is missing, so 14 can't turn up either: it would have to be 2 times 7.",
    'done': "Count every number that 2, 3 or 5 divides, and 14 counts too. You'd answer 14.",
}
# 2) if / if / elif: 3 and 5 share a branch, because every tie so far involved the 2.
HARD_TIE = 12
NOTES_TIE = {
    ('move', 6): "The first tie is between 2 and 3.",
    ('move', 10): "The second is between 2 and 5. So it's tempting to check the 2 on its own, and then either the 3 or the 5.",
    ('pick', 15): "And here's a tie without the 2: it's 3 times 5, and 5 times 3.",
    ('move', 15): "Write else-if for the 5, and its pointer stays put. Then 15 comes up again in the next round.",
    'done': "With the else-if, 15 is in the list twice, and you'd answer 15.",
}


def ugly(n):
    """The slow, certain answer: divide out 2, 3 and 5, and see if 1 is left."""
    x = found = 0
    while found < n:
        x += 1
        y = x
        for p in (2, 3, 5):
            while y % p == 0:
                y //= p
        found += y == 1
    return x


def divisible(n):
    """First attempt 1: count the numbers that 2, 3 or 5 divides."""
    x = found = 0
    while found < n:
        x += 1
        found += x == 1 or x % 2 == 0 or x % 3 == 0 or x % 5 == 0
    return x


def else_if(n):
    """First attempt 2: the 3 and the 5 share an if / else-if."""
    dp, i2, i3, i5 = [1], 0, 0, 0
    while len(dp) < n:
        a, b, c = dp[i2] * 2, dp[i3] * 3, dp[i5] * 5
        dp.append(min(a, b, c))
        if dp[-1] == a:
            i2 += 1
        if dp[-1] == b:
            i3 += 1
        elif dp[-1] == c:
            i5 += 1
    return dp[-1]


def trace(n):
    events = []

    def rec(kind, dp, known, ptr, nxt=None, row=None):
        events.append(dict(kind=kind, dp=list(dp[:known]), ptr=ptr, next=nxt, row=row))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def nthUglyNumber(self, n: int) -> int:
            dp = [0] * n
            dp[0] = 1
            i2 = i3 = i5 = 0
            rec('start', dp, 1, (i2, i3, i5))
            for i in range(1, n):
                next2, next3, next5 = dp[i2] * 2, dp[i3] * 3, dp[i5] * 5
                dp[i] = min(next2, next3, next5)
                rec('pick', dp, i + 1, (i2, i3, i5), (next2, next3, next5))
                if dp[i] == next2: i2 += 1
                rec('move', dp, i + 1, (i2, i3, i5), (next2, next3, next5), 2)
                if dp[i] == next3: i3 += 1
                rec('move', dp, i + 1, (i2, i3, i5), (next2, next3, next5), 3)
                if dp[i] == next5: i5 += 1
                rec('move', dp, i + 1, (i2, i3, i5), (next2, next3, next5), 5)
            try:                                               # so the step is tied to the return line
                return dp[-1]
            finally:
                rec('done', dp, n, (i2, i3, i5))

    assert Solution().nthUglyNumber(n) == ugly(n)
    return events


def nth(n):
    return f"{n}{'th' if n % 100 in (11, 12, 13) else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def words(e, n, notes):
    k, dp, own = e['kind'], e['dp'], notes is None
    v = dp[-1]
    note = (notes or {}).get(k if k in ('start', 'done') else (k, v))
    if k == 'start':
        return ("The list starts with 1. Below it are the same numbers, times 2, times 3 and times 5.",
                note or "Every other ugly number is an earlier one times 2, 3 or 5. So the next one is always in one of the three rows.", KEY)
    if k == 'done':
        return (f"The list has {n} numbers, so the {nth(n)} ugly number is {v}.",
                note or "A fixed amount of work for each number: O(n) time, and O(n) memory for the list.", END)
    who = [p for p, x in zip((2, 3, 5), e['next']) if x == v]
    if k == 'pick':
        a, b, c = e['next']
        sub = note or ("The smallest one has to be next. Any other choice would skip it." if own and len(dp) == 2 else '')
        return f"The next in each row: {a}, {b} and {c}. The smallest is {v}, so add {v}.", sub, KEY if sub else 1.6
    if len(who) == 1:
        return (f"Only the row for {who[0]} had the {v}, so only its marker moves on.",
                note or "Its next number is 2 times the 2 we just added. The rows grow with the list.", STEP)
    return (f"The rows for {who[0]} and {who[1]} both had the {v}. Move both markers.",
            note or (f"Move only one, and the {v} would be added twice." if own else ''), KEY if note or own else STEP)


def build(n, subtitle, notes=None):
    sc = Scene('#264 Ugly Number II: merge three rows', subtitle, side_width=250)
    legend = [(ACTIVE, 'next in its row'), (style('gold')[1], 'the smallest, added to the list'), (style('muted')[1], 'used up')]
    for e in trace(n):
        k, dp, ptr = e['kind'], e['dp'], e['ptr']
        if k == 'move':                                        # plain moves show in the next step
            who = [p for p, x in zip((2, 3, 5), e['next']) if x == dp[-1]]
            if e['row'] != who[-1]:                            # one step, once the last of them has moved
                continue
            if len(dp) == n or len(who) == 1 and (len(dp) > 2 or notes is not None):
                continue
        m = len(dp)
        shown = m - 1 if k == 'pick' else m                    # the new number isn't multiplied until it's in the list
        rows = [[dp[c] if c < m else None for c in range(n)]]
        rows += [[dp[c] * p if c < shown else None for c in range(n)] for p in (2, 3, 5)]
        st = {(0, c): 'plain' if c < m else 'muted' for c in range(n)}
        for r, i in enumerate(ptr, 1):
            for c in range(n):
                st[(r, c)] = 'muted' if c < i or c >= shown else 'active' if c == i and k != 'done' else 'plain'
        if k == 'pick':
            st[(0, m - 1)] = 'gold'
            for r, (i, x) in enumerate(zip(ptr, e['next']), 1):
                if x == dp[-1]:
                    st[(r, i)] = 'gold'
        if k == 'done':
            st[(0, n - 1)] = 'good'
        side = [(f'i{p}', str(i)) for p, i in zip((2, 3, 5), ptr)]
        if k == 'pick':
            side += [(f'next{p}', f'{dp[i]} x {p} = {x}', 'gold' if x == dp[-1] else 'plain')
                     for p, i, x in zip((2, 3, 5), ptr, e['next'])]
        cap, sub, hold = words(e, n, notes)
        sc.frame(DPTableView(rows, row_labels=['dp', 'x 2', 'x 3', 'x 5'], col_labels=[str(c) for c in range(n)], styles=st, max_cell=52, font=17),
                 cap, sub, hold, side=MapView(side, 'Variables', headers=('name', 'value')), counters={'found': f'{m} of {n}'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                    # both first attempts pass both samples
        assert ugly(n) == divisible(n) == else_if(n) == want
    assert ugly(HARD_DIV) == 15 and divisible(HARD_DIV) == 14
    assert ugly(HARD_TIE) == 16 and else_if(HARD_TIE) == 15
    return [
        (build(HARD_DIV, f'Hard example: n = {HARD_DIV}, one more than the LeetCode example. Answer 15.', NOTES_DIV),
         "Counting every number that 2, 3 or 5 divides passes both samples. One number later it goes wrong: 14 is divisible by 2, "
         "but it's also 2 times 7, so it isn't ugly. That attempt answers 14. The answer is 15."),
        (build(HARD_TIE, f'Hard example: n = {HARD_TIE}. Two rows can tie, and the 2 needn\'t be one of them. Answer 16.', NOTES_TIE),
         "Checking the 2 on its own, and then the 3 or else the 5, passes both samples, because each tie up to there involves the 2. "
         "But 15 is a tie between 3 and 5. That attempt adds it twice and answers 15. The answer is 16."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'n = {MAIN}. Ugly numbers have no prime factors other than 2, 3 and 5.')
    finish(sc, 264, "Watch the 6: it's next in two rows at once, as 3 times 2 and as 2 times 3. Both markers have to move on, or 6 would be added twice.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
