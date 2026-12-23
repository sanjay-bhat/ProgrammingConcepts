#!/usr/bin/env python3
"""#189 Rotate Array: two blocks change places with three reversals.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. A second list travels along with the
numbers so each block keeps its colour.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS, K = [1, 2, 3, 4, 5, 6, 7], 3                    # LeetCode example 1
SAMPLES = [((NUMS, K), [5, 6, 7, 1, 2, 3, 4]), (([-1, -100, 3, 99], 2), [3, 99, -1, -100])]

# Hard example (interactive page only). k is larger than the list. The one-liner nums[-k:] + nums[:-k] passes
# both samples, and here it returns the list unchanged.
HARD = ([1, 2, 3, 4, 5, 6, 7, 8], 19)
HARD_NOTES = {
    'start': "There are only 8 numbers. What does moving 19 places even mean?",
    'mod': "8 steps bring every number home, and so do 16. Only the last 3 of the 19 steps make a difference.",
    'whole': "The block of 3 is in front. Without the remainder we'd now try to reverse 19 numbers out of 8.",
    'done': "Forget k % n, and nums[-k:] + nums[:-k] hands the list back unchanged. The reversals would run off its end.",
}


def plain_solution(nums, k):
    """The notebook's solution, to cross-check the traced run."""
    nums = nums[:]

    def reverse(lo, hi):
        while lo < hi:
            nums[lo], nums[hi] = nums[hi], nums[lo]
            lo += 1; hi -= 1
    k %= len(nums)
    reverse(0, len(nums) - 1)
    reverse(0, k - 1)
    reverse(k, len(nums) - 1)
    return nums


def without_remainder(nums, k):
    """First attempt: cut off the last k and put them in front, without k % n."""
    return nums[-k:] + nums[:-k]


def trace(nums, k):
    nums = nums[:]
    front = k % len(nums)                             # display only: which block each number belongs to
    tag = [int(i >= len(nums) - front) for i in range(len(nums))]
    events, st = [], {'swaps': 0, 'part': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, nums=nums[:], tag=tag[:], swaps=st['swaps'], part=st['part'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def rotate(self, nums: list[int], k: int) -> None:
            def reverse(lo: int, hi: int) -> None:
                st['part'] = (lo, hi)                                    # display only
                while lo < hi:
                    nums[lo], nums[hi] = nums[hi], nums[lo]
                    tag[lo], tag[hi] = tag[hi], tag[lo]                  # display only
                    st['swaps'] += 1                                     # display only
                    rec('swap', lo=lo, hi=hi)
                    lo += 1; hi -= 1
            rec('start', k=k)
            asked = k                                                    # display only
            k %= len(nums)
            rec('mod', k=k, asked=asked)
            reverse(0, len(nums) - 1)
            rec('whole', k=k)
            reverse(0, k - 1)
            rec('first', k=k)
            reverse(k, len(nums) - 1)
            rec('second', k=k)
            st['part'] = None                                            # display only
            rec('done', k=k)

    Solution().rotate(nums, k)
    want = events[0]['nums']
    for _ in range(k):                                                   # one step at a time, as a second check
        want = want[-1:] + want[:-1]
    assert nums == want == plain_solution(events[0]['nums'], k)
    return events


def words(e, notes):
    kind, n = e['kind'], len(e['nums'])
    note = (notes or {}).get(kind)
    if kind == 'start':
        return (f"Move every number {e['k']} places to the right. What falls off the end comes back in at the front.",
                note or "And do it inside the same list, without a second one.", KEY if note else STEP)
    if kind == 'mod':
        if e['asked'] != e['k']:
            return (f"{e['asked']} % {n} = {e['k']}. So the last {e['k']} numbers have to go to the front.", note or '', KEY)
        return (f"{e['asked']} % {n} is still {e['k']}. So the last {e['k']} numbers have to go in front of the other {n - e['k']}.",
                "Two blocks that change places.", STEP * 1.2)
    if kind == 'swap':
        return f"Swap positions {e['lo']} and {e['hi']}, then move inwards.", '', QUICK * 1.4
    if kind == 'whole':
        return ("The whole list is reversed, and the blocks have changed places.",
                note or "But each block is backwards. Two more reversals fix that.", KEY)
    if kind == 'first':
        return f"The first {e['k']} numbers are in their old order again.", note or '', STEP
    if kind == 'second':
        return f"And so are the other {n - e['k']}.", note or '', STEP
    return (f"Finished: {e['nums']}.", note or f"{e['swaps']} swaps for {n} numbers, and no second list.", END)


def build(nums, k, subtitle, notes=None):
    sc = Scene('#189 Rotate Array: turn it all round, then each block', subtitle)
    legend = [(style('gold')[1], 'the block that goes to the front'), (style('window')[1], 'the others'), (ACTIVE, 'being swapped')]
    n = len(nums)
    front = k % n
    steps = ['reverse everything', f'reverse the first {front}', f'reverse the other {n - front}']
    phase = 0
    for e in trace(nums, k):
        kind = e['kind']
        look = {i: 'plain' if kind == 'start' else ('gold' if t else 'window') for i, t in enumerate(e['tag'])}
        pointers = {}
        if kind == 'swap':
            look[e['lo']] = look[e['hi']] = 'active'
            pointers = {'lo': e['lo'], 'hi': e['hi']}
        window = e['part'] if e['part'] and e['part'][0] <= e['part'][1] else None
        now = {'start': -1, 'mod': -1, 'done': 3}.get(kind, phase)
        lines = [(f"{t + 1}. {s}{'   (done)' if t < now or (t == now and kind != 'swap') else ''}",
                  'good' if t < now or (t == now and kind != 'swap') else 'active' if t == now else 'muted') for t, s in enumerate(steps)]
        if kind in ('whole', 'first'):
            phase += 1
        cap, sub, hold = words(e, notes)
        sc.frame([ArrayView(e['nums'], look, pointers=pointers, window=window, cell=66), TextView(lines, size=21)],
                 cap, sub, hold, legend=legend, counters={'k': e.get('k', front), 'swaps': e['swaps']})
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for (nums, k), want in SAMPLES:                            # the first attempt passes both samples
        assert plain_solution(nums, k) == without_remainder(nums, k) == want
    assert plain_solution(*HARD) == [6, 7, 8, 1, 2, 3, 4, 5] and without_remainder(*HARD) == HARD[0]
    return (build(*HARD, f'Hard example: nums = {HARD[0]}, k = {HARD[1]}. More steps than numbers. Answer [6, 7, 8, 1, 2, 3, 4, 5].',
                  HARD_NOTES),
            "k is larger than the list. Without k % n, the popular nums[-k:] + nums[:-k] passes both of LeetCode's examples, but "
            "here it returns the list unchanged.")


def main():
    args = cli()
    sc = build(NUMS, K, f'nums = {NUMS}, k = {K}')
    finish(sc, 189, "Watch the moment the whole list has been reversed: the two blocks have already changed places, and only their order inside is wrong.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
