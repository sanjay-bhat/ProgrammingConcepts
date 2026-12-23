#!/usr/bin/env python3
"""#1053 Previous Permutation With One Swap: change as far to the right as possible.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 9, 4, 6, 7]                                           # LeetCode example 3
SAMPLES = [([3, 2, 1], [3, 1, 2]), ([1, 1, 5], [1, 1, 5]), (MAIN, [1, 7, 4, 6, 9])]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the kind of step, or by (kind, place), and hold the frame.
# 1) Swapping with the largest number behind the place, without checking that it's smaller.
HARD_LARGEST = [2, 5, 1, 3, 7]
NOTES_LARGEST = {
    'place': "The numbers behind the 5 go up. So why not simply take the last one, the 7?",
    'best': "The 7 is larger than the 5. If it moved to the front, the array would grow.",
    'done': "With the 7, you'd get 2, 7, 1, 3, 5. That's larger than the array we started with.",
}
# 2) Swapping with the last copy of the best number.
HARD_COPY = [5, 2, 4, 4, 6]
NOTES_COPY = {
    'best': "There are two of them. For the place where the 5 is now, it doesn't matter which one we take.",
    ('found', 2): "The 5 moves to where the 4 was. The further to the left it lands, the larger the array stays.",
    'done': "With the second 4, you'd get 4, 2, 4, 5, 6. In the third place, 4 is less than 5, so that's a bigger step down.",
}


def by_swapping(arr):
    """The slow, certain answer: every swap, and the largest result that's smaller."""
    best = None
    for i, j in combinations(range(len(arr)), 2):
        b = list(arr)
        b[i], b[j] = b[j], b[i]
        if b < list(arr) and (best is None or b > best):
            best = b
    return best or list(arr)


def attempt(arr, pick):
    """The right place, but pick(arr, i) chooses the partner."""
    b = list(arr)
    for i in range(len(b) - 2, -1, -1):
        if b[i] > b[i + 1]:
            j = pick(b, i)
            b[i], b[j] = b[j], b[i]
            break
    return b


def largest_behind(b, i):
    """First attempt 1: the largest number behind the place, whatever it is."""
    return max(range(i + 1, len(b)), key=lambda j: b[j])


def last_copy(b, i):
    """First attempt 2: from the right, the first number that's smaller. That's the last copy."""
    return next(j for j in range(len(b) - 1, i, -1) if b[j] < b[i])


def trace(arr):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, arr=list(arr), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def prevPermOpt1(self, arr):
            n = len(arr)
            rec('start')
            for i in range(n - 2, -1, -1):
                if arr[i] <= arr[i + 1]:
                    rec('skip', i=i)
                    continue
                rec('place', i=i)
                best = max(x for x in arr[i + 1:] if x < arr[i])
                rec('best', i=i, best=best)
                for j in range(i + 1, n):
                    if arr[j] == best:
                        rec('found', i=i, best=best, j=j)
                        arr[i], arr[j] = arr[j], arr[i]
                        rec('swap', i=i, best=best, j=j)
                        try:
                            return arr
                        finally:
                            rec('done', i=i, best=best, j=j)
                    rec('other', i=i, best=best, j=j)
            return arr

    want = by_swapping(arr)
    assert Solution().prevPermOpt1(arr) == want
    return events


def words(e, note, seen):
    k, a = e['kind'], e['arr']
    show = ', '.join(map(str, a))
    if k == 'start':
        return ('One swap should make the array smaller, but only just. So change it as far to the right as possible.',
                note or "Come from the right, and look for a number that's larger than its neighbor.", KEY)
    if k == 'done':
        return f'The answer is {show}.', note or 'No other swap makes a smaller array that comes closer to the first one.', END
    i = e['i']
    if k == 'skip':
        first = 'skip' not in seen
        seen.add('skip')
        x, y = a[i], a[i + 1]
        cap = f'{x} and {y} are equal. Swapping them changes nothing.' if x == y else f"{x} is smaller than {y}. The numbers go up here, so there's nothing to gain."
        return cap, note or ('Nothing behind this place is smaller than the number in it.' if first else 'The part behind it still goes up all the way.'), KEY if note or first else STEP
    if k == 'place':
        return (f"{a[i]} is larger than {a[i + 1]}. That's the place where the array will change.",
                note or 'Which number behind it should go there?', KEY)
    b = e['best']
    if k == 'best':
        return (f"The largest number behind it that's smaller than {a[i]} is {b}.",
                note or 'Any other smaller number would be a bigger step down.', KEY)
    j = e['j']
    if k == 'other':
        return f"Look for the first {b} from the left. {a[j]} isn't it.", note, 1.4
    if k == 'found':
        return f"Here's the first {b}.", note or 'If there were more of them, this one would still be the right choice.', KEY if note else STEP
    return f'Swap the {a[j]} and the {a[i]}.', note or f'Everything in front of the {a[i]} is the same as before.' if i else note, STEP


def build(arr, subtitle, notes=None):
    start = list(arr)
    sc = Scene('#1053 Previous Permutation With One Swap: the smallest step down', subtitle, side_width=270)
    legend = [(ACTIVE, 'looking at'), (style('good')[1], 'swap'), (style('window')[1], 'goes up'), (style('bad')[1], 'too large')]
    seen = set()
    n = len(start)
    for e in trace(list(arr)):
        k, a = e['kind'], e['arr']
        note = (notes or {}).get((k, e.get('j')), (notes or {}).get(k, ''))
        i, j = e.get('i'), e.get('j')
        looks = {}
        pointers = {}
        if i is not None:
            pointers['i'] = i
            up = i if k == 'skip' else i + 1
            looks = {x: 'window' for x in range(up, n)}
        if k == 'skip':
            looks[i] = looks[i + 1] = 'active'
        elif k in ('place', 'best', 'other', 'found'):
            looks[i] = 'good' if k != 'place' else 'active'
            if k == 'place':
                looks[i + 1] = 'active'
            else:
                for x in range(i + 1, n):
                    if a[x] >= a[i]:
                        looks[x] = 'bad'
                    elif a[x] == e['best']:
                        looks[x] = 'good'
            if k == 'other':
                looks[j] = 'active'
        elif k in ('swap', 'done'):
            looks = {i: 'good', j: 'good'}
        if j is not None:
            pointers['j'] = j
        main = [ArrayView(a, looks, pointers, title='arr', cell=64)]
        if k in ('swap', 'done'):
            main.append(ArrayView(start, {i: 'muted', j: 'muted'}, title='was', cell=64, indices=False))
        rows = [('place', '?' if i is None or k == 'skip' else str(start[i]), None),
                ('best', str(e['best']) if 'best' in e else '?', None),
                ('first copy at', str(j) if k in ('found', 'swap', 'done') else '?', None)]
        cap, sub, hold = words(e, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Three questions', headers=('question', 'answer')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_swapping(a) == attempt(a, largest_behind) == attempt(a, last_copy) == want
    assert by_swapping(HARD_LARGEST) == [2, 3, 1, 5, 7] and attempt(HARD_LARGEST, largest_behind) == [2, 7, 1, 3, 5]
    assert by_swapping(HARD_COPY) == [4, 2, 5, 4, 6] and attempt(HARD_COPY, last_copy) == [4, 2, 4, 5, 6]
    return [
        (build(HARD_LARGEST, 'Hard example: arr = [2,5,1,3,7]. The largest number behind is too large. Answer: [2,3,1,5,7].', NOTES_LARGEST),
         "Swap with the largest number behind the place. That passes all three of LeetCode's examples, because everything behind the place is smaller "
         "there. Here the 5 would be swapped with the 7, and [2,7,1,3,5] is larger than the array itself. The right partner is the 3: [2,3,1,5,7]."),
        (build(HARD_COPY, 'Hard example: arr = [5,2,4,4,6]. The best number is there twice. Answer: [4,2,5,4,6].', NOTES_COPY),
         "Come from the right, and take the first number that's smaller. That passes all three examples too, but it finds the last copy of the 4. "
         "You'd get [4,2,4,5,6]. With the first copy, it's [4,2,5,4,6]. That's larger, and still smaller than the array."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: arr = [1,9,4,6,7]')
    finish(sc, 1053, "Watch the scan from the right: it stops at the 9, the first number that has something smaller behind it, and swaps it with the 7.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
