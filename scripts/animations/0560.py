#!/usr/bin/env python3
"""#560 Subarray Sum Equals K: every subarray is the difference of two running totals.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE, K = [1, 1, 1], 2                                        # LeetCode example 1
SAMPLES = [(SAMPLE, K), ([1, 2, 3], 3)]
# Notes are keyed by (kind, position) or 'done', and hold the frame.
SAMPLE_NOTES = {
    ('look', 1): "That's the 0 from before the first number. Without it, we'd miss this subarray.",
    ('look', 2): "It overlaps with the one before, and it still counts.",
}

# Hard examples (interactive page only), each breaking a first attempt that passes both of LeetCode's examples.
# 1) A sliding window, which needs the sum to grow with each number.
HARD_NEGATIVE, K_NEGATIVE = [3, 2, -2, 4, -2, 5], 5
NOTES_NEGATIVE = {
    ('add', 2): "The total goes down. A sliding window counts on it never doing that.",
    ('look', 4): "This one starts at the front. On the way, its sum was 7, and a window would have dropped the 3 by then.",
    ('look', 5): "The total 5 came up twice, so two subarrays end here. That's why the map counts, and doesn't just say yes or no.",
    'done': "A sliding window finds 2 of them. A map that only says yes or no finds 3.",
}
# 2) Storing the total before looking it up.
HARD_ZERO, K_ZERO = [2, -2, 0, 3, -3], 0
NOTES_ZERO = {
    ('look', 0): "With k = 0 we look for the current total itself. If we had stored it already, it would find itself here.",
    ('look', 2): "A single zero is a subarray too. That makes two that end here.",
    ('look', 4): "The total 0 came up three times before. One lookup, three subarrays.",
    'done': "If you store first and look up afterwards, you get 11. Five of those are empty subarrays.",
}


def by_trying_all(nums, k):
    return sum(sum(nums[i:j]) == k for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))


def sliding_window(nums, k):
    """First attempt 1."""
    left = total = count = 0
    for right, n in enumerate(nums):
        total += n
        while left <= right and total > k:
            total -= nums[left]
            left += 1
        if left <= right and total == k:
            count += 1
    return count


def store_first(nums, k):
    """First attempt 2: the same map, but the total goes in before the lookup."""
    seen, total, count = defaultdict(int, {0: 1}), 0, 0
    for n in nums:
        total += n
        seen[total] += 1
        count += seen[total - k]
    return count


def yes_or_no(nums, k):
    """A set of totals instead of counts."""
    seen, total, count = {0}, 0, 0
    for n in nums:
        total += n
        count += (total - k) in seen
        seen.add(total)
    return count


def trace(nums, k):
    events, totals = [], [0]
    st = {'i': None}

    def rec(kind, prefix_count, count, **kw):
        # a defaultdict also keeps a 0 for each key it was asked about; those aren't shown
        events.append(dict(kind=kind, seen={t: c for t, c in prefix_count.items() if c}, count=count, totals=list(totals), **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def subarraySum(self, nums: list[int], k: int) -> int:
            prefix_count = defaultdict(int)
            prefix_count[0] = 1
            rec('start', prefix_count, 0)
            prefix = 0
            count = 0
            for n in nums:
                st['i'] = 0 if st['i'] is None else st['i'] + 1
                prefix += n
                totals.append(prefix)
                rec('add', prefix_count, count, n=n)
                before = count
                count += prefix_count[prefix - k]
                rec('look', prefix_count, count, want=prefix - k, found=count - before)
                prefix_count[prefix] += 1
                rec('store', prefix_count, count)
            st['i'] = None
            try:                                                # so the step is tied to the return line
                return count
            finally:
                rec('done', prefix_count, count)

    assert Solution().subarraySum(list(nums), k) == by_trying_all(nums, k)
    return events


def words(e, k, notes, seen):
    kind, total = e['kind'], e['totals'][-1]
    note = notes.get(kind if kind == 'done' else (kind, e['i']))
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return "Before the first number, the total is 0. Put that into the map, once.", "The map says how often each total has come up.", STEP
    if kind == 'add':
        n = e['n']
        return f"The next number is {n}. The total is {total} now.", note or '', KEY if note else 1.1
    if kind == 'look':
        want = f"{total} - {k} = {e['want']}" if k >= 0 else f"{total} + {-k} = {e['want']}"
        if not e['found']:
            tail = f"We've never had the total {e['want']}."
        else:
            tail = f"It came up {['', 'once', 'twice'][e['found']] if e['found'] < 3 else str(e['found']) + ' times'}, so add {e['found']}."
        return f"Look for {want}. {tail}", note or ("A subarray that ends here has the sum k if the total before it was k smaller." if first else ''), KEY if note else STEP
    if kind == 'store':
        return f"Now put the total {total} into the map.", "Only now, so that it can't find itself." if first else '', STEP if first else 0.9
    return f"Finished. {e['count']} subarrays add up to {k}.", notes.get('done') or "One pass over the list, with one lookup for each number.", END


def build(nums, k, subtitle, notes):
    sc = Scene('#560 Subarray Sum Equals K: look for an earlier total', subtitle, side_width=250)
    legend = [(ACTIVE, 'the total now'), (style('gold')[1], 'an earlier total that is k smaller'), (style('good')[1], 'the numbers in between')]
    seen = set()
    for e in trace(nums, k):
        kind, i, totals = e['kind'], e['i'], e['totals']
        cols = len(nums) + 1
        rows = [[None] + list(nums), [totals[c] if c < len(totals) else None for c in range(cols)]]
        looks, links = {(0, 0): 'muted'}, []
        for c in range(1, cols):
            looks[(0, c)] = 'plain' if i is None or c > i + 1 else 'window'
        for c in range(len(totals), cols):
            looks[(1, c)] = 'muted'
        if i is not None:
            looks[(0, i + 1)] = looks[(1, i + 1)] = 'active'
        if kind == 'start':
            looks[(1, 0)] = 'active'
        if kind == 'look' and e['found']:
            starts = [c for c in range(i + 1) if totals[c] == e['want']]
            assert len(starts) == e['found']
            for j, c in enumerate(starts):
                looks[(1, c)] = 'gold'
                links.append(dict(src=(1, c), dst=(1, i + 1), lift=-(26 + 20 * (len(starts) - 1 - j)), color=style('gold')[1]))
            for c in range(starts[0] + 1, i + 2):
                looks[(0, c)] = 'good'
        cap, sub, hold = words(e, k, notes, seen)
        table = DPTableView(rows, row_labels=['number', 'total'], col_labels=['start'] + [str(j) for j in range(len(nums))], styles=looks, links=links, max_cell=62)
        hit = e.get('want') if kind == 'look' else totals[-1] if kind in ('start', 'store') else None
        side = [(str(t), str(c), ('gold' if kind == 'look' else 'active') if t == hit else None) for t, c in e['seen'].items()]
        sc.frame(table, cap, sub, hold, side=MapView(side, 'The map', headers=('total', 'how often')), counters={'k': k, 'count': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, k in SAMPLES:                                     # all three first attempts pass LeetCode's examples
        assert sliding_window(nums, k) == store_first(nums, k) == yes_or_no(nums, k) == by_trying_all(nums, k) == 2
    assert by_trying_all(HARD_NEGATIVE, K_NEGATIVE) == 4 and sliding_window(HARD_NEGATIVE, K_NEGATIVE) == 2 and yes_or_no(HARD_NEGATIVE, K_NEGATIVE) == 3
    assert by_trying_all(HARD_ZERO, K_ZERO) == 6 and store_first(HARD_ZERO, K_ZERO) == 11
    return [(build(HARD_NEGATIVE, K_NEGATIVE, 'Hard example: k = 5, and some numbers are negative.', NOTES_NEGATIVE),
             "A sliding window passes both of LeetCode's examples, because all their numbers are positive. Here some are negative, and it only finds 2 "
             "subarrays. The answer is 4."),
            (build(HARD_ZERO, K_ZERO, 'Hard example: k = 0.', NOTES_ZERO),
             "Does it matter whether you store the total first, or look it up first? Both of LeetCode's examples pass either way. With k = 0 it does: "
             "storing first gives 11, because each total finds itself. The answer is 6.")]


def main():
    args = cli()
    sc = build(SAMPLE, K, 'Two totals that are k apart: the numbers between them add up to k.', SAMPLE_NOTES)
    finish(sc, 560, "Watch the second number: the total is 2, and the 0 from before the first number is exactly k smaller, so the first two numbers add up to 2.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
