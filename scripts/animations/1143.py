#!/usr/bin/env python3
"""#1143 Longest Common Subsequence: a match steps diagonally (+1 on the box
up-left), a mismatch takes the better of dropping one letter (above or left).

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The input is LeetCode's example 1.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

A, B = "abcde", "ace"   # LeetCode example 1: answer 3 ("ace")

# Hard examples (interactive page only). Notes are keyed by box (i, j) or 'base' / 'done'
# and replace that frame's second caption line (held as a KEY moment).
# 1) The words are anagrams. Counting shared letters says 5. Taking each letter of "stare"
#    at its next position in "tears" grabs the s at the very end and says 1. Both pass all
#    three LeetCode samples. Answer: 3 ("tar").
HARD1 = ("stare", "tears")
HARD1_NOTES = {
    'base': "Both words use the same five letters, so counting shared letters would say 5. The order says otherwise.",
    (1, 5): "The only s in \"tears\" is its last letter. A greedy match takes it here and has nothing left to use.",
    (2, 1): "This box leaves the s out and starts again from t. The table keeps both choices open.",
    (3, 3): "Now t and a are both used, in order. That already beats starting with s.",
    (4, 4): "t, a, r makes 3. The greedy match is still stuck on 1.",
    'done': "Counting shared letters would have said 5, and greedy matching would have said 1.",
}
# 2) "noon" has two o's and "no" has one. "Above + 1" on a match uses that one o twice and
#    says 3, longer than "no" itself. It passes all three LeetCode samples. Answer: 2.
HARD2 = ("noon", "no")
HARD2_NOTES = {
    'base': "\"noon\" has two n's and two o's, but \"no\" has only one of each. Each letter can be used only once.",
    (2, 2): "The o in \"no\" is used now, on top of the n.",
    (3, 2): "The second o in \"noon\" meets the same o in \"no\". \"Above + 1\" would count that o twice and say 3.",
    (4, 1): "The same trap again: there's only one n in \"no\", so this box is 1, not 2.",
    'done': "\"Above + 1\" would have returned 3, which is longer than \"no\" itself.",
}


def trace(text1, text2):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def longestCommonSubsequence(self, text1: str, text2: str) -> int:
            m, n = len(text1), len(text2)
            dp = [[0] * (n + 1) for _ in range(m + 1)]
            rec('base', dp=[r[:] for r in dp], i=0, j=0)
            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    if text1[i - 1] == text2[j - 1]:
                        dp[i][j] = dp[i - 1][j - 1] + 1
                        rec('match', dp=[r[:] for r in dp], i=i, j=j)
                    else:
                        dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                        rec('skip', dp=[r[:] for r in dp], i=i, j=j)
            try:
                return dp[m][n]
            finally:                                       # recorder only
                rec('done', dp=[r[:] for r in dp], ans=dp[m][n], i=m, j=n)

    Solution().longestCommonSubsequence(text1, text2)
    return events


def traceback(dp, A, B):
    """Walk back from the corner to find which match boxes built the answer."""
    i, j, cells = len(A), len(B), []
    while i and j:
        if A[i - 1] == B[j - 1]:
            cells.append((i, j)); i -= 1; j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return cells


def build(A, B, notes=None):
    m, n = len(A), len(B)
    sc = Scene('#1143 LCS: match = diagonal + 1, otherwise the better neighbour',
               f'dp[i][j] = longest common subsequence of the first i letters of "{A}" and the first j of "{B}".')
    legend = [(ACTIVE, 'just filled'), (style('good')[1], 'letters match'), (style('gold')[1], 'empty-prefix row/column')]
    filled, first_skip, first_match = set(), True, True
    for e in trace(A, B):
        k, dp, i, j = e['kind'], e['dp'], e['i'], e['j']
        if k in ('match', 'skip'):
            filled.add((i, j))
        styles, links, rings, matches = {}, [], [], set()
        vals = [[''] * (n + 1) for _ in range(m + 1)]
        for r in range(m + 1):
            for c in range(n + 1):
                if r == 0 or c == 0:
                    vals[r][c] = dp[r][c]
                    styles[(r, c)] = 'gold'
                elif (r, c) in filled:
                    vals[r][c] = dp[r][c]
                    styles[(r, c)] = 'good' if A[r - 1] == B[c - 1] else 'plain'
        hold, rows = STEP, []
        if k == 'base':
            cap = "Row 0 and column 0 are all 0: an empty string shares nothing with anything."
            sub = "Every other box is built from the box above, the box to the left, or the one up-left."
            hold = KEY
        elif k == 'match':
            styles[(i, j)] = 'active'
            links = [dict(src=(i - 1, j - 1), dst=(i, j), color=style('good')[1], label='+1')]
            rings = [((i, j), ACTIVE)]
            rows = [('compare', f"'{A[i - 1]}' vs '{B[j - 1]}'"), ('rule', 'up-left + 1', 'good'),
                    ('dp[i][j]', str(dp[i][j]), 'active')]
            cap = f"'{A[i - 1]}' = '{B[j - 1]}': dp[{i}][{j}] = up-left {dp[i - 1][j - 1]} + 1 = {dp[i][j]}."
            if first_match:
                sub = "Use the letter in both strings at once, on top of the best answer without either."
                hold, first_match = KEY, False
            elif (i, j) == (m, n):
                sub = "Always up-left: both 'e's are used now. 'Above + 1' could count one 'e' twice."
                hold = KEY
            else:
                sub = ''
        elif k == 'skip':
            up, left = dp[i - 1][j], dp[i][j - 1]
            styles[(i, j)] = 'active'
            src = (i - 1, j) if up >= left else (i, j - 1)
            other = (i, j - 1) if src == (i - 1, j) else (i - 1, j)
            links = [dict(src=src, dst=(i, j)), dict(src=other, dst=(i, j), color=FAINT)]
            rings = [((i, j), ACTIVE)]
            rows = [('compare', f"'{A[i - 1]}' vs '{B[j - 1]}'"), ('rule', 'max(above, left)'),
                    ('dp[i][j]', str(dp[i][j]), 'active')]
            cap = f"'{A[i - 1]}' ≠ '{B[j - 1]}': dp[{i}][{j}] = max(above {up}, left {left}) = {dp[i][j]}."
            if first_skip:
                sub = "One of the two letters can't be in the answer here, so drop one and keep the better result."
                hold, first_skip = KEY, False
            else:
                sub = ''
                hold = QUICK * 1.6
        else:
            cells = traceback(dp, A, B)
            matches, word = set(cells), ''.join(A[r - 1] for r, _ in cells[::-1])
            for c in matches:
                styles[c] = 'good'
            rings = [((m, n), style('good')[1])] + [(c, style('good')[1]) for c in matches if c != (m, n)]
            rows = [('answer', str(e['ans']), 'good'), ('letters', f'"{word}"', 'good')]
            cap = f"Returns dp[{m}][{n}] = {e['ans']}. The ringed matches spell \"{word}\"."
            sub = f"{m} × {n} boxes, each filled once from three neighbours: O(m × n) time."
            hold = END
        note = (notes or {}).get(k if k in ('base', 'done') else (i, j))
        if note:
            sub, hold = note, (END if k == 'done' else KEY)
        table = DPTableView(vals, row_labels=['""'] + [f'{c}' for c in A],
                            col_labels=['""'] + [f'{c}' for c in B],
                            styles=styles, rings=rings, links=links, max_cell=52, gap=12)
        sc.frame([table], cap, sub, hold, side=MapView(rows, 'This box', headers=('', ''), empty=''),
                 legend=legend)
    return sc


def shared_letters(a, b):
    """First attempt: count the letters both strings have, ignoring order."""
    return sum(min(a.count(c), b.count(c)) for c in set(a))


def greedy(a, b):
    """First attempt: take each letter of a at its next position in b."""
    count = at = 0
    for c in a:
        if (found := b.find(c, at)) >= 0:
            count, at = count + 1, found + 1
    return count


def above_plus_one(a, b):
    """First attempt: on a match, add 1 to the box above instead of the box up-left."""
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            dp[i][j] = dp[i - 1][j] + 1 if a[i - 1] == b[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    return dp[-1][-1]


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    answer = lambda a, b: trace(a, b)[-1]['ans']
    for a, b, ans in ((A, B, 3), ("abc", "abc", 3), ("abc", "def", 0)):
        assert answer(a, b) == shared_letters(a, b) == greedy(a, b) == above_plus_one(a, b) == ans
    assert answer(*HARD1) == 3 and shared_letters(*HARD1) == 5 and greedy(*HARD1) == 1
    assert answer(*HARD2) == 2 and above_plus_one(*HARD2) == 3


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1, HARD1_NOTES),
             "The two words are anagrams, so counting shared letters says 5. Matching greedily from the first letter "
             "takes the s at the very end and says 1. Both pass all three LeetCode samples. The answer is 3."),
            (build(*HARD2, HARD2_NOTES),
             "One word repeats its letters and the other doesn't. Adding 1 to the box above on a match passes all "
             "three LeetCode samples, but here it uses the same o twice and says 3. The answer is 2.")]


def main():
    args = cli()
    sc = build(A, B)
    finish(sc, 1143, "Watch the 'e' box in the corner: the letters match, so it takes the up-left box "
                     "plus one, never the box above.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
