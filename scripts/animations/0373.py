#!/usr/bin/env python3
"""#373 Find K Pairs with Smallest Sums: every row is a line, and only its front can be next.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 7, 11], [2, 4, 6], 3)                                # LeetCode example 1
SAMPLES = [MAIN, ([1, 1, 2], [1, 2, 3], 2)]
NOTES_MAIN = {
    'start': "A row goes up from left to right. So its first pair is the smallest one it has.",
    ('push', (0, 1)): "Only this row gets a new front. The other two rows haven't lost theirs.",
    ('take', (0, 1)): "The 11 isn't in the heap, and it doesn't have to be. The 9 in front of it is smaller.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, place), or by the kind alone, and hold the frame.
# 1) Walking through the table: from the last pair, one step right or down.
HARD_WALK = ([7, 11], [7, 9, 11], 4)
NOTES_WALK = {
    ('take', (0, 1)): "If you walk with one finger, you stand on this 16 now, and may go right to 18 or down to 20.",
    ('take', (0, 2)): "That's where the finger would go as well. From here, it can only go down, to 22.",
    ('take', (1, 0)): "The finger has passed this one. It's to the left and below, so you'd never see it again. In the heap, it was waiting all the time.",
    'done': "The walk takes 14, 16, 18 and then 22. You'd return [11,11] in place of [11,7].",
}
# 2) Adding the right and the lower neighbour, without checking what's been added already.
HARD_TWICE = ([3, 5], [1, 3, 7], 5)
NOTES_TWICE = {
    ('push', (0, 1)): "If you also add the pair below each time, [5,1] comes in here. In our version, it's been in from the start.",
    ('push', (1, 1)): "[5,3] has two ways in: from above, out of [3,3], and from the left, out of [5,1]. We only use the second one.",
    ('take', (1, 1)): "It comes out once, because it went in once.",
    'done': "With both neighbours, [5,3] would come out twice, and you'd return it in place of [3,7].",
}


def by_all_pairs(nums1, nums2, k):
    """The slow, certain answer: the k smallest sums of all the pairs."""
    return sorted(a + b for a in nums1 for b in nums2)[:k]


def one_finger(nums1, nums2, k):
    """First attempt 1: from the pair just taken, go right or down, whichever is smaller."""
    row = col = 0
    pairs = []
    while True:
        pairs.append([nums1[row], nums2[col]])
        steps = [(nums1[r] + nums2[c], r, c) for r, c in ((row, col + 1), (row + 1, col)) if r < len(nums1) and c < len(nums2)]
        if len(pairs) == k or not steps:
            return pairs
        _, row, col = min(steps)


def both_neighbours(nums1, nums2, k):
    """First attempt 2: add the right and the lower neighbour of every pair."""
    heap, pairs = [(nums1[0] + nums2[0], 0, 0)], []
    while len(pairs) < k:
        _, row, col = heapq.heappop(heap)
        pairs.append([nums1[row], nums2[col]])
        for r, c in ((row, col + 1), (row + 1, col)):
            if r < len(nums1) and c < len(nums2):
                heapq.heappush(heap, (nums1[r] + nums2[c], r, c))
    return pairs


def trace(nums1, nums2, k):
    events = []
    st = dict(heap=[], taken=())

    def rec(kind, at=None):
        events.append(dict(kind=kind, at=at, heap=sorted(st['heap']), taken=st['taken']))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def kSmallestPairs(self, nums1: list[int], nums2: list[int], k: int) -> list[list[int]]:
            heap = [(nums1[row] + nums2[0], row, 0) for row in range(min(k, len(nums1)))]
            st['heap'] = heap                                    # display only
            rec('start')
            pairs = []

            while len(pairs) < k:
                _, row, col = heapq.heappop(heap)
                pairs.append([nums1[row], nums2[col]])
                st['taken'] += ((row, col),)                     # display only
                rec('take', (row, col))
                if len(pairs) == k:                              # display only
                    continue                                     # the last push changes nothing any more
                if col + 1 < len(nums2):
                    heapq.heappush(heap, (nums1[row] + nums2[col + 1], row, col + 1))
                    rec('push', (row, col + 1))
                else:                                            # display only
                    rec('end', (row, col))
            try:                                                 # so the last step is tied to the return line
                return pairs
            finally:
                rec('done')

    got = Solution().kSmallestPairs(list(nums1), list(nums2), k)
    assert [a + b for a, b in got] == by_all_pairs(nums1, nums2, k)
    return events


def words(e, nums1, nums2, k, note):
    kind, at = e['kind'], e['at']
    if kind == 'start':
        return (f"Each square is a pair, and the number in it is the sum. The first pair of every row goes into the heap.", note or "Each row goes up, so only its front can be the smallest.", KEY)
    if kind == 'done':
        return f"We have {k} pairs, so we're done.", note or "The pairs we never looked at are all at least as large as the ones in the heap.", END
    a, b = nums1[at[0]], nums2[at[1]]
    if kind == 'take':
        n = len(e['taken'])
        return f"The smallest sum in the heap is {a + b}. So [{a},{b}] is pair number {n}.", note, KEY if note else STEP + .3
    if kind == 'push':
        return f"The next pair in that row moves up: {a} plus {b} is {a + b}.", note, KEY if note else STEP + .3
    return f"The row of the {a} is finished. Nothing moves up.", note, KEY if note else STEP


def build(case, subtitle, notes=None):
    nums1, nums2, k = case
    sc = Scene('#373 Find K Pairs with Smallest Sums', subtitle, side_width=250, height=560)
    notes = notes or {}
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'waiting in the heap'), (style('good')[1], 'taken')]
    sums = [[str(a + b) for b in nums2] for a in nums1]
    for e in trace(*case):
        kind, at = e['kind'], e['at']
        note = notes.get(kind) or notes.get((kind, at), '')
        styles = {(r, c): 'window' for _, r, c in e['heap']}
        styles.update({p: 'good' for p in e['taken']})
        if kind == 'push':
            styles[at] = 'active'
        rows = [(f'[{nums1[r]},{nums2[c]}]', str(s), 'active' if kind == 'push' and (r, c) == at else 'window') for s, r, c in e['heap']]
        cap, sub, hold = words(e, nums1, nums2, k, note)
        sc.frame(DPTableView(sums, row_labels=[str(x) for x in nums1], col_labels=[str(x) for x in nums2], styles=styles,
                             rings=[(at, ACTIVE)] if kind in ('take', 'end') else [], max_cell=76, font=22, gap=8),
                 cap, sub, hold, legend=legend, counters={'k': k, 'pairs': len(e['taken'])},
                 side=MapView(rows, 'Heap, smallest first', headers=('pair', 'sum'), empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    total = lambda pairs: [a + b for a, b in pairs]              # noqa: E731
    for case in SAMPLES:                                         # both first attempts pass LeetCode's examples
        assert total(one_finger(*case)) == total(both_neighbours(*case)) == by_all_pairs(*case)
    assert by_all_pairs(*HARD_WALK) == [14, 16, 18, 18] and one_finger(*HARD_WALK) == [[7, 7], [7, 9], [7, 11], [11, 11]]
    assert by_all_pairs(*HARD_TWICE) == [4, 6, 6, 8, 10] and both_neighbours(*HARD_TWICE) == [[3, 1], [3, 3], [5, 1], [5, 3], [5, 3]]
    return [
        (build(HARD_WALK, 'Hard example: nums1 = [7,11], nums2 = [7,9,11], k = 4. The last pair is back at the left.', NOTES_WALK),
         "Walk through the table with one finger, always right or down, whichever is smaller. That passes both of LeetCode's examples. Here, the fourth pair is one "
         "you've already passed. You'd return [11,11] with the sum 22. The right one is [11,7] with 18."),
        (build(HARD_TWICE, 'Hard example: nums1 = [3,5], nums2 = [1,3,7], k = 5. One pair has two neighbours before it.', NOTES_TWICE),
         "Add the right and the lower neighbour of every pair to the heap. That also passes both examples. Here, [5,3] would go in twice, and come out twice. "
         "You'd return it a second time, where [3,7] belongs."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums1 = [1,7,11], nums2 = [2,4,6], k = 3', NOTES_MAIN)
    finish(sc, 373, "Watch what happens after each pair is taken: only the next one in the same row moves up. The other rows stay as they are.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
