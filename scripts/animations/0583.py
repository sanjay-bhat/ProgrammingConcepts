#!/usr/bin/env python3
"""#583 Delete Operation for Two Strings: equal last letters stay, otherwise one of the two has to go.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ("sea", "eat")                                     # LeetCode example 1: 2

# Notes are keyed by box (i, j) or by a kind of step; they replace the second line and hold the frame.
MAIN_NOTES = {
    'start': "Each box compares a beginning of one word with a beginning of the other. The first row and column stand for no letters at all.",
    'edge': "If one word is empty, every letter of the other one has to go. That's why the edge counts up.",
    (1, 1): "They can't both stay, because the results would end differently. Two letters, two deletions.",
    (2, 1): "Nothing is added on a match. All we pay for is the s, from before.",
    (3, 2): "Another match. The two words are sea and ea now, and only the s has to go.",
    (3, 3): "The cheaper way comes from the left: delete the t, and use what we know about sea and ea.",
    'done': "Every pair of beginnings was filled in once: m times n boxes.",
}
# Hard examples (interactive page only), each breaking a first attempt that passes both LeetCode examples.
# 1) The same six letters in both words. Counting letters without looking at the order answers 0.
HARD1 = ("silent", "listen")
NOTES1 = {
    'edge': "Both words have exactly the same letters. Counting letters would say that nothing has to go.",
    (1, 3): "The s stays, but the l and the i in front of it have to go for that.",
    (3, 1): "Here the l stays instead. The table keeps both possibilities open.",
    (5, 6): "Both words end with an n at this point. It joins the e from before.",
    (6, 6): "The t is the last letter of silent, but in listen it comes before the e and the n. It can't stay together with them.",
    'done': "Three letters can stay, so three go from each word. Counting letters would have said 0.",
}
# 2) One letter is different. With "replace" from Edit Distance (#72), the answer would be 1.
HARD2 = ("stone", "store")
NOTES2 = {
    'edge': "Only one letter is different. If replacing were allowed, one step would do. But we can only delete.",
    (3, 3): "Up to here, the words are the same, and nothing has to go.",
    (4, 4): "This is the place. n and r differ, and both have to go, one after the other. That's 2 steps, not 1.",
    (5, 5): "The e stays in both words, so nothing is added.",
    'done': "With replacing, as in Edit Distance, it would be 1. Here, the n and the r are two deletions.",
}


def counts_letters(a, b):
    """First attempt 1: how many letters does one word have more than the other? Ignores the order."""
    return sum(abs(a.count(c) - b.count(c)) for c in set(a + b))


def with_replace(a, b):
    """First attempt 2: Edit Distance, where a letter can also be replaced in one step."""
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = d[i - 1][j - 1] if a[i - 1] == b[j - 1] else 1 + min(d[i - 1][j], d[i][j - 1], d[i - 1][j - 1])
    return d[-1][-1]


def trace(word1, word2):
    events = []

    def rec(kind, i=None, j=None):
        events.append(dict(kind=kind, i=i, j=j, steps=[r[:] for r in steps]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minDistance(self, word1: str, word2: str) -> int:
            nonlocal steps
            m, n = len(word1), len(word2)
            steps = [[0] * (n + 1) for _ in range(m + 1)]
            rec('start')
            for i in range(m + 1):
                steps[i][0] = i
            for j in range(n + 1):
                steps[0][j] = j
            rec('edge')
            for i in range(1, m + 1):
                for j in range(1, n + 1):
                    if word1[i - 1] == word2[j - 1]:
                        steps[i][j] = steps[i - 1][j - 1]
                        rec('match', i, j)
                    else:
                        steps[i][j] = 1 + min(steps[i - 1][j], steps[i][j - 1])
                        rec('delete', i, j)
            rec('done', m, n)
            return steps[m][n]

    steps = []
    events.append(Solution().minDistance(word1, word2))
    return events


def way_back(steps, a, b):
    """Walk back from the corner: which boxes the answer came through, and which letters stay."""
    i, j = len(a), len(b)
    path, keep = [(i, j)], []
    while i or j:
        if i and j and a[i - 1] == b[j - 1]:
            keep.append((i, j))
            i, j = i - 1, j - 1
        elif i and (not j or steps[i - 1][j] < steps[i][j - 1]):
            i -= 1
        else:
            j -= 1
        path.append((i, j))
    return path, keep


def words(e, a, b, notes):
    k, i, j, s = e['kind'], e['i'], e['j'], e['steps']
    if k == 'start':
        return f"How many letters have to go until \"{a}\" and \"{b}\" are the same?", notes.get('start', MAIN_NOTES['start']), STEP
    if k == 'edge':
        return "Fill in the edge first: 1, 2, 3 and so on.", notes['edge'], KEY
    if k == 'done':
        return f"The answer is in the last box: {s[i][j]}.", notes['done'], END
    note = notes.get((i, j))
    x, y = a[i - 1], b[j - 1]
    if k == 'match':
        return f"{x} and {y} are the same. Both stay, so copy the {s[i][j]} from up-left.", note or '', KEY if note else STEP
    up, left = s[i - 1][j], s[i][j - 1]
    if up < left:
        why = f"Deleting the {x} is cheaper: {up} above, plus 1, is {s[i][j]}."
    elif left < up:
        why = f"Deleting the {y} is cheaper: {left} on the left, plus 1, is {s[i][j]}."
    else:
        why = f"Delete either one: {up}, plus 1, is {s[i][j]}."
    return f"{x} and {y} are different. {why}", note or '', KEY if note else 0.9


def build(a, b, subtitle, notes):
    m, n = len(a), len(b)
    sc = Scene('#583 Delete Operation: keep a match, or delete one', subtitle, side_width=270, height=620)
    legend = [(ACTIVE, 'box being filled'), (style('good')[1], 'same letter, both stay'), (style('gold')[1], 'the way to the answer')]
    *events, _ = trace(a, b)
    filled = set()
    for e in events:
        k, i, j, s = e['kind'], e['i'], e['j'], e['steps']
        if k in ('match', 'delete'):
            filled.add((i, j))
        vals, st = [[''] * (n + 1) for _ in range(m + 1)], {}
        for r in range(m + 1):
            for c in range(n + 1):
                if (r == 0 or c == 0) and k != 'start' or (r, c) in filled or (r, c) == (0, 0):
                    vals[r][c] = s[r][c]
                else:
                    st[(r, c)] = 'muted'
        links, rings, title = [], [], 'This box'
        if k == 'edge':
            for r in range(1, m + 1):
                st[(r, 0)] = 'active'
            for c in range(1, n + 1):
                st[(0, c)] = 'active'
            title, rows = 'The edge', [('one word', 'empty'), ('the other', 'all has to go')]
        elif k == 'start':
            title, rows = 'The words', [('word1', a), ('word2', b)]
        elif k == 'done':
            path, keep = way_back(s, a, b)
            for box in path:
                st[box] = 'gold'
            for box in keep:
                st[box] = 'good'
            rings = [((m, n), ACTIVE)]
            title = 'The answer'
            left = ''.join(a[r - 1] for r, _ in reversed(keep))
            rows = [('left over', left or 'nothing', 'good'), ('deleted', f'{m - len(keep)} + {n - len(keep)}', 'gold'),
                    ('steps', str(s[m][n]), 'active')]
            assert m + n - 2 * len(keep) == s[m][n]                    # the way back agrees with the table
        else:
            st[(i, j)] = 'good' if k == 'match' else 'active'
            rings = [((i, j), ACTIVE)]
            rows = [('word1', a[:i]), ('word2', b[:j])]
            if k == 'match':
                links = [dict(src=(i - 1, j - 1), dst=(i, j), color=style('good')[1])]
                rows += [('last letters', 'the same', 'good'), ('steps', str(s[i][j]), 'active')]
            else:
                up, left = s[i - 1][j], s[i][j - 1]
                links = [dict(src=(i - 1, j), dst=(i, j), color=ACTIVE if up <= left else FAINT),
                         dict(src=(i, j - 1), dst=(i, j), color=ACTIVE if left <= up else FAINT)]
                rows += [(f'delete {a[i - 1]}', f'{up} + 1'), (f'delete {b[j - 1]}', f'{left} + 1'), ('steps', str(s[i][j]), 'active')]
        cap, sub, hold = words(e, a, b, notes)
        table = DPTableView(vals, row_labels=['–'] + list(a), col_labels=['–'] + list(b), styles=st, links=links,
                            rings=rings, max_cell=56, gap=14 if m < 5 else 10)
        sc.frame(table, cap, sub, hold, side=MapView(rows, title, headers=('', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    solve = lambda a, b: trace(a, b)[-1]
    for wrong in (counts_letters, with_replace):                          # both pass LeetCode's two examples
        assert wrong(*MAIN) == 2 == solve(*MAIN) and wrong("leetcode", "etco") == 4 == solve("leetcode", "etco")
    assert solve(*HARD1) == 6 and counts_letters(*HARD1) == 0
    assert solve(*HARD2) == 2 and with_replace(*HARD2) == 1
    return [
        (build(*HARD1, 'Hard example: "silent" and "listen". The same letters, but in another order. Answer 6.', NOTES1),
         "Both words have the same six letters. Counting letters passes both of LeetCode's examples, but it answers 0 here, "
         "because it doesn't look at the order. The answer is 6."),
        (build(*HARD2, 'Hard example: "stone" and "store". One letter is different, and you can\'t replace it. Answer 2.', NOTES2),
         "One letter is different. The table for Edit Distance also passes both of LeetCode's examples, but it replaces the "
         "n and answers 1. Here you can only delete, so it takes 2 steps."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'word1 = "sea", word2 = "eat". One step deletes one letter from either word.', MAIN_NOTES)
    finish(sc, 583, "Watch the two e's meet: they both stay, so the box copies the number from up-left and nothing is added.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
