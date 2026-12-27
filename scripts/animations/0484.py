#!/usr/bin/env python3
"""#484 Find Permutation: start with 1, 2, 3, ... and turn around each run of Ds.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The numbers are shown with < and > between them, so a
wrong place is visible at once. LeetCode's examples have one D at most, so the main
example is a longer one.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = ('DDIIDI', [3, 2, 1, 4, 6, 5, 7])
SAMPLES = [('I', [1, 2]), ('DI', [2, 1, 3])]

# Notes are keyed by (place in the string, kind of step), or by the kind alone.
NOTES_MAIN = {
    'begin': "An I between two numbers is right already (green), and a D is still wrong (red).",
    (0, 'run'): "Two Ds stand between three numbers. A run always covers one number more than it has letters.",
    (0, 'turn'): "The first number has two smaller ones after it, so it can't be less than 3.",
    (2, 'up'): "Everything on the right is larger than the run on the left. So this place is right by itself.",
}
# Hard examples (interactive page only).
HARD_SWAP = ('DDIDDDI', [3, 2, 1, 7, 6, 5, 4, 8])     # 1) swapping the two neighbors at each D
NOTES_SWAP = {
    (0, 'run'): "You might swap 1 and 2 now, and then 1 and 3. That gives 2, 3, 1, and it goes up first.",
    (3, 'turn'): "One swap per D would give 5, 6, 7, 4 here. Only the last step would go down.",
    'end': "Swapping neighbors at each D gives 2, 3, 1, 5, 6, 7, 4, 8. That doesn't fit the string.",
}
HARD_LAST = ('IDIDD', [1, 3, 2, 6, 5, 4])             # 2) turning around only when an I comes
NOTES_LAST = {
    (3, 'run'): "No I comes after this run. The end of the string has to finish it.",
    'end': "If you turn around only at an I, the last run is lost: 1, 3, 2, 4, 5, 6.",
}


def fits(p, s):
    return all((a > b) == (c == 'D') for a, b, c in zip(p, p[1:], s))


def smallest_order(s):
    """Try all orders, from the smallest on."""
    return next(list(p) for p in itertools.permutations(range(1, len(s) + 2)) if fits(p, s))


def swap_neighbors(s):
    """The first attempt that swaps two neighbors at each D."""
    p = list(range(1, len(s) + 2))
    for i, c in enumerate(s):
        if c == 'D':
            p[i], p[i + 1] = p[i + 1], p[i]
    return p


def turn_at_i(s):
    """The first attempt that turns a run around only when an I comes."""
    p, start = list(range(1, len(s) + 2)), 0
    for i, c in enumerate(s):
        if c == 'I':
            p[start:i + 1] = p[start:i + 1][::-1]
            start = i + 1
    return p


def trace(s):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findPermutation(self, s: str) -> list[int]:
            perm = list(range(1, len(s) + 2))
            rec('begin', perm=perm[:], place=None, i=0)
            i = 0
            while i < len(s):
                if s[i] == 'I':
                    i += 1
                    rec('up', perm=perm[:], place=i - 1, i=i - 1)
                else:
                    start = i
                    while i < len(s) and s[i] == 'D':
                        i += 1
                    rec('run', perm=perm[:], place=start, i=i)
                    perm[start:i + 1] = reversed(perm[start:i + 1])
                    rec('turn', perm=perm[:], place=start, i=i)
            rec('end', perm=perm[:], place=None, i=len(s))
            return perm

    answer = Solution().findPermutation(s)
    assert answer == smallest_order(s)
    return events, answer


def words(e, answer, notes):
    k, place, i, p = e['kind'], e['place'], e['i'], e['perm']
    note = notes.get((place, k)) or notes.get(k, '')
    hold = KEY if note else STEP
    if k == 'begin':
        return f"We write down the numbers from 1 to {len(p)}. That's the smallest order there is.", note, KEY
    if k == 'up':
        return f"Letter {place} is an I. {p[place]} is smaller than {p[place + 1]}, so we just move on.", note, hold
    if k == 'run':
        many = 'there\'s one D' if i - place == 1 else f'there are {i - place} Ds in a row'
        return f"At letter {place}, {many}. " + f"That covers the numbers from {p[place]} to {p[i]}.", note, hold
    if k == 'turn':
        return "We turn them around: " + ', '.join(map(str, p[place:i + 1])) + '.', note, hold
    return "Every sign is right now. We return " + ', '.join(map(str, answer)) + '.', \
        note or "Each letter was looked at once, and each number moved at most once. That's O(n) time and O(1) extra space.", END


def build(case, subtitle, notes):
    s, want = case
    sc = Scene('#484 Find Permutation: turn around each run of Ds', subtitle, height=450)
    events, answer = trace(s)
    assert answer == want
    legend = [(ACTIVE, 'looked at now'), (style('good')[1], 'sign is right'), (style('bad')[1], 'sign is wrong')]
    for e in events:
        k, place, i, p = e['kind'], e['place'], e['i'], e['perm']
        cap, sub, hold = words(e, answer, notes)
        letters, row, look = {}, [], {}
        for j, v in enumerate(p):
            row.append(v)
            if place is not None and place <= j <= (i if k != 'up' else place + 1):
                look[2 * j] = 'active'
            if j < len(s):
                row.append('>' if s[j] == 'D' else '<')
                look[2 * j + 1] = 'good' if (p[j] > p[j + 1]) == (s[j] == 'D') else 'bad'
                if place is not None and place <= j < (i if k != 'up' else place + 1):
                    letters[j] = 'active'
                elif place is not None and j < place or k == 'end':
                    letters[j] = 'muted'
        if k == 'end':
            look |= {2 * j: 'good' for j in range(len(p))}
        sc.frame([ArrayView(list(s), letters, title='s   ', cell=48),
                  ArrayView(row, look, title='perm', indices=False, cell=48)],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                       # both first attempts are right for LeetCode's examples
        assert swap_neighbors(s) == turn_at_i(s) == want
    assert swap_neighbors(HARD_SWAP[0]) == [2, 3, 1, 5, 6, 7, 4, 8] and not fits(swap_neighbors(HARD_SWAP[0]), HARD_SWAP[0])
    assert turn_at_i(HARD_LAST[0]) == [1, 3, 2, 4, 5, 6]
    return [
        (build(HARD_SWAP, 'Hard example: s = "DDIDDDI". Several Ds in a row.', NOTES_SWAP),
         "With one D at a time, it's enough to swap the two neighbors. With several in a row, that only carries the smallest number to the end, "
         "and the others still go up. The whole run has to be turned around."),
        (build(HARD_LAST, 'Hard example: s = "IDIDD". The last run goes up to the end.', NOTES_LAST),
         "A loop that turns a run around when the next I comes never gets to the last one, because there's no I after it. "
         "Both of LeetCode's examples end with an I, so they don't show the mistake."),
    ]


def main():
    args = cli()
    for s, want in SAMPLES:
        assert trace(s)[1] == want
    sc = build(MAIN, 's = "DDIIDI". D means down (>), I means up (<). Which is the smallest order that fits?', NOTES_MAIN)
    finish(sc, 484, "Watch the red signs: they show where 1, 2, 3, ... goes up but should go down. Turning around the numbers of a run repairs it, and nothing else moves.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
