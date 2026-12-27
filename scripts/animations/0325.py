#!/usr/bin/env python3
"""#325 Maximum Size Subarray Sum Equals k: where was the total k less than now?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, -1, 5, -2, 3], 3)                                    # LeetCode example 1
SAMPLES = [(MAIN, 4), (([-2, -1, 2, 1], 1), 2)]                  # LeetCode's two examples
# Notes are keyed by (kind of step, position), or by 'start' / 'done', and hold the frame.
NOTES_MAIN = {
    ('keep', 1): "The start is further back than position 1, so it always gives the longer piece.",
    ('match', 3): "At the start, the total was 0. Now it's 3. So these four numbers add up to 3.",
}
# Hard examples (interactive page only).
# 1) Storing the total only if there was no match, as #525 can do it. Passes both of LeetCode's examples.
HARD_ELSE = ([4, 1, 4, -1, -5, 2, 3], 4)
NOTES_ELSE = {
    ('store', 0): "There was a match, and we store the total all the same. A later piece may begin right after this number.",
    ('match', 6): "This piece begins right after the first number. We only find it because that total was stored.",
    'done': "Store a total only when there's no match, and the 4 is never noted. You'd return 1.",
}
# 2) A sliding window. Fails LeetCode's examples too, but this one shows why.
HARD_WINDOW = ([2, 5, -3, 4, -6, 4, 1], 5)
NOTES_WINDOW = {
    ('miss', 3): "A window would hold 5, minus 3 and 4 here. That's 6, one too many, so it would drop the 5.",
    ('add', 4): "The minus 6 brings the total down again. But a window has already dropped the 5, and can't get it back.",
    ('match', 6): "The longest piece starts with that 5.",
    'done': "Drop numbers on the left whenever the sum is too big, and you'd return 1.",
}


def by_adding(nums, k):
    """The slow, certain answer: add up every piece."""
    n = len(nums)
    return max([j - i for i in range(n) for j in range(i + 1, n + 1) if sum(nums[i:j]) == k], default=0)


def store_or_match(nums, k):
    """First attempt 1: the total is only stored if there was no match."""
    first, total, longest = {0: -1}, 0, 0
    for i, num in enumerate(nums):
        total += num
        if total - k in first:
            longest = max(longest, i - first[total - k])
        elif total not in first:
            first[total] = i
    return longest


def window(nums, k):
    """First attempt 2: drop numbers on the left while the sum is too big."""
    left = total = longest = 0
    for right, num in enumerate(nums):
        total += num
        while total > k and left <= right:
            total -= nums[left]
            left += 1
        if total == k:
            longest = max(longest, right - left + 1)
    return longest


def trace(nums, k):
    events = []
    st = dict(totals=[0], seen={}, longest=0, span=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, seen=dict(st['seen']), totals=list(st['totals']), longest=st['longest'], span=st['span'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSubArrayLen(self, nums: list[int], k: int) -> int:
            first_seen = {0: -1}
            st['seen'] = first_seen                              # display only
            rec('start')
            total = 0
            longest = 0

            for i, num in enumerate(nums):
                total += num
                st['totals'].append(total)                       # display only
                rec('add', i=i, num=num, now=total)

                if total - k in first_seen:
                    old = longest                                # display only
                    longest = max(longest, i - first_seen[total - k])
                    if longest > old:                            # display only
                        st.update(longest=longest, span=(first_seen[total - k], i))
                    rec('match', i=i, now=total, first=first_seen[total - k], better=longest > old)
                else:                                            # display only
                    rec('miss', i=i, now=total)

                if total not in first_seen:
                    first_seen[total] = i
                    rec('store', i=i, now=total)
                else:                                            # display only
                    rec('keep', i=i, now=total)
            try:                                                 # so the step is tied to the return line
                return longest
            finally:
                rec('done')

    assert Solution().maxSubArrayLen(nums, k) == by_adding(nums, k)
    return events


def say(x):
    return f'minus {-x}' if x < 0 else str(x)


def words(e, k, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Find the longest piece that adds up to {k}. We keep a running total, and note where each total came up first.",
                note or "Before the first number, the total is 0. That counts as a place, too.", KEY)
    if kind == 'done':
        return f"All the numbers are read. The longest piece that adds up to {k} has {e['longest']} numbers.", note, END
    i, now = e['i'], e['now']
    if kind == 'add':
        return f"The next number is {say(e['num'])}. The total is {say(now)} now.", note, KEY if note else 1.2
    ask = f"Was the total ever {k} less than now, so {say(now - k)}?"
    if kind == 'miss':
        return f"{ask} No.", note or (f"So no piece that ends here adds up to {k}." if first_time else ''), KEY if note or first_time else 1.3
    if kind == 'store':
        return f"The total {say(now)} is new. Note position {i} for it.", note, KEY if note else 1.2
    if kind == 'keep':
        old = e['seen'][now]
        return f"The total {say(now)} is noted already, {'at the start' if old < 0 else f'at position {old}'}. We don't change that.", note, KEY if note else 1.3
    gap = i - e['first']
    where = 'at the start' if e['first'] < 0 else f"at position {e['first']}"
    return (f"{ask} Yes, first {where}. That gives a piece of length {gap}{', the longest so far' if e['better'] else ''}.",
            note, KEY if note or first_time else 2.0)


def build(case, subtitle, notes=None):
    nums, k = case
    n = len(nums)
    sc = Scene('#325 Maximum Size Subarray Sum Equals k: compare two totals', subtitle, height=520, side_width=230)
    legend = [(ACTIVE, 'now'), (style('gold')[1], f'the total was {k} less here'), (style('good')[1], f'adds up to {k}')]
    seen = set()
    for e in trace(nums, k):
        kind, totals = e['kind'], e['totals']
        i = e.get('i', -1)
        note = (notes or {}).get(kind if kind in ('start', 'done') else (kind, i), '')
        rows = [[None] + list(nums), [totals[c] if c < len(totals) else None for c in range(n + 1)]]
        looks, links = {(0, 0): 'muted'}, []
        for c in range(n + 1):
            if c >= len(totals):
                looks[(1, c)] = 'muted'
            elif c and kind != 'done':
                looks[(0, c)] = 'window'
        span = e['span'] if kind == 'done' else (e['first'], i) if kind == 'match' else None
        if kind == 'start':
            looks[(1, 0)] = 'active'
        elif kind != 'done':
            looks[(0, i + 1)] = looks[(1, i + 1)] = 'active'
        if span:
            a, b = span
            looks[(1, a + 1)] = looks[(1, b + 1)] = 'gold'
            if kind != 'done':
                looks[(1, b + 1)] = 'active'
            for c in range(a + 2, b + 2):
                looks[(0, c)] = 'good'
            links.append(dict(src=(1, a + 1), dst=(1, b + 1), lift=-44, color=style('gold')[1], label=f'+{k}'))
        table = DPTableView(rows, row_labels=['number', 'total'], col_labels=['start'] + [str(j) for j in range(n)], styles=looks, links=links, max_cell=66)
        side = []
        for v, p in e['seen'].items():
            look = 'gold' if span and p == span[0] else 'active' if (kind in ('store', 'keep') and v == e['now']) or kind == 'start' else None
            side.append((str(v), 'start' if p < 0 else str(p), look))
        cap, sub, hold = words(e, k, note, seen)
        sc.frame(table, cap, sub, hold, side=MapView(side, 'First seen', headers=('total', 'position')), counters={'k': k, 'longest': e['longest']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # the first attempt passes LeetCode's examples
        assert by_adding(*case) == store_or_match(*case) == want
    assert by_adding(*HARD_ELSE) == 6 and store_or_match(*HARD_ELSE) == 1
    assert by_adding(*HARD_WINDOW) == 6 and window(*HARD_WINDOW) == 1
    return [
        (build(HARD_ELSE, 'Hard example: nums = [4,1,4,-1,-5,2,3], k = 4. The first number is a match by itself. Answer: 6.', NOTES_ELSE),
         "Store the total only when there was no match. That's fine in problem 525, and it passes both of LeetCode's examples here. But the longest piece "
         "begins right after a match. You'd return 1. The right answer is 6."),
        (build(HARD_WINDOW, 'Hard example: nums = [2,5,-3,4,-6,4,1], k = 5. The sum gets too big and comes back down. Answer: 6.', NOTES_WINDOW),
         "Use a sliding window, and drop numbers on the left whenever the sum is too big. With negative numbers, a sum can also come down by itself. "
         "The window drops the 5, and the longest piece starts there. You'd return 1. The right answer is 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,-1,5,-2,3], k = 3', NOTES_MAIN)
    finish(sc, 325, "Watch the total when it reaches 3. It was 0 at two places before, and the first one gives the longest piece.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
