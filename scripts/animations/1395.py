#!/usr/bin/env python3
"""#1395 Count Number of Teams: pick the soldier in the middle, and count on both sides.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 5, 3, 4, 1]                                           # LeetCode example 1
SAMPLES = [(MAIN, 3), ([2, 1, 3], 0), ([1, 2, 3, 4], 4)]

# Hard examples (interactive page only). Notes are keyed by ('mul', middle) or by 'start' / 'done', and hold the frame.
# 1) Reading the number of smaller soldiers off the rating. This passes all three of LeetCode's examples.
HARD_GAPS = [2, 6, 4, 5, 8]
NOTES_GAPS = {
    'start': "The 8 is the fifth of five soldiers. The ratings have gaps here: there's no 1, no 3, and no 7.",
    ('mul', 1): "From the rating 6, you'd expect five smaller soldiers. There are only three.",
    'done': "The rating doesn't tell you how many soldiers are smaller. You have to count them.",
}
# 2) Guessing the right side from the counts on the left.
HARD_GUESS = [8, 9, 7, 5, 6]
NOTES_GUESS = {
    'start': "Say you've counted on the left. Do you know now how many are smaller on the right?",
    ('mul', 2): "None on the left are smaller. That says nothing about the right, where both of them are.",
    ('mul', 3): "Three on the left are larger, but there's only one soldier on the right. One minus three isn't a count.",
    'done': "The two sides have nothing to do with each other, so each one needs its own count.",
}


def by_hand(rating):
    """The slow, certain answer: try every three soldiers."""
    return sum(a < b < c or a > b > c for a, b, c in combinations(rating, 3))


def from_rating(rating):
    """First attempt 1: the soldier with rating x has x - 1 smaller ones, so subtract those on the left."""
    n, total = len(rating), 0
    for j in range(1, n - 1):
        left_small = sum(x < rating[j] for x in rating[:j])
        left_large = j - left_small
        total += left_small * (n - rating[j] - left_large) + left_large * (rating[j] - 1 - left_small)
    return total


def from_left(rating):
    """First attempt 2: the number of soldiers on the right, minus the count on the left."""
    n, total = len(rating), 0
    for j in range(1, n - 1):
        left_small = sum(x < rating[j] for x in rating[:j])
        left_large = j - left_small
        total += left_small * (n - j - 1 - left_small) + left_large * (n - j - 1 - left_large)
    return total


def trace(rating):
    events, st = [], dict(j=None)

    def rec(kind, count, at=None, counts=(0, 0, 0, 0)):
        events.append(dict(kind=kind, count=count, j=st['j'], at=at, counts=counts))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numTeams(self, rating: list[int]) -> int:
            n = len(rating)
            count = 0
            rec('start', count)
            for j in range(1, n - 1):
                st['j'] = j                                     # display only
                left_small = left_large = 0
                rec('middle', count)
                for i in range(j):
                    if rating[i] < rating[j]:
                        left_small += 1
                        rec('see', count, i, (left_small, left_large, 0, 0))
                    elif rating[i] > rating[j]:
                        left_large += 1
                        rec('see', count, i, (left_small, left_large, 0, 0))
                right_small = right_large = 0
                for k in range(j + 1, n):
                    if rating[k] < rating[j]:
                        right_small += 1
                        rec('see', count, k, (left_small, left_large, right_small, right_large))
                    elif rating[k] > rating[j]:
                        right_large += 1
                        rec('see', count, k, (left_small, left_large, right_small, right_large))
                count += left_small * right_large + left_large * right_small
                rec('mul', count, None, (left_small, left_large, right_small, right_large))
            st['j'] = None                                      # display only
            try:                                                # so the step is tied to the return line
                return count
            finally:
                rec('done', count)

    assert Solution().numTeams(list(rating)) == by_hand(rating) == events[-1]['count']
    return events


teams_of = lambda rating, j: [(a, rating[j], c) for a in rating[:j] for c in rating[j + 1:] if a < rating[j] < c or a > rating[j] > c]
plural = lambda k: '1 team' if k == 1 else f'{k} teams' if k else 'no team'


def words(e, rating, notes, seen):
    k, j, at = e['kind'], e['j'], e['at']
    note = (notes or {}).get((k, j) if k == 'mul' else k, '')
    if k == 'start':
        return ("How many teams of three only go up, or only go down, from left to right?",
                note or "Each team has exactly one soldier in the middle. So take them one by one as the middle.", KEY if note else 3.2)
    if k == 'middle':
        return f"The {rating[j]} is in the middle now. Who's smaller, and who's larger?", '', 1.6
    if k == 'see':
        side = 'left' if at < j else 'right'
        return f"On the {side}: {rating[at]} is {'smaller' if rating[at] < rating[j] else 'larger'} than {rating[j]}.", '', 1.0
    if k == 'mul':
        ls, ll, rs, rl = e['counts']
        first = 'mul' not in seen and ls * rl + ll * rs > 0
        if first:
            seen.add('mul')
        return (f"Going up: {ls} × {rl} = {ls * rl}. Going down: {ll} × {rs} = {ll * rs}. That's {plural(ls * rl + ll * rs)} with the {rating[j]}.",
                note or ("Smaller on the left goes with larger on the right, and the other way round." if first else ''), KEY if note or first else 2.4)
    return f"Every soldier has been in the middle. The answer is {e['count']}.", note, END


def build(rating, subtitle, notes=None):
    n = len(rating)
    sc = Scene('#1395 Count Teams: who is in the middle?', subtitle, side_width=290)
    seen, found = set(), []
    for e in trace(rating):
        k, j, at = e['kind'], e['j'], e['at']
        st, ptr = {}, {}
        if j is not None:
            upto = n - 1 if k == 'mul' else at if at is not None else -1
            st = {i: 'window' if rating[i] < rating[j] else 'gold' for i in range(upto + 1) if i != j}
            st[j] = 'active'
            ptr = {'middle': j}
        if k == 'mul':
            found += teams_of(rating, j)
        ls, ll, rs, rl = e['counts']
        table = DPTableView([[ls, rs], [ll, rl]] if j is not None else [[None, None], [None, None]], row_labels=['smaller', 'larger'], col_labels=['left', 'right'],
                            styles={(0, 0): 'window', (0, 1): 'window', (1, 0): 'gold', (1, 1): 'gold'}, max_cell=76, gap=26,
                            links=[dict(src=(0, 0), dst=(1, 1), color=style('good')[1]), dict(src=(1, 0), dst=(0, 1), color=ACTIVE)] if k == 'mul' else ())
        cap, sub, hold = words(e, rating, notes, seen)
        sc.frame([ArrayView(rating, styles=st, pointers=ptr, title='rating', cell=62),
                  ChipsView([' '.join(map(str, t)) for t in found], title='Teams', empty='(none yet)')],
                 cap, sub, hold, side=table, counters={'teams': e['count']},
                 legend=[(ACTIVE, 'middle'), (style('window')[1], 'smaller'), (style('gold')[1], 'larger')])
        assert len(found) == e['count']
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for r, want in SAMPLES:                                     # attempt 1 passes LeetCode's examples, attempt 2 fails the first and the third
        assert by_hand(r) == from_rating(r) == want
    assert [from_left(r) for r, _ in SAMPLES] == [2, 0, -1]
    assert (by_hand(HARD_GAPS), from_rating(HARD_GAPS)) == (5, 1)
    assert (by_hand(HARD_GUESS), from_left(HARD_GUESS)) == (4, -4)
    return [
        (build(HARD_GAPS, 'Hard example: rating = [2,6,4,5,8]. Answer: 5.', NOTES_GAPS),
         "If the ratings are 1 to n, the soldier with rating 5 has exactly four smaller ones. So count on the left, and subtract to get the right side. All three of "
         "LeetCode's examples pass, because their ratings have no gaps. Here they do, and you'd return 1. The answer is 5."),
        (build(HARD_GUESS, 'Hard example: rating = [8,9,7,5,6]. Answer: 4.', NOTES_GUESS),
         "Count only on the left. For the right side, take the number of soldiers there, and subtract the count from the left. It looks like a clever shortcut, but the two "
         "sides have nothing to do with each other. Here you'd return -4, and the answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: rating = [2,5,3,4,1]')
    finish(sc, 1395, "Watch how the counts cross over: smaller on the left goes with larger on the right, and larger on the left with smaller on the right.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
