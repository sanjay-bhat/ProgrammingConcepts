#!/usr/bin/env python3
"""#532 K-diff Pairs in an Array: count the values, then each value looks for its larger partner.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN, K = [3, 1, 4, 1, 5], 2                                    # LeetCode example 1
SAMPLES = [(MAIN, K, 2), ([1, 2, 3, 4, 5], 1, 4), ([1, 3, 1, 5, 4], 0, 1)]
NOTES_MAIN = {
    1: "There are two 1s in the list, but the map has only one entry for them. So this pair can't come up again.",
    'done': "Each pair was found by its smaller number, and only by that one.",
}

# Hard examples (interactive page only). Notes are keyed by the value, or by the kind of step, and hold the frame.
# 1) k = 0. The first attempt counts every two equal numbers as a pair. It passes LeetCode's examples.
HARD_ZERO = [7, 2, 7, -4, 7, 0, 0, 7]
NOTES_ZERO = {
    'start': "Now k is 0. So the partner of a 7 is another 7.",
    7: "There are six ways to pick two of the four 7s. But they all give the same pair, (7, 7).",
    2: "A lookup for 2 + 0 would find the 2 itself. That's why k = 0 needs a question of its own.",
    'done': "Counting every two equal numbers gives 7. Forgetting that k is 0 gives 4, one for each value.",
}
# 2) One pass, noting only the number that completed a pair. It passes LeetCode's examples as well.
HARD_ENDS = [1, 7, 4, -5, -2]
NOTES_ENDS = {
    1: "In a single pass over the list, the 4 would report this pair, because it comes later.",
    4: "And this one too. If we noted only the 4, the two pairs would look like one.",
    -5: "Negative numbers need no special care.",
    'done': "Note only the number that completed the pair, and the 4 and the -2 stand for two pairs each. You'd get 2.",
}


def by_trying_all(nums, k):
    """The slow, certain answer: compare every two places, and keep each pair of values once."""
    n = len(nums)
    return len({tuple(sorted((nums[i], nums[j]))) for i in range(n) for j in range(i) if abs(nums[i] - nums[j]) == k})


def no_special_case(nums, k):
    """Forget that k can be 0."""
    return sum(num + k in set(nums) for num in set(nums))


def every_two_copies(nums, k):
    """First attempt 1: for k = 0, count every way to pick two equal numbers."""
    return sum(c * (c - 1) // 2 for c in Counter(nums).values()) if k == 0 else by_trying_all(nums, k)


def note_the_later_one(nums, k):
    """First attempt 2: one pass over the list, and a set of the numbers that completed a pair."""
    seen, found = set(), set()
    for num in nums:
        if num - k in seen or num + k in seen:
            found.add(num)
        seen.add(num)
    return len(found)


def trace(nums, k):
    events = []
    st = dict(pairs=[])

    def rec(kind, counts, **kw):
        events.append(dict(kind=kind, counts=dict(counts), pairs=list(st['pairs']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findPairs(self, nums: list[int], k: int) -> int:
            counts = Counter(nums)
            rec('start', counts)
            pairs = 0
            for num, times in counts.items():
                if k == 0:
                    if times > 1:
                        pairs += 1
                        st['pairs'].append((num, num))               # display only
                        rec('copies', counts, num=num, times=times)
                    else:                                            # display only
                        rec('single', counts, num=num, times=times)
                elif num + k in counts:
                    pairs += 1
                    st['pairs'].append((num, num + k))               # display only
                    rec('found', counts, num=num, times=times)
                else:                                                # display only
                    rec('nobody', counts, num=num, times=times)
            try:                                                     # so the last step is tied to the return line
                return pairs
            finally:
                rec('done', counts)

    assert Solution().findPairs(list(nums), k) == by_trying_all(nums, k)
    return events


def words(e, k, notes, seen):
    kind = e['kind']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("Count how often each value is in the list. Then go over the different values, one at a time.",
                notes.get(kind) or f"Each value looks for the one that's {k} larger.", KEY if kind in notes else STEP)
    if kind == 'done':
        n = len(e['pairs'])
        return f"All the values have had their turn. There {'is 1 pair' if n == 1 else f'are {n} pairs'}.", notes.get(kind) or '', END
    num, times = e['num'], e['times']
    note = notes.get(num, '')
    hold = KEY if note else STEP
    if kind == 'copies':
        return f"The {num} is there {'twice' if times == 2 else f'{times} times'}. That's one pair.", note or ("Two copies are enough, and more don't change anything." if first else ''), hold
    if kind == 'single':
        return f"The {num} is there only once. It has no partner.", note, hold
    want = f"{num} + {k} = {num + k}"
    if kind == 'found':
        return f"The {num} looks for {want}. It's there, so that's a pair.", note or ("It's found by its smaller number, and by nobody else." if first else ''), KEY if first or note else STEP
    return f"The {num} looks for {want}. There's no {num + k}.", note or ("We don't look for the smaller one. That pair belongs to the other number." if first else ''), hold


def build(nums, k, subtitle, notes):
    sc = Scene('#532 K-diff Pairs: each value knows its partner', subtitle, width=880, height=560, side_width=240)
    legend = [(ACTIVE, 'this value'), (style('good')[1], 'its partner')]
    seen = set()
    for e in trace(nums, k):
        kind, num = e['kind'], e.get('num')
        keys = list(e['counts'])
        want = None if num is None else num + k
        looks = {i: 'muted' for i, v in enumerate(keys) if num is not None and i < keys.index(num)}
        copies, ptr = {}, {}
        if num is not None:
            looks[keys.index(num)] = 'active'
            ptr['value'] = keys.index(num)
            copies = {i: 'active' for i, v in enumerate(nums) if v == num}
            if kind == 'found':
                looks[keys.index(want)] = 'good'
                ptr['partner'] = keys.index(want)
                copies |= {i: 'good' for i, v in enumerate(nums) if v == want}
            elif kind == 'copies':
                looks[keys.index(num)] = 'good'
                copies = {i: 'good' for i, v in enumerate(nums) if v == num}
        if kind == 'done':
            looks = {i: 'muted' for i in range(len(keys))}
        rows = [(str(v), str(c), looks.get(i) if looks.get(i) in ('active', 'good') else None) for i, (v, c) in enumerate(e['counts'].items())]
        cap, sub, hold = words(e, k, notes, seen)
        chips = [(f'({a}, {b})', 'good') for a, b in e['pairs']]
        sc.frame([ArrayView(nums, styles=copies, title='list'), ArrayView(keys, styles=looks, pointers=ptr, title='different', indices=False),
                  ChipsView(chips, title='Pairs')], cap, sub, hold, legend=legend, counters={'k': k, 'pairs': len(e['pairs'])},
                 side=MapView(rows, 'The map', headers=('value', 'how often')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, k, want in SAMPLES:
        assert by_trying_all(nums, k) == every_two_copies(nums, k) == note_the_later_one(nums, k) == want
    assert by_trying_all(HARD_ZERO, 0) == 2 and every_two_copies(HARD_ZERO, 0) == 7 and no_special_case(HARD_ZERO, 0) == 4
    assert by_trying_all(HARD_ENDS, 3) == 4 and note_the_later_one(HARD_ENDS, 3) == 2
    return [
        (build(HARD_ZERO, 0, 'Hard example: k = 0, with several copies. Answer: 2.', NOTES_ZERO),
         "With k = 0, a pair is two equal numbers. Counting every way to pick two equal numbers passes all of LeetCode's examples. Here, the 7 is there "
         "four times, and you'd get 7. But all of those are the same pair of values, so the right answer is 2."),
        (build(HARD_ENDS, 3, 'Hard example: one number completes two pairs. Answer: 4.', NOTES_ENDS),
         "Go over the list once, and note each number that completes a pair with an earlier one. That passes all of LeetCode's examples too. Here, the 4 "
         "completes two pairs, and so does the -2, but each of them is noted only once. You'd get 2. The right answer is 4."),
    ]


def main():
    args = cli()
    sc = build(MAIN, K, 'LeetCode example 1: nums = [3, 1, 4, 1, 5], k = 2.', NOTES_MAIN)
    finish(sc, 532, "Watch the 1. It's there twice, but it has only one entry in the map, so the pair (1, 3) is found only once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
