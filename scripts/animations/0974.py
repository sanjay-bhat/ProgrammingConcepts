#!/usr/bin/env python3
"""#974 Subarray Sums Divisible by K: the same remainder twice means that the part in between fits.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([4, 5, 0, -2, -3, 1], 5)                                 # LeetCode example 1
SAMPLES = [(MAIN, 7), (([5], 9), 0)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, place), or by 'start' / 'done', and hold the frame.
# 1) The % of C#, Go, Rust and Java, which can be negative.
HARD_NEGATIVE = ([-3, 4, 1, -6, 5], 5)
NOTES_NEGATIVE = {
    'start': "This time, the running total drops below zero. What's the remainder of a negative number?",
    ('rem', 0): "Count up from the multiple below: minus 5, plus 2, is minus 3. Many languages say minus 3 here, and Python says 2.",
    ('count', 2): "Minus 3 and 2 are 5 apart, so they need the same remainder. Leave the first one at minus 3, and this match is lost.",
    ('count', 3): "Minus 4 and 1 are 5 apart as well.",
    'done': "Use the remainders as C#, Go or Rust give them, and you'd find only 1.",
}
# 2) Getting rid of the minus sign with abs().
HARD_ABS = ([-1, 2, -3, 3, -2], 4)
NOTES_ABS = {
    'start': "The totals will be minus 1, 1, minus 2, 1 and minus 1. Can we just leave out the minus signs?",
    ('rem', 1): "Minus 1 gave 3, and 1 gives 1. They're only 2 apart, and 2 isn't a multiple of 4.",
    ('count', 1): "Leave out the minus sign, and both totals would look the same. You'd count the single number 2 as divisible by 4.",
    'done': "With the minus signs removed, you'd return 6, although only 2 pieces fit.",
}


def by_adding(nums, k):
    """The slow, certain answer: add up every piece."""
    return sum(sum(nums[i:j]) % k == 0 for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))


def with_remainder(nums, k, rem):
    """The same counting, with another idea of what a remainder is."""
    seen, total, out = {0: 1}, 0, 0
    for x in nums:
        total += x
        out += seen.get(rem(total, k), 0)
        seen[rem(total, k)] = seen.get(rem(total, k), 0) + 1
    return out


def as_in_c(total, k):
    """First attempt 1: % as C#, Go, Rust and Java do it. It keeps the minus sign."""
    return int(math.fmod(total, k))


def without_sign(total, k):
    """First attempt 2: drop the minus sign first."""
    return abs(total) % k


def trace(nums, k):
    events = []
    st = dict(count={}, sums=[0], rems=[0], result=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=dict(st['count']), sums=list(st['sums']), rems=list(st['rems']), result=st['result'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def subarraysDivByK(self, nums: list[int], k: int) -> int:
            remainder_count = {0: 1}
            st['count'] = remainder_count                       # display only
            rec('start')
            prefix_sum = 0
            result = 0
            i = -1                                              # display only

            for num in nums:
                i += 1                                          # display only
                prefix_sum += num
                rem = prefix_sum % k
                st['sums'].append(prefix_sum)                   # display only
                st['rems'].append(rem)                          # display only
                rec('rem', i=i, num=num, rem=rem)

                result += remainder_count.get(rem, 0)
                st['result'] = result                           # display only
                rec('count', i=i, rem=rem, found=remainder_count.get(rem, 0))
                remainder_count[rem] = remainder_count.get(rem, 0) + 1
                rec('store', i=i, rem=rem)

            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().subarraysDivByK(nums, k) == by_adding(nums, k)
    return events


def say(x):
    return f'minus {-x}' if x < 0 else str(x)


def words(e, nums, k, note, seen):
    kind = e['kind']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"How many pieces of the array add up to a multiple of {k}? Before the first number, the total is 0.",
                note or 'So remainder 0 has come up once already. That pays off later.', KEY if note else 3.2)
    if kind == 'done':
        return f"All the numbers are used. {e['result']} pieces add up to a multiple of {k}.", note or "One pass, and one lookup per number.", END
    i, rem = e['i'], e['rem']
    if kind == 'rem':
        total = e['sums'][-1]
        if total < 0:
            return (f"The total is now {say(total)}. The next multiple of {k} below it is {say(total - rem)}, so the remainder is {rem}.", note, KEY if note else 2.2)
        return (f"The total is now {total}. Divide it by {k}, and the remainder is {rem}.",
                note or (f"That means it's {rem} more than a multiple of {k}." if first and rem else ''), KEY if note else 2.0 if first else 1.2)
    if kind == 'store':
        n = e['count'][rem]
        return f"Remember it: remainder {rem} has come up {'once' if n == 1 else 'twice' if n == 2 else f'{n} times'} now.", note, KEY if note else 0.9
    f = e['found']
    if not f:
        return f"Remainder {rem} hasn't come up before. So no piece that ends here works.", note, KEY if note else 1.2
    hit = 'hit' not in seen
    seen.add('hit')
    empty = rem == 0 and 0 in e['rems'][:1] and e['rems'][:-1].count(0) == 1
    sub = ''
    if hit:
        sub = "The total started with the same remainder and came back to it. So what was added in between is a multiple."
    elif empty:
        sub = "It's the one from the very beginning, so the piece is everything up to here."
    return (f"Remainder {rem} has come up {'once' if f == 1 else 'twice' if f == 2 else f'{f} times'} before. So {'1 piece' if f == 1 else f'{f} pieces'} that end{'s' if f == 1 else ''} here work{'s' if f == 1 else ''}.",
            note or sub, KEY if note or sub else 1.8)


def build(case, subtitle, notes=None):
    nums, k = case
    n = len(nums)
    sc = Scene('#974 Subarray Sums Divisible by K: the same remainder twice', subtitle, side_width=230)
    legend = [(ACTIVE, 'now'), (style('good')[1], 'same remainder before')]
    seen = set()
    for e in trace(nums, k):
        kind = e['kind']
        i = e.get('i', -1)
        note = (notes or {}).get((kind, i) if i >= 0 else kind, '')
        looks, chips = {}, []
        if i >= 0:
            looks = {(0, i + 1): 'active', (1, i + 1): 'active'}
            if kind == 'count':
                for j in range(i + 1):
                    if e['rems'][j] == e['rem']:
                        looks[0, j] = looks[1, j] = 'good'
                        chips.append((', '.join(map(str, nums[j:i + 1])), 'good'))
        if kind == 'start':
            looks = {(0, 0): 'good', (1, 0): 'good'}
        pad = [None] * (n + 1 - len(e['sums']))
        rows = [(f'remainder {r}', f'{c}x', *(['active'] if r == e.get('rem') and kind == 'store' else ['good'] if kind == 'count' and r == e['rem'] else [])) for r, c in e['count'].items()]
        cap, sub, hold = words(e, nums, k, note, seen)
        main = [DPTableView([e['sums'] + pad, e['rems'] + pad], row_labels=['total', f'mod {k}'], col_labels=['start'] + [str(x) for x in nums], styles=looks, max_cell=62, gap=6,
                            title='The running total after each number, and its remainder')]
        if kind == 'count':
            main.append(ChipsView(chips, 'Pieces that end here and work', empty='(none)'))
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Came up', headers=('', '')), counters={'pieces': e['result']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (nums, k), want in SAMPLES:                             # both first attempts pass LeetCode's examples
        assert by_adding(nums, k) == with_remainder(nums, k, as_in_c) == with_remainder(nums, k, without_sign) == want
    assert by_adding(*HARD_NEGATIVE) == 4 and with_remainder(*HARD_NEGATIVE, as_in_c) == 1
    assert by_adding(*HARD_ABS) == 2 and with_remainder(*HARD_ABS, without_sign) == 6
    return [
        (build(HARD_NEGATIVE, 'Hard example: nums = [-3,4,1,-6,5], k = 5. Answer: 4.', NOTES_NEGATIVE),
         "In C#, Go, Rust and Java, the remainder of a negative number is negative or 0. Both of LeetCode's examples pass anyway, because their running totals never drop "
         "below zero. Here minus 3 and 2 belong together, but they'd be counted separately. You'd find 1 piece and not 4."),
        (build(HARD_ABS, 'Hard example: nums = [-1,2,-3,3,-2], k = 4. Answer: 2.', NOTES_ABS),
         "If the minus sign is a problem, take the absolute value first? That passes both examples too. But minus 1 and 1 aren't a multiple of 4 apart. "
         "Here you'd throw together totals that have nothing to do with each other, and count 6 pieces, not 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [4,5,0,-2,-3,1], k = 5')
    finish(sc, 974, "Watch the second number: the total goes from 4 to 9, and both leave a remainder of 4. So the 5 in between is a piece that works.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
