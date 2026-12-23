#!/usr/bin/env python3
"""#115 Distinct Subsequences: box (i, j) = how many ways the first i letters of s can spell the first j letters of t.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

EXAMPLE = ("rabbbit", "rabbit")                          # LeetCode example 1
SAMPLES = [(EXAMPLE, 3), (("babgbag", "bag"), 5)]

# Hard examples (interactive page only). Notes are keyed by (kind, i, j) and
# replace that frame's second caption line (held as a KEY moment).
# 1) Four e's for a double e. The one-row version of this table has to save the
#    old value of the box to the left before overwriting it. Saving it only when
#    the letters differ gives 3 and 5 on the samples (with three b's the slip
#    happens to add up to 3 anyway), and 4 instead of 6 here.
HARD1 = ("sleeeep", "sleep")
HARD1_NOTES = {
    ('match', 4, 4): "This e can be the first e of sleep or the second one. That's why two boxes in this row grow.",
    ('match', 5, 4): "The 2 comes from the row ABOVE. A one-row table has already overwritten it, unless you saved it in time.",
    ('match', 6, 4): "Six ways to pick two e's out of four. Save the wrong value and this box says 4.",
    ('done', 7, 5): "A one-row table that saves the old value only when the letters differ gives 4. It still passes both samples.",
}
# 2) Every letter matches, so every step is a choice. Plain recursion without a
#    table passes both samples; here it makes 325 calls for 32 boxes, and it
#    never finishes on long strings.
HARD2 = ("aaaaaaaa", "aaaa")
HARD2_NOTES = {
    ('match', 2, 1): "Every single box is a real choice now: leave this a out, or use it.",
    ('match', 4, 2): "Plain recursion works this box out again each time a different route reaches it. The table does it once.",
    ('match', 8, 4): "The table did 32 additions. Trying every choice without a table takes 325 calls for the same 70.",
    ('done', 8, 4): "With 20 and 10 a's it's 200 boxes against 1,233,331 calls. At 1,000 letters, recursion never finishes.",
}


def forgets_to_save(s, t):
    """First attempt 1: one row, with the old left-hand value saved only when the letters differ."""
    row = [1] + [0] * len(t)
    for ch in s:
        saved = row[0]
        for j in range(1, len(t) + 1):
            old = row[j]
            if ch == t[j - 1]:
                row[j] += saved
            else:
                saved = old
    return row[-1]


def plain_recursion(s, t):
    """First attempt 2: try both choices every time, remember nothing. Returns (answer, calls)."""
    calls = [0]

    def ways(i, j):
        calls[0] += 1
        if j == len(t):
            return 1
        if i == len(s):
            return 0
        return ways(i + 1, j) + (ways(i + 1, j + 1) if s[i] == t[j] else 0)
    return ways(0, 0), calls[0]


def trace(s, t):
    events = []

    def rec(kind, dp, i=0, j=0):
        table = [list(row) if r < i or kind in ('base', 'done') else
                 [v if c <= j else None for c, v in enumerate(row)] if r == i else [row[0]] + [None] * len(t)
                 for r, row in enumerate(dp)]
        events.append(dict(kind=kind, i=i, j=j, table=table, up=dp[i - 1][j] if i and j else None,
                           diag=dp[i - 1][j - 1] if i and j else None))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numDistinct(self, s: str, t: str) -> int:
            m, n = len(s), len(t)
            dp = [[0] * (n + 1) for _ in range(m + 1)]
            for i in range(m + 1):
                dp[i][0] = 1
            rec('base', dp)
            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    dp[i][j] = dp[i - 1][j]
                    if s[i - 1] == t[j - 1]:
                        dp[i][j] += dp[i - 1][j - 1]
                        rec('match', dp, i, j)
                    else:
                        rec('copy', dp, i, j)
            rec('done', dp, m, n)
            return dp[m][n]

    Solution().numDistinct(s, t)
    first = events[0]                      # only the starting values, not the zeros to be overwritten
    first['table'] = [[1] + [0] * len(t)] + [[1] + [None] * len(t) for _ in s]
    return events


def words(e, s, t, seen, notes=None):
    cap, sub, hold = _words(e, s, t, seen)
    if notes is not None:
        key = (e['kind'], e['i'], e['j'])
        if key in notes:
            return cap, notes[key], (END if e['kind'] == 'done' else KEY)
        if hold == KEY:
            hold = STEP
    return cap, sub, hold


def ways(k):
    return f"{k} way{'' if k == 1 else 's'}"


def _words(e, s, t, seen):
    k, i, j, up, diag = e['kind'], e['i'], e['j'], e['up'], e['diag']
    if k == 'base':
        return ("Each box asks: how many ways can the letters so far in s spell the letters so far in t?",
                "First column: one way to spell nothing, by using no letters. Top row: with no letters, you can't spell anything.", KEY)
    if k == 'done':
        n = e['table'][i][j]
        return (f'The last box says {n}: "{s}" can spell "{t}" in {ways(n)}.',
                "Every box took one addition at most: O(m × n) time.", END)
    if k == 'copy':
        v = e['table'][i][j]
        return (f"'{s[i - 1]}' isn't '{t[j - 1]}', so it can't be the last letter here. Copy the box above: {v}.",
                "", QUICK if v == 0 else QUICK * 1.6)
    a = f"The letters match: '{s[i - 1]}'. "
    if up == 0 and diag == 0:
        return (a + "But there's no way to spell what comes before it, so still 0.", "", QUICK * 1.4)
    if up == 0:
        sub = '' if 'use' in seen else "Using it means the letters before it must spell everything before this in t: the diagonal box."
        seen.add('use')
        return (a + f"Without it there was no way. Using it gives {diag}.", sub, STEP)
    first = 'both' not in seen
    seen.add('both')
    return (a + f"Leave it out: {ways(up)}. Use it: {ways(diag)}. Total {up + diag}.",
            "We don't pick one. Both kinds of answer count, so add them." if first else "", KEY if first or up + diag == 3 and 'three' not in seen and not seen.add('three') else STEP)


def build(case, notes=None):
    s, t = case
    m, n = len(s), len(t)
    sc = Scene('#115 Distinct Subsequences: leave the letter out, or use it',
               f's = "{s}" (down the side), t = "{t}" (across the top).', height=760, side_width=300)
    legend = [(ACTIVE, 'box being filled'), (style('window')[1], 'leave it out: from above'), (style('good')[1], 'use it: from the diagonal')]
    seen = set()
    for e in trace(s, t):
        k, i, j, tb = e['kind'], e['i'], e['j'], e['table']
        styles = {(r, c): ('plain' if v else 'muted') for r, row in enumerate(tb) for c, v in enumerate(row) if v is not None}
        links, rows, rings = [], [], []
        if k == 'base':
            styles.update({(r, 0): 'gold' for r in range(m + 1)})
            rows = [('spell nothing', '1 way', 'gold'), ('no letters left', '0 ways', 'muted')]
        if k in ('match', 'copy'):
            rings = [((i, j), ACTIVE)]
            styles[(i, j)] = 'active'
            styles[(i - 1, j)] = 'window'
            links.append(dict(src=(i - 1, j), dst=(i, j), color=style('window')[1]))
            rows = [('leave it out', str(e['up']), 'window')]
            if k == 'match':
                styles[(i - 1, j - 1)] = 'good'
                links.append(dict(src=(i - 1, j - 1), dst=(i, j), color=style('good')[1]))
                rows.append(('use it', f"+ {e['diag']}", 'good'))
            else:
                rows.append(('use it', "can't", 'muted'))
            rows.append(('this box', str(tb[i][j]), 'active'))
        if k == 'done':
            styles[(m, n)] = 'good'
            rings = [((m, n), style('good')[1])]
            rows = [('answer', str(tb[m][n]), 'good')]
        table = DPTableView(tb, row_labels=['""'] + list(s), col_labels=['""'] + list(t), styles=styles,
                            rings=rings, links=links, max_cell=46, gap=10)
        title = {'base': 'Starting values', 'done': 'Finished'}.get(k, f'"{s[:i]}" spells "{t[:j]}"')
        cap, sub, hold = words(e, s, t, seen, notes)
        sc.frame([table], cap, sub, hold, side=MapView(rows, title, headers=('', 'ways')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                            # both samples pass
        assert trace(*case)[-1]['table'][-1][-1] == want == forgets_to_save(*case) == plain_recursion(*case)[0]
    assert trace(*HARD1)[-1]['table'][-1][-1] == 6 and forgets_to_save(*HARD1) == 4
    assert trace(*HARD2)[-1]['table'][-1][-1] == 70 and plain_recursion(*HARD2) == (70, 325)
    return [(build(HARD1, HARD1_NOTES),
             "Four e's and a double e to spell. Squeeze the table into one row, save the old value at the wrong moment, and "
             "both samples still pass, but this answer comes out as 4 instead of 6."),
            (build(HARD2, HARD2_NOTES),
             "Every letter matches, so every step is a choice. Recursion without a table passes both samples, but needs "
             "325 calls for these 32 boxes, and the gap explodes as the strings grow.")]


def main():
    args = cli()
    sc = build(EXAMPLE)
    finish(sc, 115, "Watch the second and third b: each one can be left out or used, and the two counts are added. "
                    "That's where the 3 comes from.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
