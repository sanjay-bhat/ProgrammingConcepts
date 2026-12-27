#!/usr/bin/env python3
"""#523 Continuous Subarray Sum: the same remainder twice, at least two steps apart.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([23, 2, 4, 6, 7], 6)                                     # LeetCode example 1
SAMPLES = [(MAIN, True), (([23, 2, 6, 4, 7], 6), True), (([23, 2, 6, 4, 7], 13), False)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, position), or by 'start' / 'done', and hold the frame.
# 1) Forgetting the length: a repeated remainder is taken as a yes at once.
HARD_SHORT = ([7, 3, 14, 1, 9], 7)
NOTES_SHORT = {
    'start': "Two of these numbers, 7 and 14, are multiples of 7 on their own. A piece needs at least two numbers, though.",
    ('found', 0): "Leave out the length, and you'd say yes right here.",
    ('found', 2): "14 is a multiple of 7, but it's alone again.",
    'done': "Only ask whether a remainder has come up before, and you'd return true after the first number.",
}
# 2) Overwriting the position each time.
HARD_LATEST = ([1, 3, 12, 6, 4], 6)
NOTES_LATEST = {
    ('found', 2): "Now it's tempting to write down position 2 for this remainder. We don't. The older position leaves more room.",
    ('found', 3): "If we'd written down position 2, this would be 1 number again, and the piece would be lost.",
    'done': "Always keep the latest position, and every repeat here looks like a single number. You'd return false.",
}


def by_adding(nums, k):
    """The slow, certain answer: add up every piece of two or more numbers."""
    return any(sum(nums[i:j]) % k == 0 for i in range(len(nums)) for j in range(i + 2, len(nums) + 1))


def no_length(nums, k):
    """First attempt 1: any repeated remainder will do."""
    seen, total = {0}, 0
    for x in nums:
        total += x
        if total % k in seen:
            return True
        seen.add(total % k)
    return False


def keep_latest(nums, k):
    """First attempt 2: the position is overwritten each time."""
    last, total = {0: -1}, 0
    for i, x in enumerate(nums):
        total += x
        if i - last.get(total % k, i) >= 2:
            return True
        last[total % k] = i
    return False


def trace(nums, k):
    events = []
    st = dict(rems=[0], seen={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, seen=dict(st['seen']), rems=list(st['rems']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def checkSubarraySum(self, nums: list[int], k: int) -> bool:
            first_seen = {0: -1}
            st['seen'] = first_seen                             # display only
            rec('start')
            remainder = 0

            for i, num in enumerate(nums):
                before = remainder                              # display only
                remainder = (remainder + num) % k
                st['rems'].append(remainder)                    # display only
                rec('rem', i=i, num=num, rem=remainder, before=before)

                if remainder in first_seen:
                    rec('found', i=i, rem=remainder, first=first_seen[remainder])
                    if i - first_seen[remainder] >= 2:
                        try:                                    # so the step is tied to the return line
                            return True
                        finally:
                            rec('done', i=i, first=first_seen[remainder], answer=True)
                else:
                    first_seen[remainder] = i
                    rec('store', i=i, rem=remainder)
            try:
                return False
            finally:
                rec('done', answer=False)

    assert Solution().checkSubarraySum(nums, k) is by_adding(nums, k)
    return events


def words(e, nums, k, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"Do two or more numbers in a row add up to a multiple of {k}? Before the first number, the total is 0.",
                note or "So remainder 0 has come up once already. Its position is minus 1, one step before the first number.", KEY)
    if kind == 'done':
        if e['answer']:
            piece = nums[e['first'] + 1:e['i'] + 1]
            return (f"That's at least 2, so the answer is true. {' + '.join(map(str, piece))} is {sum(piece)}, a multiple of {k}.",
                    note or "We never looked at pieces, only at the remainders.", END)
        return "No remainder came back after two numbers or more. The answer is false.", note, END
    i, rem = e['i'], e['rem']
    if kind == 'rem':
        num = e['num']
        if i == 0:
            return f"The first number is {num}. Divide it by {k}, and the remainder is {rem}.", note or "Only the remainder matters. The rest of the total can be forgotten.", KEY if note else 2.4
        return f"{e['before']} plus {num} is {e['before'] + num}. Divided by {k}, that leaves {rem}.", note, KEY if note else 1.5
    if kind == 'store':
        return f"Remainder {rem} is new. Write down its position, {i}.", note or ("If it ever comes back, we'll know how far away we are." if first_time else ''), KEY if note else 2.0 if first_time else 1.2
    gap = i - e['first']
    where = 'the start' if e['first'] < 0 else f"position {e['first']}"
    if gap >= 2:
        return (f"Remainder {rem} came up before, at {where}. That's {gap} numbers ago.",
                note or "The total went away from this remainder and came back. So what was added in between is a multiple.", KEY)
    return f"Remainder {rem} came up before, at {where}. That's only 1 number ago.", note or "A piece needs at least two numbers.", KEY


def build(case, subtitle, notes=None):
    nums, k = case
    n = len(nums)
    sc = Scene('#523 Continuous Subarray Sum: the same remainder twice', subtitle, height=520, side_width=250)
    legend = [(ACTIVE, 'now'), (style('gold')[1], 'same remainder before'), (style('good')[1], 'numbers in between')]
    seen = set()
    for e in trace(nums, k):
        kind, rems = e['kind'], e['rems']
        i = e.get('i', len(rems) - 2)
        note = (notes or {}).get(kind if kind in ('start', 'done') else (kind, i), '')
        rows = [[None] + list(nums), [rems[c] if c < len(rems) else None for c in range(n + 1)]]
        looks, links = {(0, 0): 'muted'}, []
        for c in range(n + 1):
            if c >= len(rems):
                looks[(1, c)] = 'muted'
            elif c and kind != 'start':
                looks[(0, c)] = 'window'
        if kind == 'start':
            looks[(1, 0)] = 'active'
        elif kind != 'done' or e['answer']:
            looks[(0, i + 1)] = looks[(1, i + 1)] = 'active'
        first = e.get('first')
        if first is not None:
            good = i - first >= 2
            looks[(1, first + 1)] = 'gold'
            for c in range(first + 2, i + 2):
                looks[(0, c)] = 'good' if good else 'bad'
            links.append(dict(src=(1, first + 1), dst=(1, i + 1), lift=-40, color=style('gold')[1], label=f'{i - first} number{"s" if good else ""}'))
        table = DPTableView(rows, row_labels=['number', 'remainder'], col_labels=['start'] + [str(j) for j in range(n)], styles=looks, links=links, max_cell=64)
        side = []
        for r, p in e['seen'].items():
            look = 'gold' if first is not None and p == first else 'active' if kind in ('start', 'store') and p == (i if kind == 'store' else -1) else None
            side.append((str(r), str(p), look))
        cap, sub, hold = words(e, nums, k, note, seen)
        sc.frame(table, cap, sub, hold, side=MapView(side, 'First seen', headers=('remainder', 'position')), counters={'k': k}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_adding(*case) == no_length(*case) == keep_latest(*case) == want
    assert by_adding(*HARD_SHORT) is False and no_length(*HARD_SHORT) is True
    assert by_adding(*HARD_LATEST) is True and keep_latest(*HARD_LATEST) is False
    return [
        (build(HARD_SHORT, 'Hard example: nums = [7,3,14,1,9], k = 7. Multiples, but each one alone. Answer: false.', NOTES_SHORT),
         "Put the remainders into a set, and say yes as soon as one comes back. That passes all of LeetCode's examples. Here, 7 and 14 bring the "
         "remainder back on their own, and a piece needs two numbers. You'd return true. The right answer is false."),
        (build(HARD_LATEST, 'Hard example: nums = [1,3,12,6,4], k = 6. The same remainder three times. Answer: true.', NOTES_LATEST),
         "Always write down the latest position of a remainder. That passes all of LeetCode's examples, too. Here, remainder 4 comes up three "
         "times in a row, and each time it's only one number away from the last. You'd return false. The right answer is true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [23,2,4,6,7], k = 6')
    finish(sc, 523, "Watch remainder 5. It comes up after 23, and again two numbers later, so those two numbers add up to a multiple of 6.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
