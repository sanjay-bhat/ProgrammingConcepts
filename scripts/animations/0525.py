#!/usr/bin/env python3
"""#525 Contiguous Array: the same balance twice means as many 1s as 0s in between.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [0, 1, 1, 1, 1, 1, 0, 0, 0]                               # LeetCode example 3
SAMPLES = [([0, 1], 2), ([0, 1, 0], 2), (MAIN, 6)]

# Notes are keyed by (kind of step, position), or by 'start' / 'done', and hold the frame.
MAIN_NOTES = {
    ('match', 8): "Up as often as down since then: three 1s and three 0s.",
}
# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# 1) Overwriting the position each time.
HARD_LATEST = [1, 1, 0, 1, 0, 1, 0]
NOTES_LATEST = {
    'start': "The balance will only go back and forth between 1 and 2 here.",
    ('match', 2): "It's tempting to write down position 2 for this balance now. We don't, since a later start only gives shorter pieces.",
    ('match', 4): "Measured from the latest visit, at position 2, this would be 2 again.",
    ('match', 6): "The first visit is still in the map, so we get the whole distance.",
    'done': "Always keep the latest position, and no distance is ever longer than 2. You'd return 2.",
}
# 2) Shrinking the array from both ends.
HARD_ENDS = [0, 0, 0, 1, 1, 1, 1, 1, 0]
NOTES_ENDS = {
    'start': "Five 1s and four 0s in total. Can we just cut off a number at one of the ends, until it's even?",
    ('match', 5): "Both ends of the whole array are 0s, and we'd have to cut one. If we'd cut on the left, this piece would be gone.",
    'done': "Cut on the left when both ends look the same, and you'd end up with the last two numbers. You'd return 2.",
}


def by_counting(nums):
    """The slow, certain answer: count both numbers in every piece."""
    n = len(nums)
    return max([j - i for i in range(n) for j in range(i + 1, n + 1) if 2 * sum(nums[i:j]) == j - i], default=0)


def keep_latest(nums):
    """First attempt 1: the position is overwritten each time."""
    last, balance, longest = {0: -1}, 0, 0
    for i, num in enumerate(nums):
        balance += 1 if num == 1 else -1
        longest = max(longest, i - last.get(balance, i))
        last[balance] = i
    return longest


def shrink(nums):
    """First attempt 2: cut off the number there's too much of, at either end. If neither end has it, cut on the left."""
    left, right = 0, len(nums) - 1
    while left <= right:
        ones = sum(nums[left:right + 1])
        zeros = right - left + 1 - ones
        if ones == zeros:
            return right - left + 1
        too_many = 1 if ones > zeros else 0
        if nums[left] != too_many and nums[right] == too_many:
            right -= 1
        else:
            left += 1
    return 0


def trace(nums):
    events = []
    st = dict(bal=[0], seen={}, longest=0, span=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, seen=dict(st['seen']), bal=list(st['bal']), longest=st['longest'], span=st['span'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMaxLength(self, nums: List[int]) -> int:
            first_seen = {0: -1}
            st['seen'] = first_seen                             # display only
            rec('start')
            balance = 0
            longest = 0

            for i, num in enumerate(nums):
                balance += 1 if num == 1 else -1
                st['bal'].append(balance)                       # display only
                rec('move', i=i, num=num, now=balance)

                if balance in first_seen:
                    old = longest                               # display only
                    longest = max(longest, i - first_seen[balance])
                    if longest > old:                           # display only
                        st.update(longest=longest, span=(first_seen[balance], i))
                    rec('match', i=i, now=balance, first=first_seen[balance], better=longest > old)
                else:
                    first_seen[balance] = i
                    rec('store', i=i, now=balance)
            try:                                                # so the step is tied to the return line
                return longest
            finally:
                rec('done')

    assert Solution().findMaxLength(nums) == by_counting(nums)
    return events


def say(x):
    return f'minus {-x}' if x < 0 else str(x)


def words(e, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("Find the longest piece with as many 0s as 1s. Each 1 is a step up, each 0 a step down. We start at height 0.",
                note or "So height 0 counts as visited already, one step before the first number.", KEY)
    if kind == 'done':
        a = e['longest']
        return f"All the numbers are read. The longest even piece has {a} numbers.", note or f"That's {a // 2} of each.", END
    i, now = e['i'], say(e['now'])
    if kind == 'move':
        return f"The number is {e['num']}, so go {'up' if e['num'] else 'down'}. The balance is {now}.", note, KEY if note else 1.1
    if kind == 'store':
        return f"We've never been at {now}. Write down position {i}.", note or ("If we ever come back to this height, we'll know how long it took." if first_time else ''), KEY if note else 2.0 if first_time else 1.0
    gap = i - e['first']
    where = 'at the start' if e['first'] < 0 else f"at position {e['first']}"
    return (f"The balance was {now} before, first {where}. That's {gap} numbers ago{', the longest so far' if e['better'] else ''}.",
            note or ("We're back at the same height. So we went up as often as down, and that means as many 1s as 0s." if first_time else ''),
            KEY if note or first_time else 1.8)


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#525 Contiguous Array: back at the same height', subtitle, height=560, side_width=230)
    legend = [(ACTIVE, 'now'), (style('gold')[1], 'same balance, first time'), (style('good')[1], 'as many 1s as 0s')]
    seen = set()
    for e in trace(nums):
        kind, bal = e['kind'], e['bal']
        i = e.get('i', len(bal) - 2)
        note = (notes or {}).get(kind if kind in ('start', 'done') else (kind, i), '')
        rows = [[None] + list(nums), [bal[c] if c < len(bal) else None for c in range(n + 1)]]
        looks, links = {(0, 0): 'muted'}, []
        for c in range(n + 1):
            if c >= len(bal):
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
            looks[(1, a + 1)] = 'gold'
            if kind == 'done':
                looks[(1, b + 1)] = 'gold'
            for c in range(a + 2, b + 2):
                looks[(0, c)] = 'good'
            links.append(dict(src=(1, a + 1), dst=(1, b + 1), lift=-44, color=style('gold')[1], label=f'{b - a} numbers'))
        table = DPTableView(rows, row_labels=['number', 'balance'], col_labels=['start'] + [str(j) for j in range(n)], styles=looks, links=links, max_cell=62)
        side = []
        for v, p in e['seen'].items():
            look = 'gold' if span and p == span[0] else 'active' if (kind == 'store' and p == i) or kind == 'start' else None
            side.append((str(v), str(p), look))
        cap, sub, hold = words(e, note, seen)
        sc.frame(table, cap, sub, hold, side=MapView(side, 'First seen', headers=('balance', 'position')), counters={'longest': e['longest']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_counting(nums) == keep_latest(nums) == shrink(nums) == want
    assert by_counting(HARD_LATEST) == 6 and keep_latest(HARD_LATEST) == 2
    assert by_counting(HARD_ENDS) == 6 and shrink(HARD_ENDS) == 2
    return [
        (build(HARD_LATEST, 'Hard example: nums = [1,1,0,1,0,1,0]. The same two heights again and again. Answer: 6.', NOTES_LATEST),
         "Always write down the latest position of a balance. That passes all of LeetCode's examples. Here, the balance keeps coming back to 1, "
         "and the latest visit is never more than two numbers away. You'd return 2. The right answer is 6."),
        (build(HARD_ENDS, "Hard example: nums = [0,0,0,1,1,1,1,1,0]. LeetCode's third example, backwards. Answer: 6.", NOTES_ENDS),
         "Start with everything, and cut off numbers at the ends until it's even. That passes all of LeetCode's examples. Turn the third one "
         "around, though, and the wrong end gets cut. You'd return 2. The right answer is still 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: nums = [0,1,1,1,1,1,0,0,0]', MAIN_NOTES)
    finish(sc, 525, "Watch the three 0s at the end. Each one brings the balance back to a height we've seen, and each time the first visit is further away.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
