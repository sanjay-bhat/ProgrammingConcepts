#!/usr/bin/env python3
"""#135 Candy: one pass looking left, one pass looking right, and max to keep both rules.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

RATINGS = [1, 0, 2]                                   # LeetCode example 1: answer 5
SAMPLES = [(RATINGS, 5), ([1, 2, 2], 4)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) The way back overwrites instead of taking the max: the 5 drops to 2, below the 4 beside it. 12, not 14.
HARD_MAX = [1, 3, 4, 5, 2, 2, 1]
# 2) One candy plus one for each lower-rated neighbour: a slope of four needs more than that. 15, not 18.
HARD_SLOPE = [4, 2, 1, 3, 6, 5, 2, 1]

# Notes replace the second caption line and hold the frame as a key moment. Keys: (pass, child).
NOTES_MAX = {
    ('left', 5): "The two children rated 2 have no rule between them, so this one starts again from 1.",
    ('right', 4): "Equal again, so nothing changes. This child can have less than the one beside them.",
    ('right', 3): "This is what max is for. Overwriting the 4 with a 2 would leave this child with less than the 4-rated one next door.",
    'done': "Without the max, the child rated 5 would get only 2 candies, and the total would be 12.",
}
NOTES_SLOPE = {
    ('left', 4): "The top of the climb from the left. So far 3 is enough, because we haven't looked at the right side yet.",
    ('right', 5): "This number came from two places further along. Checking only the next-door neighbours' ratings can't see that far.",
    ('right', 4): "The slope on the right is longer than the one on the left, so this time the way back wins.",
    'done': "Giving 1, plus 1 for each lower-rated neighbour, stops at 3 candies per child and totals 15.",
}


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def candy(self, ratings: list[int]) -> int:
        n = len(ratings)
        candies = [1] * n
        for i in range(1, n):
            if ratings[i] > ratings[i-1]:
                candies[i] = candies[i-1] + 1
        for i in range(n-2, -1, -1):
            if ratings[i] > ratings[i+1]:
                candies[i] = max(candies[i], candies[i+1] + 1)
        return sum(candies)


def no_max(ratings):
    """First attempt: the same two passes, but the second one overwrites."""
    n = len(ratings)
    candies = [1] * n
    for i in range(1, n):
        if ratings[i] > ratings[i-1]:
            candies[i] = candies[i-1] + 1
    for i in range(n-2, -1, -1):
        if ratings[i] > ratings[i+1]:
            candies[i] = candies[i+1] + 1
    return candies


def count_lower(ratings):
    """First attempt: 1 candy, plus 1 for each neighbour with a lower rating."""
    n = len(ratings)
    return [1 + (i > 0 and ratings[i] > ratings[i-1]) + (i < n-1 and ratings[i] > ratings[i+1]) for i in range(n)]


def fair(ratings, candies):
    return all((a <= b or x > y) and (b <= a or y > x)
               for a, b, x, y in zip(ratings, ratings[1:], candies, candies[1:]))


def trace(ratings):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, candies=list(candies), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    n = len(ratings)
    candies = [1] * n
    rec('start')
    for i in range(1, n):
        old = candies[i]                                       # display only
        if ratings[i] > ratings[i-1]:
            candies[i] = candies[i-1] + 1
            rec('left', i=i, by=i-1, old=old, higher=True)
        else:
            rec('left', i=i, by=i-1, old=old, higher=False)
    rec('turn')
    for i in range(n-2, -1, -1):
        old = candies[i]                                       # display only
        if ratings[i] > ratings[i+1]:
            candies[i] = max(candies[i], candies[i+1] + 1)
            rec('right', i=i, by=i+1, old=old, higher=True)
        else:
            rec('right', i=i, by=i+1, old=old, higher=False)
    ans = sum(candies)
    rec('done', ans=ans)
    assert ans == Solution().candy(ratings) and fair(ratings, candies)
    return events


def words(e, ratings, notes):
    k, c = e['kind'], e['candies']
    if k == 'start':
        return ("Taller bars are higher ratings. Everyone starts with 1 candy.",
                "First pass, left to right: compare each child only with the one on their left.", STEP)
    if k == 'turn':
        return ("Every rule about a left neighbour now holds. Turn round and do the same for right neighbours.",
                "Going backwards means the child on the right is always final before anyone copies from them.", STEP)
    if k == 'done':
        return (f"{' + '.join(map(str, c))} = {e['ans']} candies.",
                notes.get('done', "Each child got the least that both sides demand, so no smaller total can be fair."), END)
    i, by, side = e['i'], e['by'], k
    note = notes.get((k, i))
    here, there = f"Child {i} is rated {ratings[i]}", f"the child on their {side} is rated {ratings[by]}"
    if not e['higher']:
        why = "the same" if ratings[i] == ratings[by] else "higher"
        cap = (f"{here}, and {there}. Equal ratings make no rule, so they stay at {c[i]}." if why == 'the same'
               else f"{here}, and {there}. Not higher, so they stay at {c[i]}.")
        return cap, note or '', KEY if note else STEP
    need = c[by] + 1
    if k == 'left':
        return f"{here}, above the {ratings[by]} on their left. Give one more than {c[by]}, which makes {need}.", note or '', KEY if note else STEP
    if e['old'] >= need:
        cap = f"{here}, above the {ratings[by]} on their right. They need at least {need} and already have {e['old']}, so keep it."
    else:
        cap = f"{here}, above the {ratings[by]} on their right. They have {e['old']} but need {need}, so give them {need}."
    if note:
        return cap, note, KEY
    if not notes:
        return cap, "The first pass couldn't know this. From the left, nobody had looked at the 0 yet.", KEY
    return cap, '', STEP


def build(ratings, subtitle, notes=None):
    notes = notes or {}
    n, top = len(ratings), max(ratings)
    sc = Scene('#135 Candy: one pass from each side', subtitle, side_width=250)
    legend = [(ACTIVE, 'this child'), (style('window')[1], 'neighbour compared'), (style('good')[1], 'raised above 1')]
    for e in trace(ratings):
        k, c = e['kind'], e['candies']
        i, by = e.get('i'), e.get('by')
        vals = [['' for _ in ratings] for _ in range(top)] + [list(ratings), list(c)]
        cells, arrows, rows = {}, [], []
        for col, v in enumerate(ratings):
            bar = 'active' if col == i else 'window' if col == by else 'land'
            cells.update({(r, col): bar if top - r <= v else 'muted' for r in range(top)})
            cells[(top + 1, col)] = 'active' if col == i else 'window' if col == by else 'good' if c[col] > 1 else None
        if k in ('left', 'right'):
            need = c[by] + 1 if e['higher'] else 1
            arrows = [((top + 1, by), (top + 1, i))] if e['higher'] else []
            rows = [('rating', ratings[i], 'active'), (f'on the {k}', ratings[by], 'window'), ('higher?', 'yes' if e['higher'] else 'no', None),
                    ('had', e['old'], None), ('needs', need, None), ('gets', c[i], 'good' if c[i] > e['old'] else 'active')]
        else:
            rows = [(f'child {x}', v, 'good' if k == 'done' else None) for x, v in enumerate(c)]
        table = DPTableView(vals, row_labels=[''] * top + ['rating', 'candies'], col_labels=[f'child {x}' for x in range(n)] if n < 6 else list(range(n)),
                            styles={a: s for a, s in cells.items() if s}, arrows=arrows, max_cell=64)
        head = {'left': 'Pass 1: look left', 'right': 'Pass 2: look right'}.get(k, 'Candies')
        cap, sub, hold = words(e, ratings, notes)
        sc.frame(table, cap, sub, hold, side=MapView(rows, head, headers=('what', 'amount')),
                 counters={'total': sum(c)}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for r, want in SAMPLES:                           # both slips pass both samples
        assert Solution().candy(r) == sum(no_max(r)) == sum(count_lower(r)) == want
    assert Solution().candy(HARD_MAX) == 14 and sum(no_max(HARD_MAX)) == 12 and not fair(HARD_MAX, no_max(HARD_MAX))
    assert Solution().candy(HARD_SLOPE) == 18 and sum(count_lower(HARD_SLOPE)) == 15 and not fair(HARD_SLOPE, count_lower(HARD_SLOPE))
    return [
        (build(HARD_MAX, 'Hard example: a long climb, then a drop. Watch the child rated 5 on the way back. Answer 14.', NOTES_MAX),
         "Leaving out the max, so the way back overwrites the first pass, gives the right answer on both LeetCode samples. Here "
         "it takes candies away from the child at the top of the climb and says 12. The answer is 14."),
        (build(HARD_SLOPE, 'Hard example: slopes longer than one step on both sides. Answer 18.', NOTES_SLOPE),
         "Giving each child 1 candy, plus 1 for each lower-rated neighbour, also passes both samples. On longer slopes it runs "
         "out: nobody ever gets more than 3, and the total comes to 15. The answer is 18."),
    ]


def main():
    args = cli()
    sc = build(RATINGS, 'ratings = [1, 0, 2]. Bar height is the rating; the bottom row is the candies.')
    finish(sc, 135, "The key moment is the last step back: child 0 looked finished after the first pass, and only the "
                    "right-to-left pass can see that they're rated above the child next to them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
