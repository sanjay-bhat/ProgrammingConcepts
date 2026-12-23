#!/usr/bin/env python3
"""#421 Maximum XOR of Two Numbers in an Array: decide the answer bit by bit, from the highest one.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 10, 5, 25, 2, 8]                                     # LeetCode example 1
SAMPLES = [(MAIN, 28), ([14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70], 127)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (value of the bit, step) or 'done', and hold the frame.
# 1) Going on with one pair, and forgetting the others that are just as good so far.
HARD_PAIR = [12, 0, 10, 5]
NOTES_PAIR = {
    (4, 'found'): "But 10 and 5 have 10 and 01, and that's 11 as well. Both pairs are equally good so far.",
    (2, 'found'): "Go on with 12 and 0 only, and this bit is lost: both have a 0 here.",
    'done': "It's 10 and 5. If you hold on to 12 and 0, you get 12.",
}
# 2) Stopping at the first bit that can't be a 1.
HARD_STOP = [24, 18, 29, 19]
NOTES_STOP = {
    (16, 'none'): "Every number has a 1 here, so any two of them cancel it out. Is it all over now?",
    (8, 'found'): "It isn't. A 0 in front doesn't stop the next bit from being a 1.",
    'done': "It's 29 and 18. If you stop at the first bit that fails, you get 0.",
}


def by_pairs(nums):
    """The slow, certain answer: every pair."""
    return max(a ^ b for a in nums for b in nums)


def one_pair(nums):
    """First attempt 1: split into two groups at each bit, but only follow the first way that works."""
    left, right, best = nums, nums, 0
    for i in range(max(nums).bit_length() - 1, -1, -1):
        def part(group, want):
            return [x for x in group if x >> i & 1 == want]
        for a, b in ((1, 0), (0, 1), (1, 1), (0, 0)):
            if part(left, a) and part(right, b):
                left, right = part(left, a), part(right, b)
                best |= (a ^ b) << i
                break
    return best


def stop_early(nums):
    """First attempt 2: the first bit that can't be a 1 ends the search."""
    best = mask = 0
    for i in range(max(nums).bit_length() - 1, -1, -1):
        mask |= 1 << i
        prefixes = {n & mask for n in nums}
        if not any((best | 1 << i) ^ p in prefixes for p in prefixes):
            break
        best |= 1 << i
    return best


def trace(nums):
    events = []
    top = max(nums).bit_length() - 1

    def rec(kind, i, best, **kw):
        if i is None or i <= top:                               # above that, every number has zeros only
            events.append(dict(kind=kind, i=i, best=best, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMaximumXOR(self, nums):
            max_xor = 0
            mask = 0
            rec('start', None, 0)
            for i in range(31, -1, -1):
                mask |= (1 << i)
                prefixes = {n & mask for n in nums}
                rec('cut', i, max_xor)
                candidate = max_xor | (1 << i)
                rec('hope', i, max_xor, want=candidate)
                asked = 0
                for p in prefixes:
                    asked += 1
                    try:                                # so a round without a partner is tied to the question
                        if candidate ^ p in prefixes:
                            max_xor = candidate
                            rec('found', i, max_xor, want=candidate, pair=(p, candidate ^ p))
                            break
                    finally:
                        if asked == len(prefixes) and max_xor != candidate:
                            rec('none', i, max_xor, want=candidate)
            rec('done', None, max_xor)
            return max_xor

    assert Solution().findMaximumXOR(nums) == by_pairs(nums)
    return events


def build(nums, subtitle, notes=None):
    bits = max(nums).bit_length()
    sc = Scene('#421 Maximum XOR: the highest bit first', subtitle, side_width=300)
    legend = [(style('window')[1], 'cut off after this bit'), (style('good')[1], 'partners'), (style('bad')[1], 'no partner')]
    row = lambda v: list(format(v, f'0{bits}b'))
    seen = set()
    cols = [str(1 << c) for c in range(bits - 1, -1, -1)]
    result = {}                                                 # answer bits decided so far
    for e in trace(nums):
        k, i, best = e['kind'], e['i'], e['best']
        first = k not in seen
        seen.add(k)
        kept = bits if i is None else bits - i                  # how many bits each number keeps in this round
        show = lambda v, n=None: format(v, f'0{bits}b')[:n or kept]
        note = (notes or {}).get('done' if k == 'done' else (1 << i if i is not None else 0, k), '')
        cs, rings, side = {}, [], []
        prefixes = [] if i is None else list(dict.fromkeys(show(n) for n in nums))
        partners = {show(p) for p in e.get('pair', ())}
        if k in ('found', 'none'):
            result[bits - 1 - i] = str(best >> i & 1)
        winners = ()
        if k == 'done':
            winners = next(((a, b) for x, a in enumerate(nums) for b in nums[x + 1:] if a ^ b == best), ())
        for r, n in enumerate(nums):
            for c in range(bits):
                if k == 'start':
                    continue
                cs[(r, c)] = 'muted' if c >= kept else 'good' if show(n) in partners or n in winners else 'plain' if k == 'done' else 'window'
        if k in ('hope', 'found', 'none'):
            want = show(e['want'])
            for p in prefixes:
                q = ''.join('1' if x != y else '0' for x, y in zip(p, want))
                side.append((p, f'{q}{" is there" if q in prefixes else ""}' if k != 'hope' else q,
                             'good' if q in prefixes and k == 'found' else 'bad' if k == 'none' else 'plain'))
        elif k == 'cut':
            side = [(p, '') for p in prefixes]
        hoped = [list(show(e['want'])) + [''] * (bits - kept)] if 'want' in e else [[''] * bits]
        answer = [result.get(c, '') for c in range(bits)]
        low = {(0, c): ('active' if k == 'hope' else 'good' if k == 'found' else 'bad') if v else 'muted' for c, v in enumerate(hoped[0])}
        low |= {(1, c): 'gold' if v else 'muted' for c, v in enumerate(answer)}
        if i is not None:
            rings.append(((1, bits - 1 - i), ACTIVE))
        main = [DPTableView([row(n) for n in nums], row_labels=[f'{n:>9}' for n in nums], col_labels=cols, styles=cs, max_cell=34, gap=5),
                DPTableView([hoped[0], answer], row_labels=['hoped for', 'answer'], styles=low, rings=rings, max_cell=34, gap=5)]
        place = '' if i is None else str(1 << i)
        if k == 'start':
            cap, sub, hold = ("A 1 on the left is worth more than all the bits to its right together.",
                              "So decide the bits of the answer from left to right.", 2.8)
        elif k == 'cut':
            cap = f"Cut every number off after the bit for {place}. Put these beginnings into a set."
            sub, hold = note or ("Always start from all the numbers again." if first else ''), KEY if note else 1.7 if first else 1.2
        elif k == 'hope':
            cap = f"Can the bit for {place} be a 1? Then two of the beginnings need the XOR {show(e['want'])}."
            sub = note or ("For each one, only one partner would do: the hoped-for bits XOR its own." if first else '')
            hold = KEY if note else 2.6 if first else 1.5
        elif k == 'found':
            a, b = (show(p) for p in e['pair'])
            cap = f"{a} and {b} are both there. The bit is a 1."
            again = kept == 2
            sub = note or ("Only this bit is new. The same pair has all the earlier ones as well." if again else '')
            hold = KEY if note or first else 1.9
        elif k == 'none':
            cap = "Nobody finds a partner. The bit is a 0."
            sub = note or ("The answer keeps what it has, and the search goes on with the next bit." if first and i else '')
            hold = KEY if note or first else 1.9
        else:
            cap = f"All the bits are decided. The answer is {format(best, 'b')}, which is {best}."
            sub, hold = note or f"It comes from {winners[0]} and {winners[1]}.", END
        sc.frame(main, cap, sub, hold, side=MapView(side, 'The set', headers=('beginning', 'partner it needs' if k in ('hope', 'found', 'none') else ''),
                                                    empty='(no round is running)' if k == 'done' else '(empty)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert one_pair(nums) == stop_early(nums) == by_pairs(nums) == want
    assert by_pairs(HARD_PAIR) == 15 and one_pair(HARD_PAIR) == 12
    assert by_pairs(HARD_STOP) == 15 and stop_early(HARD_STOP) == 0
    return [
        (build(HARD_PAIR, f'Hard example: nums = {HARD_PAIR}. After two bits, two pairs are equally good. Answer: 15.', NOTES_PAIR),
         "After two bits, 12 and 0 are as good as 10 and 5. A version that picks one pair and goes on with it passes LeetCode's examples, "
         "but here it answers 12. The answer is 15, because each round looks at all the numbers again."),
        (build(HARD_STOP, f'Hard example: nums = {HARD_STOP}. All of them have the highest bit. Answer: 15.', NOTES_STOP),
         "The first bit can't be a 1, because all four numbers have it. A version that stops there passes LeetCode's examples, "
         "but here it answers 0. The answer is 15: a 0 in one place says nothing about the places after it."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'nums = {MAIN}')
    finish(sc, 421, "Watch the answer at the bottom: each round decides one bit, by asking if two beginnings fit together.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
