#!/usr/bin/env python3
"""#1312 Minimum Insertion Steps to Make a String Palindrome: compare the string with itself, written backward.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'mbadm'                                                   # LeetCode example 2
SAMPLES = [('zzazz', 0), (MAIN, 2), ('leetcode', 5)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (row, column) of the table or by the kind of step, and hold the frame.
# 1) Counting the letters without a twin.
HARD_TWINS = 'abcabc'
NOTES_TWINS = {
    'start': "Every letter occurs exactly twice. So everyone has a partner already, and the answer is 0. Right?",
    (3, 1): "This c and its twin at the end can be a pair. But then the a and the b in front of it are left out.",
    'done': "Count the letters without a twin, and you'd return 0. But the twins stand in the wrong places.",
}
# 2) Walking in from both ends, and skipping the side that lets the next letters fit.
HARD_PEEK = 'cbbacb'
NOTES_PEEK = {
    'start': "The two ends are c and b. Skip the c, and two b's meet. Skip the b, and two c's meet. Which one is better?",
    (1, 2): "The first c and the other c can be a pair. Whoever skips the first one because the b's fit loses that.",
    (6, 6): "The table never had to choose between the two ends. It has kept both ways, and the better one wins.",
    'done': "Skip the c at the start because the b's fit, and you'd need 3 insertions.",
}


def pieces(s):
    """(cost, plan) by trying both ends: independent of the notebook's method."""
    @lru_cache(None)
    def go(i, j):
        if i > j:
            return 0, ()
        if i == j:
            return 0, ((s[i], 'good'),)
        if s[i] == s[j]:
            cost, mid = go(i + 1, j - 1)
            return cost, ((s[i], 'good'), *mid, (s[j], 'good'))
        (a, left), (b, right) = go(i + 1, j), go(i, j - 1)
        if a <= b:
            return a + 1, ((s[i], 'plain'), *left, (s[i], 'active'))
        return b + 1, ((s[j], 'active'), *right, (s[j], 'plain'))
    return go(0, len(s) - 1)


def count_odd(s):
    """First attempt 1: every letter without a twin costs one, except the middle one."""
    return max(0, sum(s.count(c) % 2 for c in set(s)) - 1)


def peek(s):
    """First attempt 2: from both ends; if they differ, skip the side that lets the next letters fit."""
    i, j, cost = 0, len(s) - 1, 0
    while i < j:
        if s[i] == s[j]:
            i, j = i + 1, j - 1
            continue
        cost += 1
        if s[i + 1] == s[j] or s[i] != s[j - 1]:
            i += 1
        else:
            j -= 1
    return cost


def trace(s):
    events = []
    st = dict(lcs=[], known=set())

    def rec(kind, i=0, j=0):
        st['known'].add((i, j))
        events.append(dict(kind=kind, i=i, j=j, lcs=[r[:] for r in st['lcs']], known=set(st['known'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minInsertions(self, s: str) -> int:
            n = len(s)
            rev = s[::-1]
            lcs = [[0] * (n + 1) for _ in range(n + 1)]
            st['lcs'] = lcs                                     # display only
            rec('start')

            for i in range(1, n + 1):
                for j in range(1, n + 1):
                    if s[i - 1] == rev[j - 1]:
                        lcs[i][j] = lcs[i - 1][j - 1] + 1
                        rec('pair', i, j)
                    else:
                        lcs[i][j] = max(lcs[i - 1][j], lcs[i][j - 1])
                        rec('differ', i, j)

            try:                                                # so the step is tied to the return line
                return n - lcs[n][n]
            finally:
                rec('done', n, n)

    assert Solution().minInsertions(s) == pieces(s)[0]
    return events


def words(e, s, note, first):
    k, i, j, n = e['kind'], e['i'], e['j'], len(s)
    v = e['lcs'][i][j]
    if k == 'start':
        return ("Write the string backward, and look for the longest string that's hidden in both.",
                note or "Those letters can stay as they are. Every other letter needs one inserted partner.", KEY)
    if k == 'done':
        plan = ''.join(c for c, _ in pieces(s)[1])
        return (f"{n} letters, and {v} of them can stay. So {n - v} {'is' if n - v == 1 else 'are'} inserted, for example {plan}.",
                note or "Green letters stay. Each of the white ones got an orange partner.", END)
    a, b = s[i - 1], s[::-1][j - 1]
    if k == 'pair':
        d = e['lcs'][i - 1][j - 1]
        last = i == j == n
        return (f"Both end with {a}. Use the pair: 1 more than the {d} diagonally before it, so {v}.",
                note or ("The blue cell is the best result without these two letters." if first else
                         f"That was the last cell. {v} letters can stay." if last else ''), KEY if note or first or last else 1.6)
    return (f"{a} and {b} differ. Take the larger one of above and left: {v}.",
            note or ("At least one of the two letters isn't needed here, so leave it out." if first else ''), KEY if note else STEP if first else 0.8)


def build(s, subtitle, notes=None):
    n, back = len(s), s[::-1]
    sc = Scene('#1312 Make a String a Palindrome', subtitle, side_width=250)
    legend = [(ACTIVE, 'this cell'), (style('window')[1], 'where the number comes from'), (style('good')[1], 'can stay')]
    seen = set()
    for e in trace(s):
        k, i, j = e['kind'], e['i'], e['j']
        note = (notes or {}).get((i, j) if k in ('pair', 'differ') else k, '')
        looks = {(0, c): 'muted' for c in range(n + 1)} | {(r, 0): 'muted' for r in range(n + 1)}
        rows = []
        if k in ('pair', 'differ'):
            looks[i, j] = 'good' if k == 'pair' else 'active'
            up, left = e['lcs'][i - 1][j], e['lcs'][i][j - 1]
            looks[(i - 1, j - 1) if k == 'pair' else (i - 1, j) if up > left else (i, j - 1)] = 'window'
            rows = [('forward', s[:i]), ('backward', back[:j]), ('shared', str(e['lcs'][i][j]), 'good' if k == 'pair' else 'active')]
        if k == 'done':
            looks[n, n] = 'good'
            rows = [('letters', str(n)), ('can stay', str(e['lcs'][n][n]), 'good'), ('insert', str(n - e['lcs'][n][n]), 'active')]
        shown = [[e['lcs'][r][c] if r * c == 0 or (r, c) in e['known'] else None for c in range(n + 1)] for r in range(n + 1)]
        cap, sub, hold = words(e, s, note, k not in seen)
        seen.add(k)
        if k == 'done':
            plan = pieces(s)[1]
            top = ArrayView([c for c, _ in plan], {x: st for x, (_, st) in enumerate(plan)}, indices=False, cell=46)
        else:
            top = ArrayView(list(s), {x: 'window' for x in range(i)} | ({i - 1: 'good' if k == 'pair' else 'active'} if i else {}),
                            indices=False, cell=46)
        table = TableView(shown, row_labels=['-', *s], col_labels=['-', *back], styles=looks)
        sc.frame([top, table], cap, sub, hold, side=MapView(rows, 'So far' if k != 'done' else 'Result', headers=('', ''), empty='(nothing yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert pieces(s)[0] == count_odd(s) == peek(s) == want
    assert pieces(HARD_TWINS)[0] == 3 and count_odd(HARD_TWINS) == 0
    assert pieces(HARD_PEEK)[0] == 2 and peek(HARD_PEEK) == 3
    return [
        (build(HARD_TWINS, 'Hard example: s = "abcabc". Every letter has a twin. Answer: 3.', NOTES_TWINS),
         "Count the letters that occur an odd number of times. Each needs a partner, except the one in the middle. That passes all three of LeetCode's "
         "examples. Here every letter occurs twice, so you'd return 0. But the order is wrong, and the answer is 3."),
        (build(HARD_PEEK, 'Hard example: s = "cbbacb". Both ends could be skipped. Answer: 2.', NOTES_PEEK),
         "Walk in from both ends. If the letters differ, look one further and skip the side that fits then. That passes all three examples too. Here both "
         "sides fit after one skip. Skip the c first, and you end up with 3 insertions. The answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: s = "mbadm"')
    finish(sc, 1312, "Watch the last cell: the two outer letters are a pair as well, and that makes 3 letters that can stay.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
