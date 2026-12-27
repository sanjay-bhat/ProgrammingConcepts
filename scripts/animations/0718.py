#!/usr/bin/env python3
"""#718 Maximum Length of Repeated Subarray: count the matches in a row, and go back to 0 on a mismatch.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The code overwrites a single row. The
picture puts the finished rows under each other, so that a common stretch shows
up as a diagonal.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3, 2, 1], [3, 2, 1, 4, 7])                 # LeetCode example 1: 3

# Notes are keyed by box (i, j), by ('best', i, j) or by a kind of step; they replace the second line and hold the frame.
MAIN_NOTES = {
    'start': "Each row belongs to a number of the first list, each column to a number of the second one.",
    (1, 5): "The row is filled from right to left, so that the box we look back at is still the old one.",
    (3, 1): "The 3 is the first number of the second list. Nothing comes before it, so a new stretch starts.",
    (4, 2): "One step back in both lists, 3 met 3. So this is the second match in a row.",
    (5, 3): "Now it's 3, 2, 1 in both lists: three matches in a row, down the diagonal.",
    'done': "Every pair was looked at once, m times n steps, and the code kept only one row.",
}
# Hard examples (interactive page only), each breaking a first attempt that passes both LeetCode examples.
# 1) A number in the way. Without going back to 0, or with the rule of #1143 (gaps allowed), the answer would be 4.
HARD1 = ([1, 2, 8, 3, 4], [1, 2, 3, 4, 9])
NOTES1 = {
    'start': "1, 2, 3, 4 is in both lists, but the first one has an 8 in the middle.",
    (2, 2): "1, 2 in both lists. So far, so good.",
    (3, 2): "The 8 doesn't match anything. The 2 that was stored here has to be wiped out, or it would live on.",
    (4, 3): "One step back, there's a 0, because the 8 is in between. If the 2 were still there, this would become 3.",
    (5, 4): "3, 4 is a stretch of its own, and it's just as long as 1, 2.",
    'done': "Without going back to 0, the answer would be 4, right across the gap.",
}
# 2) Many equal numbers. A single row filled from left to right counts the same 7 again and again: 4.
HARD2 = ([7, 7, 3], [3, 7, 7, 7, 7])
NOTES2 = {
    'start': "There are four 7s in the second list, but only two in the first one. So the answer can't be more than 2.",
    (1, 5): "We start on the right. The box we look back at is still 0, as it should be.",
    (1, 4): "Again we look back at a 0. From left to right, it would already be a 2 here, all from the same 7.",
    (1, 2): "One 7 of the first list, so a count of 1 everywhere. From left to right, it would be 1, 2, 3, 4.",
    (2, 5): "This is the second 7, and it looks back at the 1 of the first 7. Two matches in a row.",
    'done': "From left to right, the answer would be 4, more than the whole first list has numbers.",
}


def with_gaps(a, b):
    """First attempt 1: the table for the longest common subsequence (#1143), where gaps are allowed."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = d[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(d[i - 1][j], d[i][j - 1])
    return d[-1][-1]


def without_zero(a, b):
    """First attempt 2: one row, but a mismatch leaves the old count where it is."""
    run, best = [0] * (len(b) + 1), 0
    for x in a:
        for j in range(len(b), 0, -1):
            if x == b[j - 1]:
                run[j] = run[j - 1] + 1
                best = max(best, run[j])
    return best


def left_to_right(a, b):
    """First attempt 3: one row, filled in the wrong direction."""
    run, best = [0] * (len(b) + 1), 0
    for x in a:
        for j in range(1, len(b) + 1):
            run[j] = run[j - 1] + 1 if x == b[j - 1] else 0
            best = max(best, run[j])
    return best


def trace(nums1, nums2):
    events, done = [], []                                              # done: finished rows, display only

    def rec(kind, i, j, run, best):
        events.append(dict(kind=kind, i=i, j=j, run=run[:], best=best, rows=[r[:] for r in done]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findLength(self, nums1: list[int], nums2: list[int]) -> int:
            n = len(nums2)
            run = [0] * (n + 1)
            best = 0
            done.append(run[:])                                        # display only
            rec('start', 0, None, run, best)
            i = 0                                                      # display only
            for x in nums1:
                i += 1                                                 # display only
                for j in range(n, 0, -1):
                    if x == nums2[j - 1]:
                        run[j] = run[j - 1] + 1
                        rec('match', i, j, run, best)
                        old = best                                     # display only
                        best = max(best, run[j])
                        if best > old:                                 # display only
                            rec('best', i, j, run, best)
                    else:
                        run[j] = 0
                        rec('zero', i, j, run, best)
                done.append(run[:])                                    # display only
            rec('done', len(nums1), None, run, best)
            return best

    events.append(Solution().findLength(nums1, nums2))
    return events


def words(e, a, b, notes):
    k, i, j = e['kind'], e['i'], e['j']
    if k == 'start':
        return "How long is the longest stretch that's in both lists?", notes['start'], KEY
    if k == 'done':
        return f"The largest count is the answer: {e['best']}.", notes['done'], END
    if k == 'best':
        return f"{e['best']} is the largest count so far.", '', 0.8
    note = notes.get((i, j))
    x, y = a[i - 1], b[j - 1]
    if k == 'zero':
        return f"{x} and {y} are different. No common stretch ends here, so it's 0.", note or '', KEY if note else 0.6
    before = e['rows'][i - 1][j - 1]
    return f"{x} and {x} are the same. One step back there's a {before}, plus 1 is {e['run'][j]}.", note or '', KEY if note else 1.0


def build(a, b, subtitle, notes):
    m, n = len(a), len(b)
    sc = Scene('#718 Repeated Subarray: matches in a row', subtitle, side_width=290, height=640 if m > 3 else 560)
    legend = [(ACTIVE, 'box being filled'), (style('good')[1], 'match'), (style('gold')[1], 'the longest stretch')]
    *events, _ = trace(a, b)
    top = None                                                         # where the largest count was seen first
    for e in events:
        k, i, j = e['kind'], e['i'], e['j']
        if k == 'best':
            top = (i, j)
        vals, st = [[''] * (n + 1) for _ in range(m + 1)], {}
        for r in range(m + 1):
            for c in range(n + 1):
                if r < len(e['rows']):
                    vals[r][c] = e['rows'][r][c]
                elif r == i and (c == 0 or c >= j):
                    vals[r][c] = e['run'][c]
                if vals[r][c] == '':
                    st[(r, c)] = 'muted'
                elif vals[r][c] > 0:
                    st[(r, c)] = 'good'
        links, rings = [], []
        rows = []
        if k in ('match', 'zero', 'best'):
            st[(i, j)] = 'good' if k != 'zero' else 'active'
            rings = [((i, j), ACTIVE)]
            rows = [('nums1', str(a[i - 1])), ('nums2', str(b[j - 1]))]
            if k == 'match':
                links = [dict(src=(i - 1, j - 1), dst=(i, j), color=style('good')[1])]
        if k in ('best', 'done') and top:
            for q in range(e['best']):
                st[(top[0] - q, top[1] - q)] = 'gold'
            if k == 'done':
                stretch = a[top[0] - e['best']:top[0]]
                assert stretch == b[top[1] - e['best']:top[1]]         # the diagonal really is a common stretch
                rows = [('stretch', ', '.join(map(str, stretch)), 'gold')]
        rows += [('run', ' '.join(map(str, e['run']))), ('best', str(e['best']), 'active' if k in ('best', 'done') else 'plain')]
        cap, sub, hold = words(e, a, b, notes)
        table = DPTableView(vals, row_labels=['–'] + [str(x) for x in a], col_labels=['–'] + [str(y) for y in b], styles=st,
                            links=links, rings=rings, max_cell=56, gap=12)
        sc.frame(table, cap, sub, hold, side=MapView(rows, 'Now', headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    solve = lambda a, b: trace(a, b)[-1]
    zeros = ([0] * 5, [0] * 5)                                            # LeetCode example 2
    for wrong in (with_gaps, without_zero):                               # both pass LeetCode's two examples
        assert wrong(*MAIN) == 3 == solve(*MAIN) and wrong(*zeros) == 5 == solve(*zeros)
        assert wrong(*HARD1) == 4
    assert left_to_right(*zeros) == 5 and left_to_right(*HARD2) == 4
    assert solve(*HARD1) == 2 == solve(*HARD2)
    return [
        (build(*HARD1, 'Hard example: [1,2,8,3,4] and [1,2,3,4,9]. The 8 cuts the stretch in two. Answer 2.', NOTES1),
         "The 8 stands in the middle of 1, 2, 3, 4. Code that allows gaps, or that doesn't go back to 0 on a mismatch, "
         "passes both of LeetCode's examples, but it answers 4 here. The answer is 2."),
        (build(*HARD2, 'Hard example: [7,7,3] and [3,7,7,7,7]. The same number many times. Answer 2.', NOTES2),
         "The second list has four 7s, the first one only two. If you fill the single row from left to right, one 7 is "
         "counted several times, and the answer comes out as 4. From right to left, it's 2."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'nums1 = [1,2,3,2,1], nums2 = [3,2,1,4,7]. No gaps allowed.', MAIN_NOTES)
    finish(sc, 718, "Watch the diagonal: every match adds 1 to the box up and to the left, so 3, 2, 1 counts up to 3.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
