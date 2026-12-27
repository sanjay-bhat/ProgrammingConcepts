#!/usr/bin/env python3
"""#396 Rotate Function: each score comes from the one before it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Each row of the table is one rotation,
and the head of each column is the factor.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [4, 3, 2, 6]                                   # LeetCode example 1: 26
SAMPLES = [(MAIN, 26), ([100], 0)]

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# Notes are keyed by (rotation, kind of step); they replace the second caption line and hold the frame.
# 1) The best score starts at 0.
HARD_NEGATIVE = [-3, -1, -4, -2]
NOTES_NEGATIVE = {
    (0, 'start'): "If you start the best score at 0, it's higher than anything that comes, and you'd answer 0.",
    (1, 'last'): "The number is negative. Taking away a negative number adds something, and the code does that by itself.",
    (2, 'best'): "It's still below 0, and it's still the highest one.",
}
# 2) The list as it is gets forgotten.
HARD_FIRST = [-5, 0, 2, 7, 9]
NOTES_FIRST = {
    (0, 'start'): "The large numbers already have the large factors. The loop starts with the first rotation, so this score has to be counted here.",
    (1, 'score'): "If you compare only the scores inside the loop, this one becomes your best, and you'd answer 29.",
}


def from_zero(nums):
    """First attempt 1: the best score starts at 0."""
    return max(0, *by_hand(nums))


def only_the_loop(nums):
    """First attempt 2: compare only the scores that the loop works out, and give 0 if there are none."""
    return max(by_hand(nums)[1:], default=0)


def by_hand(nums):
    """All the scores, from really rotating the list. For the check."""
    out, a = [], list(nums)
    for _ in nums:
        out.append(sum(i * x for i, x in enumerate(a)))
        a = [a[-1]] + a[:-1]
    return out


def trace(nums):
    events, scores = [], []

    def rec(kind, k=0, **kw):
        events.append(dict(kind=kind, k=k, scores=list(scores), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxRotateFunction(self, nums: list[int]) -> int:
            n = len(nums)
            total = sum(nums)
            rec('total', total=total, best='-')
            score = sum(i * x for i, x in enumerate(nums))
            scores.append(score)                                                     # display only
            rec('first', total=total, best='-')
            best = score
            rec('start', total=total, best=best)
            for k in range(1, n):
                last = nums[n - k]
                rec('last', k, total=total, best=best, last=last)
                score += total - n * last
                scores.append(score)                                                 # display only
                rec('score', k, total=total, best=best, last=last)
                better = score > best                                                # display only
                best = max(best, score)
                if better:                                                           # display only
                    rec('best', k, total=total, best=best, last=last)
            rec('done', n - 1, total=total, best=best)
            return best

    assert Solution().maxRotateFunction(nums) == max(by_hand(nums)) and scores == by_hand(nums)
    return events


def num(x):
    return f'({x})' if x < 0 else str(x)


def words(e, nums, notes, seen):
    kind, k, n, total = e['kind'], e['k'], len(nums), e['total']
    note = notes.get((k, kind))
    hold = KEY if note or kind not in seen else STEP
    if kind == 'total':
        return f"First, add up all the numbers. The sum is {total}, and rotating doesn't change it.", note or '', STEP
    if kind == 'first':
        return (f"Only the first score is worked out the long way: {' + '.join(f'{i}×{num(x)}' for i, x in enumerate(nums))} = {e['scores'][0]}.",
                note or 'The head of each column is the factor.', STEP)
    if kind == 'start':
        return f"The list as it is counts, too. So the best score starts at {e['best']}.", note or '', KEY if note else STEP
    if kind == 'last':
        return (f"Rotation {k}: the number at the end is {e['last']}. It moves to the front, and all the others go up one place.",
                note or ("What does that do to the score?" if k == 1 else ''), hold)
    if kind == 'score':
        old = e['scores'][-2]
        return (f"Each number counts once more, so we add {num(total)}. Then the {e['last']} falls from factor {n} to 0. {old} + {num(total)} − {n}×{num(e['last'])} = {e['scores'][-1]}.",
                note or (f"The {e['last']} had factor {n - 1}. The sum moved it up to {n} as well, so we take it away {n} times." if k == 1 else ''), hold)
    if kind == 'best':
        return f"{e['best']} is higher than the best score so far, so we keep it.", note or '', KEY if note else STEP
    return (f"All {n} rotations are compared. The highest score is {e['best']}.",
            'Each new score needs only one line of arithmetic, however long the list is. O(n) time and O(1) space.', END)


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#396 Rotate Function: from one score to the next', subtitle, side_width=230)
    seen = set()
    for e in trace(nums):
        cap, sub, hold = words(e, nums, notes or {}, seen)
        seen.add(e['kind'])
        kind, k = e['kind'], e['k']
        rows, styles = [], {}
        for r in range(n):
            shown = r < max(1, len(e['scores']))
            a = nums[n - r:] + nums[:n - r]
            rows.append([*(a if shown else [None] * n), e['scores'][r] if r < len(e['scores']) else None])
            for c in range(n + 1):
                styles[(r, c)] = 'plain' if shown else 'muted'
            if shown and r < len(e['scores']) and kind not in ('total', 'first') and e['scores'][r] == e['best']:
                styles[(r, n)] = 'good'
        if kind == 'last':
            styles[(k - 1, n - 1)] = 'gold'
        if kind in ('score', 'best'):
            styles[(k, 0)] = 'gold'
        if kind == 'first' or kind == 'score':
            styles[(k, n)] = 'active'
        table = TableView(rows, ['as it is'] + [f'rotated {r}' for r in range(1, n)], [f'×{i}' for i in range(n)] + ['score'], styles)
        side = MapView([('total', str(e['total'])), ('last', str(e.get('last', '-'))), ('best', str(e['best']), 'good')],
                       'What we keep', headers=('name', 'value'))
        sc.frame([table], cap, sub, hold, side=side, counters={'n': n},
                 legend=[(style('gold')[1], 'moves to the front'), (ACTIVE, 'new score'), (style('good')[1], 'best so far')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    def last(nums):
        return trace(nums)[-1]['best']
    for nums, want in SAMPLES:                              # the first attempts pass both samples
        assert last(nums) == from_zero(nums) == only_the_loop(nums) == want
    assert last(HARD_NEGATIVE) == -11 and from_zero(HARD_NEGATIVE) == 0
    assert last(HARD_FIRST) == 61 and only_the_loop(HARD_FIRST) == 29
    return [
        (build(HARD_NEGATIVE, 'Hard example: every score is below 0. Answer -11.', NOTES_NEGATIVE),
         "All four numbers are negative, and so are all four scores. Start the best score at 0, and you pass both of LeetCode's "
         "examples, but here you'd say 0. The highest score is -11."),
        (build(HARD_FIRST, 'Hard example: the best score comes without any rotation. Answer 61.', NOTES_FIRST),
         "The list is best as it is. Compare only the scores that the loop works out, and you pass both of LeetCode's examples, "
         "but here you'd say 29. The answer is 61."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Each row is one rotation. The score is every number times its factor, added up.')
    finish(sc, 396, "Watch the 6: it falls from the highest factor to 0, while all the others move up by one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
