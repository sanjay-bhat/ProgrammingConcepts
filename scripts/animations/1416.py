#!/usr/bin/env python3
"""#1416 Restore The Array: only decide what the last number is.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('1317', 2000)                                            # LeetCode example 3
SAMPLES = [(('1000', 10000), 1), (('1000', 10), 0), (MAIN, 8)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (first digits, start of the last number) for a try, by the number of digits for
# the end of an entry, or by 'start' / 'done', and hold the frame.
# 1) Stopping at the first zero, instead of skipping only that one start.
HARD_ZERO = ('2105', 105)
NOTES_ZERO = {
    'start': "There's a zero in the middle. No number can start there. But what about the digit behind it?",
    (4, 2): "This start is no good. That says nothing about the next one, though, so keep looking.",
    (4, 3): "This one is right behind the zero, and it counts. If you'd stopped at the zero, you'd have missed it.",
    'done': "Stop looking at the first zero, and you'd return 1.",
}
# 2) Every gap can be cut or not, so 2 x 2 x 2.
HARD_GAPS = ('2115', 25)
NOTES_GAPS = {
    'start': "There are three gaps, and no zeros. If each gap could be cut or not, that'd be 8 ways.",
    (3, 0): "Here the limit gets in the way. Two gaps without a cut in a row would make a number that's too large.",
    'done': "Two times two times two is 8, but three of those have a number above 25.",
}


def by_cutting(s, k):
    """The slow, certain answer: every way to cut the string, with only good numbers in it."""
    if not s:
        return [[]]
    return [[s[:b], *rest] for b in range(1, len(s) + 1) if s[0] != '0' and int(s[:b]) <= k for rest in by_cutting(s[b:], k)]


def stop_at_zero(s, k):
    """First attempt 1: 'break' at a zero, instead of 'continue'."""
    ways = [1] + [0] * len(s)
    for i in range(1, len(s) + 1):
        for j in range(max(0, i - len(str(k))), i):
            if s[j] == '0':
                break
            if int(s[j:i]) <= k:
                ways[i] += ways[j]
    return ways[-1]


def free_gaps(s, k):
    """First attempt 2: a zero sticks to the digit before it. Every other gap can be cut or not."""
    pieces = []
    for ch in s:
        if ch == '0':
            pieces[-1] += ch
        else:
            pieces.append(ch)
    return 0 if any(int(p) > k for p in pieces) else 2 ** (len(pieces) - 1)


def trace(s, k):
    events, tries = [], []
    st = dict(dp=[], i=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=list(st['dp']), i=st['i'], tries=list(tries), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numberOfArrays(self, s: str, k: int) -> int:
            MOD = 10**9 + 7
            n = len(s)
            dp = [0] * (n + 1)
            dp[0] = 1
            max_digits = len(str(k))
            st['dp'] = dp                                       # display only
            rec('start')

            for i in range(1, n + 1):
                st['i'] = i                                     # display only
                tries.clear()                                   # display only
                for j in range(max(0, i - max_digits), i):
                    if s[j] == '0':
                        tries.append((j, 'starts with 0', 0))   # display only
                        rec('zero', j=j)
                        continue
                    num = int(s[j:i])
                    if num > k:
                        tries.append((j, 'too large', 0))       # display only
                        rec('big', j=j)
                        continue
                    dp[i] = (dp[i] + dp[j]) % MOD
                    tries.append((j, dp[j], 1))                 # display only
                    rec('add', j=j)
                rec('sum')

            try:                                                # so the step is tied to the return line
                return dp[n]
            finally:
                rec('done')

    assert Solution().numberOfArrays(s, k) == len(by_cutting(s, k))
    return events


def ways(x):
    return f"{x} way{'' if x == 1 else 's'}"


def words(e, s, k, note):
    kind, i, dp, n = e['kind'], e['i'], e['dp'], len(s)
    if kind == 'start':
        return (f"Cut the digits into numbers from 1 to {k}. No number may start with a zero.",
                note or "An empty text can be read in one way: with no numbers at all. That's the 1 on the left.", KEY if note else 3.0)
    if kind == 'done':
        return f"All {n} digits can be read in {ways(dp[n])}, so that's the answer.", note or 'Every number in the row was built from the ones on its left.', END
    if kind == 'sum':
        why = f"Added up, {s[:i]} can be read in {ways(dp[i])}." if len(e['tries']) > 1 else f"So {s[:i]} can be read in {ways(dp[i])}."
        return why, note or ('Write it down. The later digits will need it.' if i == 1 else ''), KEY if note else 1.3
    j = e['j']
    last = s[j:i]
    if kind == 'zero':
        return f"Could the last number start at this zero? No, {last} isn't written like that.", note, KEY if note else 1.6
    if kind == 'big':
        return f"The last number can't be {last}. That's more than {k}.", note, KEY if note else 1.6
    if j == 0:
        return f"The last number could be {last}. Nothing comes before it, so that's 1 way.", note, KEY if note else 1.6 if i < 3 else 1.3
    key = i == n and j == n - 2
    return (f"The last number could be {last}. Before it comes {s[:j]}, and we know that one: {ways(dp[j])}.",
            note or ("Those ways are finished. They only need this last number at the end." if key else ''), KEY if note or key else 1.6)


def build(case, subtitle, notes=None):
    s, k = case
    n = len(s)
    sc = Scene('#1416 Restore The Array: what could the last number be?', subtitle, side_width=270)
    legend = [(ACTIVE, 'last number'), (style('window')[1], 'digits before it'), (style('good')[1], 'counted')]
    for e in trace(*case):
        kind, i, j = e['kind'], e['i'], e.get('j')
        note = (notes or {}).get(kind if kind in ('start', 'done') else i if kind == 'sum' else (i, j), '')
        cells = {x: 'muted' for x in range(i, n)} if i else {}
        looks, cuts = {}, []
        if j is not None:
            cells.update({x: 'window' for x in range(j)} | {x: 'active' if kind == 'add' else 'bad' for x in range(j, i)})
            cuts = [j] if j else []
            looks = {(0, i): 'active', (0, j): 'window' if kind == 'add' else 'plain'}
        if kind in ('sum', 'done'):
            cells.update({x: 'good' for x in range(i)})
            looks = {(0, i): 'good'}
        if kind == 'start':
            looks = {(0, 0): 'good'}
        shown = [[v if c <= i else None for c, v in enumerate(e['dp'])]]
        rows = [(s[a:i], f'+ {v}' if ok else v, *(['active' if ok else 'bad'] if a == j else ['good'] if ok and kind == 'sum' else [] if ok else ['muted'])) for a, v, ok in e['tries']]
        if kind == 'done':
            got = [' '.join(g) for g in by_cutting(s, k)]
            half = len(got) if len(got) < 5 else (len(got) + 1) // 2        # more than four: two columns
            rows = [(g, got[x + half] if x + half < len(got) else '', 'good') for x, g in enumerate(got[:half])]
        cap, sub, hold = words(e, s, k, note)
        sc.frame([ArrayView(list(s), cells, title='s', indices=False, cell=58, cuts=cuts),
                  DPTableView(shown, row_labels=['ways'], col_labels=['none'] + [s[:c] for c in range(1, n + 1)], styles=looks, max_cell=58, gap=12,
                              title='In how many ways can you read the first digits?')],
                 cap, sub, hold, side=MapView(rows, 'All the ways' if kind == 'done' else 'The last number', headers=('', '') if kind == 'done' else ('number', 'ways before'), empty='(nothing yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert len(by_cutting(*case)) == stop_at_zero(*case) == free_gaps(*case) == want
    assert len(by_cutting(*HARD_ZERO)) == 2 and stop_at_zero(*HARD_ZERO) == 1
    assert len(by_cutting(*HARD_GAPS)) == 5 and free_gaps(*HARD_GAPS) == 8
    return [
        (build(HARD_ZERO, 'Hard example: s = "2105", k = 105. Answer: 2.', NOTES_ZERO),
         "No number starts with a zero, so stop looking when you meet one. With 'break' in place of 'continue', all three of LeetCode's examples still pass. "
         "Here you'd never get to the 5 behind the zero, and you'd return 1. There are 2 ways: 2, 105 and 2, 10, 5."),
        (build(HARD_GAPS, 'Hard example: s = "2115", k = 25. Answer: 5.', NOTES_GAPS),
         "Every gap between two digits can be cut or not, so multiply 2 by itself once for each gap. That passes all three examples, because there k is either "
         "very large or stops everything. Here you'd get 8, but three of those have a number above 25. The answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: s = "1317", k = 2000')
    finish(sc, 1416, "Watch the last digit: each possible last number leaves some digits in front, and the number of ways for those is already in the row.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
