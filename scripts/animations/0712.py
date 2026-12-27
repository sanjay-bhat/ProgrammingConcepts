#!/usr/bin/env python3
"""#712 Minimum ASCII Delete Sum: equal letters stay for free, otherwise pay for the cheaper way out.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The code keeps only two rows. The
picture keeps the older ones in grey, so that you can see where the numbers
came from.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ("sea", "eat")                                     # LeetCode example 1: 231

# Notes are keyed by box (i, j) or by a kind of step; they replace the second line and hold the frame.
MAIN_NOTES = {
    'edge': "The first string is still empty, so all the letters of the second one have to go. Their prices add up.",
    (1, 0): "Here it's the other way round: the second string is empty, so the s has to go.",
    (1, 1): "Both ways cost the same here. Nothing stays, so we pay for the s and for the e.",
    (2, 1): "The e stays in both. All we've paid for is the s.",
    (3, 2): "The a stays as well. The older rows are grey, because only the row right above is still needed.",
    (3, 3): "Coming from the left means deleting a letter of the second string, so we pay 116 for the t.",
    'done': "115 for the s and 116 for the t. The code only ever kept two rows.",
}
# Hard examples (interactive page only), each breaking a plausible first attempt.
# 1) Keeping the longest common part keeps five a's and pays 976. It passes both LeetCode examples.
HARD1 = ("aaaaazzzz", "zzzzaaaaa")
NOTES1 = {
    'edge': "Either the five a's can stay, or the four z's, but not both. Five is more than four. Is it cheaper as well?",
    (5, 9): "Here all five a's stay, and the four z's in front of them have to go. That's 488 for four letters.",
    (9, 4): "And here all four z's stay, and the five a's in front of them have to go. Five letters, but only 485.",
    (9, 9): "From above, it would be 976, with the five a's still there. From the left, it's 970, with the four z's.",
    'done': "Keeping the longest common part, the five a's, would cost 976.",
}
# 2) An edge that holds only the price of the last letter, and not the sum. It passes the first LeetCode example.
HARD2 = ("boat", "at")
NOTES2 = {
    'edge': "This is a running sum: 97 for the a, and 97 plus 116 for a and t together.",
    (1, 0): "The b has to go. So far, a sum and a single price look the same.",
    (2, 0): "Two letters, b and o, so 98 plus 111. An edge with only the price of the last letter would say 111.",
    (3, 1): "The a stays, and the b and the o in front of it are paid for. This is where the wrong edge would do its damage.",
    'done': "With only the last price on the edge, the answer would be 111, as if the b were free.",
}


def longest_part_kept(a, b):
    """First attempt 1: keep the longest common subsequence (the most valuable one, if there are several)."""
    d = [[(0, 0)] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                d[i][j] = (d[i - 1][j - 1][0] + 1, d[i - 1][j - 1][1] + ord(a[i - 1]))
            else:
                d[i][j] = max(d[i - 1][j], d[i][j - 1])
    return sum(map(ord, a + b)) - 2 * d[-1][-1][1]


def edge_without_sum(a, b):
    """First attempt 2: the edge holds the price of one letter, not of all the letters so far."""
    d = [[0] + [ord(c) for c in b]] + [[ord(c)] + [0] * len(b) for c in a]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = d[i - 1][j - 1] if a[i - 1] == b[j - 1] else min(d[i - 1][j] + ord(a[i - 1]), d[i][j - 1] + ord(b[j - 1]))
    return d[-1][-1]


def trace(s1, s2):
    events, done = [], []                                              # done: finished rows, display only

    def rec(kind, i, j, now=None):
        rows = [r[:] for r in done] + ([now[:]] if now is not None else [])
        events.append(dict(kind=kind, i=i, j=j, rows=rows))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minimumDeleteSum(self, s1: str, s2: str) -> int:
            n = len(s2)
            above = [0] * (n + 1)
            for j in range(1, n + 1):
                above[j] = above[j - 1] + ord(s2[j - 1])
            done.append(above[:])                                      # display only
            rec('edge', 0, None)
            i = 0                                                      # display only
            for a in s1:
                i += 1                                                 # display only
                row = [0] * (n + 1)
                row[0] = above[0] + ord(a)
                rec('first', i, 0, row)
                for j in range(1, n + 1):
                    b = s2[j - 1]
                    if a == b:
                        row[j] = above[j - 1]
                        rec('match', i, j, row)
                    else:
                        row[j] = min(above[j] + ord(a), row[j - 1] + ord(b))
                        rec('pay', i, j, row)
                above = row
                done.append(row[:])                                    # display only
            rec('done', len(s1), n)
            return above[n]

    events.append(Solution().minimumDeleteSum(s1, s2))
    return events


def way_back(d, a, b):
    """Walk back from the corner: which boxes the answer came through, and which letters stay."""
    i, j = len(a), len(b)
    path, keep = [(i, j)], []
    while i or j:
        if i and j and a[i - 1] == b[j - 1]:
            keep.append((i, j))
            i, j = i - 1, j - 1
        elif i and (not j or d[i - 1][j] + ord(a[i - 1]) < d[i][j - 1] + ord(b[j - 1])):
            i -= 1
        else:
            j -= 1
        path.append((i, j))
    return path, keep


def words(e, a, b, notes, fast):
    k, i, j, d = e['kind'], e['i'], e['j'], e['rows']
    if k == 'edge':
        return "The first row: add up the prices of the second string.", notes['edge'], KEY
    if k == 'done':
        return f"The lowest price is in the last box: {d[i][j]}.", notes['done'], END
    note = notes.get((i, j))
    x, p = a[i - 1], ord(a[i - 1])
    if k == 'first':
        cap = f"A new row for {x}. In the first box, {x} has to go: {d[i - 1][0]} plus {p} is {d[i][0]}."
    elif k == 'match':
        cap = f"{x} and {x} are the same. Both stay for free, so copy the {d[i][j]} from up-left."
    else:
        y, q = b[j - 1], ord(b[j - 1])
        up, left = d[i - 1][j] + p, d[i][j - 1] + q
        if up == left:
            cap = f"{x} and {y} are different. Either way, it's {up}."
        elif up < left:
            cap = f"{x} and {y} are different. Deleting the {x} is cheaper: {d[i - 1][j]} plus {p} is {up}."
        else:
            cap = f"{x} and {y} are different. Deleting the {y} is cheaper: {d[i][j - 1]} plus {q} is {left}."
    return cap, note or '', KEY if note else (0.45 if fast else 1.0)


def build(a, b, subtitle, notes):
    m, n = len(a), len(b)
    fast = m * n > 40
    sc = Scene('#712 Minimum ASCII Delete Sum: the cheapest bill', subtitle, side_width=270, height=720 if fast else 620)
    legend = [(ACTIVE, 'box being filled'), (style('good')[1], 'same letter, free'), (style('gold')[1], 'the way to the answer'),
              (FAINT, 'row no longer needed')]
    *events, _ = trace(a, b)
    for e in events:
        k, i, j, d = e['kind'], e['i'], e['j'], e['rows']
        vals, st = [[''] * (n + 1) for _ in range(m + 1)], {}
        for r in range(m + 1):
            for c in range(n + 1):
                if k in ('edge', 'done') and r < len(d) or r < i or r == i and c <= j:
                    vals[r][c] = d[r][c]
                if vals[r][c] == '' or r < i - 1:
                    st[(r, c)] = 'muted'
        links, rings, title = [], [], 'This box'
        if k == 'edge':
            for c in range(1, n + 1):
                st[(0, c)] = 'active'
            title = 'Prices'
            rows = [(c, str(ord(c))) for c in sorted(set(a + b))]
        elif k == 'done':
            path, keep = way_back(d, a, b)
            for box in path:
                st[box] = 'gold'
            for box in keep:
                st[box] = 'good'
            rings = [((m, n), ACTIVE)]
            title = 'The answer'
            in_a, in_b = {r - 1 for r, _ in keep}, {c - 1 for _, c in keep}
            gone = [''.join(c for q, c in enumerate(w) if q not in s) for w, s in ((a, in_a), (b, in_b))]
            assert sum(map(ord, ''.join(gone))) == d[m][n]             # the way back agrees with the table
            rows = [('left over', ''.join(a[r] for r in sorted(in_a)) or 'nothing', 'good'),
                    ('s1 loses', gone[0] or 'nothing', 'gold'), ('s2 loses', gone[1] or 'nothing', 'gold'),
                    ('price', str(d[m][n]), 'active')]
        else:
            st[(i, j)] = 'good' if k == 'match' else 'active'
            rings = [((i, j), ACTIVE)]
            rows = [('s1', a[:i]), ('s2', b[:j] or 'empty')]
            p = ord(a[i - 1])
            if k == 'first':
                links = [dict(src=(i - 1, 0), dst=(i, 0))]
                rows += [(f'delete {a[i - 1]}', f'{d[i - 1][0]} + {p}'), ('price', str(d[i][0]), 'active')]
            elif k == 'match':
                links = [dict(src=(i - 1, j - 1), dst=(i, j), color=style('good')[1])]
                rows += [('last letters', 'the same', 'good'), ('price', str(d[i][j]), 'active')]
            else:
                q = ord(b[j - 1])
                up, left = d[i - 1][j] + p, d[i][j - 1] + q
                links = [dict(src=(i - 1, j), dst=(i, j), color=ACTIVE if up <= left else FAINT),
                         dict(src=(i, j - 1), dst=(i, j), color=ACTIVE if left <= up else FAINT)]
                rows += [(f'delete {a[i - 1]}', f'{d[i - 1][j]} + {p}'), (f'delete {b[j - 1]}', f'{d[i][j - 1]} + {q}'),
                         ('price', str(d[i][j]), 'active')]
        cap, sub, hold = words(e, a, b, notes, fast)
        table = DPTableView(vals, row_labels=['–'] + list(a), col_labels=['–'] + list(b), styles=st, links=links,
                            rings=rings, max_cell=56, gap=8 if fast else 14)
        sc.frame(table, cap, sub, hold, side=MapView(rows, title, headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    solve = lambda a, b: trace(a, b)[-1]
    assert solve(*MAIN) == 231 == longest_part_kept(*MAIN) == edge_without_sum(*MAIN)
    assert solve("delete", "leet") == 403 == longest_part_kept("delete", "leet")
    assert solve(*HARD1) == 970 and longest_part_kept(*HARD1) == 976
    assert solve(*HARD2) == 209 and edge_without_sum(*HARD2) == 111
    return [
        (build(*HARD1, 'Hard example: "aaaaazzzz" and "zzzzaaaaa". The longer common part is worth less. Answer 970.', NOTES1),
         "Five a's or four z's can stay, but not both. Keeping the longest common part passes both of LeetCode's examples. "
         "Here it keeps the a's and pays 976. The four z's are worth more, so the answer is 970."),
        (build(*HARD2, 'Hard example: "boat" and "at". Two letters have to go before the first match. Answer 209.', NOTES2),
         "The edge of the table has to add the prices up. With only the price of the last letter in each box, LeetCode's first "
         "example still comes out right, but this one gives 111. The answer is 209."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 's1 = "sea", s2 = "eat". Deleting a letter costs its ASCII code: a is 97, e 101, s 115, t 116.', MAIN_NOTES)
    finish(sc, 712, "Watch the last box: deleting the t from the left costs 116, and that's cheaper than coming from above and deleting the a.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
