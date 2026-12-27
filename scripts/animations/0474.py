#!/usr/bin/env python3
"""#474 Ones and Zeroes: for every budget of zeros and ones, take the string or leave it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The selection marked in the side
panel is built beside the table by the same steps, and its size is checked
against the box at every step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (["10", "0001", "111001", "1", "0"], 5, 3)         # LeetCode example 1: 4

# Notes are keyed by (string number, zeros, ones), (string number, 'price') or a kind of step; they hold the frame.
MAIN_NOTES = {
    'start': "Each box is a budget: the row says how many zeros we may use, the column how many ones.",
    (0, 5, 3): "We start with the largest budget and go down. You'll see in a moment why the direction matters.",
    (1, 5, 3): "Both strings fit into the full budget now.",
    (2, 'price'): "The loops don't even start. The table stays as it is.",
    (3, 5, 3): "No zeros in the price, so we look at the same row, two ones allowed. That box still says 2.",
    (4, 5, 3): "That's the box we want. This string will be offered to the smaller budgets as well, but they don't matter any more.",
    'done': "Each string looked at every budget once: strings times m times n.",
}
# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) Shortest strings first passes both LeetCode examples. Here it buys "1" and "11" and answers 2.
HARD1 = (["11", "001", "010", "1"], 5, 3)
NOTES1 = {
    'start': "Two short strings and two long ones. Buying the shortest first would take 1 and 11, and use up all the ones.",
    (0, 5, 3): "The 11 is taken for now. Nothing's final, because every budget keeps its own answer.",
    (2, 5, 2): "Here it turns. With two ones allowed, both long strings fit, and that beats the 11 on its own.",
    (3, 5, 3): "The last one pays for the 1, and the rest buys both long strings. The 11 is out.",
    'done': "Buying the shortest strings first answers 2.",
}
# 2) Going up through the budgets picks the same string several times: 4 out of 3 strings.
HARD2 = (["0", "01", "10"], 4, 2)
NOTES2 = {
    'start': "Three strings, so the answer can't be more than 3. Going up through the budgets answers 4.",
    (0, 4, 2): "We read the box for 3 zeros. It's still 0, because we're going down. That's what we want.",
    (0, 3, 2): "Going up, the box above would hold a 2 by now, and this one would get 3. All from a single 0.",
    (1, 4, 2): "The 0 and the 01, one of each.",
    'done': "Going up answers 4, by buying the string 0 four times.",
}


def plain_solution(strs, m, n):
    """The notebook's solution, to cross-check the traced run."""
    best = [[0] * (n + 1) for _ in range(m + 1)]
    for s in strs:
        zeros = s.count('0')
        ones = len(s) - zeros
        for i in range(m, zeros - 1, -1):
            for j in range(n, ones - 1, -1):
                taken = best[i - zeros][j - ones] + 1
                if taken > best[i][j]:
                    best[i][j] = taken
    return best[m][n]


def shortest_first(strs, m, n):
    """First attempt 1: buy the shortest string that still fits, again and again."""
    count = 0
    for s in sorted(strs, key=len):
        if s.count('0') <= m and s.count('1') <= n:
            m, n, count = m - s.count('0'), n - s.count('1'), count + 1
    return count


def going_up(strs, m, n):
    """First attempt 2: the budgets from small to large."""
    best = [[0] * (n + 1) for _ in range(m + 1)]
    for s in strs:
        zeros = s.count('0')
        ones = len(s) - zeros
        for i in range(zeros, m + 1):
            for j in range(ones, n + 1):
                best[i][j] = max(best[i][j], best[i - zeros][j - ones] + 1)
    return best[m][n]


def trace(strs, m, n):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, best=[r[:] for r in best], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMaxForm(self, strs: list[str], m: int, n: int) -> int:
            nonlocal best
            best = [[0] * (n + 1) for _ in range(m + 1)]
            sets = [[()] * (n + 1) for _ in range(m + 1)]              # display only: which strings each box holds
            k = -1                                                     # display only: number of the string
            rec('start', k=None, i=None, j=None, zeros=0, ones=0, picked=())
            for s in strs:
                k += 1                                                 # display only
                zeros = s.count('0')
                ones = len(s) - zeros
                rec('price', k=k, i=None, j=None, zeros=zeros, ones=ones, picked=())
                for i in range(m, zeros - 1, -1):
                    for j in range(n, ones - 1, -1):
                        taken = best[i - zeros][j - ones] + 1
                        was = best[i][j]                               # display only
                        if taken > best[i][j]:
                            best[i][j] = taken
                            sets[i][j] = sets[i - zeros][j - ones] + (k,)   # display only
                            assert len(set(sets[i][j])) == taken       # no string twice
                            rec('take', k=k, i=i, j=j, zeros=zeros, ones=ones, was=was, picked=sets[i][j])
                        else:                                          # display only
                            rec('leave', k=k, i=i, j=j, zeros=zeros, ones=ones, was=was, picked=sets[i][j])
            rec('done', k=None, i=m, j=n, zeros=0, ones=0, picked=sets[m][n])
            return best[m][n]

    best = []
    assert Solution().findMaxForm(strs, m, n) == plain_solution(strs, m, n)
    return events


def count(k, word):
    return f"{k} {word}{'' if k == 1 else 's'}"


def words(e, strs, m, n, notes):
    k, i, j, q = e['kind'], e['i'], e['j'], e['k']
    if k == 'start':
        return "The table starts with 0 everywhere: no strings seen, nothing bought.", notes['start'], KEY
    if k == 'done':
        return f"The box for {count(m, 'zero')} and {count(n, 'one')} says {e['best'][m][n]}. That's the answer.", notes['done'], END
    s, z, o = strs[q], e['zeros'], e['ones']
    if k == 'price':
        note = notes.get((q, 'price'))
        if z > m or o > n:
            return f"\"{s}\" costs {count(z, 'zero')} and {count(o, 'one')}. That's more than we have.", note or '', KEY if note else STEP
        return f"\"{s}\" costs {count(z, 'zero')} and {count(o, 'one')}. Offer it to every budget, the largest first.", note or '', KEY if note else STEP
    note, rest = notes.get((q, i, j)), e['best'][i - z][j - o]
    # e['best'] is the table after the step, and the box that was read is never the one that was written
    if k == 'take':
        cap = f"Budget {i} and {j}: take it, and {i - z} and {j - o} are left. That box says {rest}, so now it's {rest + 1}."
    else:
        cap = f"Budget {i} and {j}: taking it would give {rest} + 1 = {rest + 1}. We have {e['was']} already, so leave it."
    return cap, note or '', KEY if note else (0.55 if k == 'take' else QUICK)


def build(strs, m, n, subtitle, notes):
    sc = Scene('#474 Ones and Zeroes: take it or leave it', subtitle, side_width=300, height=600)
    legend = [(ACTIVE, 'budget we are at'), (style('window')[1], 'budget that is left'), (style('good')[1], 'taken, or the answer')]
    for e in trace(strs, m, n):
        k, i, j, q = e['kind'], e['i'], e['j'], e['k']
        st, links, rings = {}, [], []
        if q is not None:
            for r in range(m + 1):
                for c in range(n + 1):
                    if r < e['zeros'] or c < e['ones']:
                        st[(r, c)] = 'muted'                          # this budget can't afford the string
        if k in ('take', 'leave'):
            src = (i - e['zeros'], j - e['ones'])
            st[src] = 'window'
            st[(i, j)] = 'good' if k == 'take' else 'active'
            rings = [((i, j), ACTIVE)]
            links = [dict(src=src, dst=(i, j), color=ACTIVE if k == 'take' else FAINT)]
        if k == 'done':
            st[(m, n)] = 'good'
            rings = [((m, n), style('good')[1])]
        rows = []
        for t, s in enumerate(strs):
            if t in e['picked']:
                mark = 'in this box' if k != 'done' else 'bought'
            elif t == q:
                mark = 'too much' if k == 'price' and (e['zeros'] > m or e['ones'] > n) else 'left out' if k == 'leave' else 'looking at it'
            else:
                mark = ''
            rows.append((s, mark, 'good' if t in e['picked'] else 'bad' if mark == 'too much' else 'active' if t == q else None))
        cap, sub, hold = words(e, strs, m, n, notes)
        table = DPTableView(e['best'], row_labels=[count(r, 'zero') for r in range(m + 1)],
                            col_labels=['0 ones'] + [str(c) for c in range(1, n + 1)],
                            styles=st, links=links, rings=rings, max_cell=46, gap=14)
        sc.frame(table, cap, sub, hold, side=MapView(rows, 'Strings', headers=('string', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    second = (["10", "0", "1"], 1, 1)                                   # LeetCode example 2
    assert plain_solution(*MAIN) == 4 == shortest_first(*MAIN) and plain_solution(*second) == 2 == shortest_first(*second)
    assert going_up(*MAIN) == 8 and going_up(*second) == 2
    assert plain_solution(*HARD1) == 3 and shortest_first(*HARD1) == 2
    assert plain_solution(*HARD2) == 3 and going_up(*HARD2) == 4
    return [
        (build(*HARD1, 'Hard example: "11", "001", "010" and "1" with 5 zeros and 3 ones. The short one is a trap. Answer 3.', NOTES1),
         "Buying the shortest strings first passes both of LeetCode's examples. Here it takes \"1\" and \"11\", which uses up "
         "all the ones, and answers 2. The answer is 3."),
        (build(*HARD2, 'Hard example: "0", "01" and "10" with 4 zeros and 2 ones. Each string is there once. Answer 3.', NOTES2),
         "The direction of the loops matters. Going from small budgets to large ones buys the string \"0\" four times and "
         "answers 4, although there are only three strings."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, '"10", "0001", "111001", "1", "0" with at most 5 zeros and 3 ones. Buy as many strings as you can.', MAIN_NOTES)
    finish(sc, 474, "Watch the corner box: each string is either left, or paid for, and then the smaller budget says how many the rest can buy.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
