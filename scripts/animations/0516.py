#!/usr/bin/env python3
"""#516 Longest Palindromic Subsequence: compare the two ends of each piece, short pieces first.

The notebook keeps a single row, `best`. The table drawn here is the history of that row:
one line for each start.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The palindrome at the end is read back from the recorded rows.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'bbbab'                                                   # LeetCode example 1
SAMPLES = [(MAIN, 4), ('cbbd', 2)]

# Notes are keyed by (kind of step, piece), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('equal', 'bab'): "Equal ends always go together, around the best of what's between them.",
    ('differ', 'bba'): "An a and a b can't be a pair. So one of the two has to go.",
    ('equal', 'bbbab'): "The first and the last b are the outer pair. Between them, bba has another pair of b.",
    'done': "The a had no partner, so it was left out.",
}
# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# 1) Counting the most common letter.
HARD_COMMON = 'banana'
NOTES_COMMON = {
    ('equal', 'ana'): "Two different letters work together here. The n is alone in the middle.",
    ('equal', 'nan'): "The same with two n, and an a in the middle.",
    ('equal', 'anana'): "Around nan, there's room for another pair of a. That's all three a and both n.",
    'done': "Count only the most common letter, the a, and you'd get 3.",
}
# 2) Looking one letter ahead: if neither side matches right away, both ends are dropped.
HARD_AHEAD = 'google'
NOTES_AHEAD = {
    ('equal', 'goog'): "The first g finds its partner here. That's the best palindrome of the whole word.",
    ('differ', 'googl'): "The l can't help. We leave it out and keep the 4.",
    ('differ', 'google'): "Neither side matches right away. But both ways are worked out already, so nothing is lost.",
    'done': "Drop both ends when no match is in sight, and the first g is gone at once. You'd get 1.",
}


def by_every_choice(s):
    """The slow, certain answer: keep or delete each letter."""
    picks = (''.join(c for b, c in enumerate(s) if m >> b & 1) for m in range(1, 1 << len(s)))
    return max(len(t) for t in picks if t == t[::-1])


def most_common_letter(s):
    """First attempt 1: only copies of one letter."""
    return max(s.count(c) for c in s)


def one_letter_ahead(s):
    """First attempt 2: from both ends. If they differ, drop the one that gives a match right away, or else both."""
    i, j, size = 0, len(s) - 1, 0
    while i < j:
        if s[i] == s[j]:
            size, i, j = size + 2, i + 1, j - 1
        elif s[i + 1] == s[j]:
            i += 1
        elif s[i] == s[j - 1]:
            j -= 1
        else:
            i, j = i + 1, j - 1
    return size + (i == j)


def trace(s):
    events, table = [], {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, table=dict(table), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestPalindromeSubseq(self, s: str) -> int:
            n = len(s)
            best = [0] * n

            for i in range(n - 1, -1, -1):
                best[i] = 1
                table[(i, i)] = 1                                # display only
                rec('single', i=i, j=i)
                inner = 0
                for j in range(i + 1, n):
                    below = best[j]
                    if s[i] == s[j]:
                        best[j] = inner + 2
                        table[(i, j)] = best[j]                  # display only
                        rec('equal', i=i, j=j, inner=inner)
                    else:
                        best[j] = max(below, best[j - 1])
                        table[(i, j)] = best[j]                  # display only
                        rec('differ', i=i, j=j, below=below, left=best[j - 1])
                    inner = below
            try:                                                 # so the last step is tied to the return line
                return best[n - 1]
            finally:
                rec('done', i=0, j=n - 1)

    assert Solution().longestPalindromeSubseq(s) == by_every_choice(s)
    return events


def way_back(s, table):
    """([letters kept], [boxes visited]) of one longest palindrome."""
    i, j, kept, seen = 0, len(s) - 1, [], []
    while i <= j:
        seen.append((i, j))
        if i == j or s[i] == s[j]:
            kept += [i] if i == j else [i, j]
            i, j = i + 1, j - 1
        elif table[(i + 1, j)] >= table[(i, j - 1)]:
            i += 1
        else:
            j -= 1
    return sorted(kept), seen


def words(s, e, note, seen):
    k, i, j = e['kind'], e['i'], e['j']
    piece = s[i:j + 1]
    if k == 'single':
        first = k not in seen
        return (f'"{piece}": a single letter is a palindrome with length 1.',
                note or (f"We start at the back, and move the start to the front. That way, short pieces come first." if first else ''), KEY if first else 0.9)
    if k == 'equal':
        inner = s[i + 1:j]
        cap = f'"{piece}": both ends are {s[i]}. '
        cap += f'Between them, "{inner}" gives {e["inner"]}, plus 2 makes {e["inner"] + 2}.' if inner else "There's nothing between them, so that's 2."
        return cap, note, KEY if note else STEP
    if k == 'differ':
        a, b = e['below'], e['left']
        return (f'"{piece}": the ends {s[i]} and {s[j]} are different. Without the first letter, it\'s {a}. Without the last one, it\'s {b}. '
                + (f'Both are the same, so {a}.' if a == b else f'We take the {max(a, b)}.'), note, KEY if note else STEP)
    kept, _ = way_back(s, e['table'])
    return f'"{piece}": the longest palindrome has {len(kept)} letters, {"".join(s[x] for x in kept)}.', note, END


def build(s, subtitle, notes):
    n = len(s)
    sc = Scene('#516 Longest Palindromic Subsequence: compare the ends', subtitle, side_width=285, height=620 if n < 6 else 660)
    legend = [(ACTIVE, 'this piece'), (style('good')[1], 'result we use'), (style('gold')[1], 'result we also looked at')]
    green, grey, seen = style('good')[1], '#a3abb8', set()
    for e in trace(s):
        k, i, j, t = e['kind'], e['i'], e['j'], e['table']
        note = notes.get(k) or notes.get((k, s[i:j + 1]), '')
        grid = [[t.get((r, c)) for c in range(n)] for r in range(n)]
        st = {(r, c): 'muted' if (r, c) not in t or r > i + 1 else 'plain' for r in range(n) for c in range(n)}
        cells = {x: 'window' if i <= x <= j else 'muted' for x in range(n)}
        cells[i] = cells[j] = 'active'
        links, title = [], f'"{s[i:j + 1]}"'
        st[(i, j)] = 'active'
        if k == 'single':
            rows = [('single letter', 1, 'active')]
        elif k == 'equal':
            cells[i] = cells[j] = 'good'
            rows = [('inside', e['inner'], 'good'), ('result', f"{e['inner']} + 2 = {t[(i, j)]}", 'active')]
            if j > i + 1:
                st[(i + 1, j - 1)] = 'good'
                links = [dict(src=(i + 1, j - 1), dst=(i, j), color=green)]
        elif k == 'differ':
            a, b = e['below'], e['left']
            st[(i + 1, j)], st[(i, j - 1)] = 'good' if a >= b else 'gold', 'good' if b >= a else 'gold'
            links = [dict(src=(i + 1, j), dst=(i, j), color=green if a >= b else grey), dict(src=(i, j - 1), dst=(i, j), color=green if b >= a else grey)]
            rows = [('without first', a, 'good' if a >= b else 'gold'), ('without last', b, 'good' if b >= a else 'gold'), ('result', max(a, b), 'active')]
        else:
            kept, path = way_back(s, t)
            cells = {x: 'good' if x in kept else 'muted' for x in range(n)}
            st = {(r, c): 'muted' for r in range(n) for c in range(n)}
            st.update({q: 'good' for q in path})
            links = [dict(src=b, dst=a, color=green) for a, b in zip(path, path[1:])]
            rows, title = [('letters kept', ''.join(s[x] for x in kept), 'good'), ('length', len(kept), 'good')], 'Result'
        cap, sub, hold = words(s, e, note, seen)
        seen.add(k)
        table = DPTableView(grid, row_labels=[f'from {c}' for c in s], col_labels=[f'to {c}' for c in s], styles=st, links=links, max_cell=46 if n < 6 else 42, gap=13)
        sc.frame([ArrayView(list(s), cells, cell=42, indices=False), table], cap, sub, hold, legend=legend, side=MapView(rows, title, headers=('part', 'length')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_every_choice(s) == most_common_letter(s) == one_letter_ahead(s) == want
    assert by_every_choice(HARD_COMMON) == 5 and most_common_letter(HARD_COMMON) == 3
    assert by_every_choice(HARD_AHEAD) == 4 and one_letter_ahead(HARD_AHEAD) == 1
    return [
        (build(HARD_COMMON, 'Hard example: s = "banana". Two different letters form the palindrome. Answer: 5.', NOTES_COMMON),
         "Count the most common letter, because equal letters are always a palindrome. That passes both of LeetCode's examples. Here, you'd get 3. "
         "The right answer is 5."),
        (build(HARD_AHEAD, 'Hard example: s = "google". The partner of the first g is two letters away from the end. Answer: 4.', NOTES_AHEAD),
         "Compare the ends, look one letter ahead, and drop both ends if there's no match. That passes both of LeetCode's examples. Here, the first g is "
         "dropped at once, and you'd get 1. The right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "bbbab". Letters may be deleted, but not moved.', NOTES_MAIN)
    finish(sc, 516, "Watch the two ends of each piece: equal ones form a pair, and if they differ, one of them has to go.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
