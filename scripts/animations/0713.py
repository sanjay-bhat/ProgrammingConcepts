#!/usr/bin/env python3
"""#713 Subarray Product Less Than K: the length of the window is the number of new pieces.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([10, 5, 2, 6], 100)                                      # LeetCode example 1
SAMPLES = [(MAIN, 8), (([1, 2, 3], 0), 0)]
# Notes are keyed by (kind of step, position of the new number), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('fits', 1): "The longest one that ends here is 10 times 5. If that's below k, the 5 alone is, too.",
    ('fits', 3): "The window has 3 numbers, so 3 pieces end here. There's no need to check each of them.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Letting only one number leave: an if in place of the while.
HARD_IF = ([2, 3, 4, 50, 1], 100)
NOTES_IF = {
    'start': "There's one large number among small ones. How many numbers does it push out?",
    ('drop', 3): "This is where an if would stop. But it's still too large.",
    ('fits', 3): "Three numbers had to leave for one that came in. Now only the 50 is left.",
    'done': "Let only one number leave each time, and three pieces that are too large slip in. You'd return 12.",
}
# 2) Adding logarithms, which are rounded.
HARD_LOG = ([5, 5, 5, 5], 125)
NOTES_LOG = {
    'start': "5 times 5 times 5 is exactly 125. So three numbers are one too many.",
    ('over', 2): "Logarithms are rounded. Added up, these three come out a tiny bit below the logarithm of 125, so this piece would count.",
    'done': "Add up logarithms, and the two pieces with a product of exactly 125 count as well. You'd return 9.",
}


def by_every_piece(nums, k):
    """The slow, certain answer: multiply every piece."""
    return sum(math.prod(nums[i:j]) < k for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))


def only_one_leaves(nums, k):
    """First attempt 1: an if where the while has to be."""
    if k <= 1:
        return 0
    product, left, count = 1, 0, 0
    for right, n in enumerate(nums):
        product *= n
        if product >= k:
            product //= nums[left]
            left += 1
        count += right - left + 1
    return count


def with_logarithms(nums, k):
    """First attempt 2: add logarithms, and compare with the logarithm of k."""
    if k <= 1:
        return 0
    total, left, count = 0.0, 0, 0
    for right, n in enumerate(nums):
        total += math.log(n)
        while total >= math.log(k):
            total -= math.log(nums[left])
            left += 1
        count += right - left + 1
    return count


def trace(nums, k):
    events = []
    st = dict(product=1, left=0, count=0, right=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numSubarrayProductLessThanK(self, nums: list[int], k: int) -> int:
            if k <= 1:
                return 0

            product = 1
            left = count = 0
            rec('start')

            for right, n in enumerate(nums):
                product *= n
                st.update(right=right, product=product)          # display only
                rec('over' if product >= k else 'in', n=n)

                while product >= k:
                    product //= nums[left]
                    left += 1
                    st.update(left=left, product=product)        # display only
                    rec('drop', out=nums[left - 1])

                count += right - left + 1
                st['count'] = count                              # display only
                rec('fits', new=right - left + 1)
            try:                                                 # so the last step is tied to the return line
                return count
            finally:
                rec('done')

    assert Solution().numSubarrayProductLessThanK(list(nums), k) == by_every_piece(nums, k)
    return events


def words(e, k, note, seen):
    kind = e['kind']
    if kind == 'start':
        return f"The product has to stay below {k}. The window is still empty.", note or "For each number, we ask how many good pieces end there.", KEY
    if kind == 'done':
        return f"That's the whole list. {e['count']} pieces have a product below {k}.", note or "Each piece was counted once, at the number where it ends.", END
    if kind == 'in':
        return f"{e['n']} comes in. The product is {e['product']}, and that's below {k}.", note, KEY if note else STEP
    if kind == 'over':
        why = f"exactly {k}, but it has to be less" if e['product'] == k else f"{e['product']}, and that's too large"
        return f"{e['n']} comes in. The product is {why}.", note, KEY
    if kind == 'drop':
        tail = 'It has to go on.' if e['product'] >= k else "That's below the limit again."
        return f"{e['out']} leaves on the left. Dividing by it makes the product {e['product']}. {tail}", note, KEY if note else STEP
    n = e['new']
    return f"The window has {n} number{'s' if n != 1 else ''}, so {n} new piece{'s end' if n != 1 else ' ends'} here. Add {n}.", note, KEY if note or n > 1 else STEP


def build(case, subtitle, notes=None):
    nums, k = case
    sc = Scene('#713 Subarray Product Less Than K: how many pieces end here?', subtitle, height=530)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'new number'), (style('window')[1], 'window'), (style('bad')[1], 'too large'), (style('good')[1], 'pieces that count')]
    for e in trace(nums, k):
        kind, left, right = e['kind'], e['left'], e['right']
        note = notes.get(kind) or notes.get((kind, right), '')
        if kind == 'drop' and left > 1 and notes is NOTES_IF:
            note = ''                                            # the note belongs to the first one that leaves
        cells, span, marks = {i: 'muted' for i in range(left)}, None, {}
        if right is not None and kind != 'done':
            over = e['product'] >= k
            cells.update({i: 'bad' if over else 'window' for i in range(left, right + 1)})
            if not over:
                cells[right] = 'active'
            span, marks = (left, right), {'left': left, 'right': right}
        if kind == 'done':
            cells = {i: 'plain' for i in range(len(nums))}
        views = [ArrayView(nums, cells, pointers=marks, window=span)]
        if kind != 'done':
            new = [' · '.join(map(str, nums[i:right + 1])) for i in range(left, right + 1)] if kind == 'fits' else []
            views.append(ChipsView([(x, 'good') for x in new], title='New pieces that end here', empty='(not counted yet)'))
        cap, sub, hold = words(e, k, note, seen)
        seen.add(kind)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'product': e['product'], 'count': e['count']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_piece(*case) == only_one_leaves(*case) == with_logarithms(*case) == want
    assert by_every_piece(*HARD_IF) == 9 and only_one_leaves(*HARD_IF) == 12
    assert by_every_piece(*HARD_LOG) == 7 and with_logarithms(*HARD_LOG) == 9
    return [
        (build(HARD_IF, 'Hard example: nums = [2,3,4,50,1], k = 100. One large number after three small ones. Answer: 9.', NOTES_IF),
         "Let one number leave when the product is too large, with an if and not a while. That passes both of LeetCode's examples. Here, the 50 has to push "
         "out three numbers. With only one gone, you'd return 12. The right answer is 9."),
        (build(HARD_LOG, 'Hard example: nums = [5,5,5,5], k = 125. The product is exactly k. Answer: 7.', NOTES_LOG),
         "Add up logarithms, so that the products can't get too large. That passes both of LeetCode's examples, too. But logarithms are rounded. Here, a product "
         "of exactly 125 looks slightly smaller, and you'd return 9. The right answer is 7."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [10,5,2,6], k = 100', NOTES_MAIN)
    finish(sc, 713, "Watch the pieces under the list: at each number, there are exactly as many new ones as the window has numbers.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
