#!/usr/bin/env python3
"""#1209 Remove All Adjacent Duplicates in String II: groups of equal letters, each with its count.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter
from itertools import groupby
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('deeedbbcccbdaa', 3)                                     # LeetCode example 2
SAMPLES = [(('abcd', 2), 'abcd'), (MAIN, 'aa'), (('pbbcggttciiippooaais', 2), 'ps')]
# Notes are keyed by (kind of step, position of the letter), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('join', 4): "The three e's between them are gone. The first d was still on the stack with its count, so we didn't have to look back.",
    ('gone', 9): "The two b's are last again. We still know that there are two.",
}

# Hard examples (interactive page only).
# 1) Counting letters in the whole string. Passes all three of LeetCode's examples.
HARD_TOTAL = ('cabbbacc', 3)
NOTES_TOTAL = {
    'start': "There are three c's, three b's and two a's in the whole string. But which of them come together?",
    ('new', 6): "The first c is at the bottom of the stack. The a's lie between them, so this is a group of its own.",
    'done': "The three c's never stood side by side. Count them in the whole string, and only the two a's would be left.",
}
# 2) Removing the whole run when it's longer than k. Passes LeetCode's first two examples, but not the third.
HARD_LONGER = ('aabbbbab', 3)
NOTES_LONGER = {
    ('gone', 4): "Exactly three go. There's a fourth b, and it hasn't been read yet.",
    ('new', 5): "The fourth b is left over. It stands behind the two a's, and keeps them apart from the next one.",
    'done': "Remove all four b's at once, and the three a's come together and vanish, too. You'd return only b.",
}


def by_searching(s, k):
    """The slow, certain answer: remove the first run of k, and start again."""
    while True:
        at = next((i for i in range(len(s) - k + 1) if s[i:i + k] == s[i] * k), None)
        if at is None:
            return s
        s = s[:at] + s[at + k:]


def count_everywhere(s, k):
    """First attempt 1: how often is each letter there in total? Keep the remainder modulo k."""
    keep, out = {c: n % k for c, n in Counter(s).items()}, ''
    for c in s:
        if keep[c]:
            out += c
            keep[c] -= 1
    return out


def whole_runs(s, k):
    """First attempt 2: remove every run of k or more, all of it, until nothing changes."""
    while True:
        rest = ''.join(run for run in (''.join(g) for _, g in groupby(s)) if len(run) < k)
        if rest == s:
            return s
        s = rest


def trace(s, k):
    events = []
    st = dict(i=None, groups=[])

    def rec(kind, **kw):
        events.append({**st, 'groups': [tuple(g) for g in st['groups']], 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def removeDuplicates(self, s: str, k: int) -> str:
            groups = []
            st['groups'] = groups                                # display only
            rec('start')

            i = -1                                               # display only
            for c in s:
                i += 1                                           # display only
                st['i'] = i                                      # display only
                if groups and groups[-1][0] == c:
                    groups[-1][1] += 1
                    rec('join', full=groups[-1][1] == k)
                else:
                    groups.append([c, 1])
                    rec('new')
                if groups[-1][1] == k:
                    groups.pop()
                    rec('gone')

            st['i'] = None                                       # display only
            try:                                                 # so the last step is tied to the return line
                return ''.join(c * count for c, count in groups)
            finally:
                rec('done', answer=''.join(c * count for c, count in groups))

    assert Solution().removeDuplicates(s, k) == by_searching(s, k)
    return events


def words(e, s, k, note):
    kind, i, groups = e['kind'], e['i'], e['groups']
    if kind == 'start':
        return f"When {k} equal letters stand side by side, they vanish, and the rest closes the gap.", note or "We'll keep the letters in groups, and count how many are in a row.", KEY
    if kind == 'done':
        return f"That was the last letter. What's left is {e['answer']}.", note or "We read each letter once, and never went back.", END
    c = s[i]
    if kind == 'new':
        if len(groups) == 1:
            return f"The next letter is {c}. There's no group before it, so it starts a new one.", note, KEY if note else STEP
        return f"The next letter is {c}. The last group has the letter {groups[-2][0]}, so {c} starts a new one.", note, KEY if note else STEP
    if kind == 'join':
        n = groups[-1][1]
        return f"The next letter is {c}, the same as in the last group. That makes {n} in a row.", note, KEY if note else STEP
    if groups:
        a, n = groups[-1]
        return f"{k} in a row, so the group with the letter {c} vanishes. The last group is {a} again, with a count of {n}.", note, KEY if note else 2.0
    return f"{k} in a row, so the group with the letter {c} vanishes. Nothing is left before it.", note, KEY if note else 2.0


def build(case, subtitle, notes=None):
    s, k = case
    n = len(s)
    sc = Scene('#1209 Remove All Adjacent Duplicates in String II', subtitle, height=560, side_width=170)
    notes = notes or {}
    legend = [(ACTIVE, 'this letter'), (style('window')[1], 'left so far'), (style('bad')[1], 'vanishes now')]
    size = min(60, 620 // n - 4)
    before = ''
    for e in trace(s, k):
        kind, i, groups = e['kind'], e['i'], e['groups']
        note = notes.get(kind) or notes.get((kind, i))
        top = {j: 'muted' for j in range(n if kind == 'done' else i or 0)}
        if i is not None:
            top[i] = 'active'
        now = ''.join(c * m for c, m in groups)
        row = before if kind == 'gone' else now
        marks = {j: 'window' for j in range(len(row))} | {j: 'muted' for j in range(len(row), n)}
        if kind in ('new', 'join'):
            marks[len(row) - 1] = 'active'
        if kind == 'gone':
            marks.update({j: 'bad' for j in range(len(now), len(row))})
        if kind == 'done':
            marks.update({j: 'good' for j in range(len(row))})
        before = now
        items = [(f'{c}: {m}', 'active' if kind in ('new', 'join') and j == len(groups) - 1 else 'window') for j, (c, m) in enumerate(groups)]
        cap, sub, hold = words(e, s, k, note or '')
        sc.frame([ArrayView(list(s), top, title='s   ', cell=size, indices=False),
                  ArrayView(list(row) + [None] * (n - len(row)), marks, title='left', cell=size, indices=False)], cap, sub, hold, legend=legend,
                 side=StackView(items, 'Groups', note='newest on top', empty='(none)'), counters={'k': k})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # the first attempt passes all of LeetCode's examples
        assert by_searching(*case) == count_everywhere(*case) == want
    assert [whole_runs(*case) for case, _ in SAMPLES] == ['abcd', 'aa', 'pis']  # and the second only the first two
    assert by_searching(*HARD_TOTAL) == 'caacc' and count_everywhere(*HARD_TOTAL) == 'aa'
    assert by_searching(*HARD_LONGER) == 'aabab' and whole_runs(*HARD_LONGER) == 'b'
    return [
        (build(HARD_TOTAL, 'Hard example: s = "cabbbacc", k = 3. Three c\'s that never meet. Answer: "caacc".', NOTES_TOTAL),
         "Count each letter in the whole string, and keep the remainder. That passes all three of LeetCode's examples. Here, there are three c's, but they never "
         "stand side by side. You'd return aa. The right answer is caacc."),
        (build(HARD_LONGER, 'Hard example: s = "aabbbbab", k = 3. Four in a row. Answer: "aabab".', NOTES_LONGER),
         "Remove the whole run when it's long enough. That passes LeetCode's first two examples. Here, four b's stand side by side, but only three may go. "
         "You'd return b. The right answer is aabab."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: s = "deeedbbcccbdaa", k = 3', NOTES_MAIN)
    finish(sc, 1209, "Watch the d after the three e's: it joins the d from the start, and the count goes on from there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
