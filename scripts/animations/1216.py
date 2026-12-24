#!/usr/bin/env python3
"""#1216 Valid Palindrome III: what the string has in common with its own reverse can stay.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'abcdeca', 2                                              # LeetCode example 1
SAMPLES = [(MAIN, True), (('abbababa', 1), True)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (i, j) of a match, or by the kind of step, and hold the frame.
# 1) Two pointers that look one letter ahead to decide which side to drop.
HARD_AHEAD = 'abcbab', 1
NOTES_AHEAD = {
    'start': "The outer letters differ. A b comes next on the left, so it looks like a good idea to drop the a.",
    (4, 5): 'All of "abcb" is in the backwards string as well, in the same order. That includes the first a.',
    'done': "Only the last b has to go: abcba. If you drop the first a because a b comes next, you need three, and you'd return false.",
}
# 2) Counting the letters that appear an odd number of times.
HARD_ODD = 'abcabc', 2
NOTES_ODD = {
    'start': "Every letter is there twice, so they'd all have a partner. But are the partners in the right places?",
    'last': "Three letters can stay, although there are three pairs.",
    'done': "If you only counted the letters without a partner, you'd find none, and return true.",
}


def fewest(s):
    """The slow, certain answer: try every selection of letters to keep, the longest first. Returns the kept places."""
    for size in range(len(s), 0, -1):
        for keep in itertools.combinations(range(len(s)), size):
            t = [s[i] for i in keep]
            if t == t[::-1]:
                return keep


def look_ahead(s, k):
    """First attempt: from both ends inward. If the letters differ, drop the left one if the next one fits, or else the right one."""
    i, j, dropped = 0, len(s) - 1, 0
    while i < j:
        if s[i] == s[j]:
            i, j = i + 1, j - 1
        else:
            dropped += 1
            if s[i + 1] == s[j]:
                i += 1
            else:
                j -= 1
    return dropped <= k


def count_odd(s, k):
    """First attempt: only one letter may be without a partner, so drop the other ones."""
    return sum(v % 2 for v in Counter(s).values()) - 1 <= k


def trace(s, k):
    events = []
    want = len(s) - len(fewest(s)) <= k
    st = dict(dp=[], known=set())

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=[r[:] for r in st['dp']], known=set(st['known']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isValidPalindrome(self, s, k):
            n = len(s)
            rev = s[::-1]
            dp = [[0] * (n + 1) for _ in range(n + 1)]
            st['dp'] = dp                                       # display only
            st['known'] = {(0, x) for x in range(n + 1)} | {(x, 0) for x in range(n + 1)}
            rec('start')
            for i in range(1, n + 1):
                for j in range(1, n + 1):
                    if s[i-1] == rev[j-1]:
                        dp[i][j] = dp[i-1][j-1] + 1
                        st['known'].add((i, j))                 # display only
                        rec('match', i=i, j=j)
                    else:
                        dp[i][j] = max(dp[i-1][j], dp[i][j-1])
                        st['known'].add((i, j))                 # display only
                        rec('other', i=i, j=j, js=[j])
            rec('last')
            try:                                                # so the step is tied to the return line
                return n - dp[n][n] <= k
            finally:
                rec('done')

    assert Solution().isValidPalindrome(s, k) == want
    return events


def shorten(events):
    """Cells next to each other without a match do the same thing, so they share one step."""
    out = []
    for e in events:
        if e['kind'] == 'other' and out[-1]['kind'] == 'other' and out[-1]['i'] == e['i']:
            e['js'] = out.pop()['js'] + e['js']
        out.append(e)
    return out


def count(x, what='letter'):
    return f'{x} {what}' + ('' if x == 1 else 's')


def words(e, s, k, note, seen):
    n, rev, kind = len(s), s[::-1], e['kind']
    if kind == 'start':
        return (f'Drop at most {k} of the letters in "{s}". Can you get a palindrome?',
                note or 'The rows are the string, and the columns are the same string backwards. What do the two have in common?', KEY)
    if kind == 'match':
        i, j = e['i'], e['j']
        v = e['dp'][i][j]
        return (f"The row and the column both have {'an' if s[i - 1] in 'aeio' else 'a'} {s[i - 1]}. Take the cell diagonally above, {v - 1}, and add 1. That makes {v}.",
                note or ("A cell says how many letters the two beginnings have in common, in the same order." if seen < 1 else
                         f'So "{s[:i]}" and "{rev[:j]}" have {count(v)} in common.'), KEY if note or seen < 2 else 1.5)
    if kind == 'other':
        i, js = e['i'], e['js']
        cols = 'this column' if len(js) == 1 else f'these {len(js)} columns'
        return (f"No {s[i - 1]} in {cols}. Take the larger one of the two neighbors, above and on the left.",
                'One of the two letters is of no use here, so nothing gets added.' if i == 1 else '', 0.9)
    v = e['dp'][n][n]
    if kind == 'last':
        return (f"The last cell compares the whole strings: they have {count(v)} in common.",
                note or f"Those {v} read the same in both directions, so they can stay. How many have to go?", KEY)
    ok = n - v <= k
    return (f"{n} letters minus {v} is {n - v}, and we may drop {k}. {'That is enough' if ok else 'That is not enough'}, so the answer is {str(ok).lower()}.",
            note or f'For example, drop {" and ".join(s[i] for i in range(n) if i not in fewest(s))}: {"".join(s[i] for i in fewest(s))} is a palindrome.', END)


def build(problem, subtitle, notes=None):
    s, k = problem
    n, rev = len(s), s[::-1]
    sc = Scene('#1216 Valid Palindrome III: compare it with its own reverse', subtitle, side_width=250)
    legend = [(style('good')[1], 'match'), (ACTIVE, 'no match'), (style('window')[1], 'where it comes from')]
    keep, seen = fewest(s), 0
    for e in shorten(trace(s, k)):
        kind = e['kind']
        note = (notes or {}).get((e['i'], e['j']) if kind == 'match' else kind, '')
        styles, arrows, rows = {}, [], []
        for x in range(n + 1):
            styles[0, x] = styles[x, 0] = 'muted'
        if kind == 'match':
            i, j = e['i'], e['j']
            styles[i, j], styles[i - 1, j - 1] = 'good', 'window'
            arrows = [((i - 1, j - 1), (i, j))]
            rows = [('row', s[i - 1]), ('column', rev[j - 1]), ('same?', 'yes', 'good'), ('value', f"{e['dp'][i - 1][j - 1]} + 1 = {e['dp'][i][j]}")]
        elif kind == 'other':
            i, js = e['i'], e['js']
            for j in js:
                styles[i, j] = 'active'
            rows = [('row', s[i - 1]), ('column', ' '.join(rev[j - 1] for j in js)), ('same?', 'no', 'bad'), ('value', 'the larger')]
        elif kind in ('last', 'done'):
            styles[n, n] = 'good'
            rows = [('letters', n), ('can stay', e['dp'][n][n], 'good')]
            if kind == 'done':
                rows += [('have to go', n - e['dp'][n][n], 'bad'), ('allowed', k)]
        else:
            rows = [('string', s), ('backwards', rev), ('allowed', k)]
        shown = [[e['dp'][r][c] if (r, c) in e['known'] else None for c in range(n + 1)] for r in range(n + 1)]
        table = TableView(shown, row_labels=[' '] + list(s), col_labels=[' '] + list(rev), styles=styles, arrows=arrows)
        cap, sub, hold = words(e, s, k, note, seen)
        seen += kind == 'match'
        main = [table]
        if kind == 'done':
            main = [ArrayView(list(s), {i: 'good' if i in keep else 'bad' for i in range(n)}, title='s', indices=False, cell=48),
                    ChipsView([(s[i], 'good') for i in keep], 'What stays')]
        sc.frame(main, cap, sub, hold, legend=legend if kind != 'done' else [(style('good')[1], 'stays'), (style('bad')[1], 'goes')],
                 side=MapView(rows, 'The answer' if kind in ('last', 'done') else 'The question' if kind == 'start' else 'This cell', headers=('what', 'is')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert (len(a[0]) - len(fewest(a[0])) <= a[1]) == look_ahead(*a) == count_odd(*a) == want
    assert len(fewest(HARD_AHEAD[0])) == 5 and not look_ahead(*HARD_AHEAD) and look_ahead(HARD_AHEAD[0], 3) and not look_ahead(HARD_AHEAD[0], 2)
    assert len(fewest(HARD_ODD[0])) == 3 and count_odd(*HARD_ODD)
    return [
        (build(HARD_AHEAD, 'Hard example: s = "abcbab", k = 1. Which side should go? Answer: true.', NOTES_AHEAD),
         "Go inward from both ends. If the letters differ, drop the left one if the letter behind it fits, or else the right one. That passes both of LeetCode's examples. "
         "Here it drops the first a, and then needs two more, so you'd return false. But if only the last b goes, abcba is left. The answer is true."),
        (build(HARD_ODD, 'Hard example: s = "abcabc", k = 2. Three pairs in the wrong order. Answer: false.', NOTES_ODD),
         "Count the letters that appear an odd number of times: only one of them may stay alone in the middle. That passes both examples too. But you can't move letters around, "
         "you can only drop them. Here every letter has a partner, and you'd return true. Still, only three letters can stay, so three have to go, and the answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "abcdeca", k = 2')
    finish(sc, 1216, "Watch the cells where both letters are the same: only there does the number grow, by one more than the cell diagonally above.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
