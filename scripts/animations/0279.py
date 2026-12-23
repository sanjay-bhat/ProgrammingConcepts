#!/usr/bin/env python3
"""#279 Perfect Squares: try every square as the last one, and look up the rest.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 12                                                       # LeetCode example 1
SAMPLES = [(12, 3), (13, 2)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (i, j), by i (its last square) or 'done', and hold the frame.
# 1) The four-squares theorem, half remembered: "4 if n is 7 more than a multiple of 8".
HARD_MOD = 28
NOTES_MOD = {
    7: "7 is the smallest number that needs four squares. The next ones are 15 and 23, always 8 apart.",
    23: "So far, a number needs four squares exactly when it's 7 more than a multiple of 8. It's tempting to use that as the rule.",
    (28, 1): "28 is 4 more than a multiple of 8, so that rule says it doesn't need four. Let's see what the table says.",
    'done': "28 is 4 times 7, and a factor of 4 changes nothing. Forget to divide it out, and you'd answer 3.",
}
# 2) "Try every first square, then keep taking the biggest one that fits."
HARD_FIRST = 48
NOTES_FIRST = {
    12: "Always taking the biggest square gives 4 here. So people repair it: try every first square, and be greedy after that.",
    32: "32 is 16 plus 16. The biggest square that fits is 25, and that would leave 7, which needs four more.",
    (48, 4): "Take a 16, and 32 is left. The table knows that 32 is 16 plus 16. Greedy would take the 25.",
    (48, 6): "The biggest square leaves 12, and that needs three more.",
    'done': "Pick the first square freely and be greedy after that, and you'd answer 4. Every step needs the free choice, not just the first.",
}


def fewest(n):
    """The slow, certain answer: which sums can be reached with 1 square, with 2, with 3..."""
    sums, k = {0}, 0
    while n not in sums:
        sums, k = {s + j * j for s in sums for j in range(1, math.isqrt(n) + 1) if s + j * j <= n}, k + 1
    return k


def is_square(x):
    return math.isqrt(x) ** 2 == x


def half_theorem(n):
    """First attempt 1: 1 for a square, 2 for a sum of two, 4 if n % 8 == 7, otherwise 3."""
    if is_square(n):
        return 1
    if any(is_square(n - j * j) for j in range(1, math.isqrt(n) + 1)):
        return 2
    return 4 if n % 8 == 7 else 3


def greedy(n):
    k = 0
    while n:
        n, k = n - math.isqrt(n) ** 2, k + 1
    return k


def first_then_greedy(n):
    """First attempt 2: try every first square, then always take the biggest."""
    return min(1 + greedy(n - j * j) for j in range(1, math.isqrt(n) + 1))


def trace(n):
    events, tried = [], []

    def rec(kind, dp, **kw):
        events.append(dict(kind=kind, dp=list(dp), tried=list(tried), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def numSquares(self, n: int) -> int:
            dp = [float('inf')] * (n + 1)
            dp[0] = 0
            rec('start', dp)
            for i in range(1, n + 1):
                tried.clear()
                j = 1
                while j * j <= i:
                    dp[i] = min(dp[i], dp[i - j * j] + 1)
                    tried.append((j, dp[i - j * j] + 1))
                    rec('try', dp, i=i, j=j, last=(j + 1) ** 2 > i)
                    j += 1
            try:                                               # so the step is tied to the return line
                return dp[n]
            finally:
                rec('done', dp)

    assert Solution().numSquares(n) == fewest(n)
    return events


def pieces(dp, n):
    """Which squares make up the answer (display only)."""
    out = []
    while n:
        j = next(j for j in range(math.isqrt(n), 0, -1) if dp[n - j * j] + 1 == dp[n])
        out.append(j * j)
        n -= j * j
    return out


def squares(k):
    return f"{k} square{'' if k == 1 else 's'}"


def words(e, n, notes):
    k, dp, own = e['kind'], e['dp'], notes is None
    if k == 'start':
        return ("One place for every number from 0 up. 0 needs no squares, and the rest aren't known yet.",
                "Each place will hold the fewest squares that add up to that number.", STEP if not own else 2.2)
    if k == 'done':
        how = ' + '.join(map(str, pieces(dp, n)))
        return (f"The last place says {dp[n]}: {n} = {how}.",
                (notes or {}).get('done') or "About n times the square root of n steps, and one stored answer per number.", END)
    i, j = e['i'], e['j']
    sq, rest = j * j, i - j * j
    total = dp[rest] + 1
    note = (notes or {}).get((i, j)) or ((notes or {}).get(i) if e['last'] else None)
    if not own and (i, j) not in notes and i != n:             # one frame per number
        how = ' + '.join(map(str, pieces(dp, i)))
        return (f"{i} needs {squares(dp[i])}: {how}.", note or '', KEY if note else 0.8)
    if rest == 0:
        return (f"{i} is a square itself. Take {sq} and nothing is left, so it needs 0 + 1 = 1.",
                note or ("That's what the 0 at the start is for." if own and i == 4 else ''), KEY if note or own and i == 4 else STEP)
    best = min(t for _, t in e['tried'])
    before = min([t for _, t in e['tried'][:-1]], default=None)
    head = f"{i}: take {sq}, and {rest} is left, which needs {dp[rest]}. That makes {total}."
    if own and i == n and j == 2:
        return head, "Better than the 4 we had. So the best rest is 8, and 8 is 4 plus 4.", KEY
    if own and i == n and e['last']:
        return head, "Worse! The biggest square isn't the best one here. That's why we try them all.", KEY
    tail = '' if before is None else f"Better than {before}, so keep it." if total < before else f"No better than {best}."
    return head, note or (tail if i == n or total < (before or 0) else ''), KEY if note else (STEP if i == n or before and total < before else 0.9)


def build(n, subtitle, notes=None):
    sc = Scene('#279 Perfect Squares: which square comes last?', subtitle, side_width=270)
    per = 13 if n < 13 else 10                                 # numbers per row of the table
    rows = (n + per) // per
    legend = [(ACTIVE, 'being worked out'), (style('window')[1], 'looked up'), (style('good')[1], 'part of the answer')]
    root = math.isqrt(n)
    for e in trace(n):
        k, dp = e['kind'], e['dp']
        whole = notes is not None and k == 'try' and (e['i'], e['j']) not in notes and e['i'] != n
        if whole and not e['last']:                            # hard examples: one step per number
            continue
        at = lambda x: (x // per, x % per)
        vals = [[('' if r * per + c > n else '∞' if dp[r * per + c] == float('inf') else dp[r * per + c])
                 for c in range(per)] for r in range(rows)]
        st = {at(x): 'plain' if dp[x] < float('inf') else 'muted' for x in range(rows * per) if x <= n}
        st.update({at(x): 'muted' for x in range(n + 1, rows * per)})
        links, sty = [], {}
        side = []
        if k == 'try':
            i, j = e['i'], e['j']
            st[at(i)] = 'active'
            best = min(t for _, t in e['tried'])
            show = [jj for jj, t in e['tried'] if t == best][-1] if whole else j
            src = i - show * show
            st[at(src)] = 'window'
            links = [dict(src=at(src), dst=at(i), label=f'+{show * show}', lift=(34 + 5 * show * show if rows == 1 else 22 if at(src)[0] == at(i)[0] else 0))]
            sty = {show - 1: 'active'}
            side = [(f'last is {jj * jj}', f'{t - 1} + 1 = {t}', 'good' if t == best else 'plain') for jj, t in e['tried']]
        if k == 'done':
            x = n
            for s in pieces(dp, n):
                st[at(x)] = 'good'
                sty[math.isqrt(s) - 1] = 'good'
                x -= s
            side = [('last square', s, 'good') for s in pieces(dp, n)]
        tiles = ArrayView([(j + 1) ** 2 for j in range(root)], styles=sty, title='squares', indices=False, cell=46)
        heads = [str(c) for c in range(per)] if rows == 1 else [f'+{c}' for c in range(per)]
        labels = ['dp'] if rows == 1 else [str(r * per) for r in range(rows)]
        table = DPTableView(vals, row_labels=labels, col_labels=heads, styles=st, links=links, max_cell=46 if rows > 1 else 42,
                            font=17, gap=6)
        space = [TextView([''] * 2, size=14)] if rows == 1 else []   # room for the arrow above the row
        views = [tiles] + space + [table]
        if rows == 1 and k != 'start':                         # the squares behind the best answer so far
            x = n if k == 'done' else e['i']
            jj = math.isqrt(pieces(dp, n)[0]) if k == 'done' else [t for t in e['tried'] if t[1] == dp[x]][-1][0]
            used = [jj * jj] + (pieces(dp, x - jj * jj) if x > jj * jj else [])
            views += [TextView(['']), ArrayView(used, styles={q: 'good' if k == 'done' else 'gold' for q in range(len(used))},
                                                title=f'best for {x} ', indices=False, cell=46)]
        cap, sub, hold = words(e, n, notes)
        title = 'The squares used' if k == 'done' else f"Choices for {e['i']}" if k == 'try' else 'Choices'
        sc.frame(views, cap, sub, hold, side=MapView(side, title, headers=('', '') if k == 'done' else ('which', 'how many'), empty='(nothing tried yet)'),
                 counters={'n': n}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                    # both first attempts pass both samples
        assert fewest(n) == half_theorem(n) == first_then_greedy(n) == want
    assert fewest(HARD_MOD) == 4 and half_theorem(HARD_MOD) == 3
    assert fewest(HARD_FIRST) == 3 and first_then_greedy(HARD_FIRST) == 4
    return [
        (build(HARD_MOD, 'Hard example: n = 28, which breaks the half-remembered theorem. Answer 4.', NOTES_MOD),
         "There's a theorem about which numbers need four squares, and people often remember half of it: the ones that are 7 more than "
         "a multiple of 8. That passes both samples and answers 3 here. The answer is 4, because 28 is 4 times 7."),
        (build(HARD_FIRST, 'Hard example: n = 48 = 16 + 16 + 16, where one free choice is not enough. Answer 3.', NOTES_FIRST),
         "Trying every first square, and then always taking the biggest one that fits, passes both samples and is right for every number up "
         "to 47. For 48 it answers 4. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'n = 12. Every number is worked out from smaller ones that are already in the table.')
    finish(sc, 279, "Watch the last three steps, when 12 tries the 1, the 4 and the 9. The biggest square leaves a bad rest, and the 4 in the middle wins.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
