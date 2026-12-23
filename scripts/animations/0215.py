#!/usr/bin/env python3
"""#215 Kth Largest Element: a min-heap that never holds more than k numbers.
Push each number; if there are k + 1, the smallest leaves. The top is the answer.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The input is LeetCode's example 1.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS, K = [3, 2, 1, 5, 6, 4], 2   # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, position in nums) or
# 'start' / 'done' and replace that frame's second caption line (held as a KEY moment).
# 1) The biggest number comes halfway through, and there are two 7s. Writing down every new
#    maximum and taking the kth from the end passes both LeetCode samples and gives 1 here.
#    Treating equal numbers as one gives 5. Answer: 7.
HARD1 = ([1, 2, 5, 9, 7, 3, 7, 8], 4)
HARD1_NOTES = {
    'start': "The biggest number, 9, arrives early, and there are two 7s. Both of those trip up quick solutions.",
    ('push', 4): "7 isn't a new maximum, so a list of running maximums would never include it. The heap takes it in.",
    ('pop', 4): "Four bigger numbers have now been seen, so 1 can't be the 4th largest.",
    ('push', 6): "A second 7 goes in beside the first. They're separate places in the ranking, so both count.",
    ('pop', 7): "The heap now holds 7, 7, 8 and 9. Count the 7s as one and the 5 would have stayed.",
    'done': "Counting down gives 9, 8, 7, 7. The kth from last running maximum would have been 1.",
}
# 2) Every number is negative. Starting with k zeros as the "largest so far" passes both
#    LeetCode samples and answers 0, which isn't even in the array. Answer: -3.
HARD2 = ([-4, -1, -7, -3, -9], 2)
HARD2_NOTES = {
    'start': "Every number is negative. The heap starts empty, not filled with zeros.",
    ('push', 0): "With two zeros already in place, -4 would lose to both of them and be thrown straight out.",
    ('pop', 3): "-4 now has two bigger numbers, -1 and -3. Bigger means closer to zero here.",
    ('pop', 4): "-9 goes in and comes straight back out, because it's the smallest number there.",
    'done': "Starting from zeros would have answered 0, a number that isn't in the array at all.",
}


class Narrow(View):
    """Draw a view in a fixed-width box (a 3-node heap spread over 500px reads badly)."""

    def __init__(self, view, width, height=None):
        self.view, self.width, self.height = view, width, height

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        self.view.draw(p, (x0 + 60, y0, min(x1, x0 + 60 + self.width), y1 if not self.height else y0 + self.height))
        self.used = self.height or self.view.used


def trace(nums, k):
    events, gone = [], []
    st = {'i': None}

    def rec(kind, heap, **kw):
        events.append(dict(kind=kind, heap=list(heap), i=st['i'], gone=list(gone), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def findKthLargest(self, nums: list[int], k: int) -> int:
            heap = []
            rec('start', heap)
            for i, num in enumerate(nums):
                st['i'] = i
                heapq.heappush(heap, num)
                rec('push', heap, num=num, over=len(heap) > k)
                if len(heap) > k:
                    out = heapq.heappop(heap)
                    gone.append(i if out == num else nums.index(out, 0))
                    rec('pop', heap, num=num, out=out)
            st['i'] = None
            rec('done', heap, ans=heap[0])
            return heap[0]

    Solution().findKthLargest(nums, k)
    return events


def nth(k):
    return f"{k}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(k, 'th') }"


def words(e, K, notes=None):
    k = e['kind']
    if notes is None or k == 'start' or (k == 'push' and e['over']):
        cap, sub, hold = _words(e, K)
    elif k == 'push':
        cap, sub, hold = f"Push {e['num']}. The heap holds {len(e['heap'])}, and up to {K} are allowed: keep everything.", "", STEP
    elif k == 'pop':
        cap, sub, hold = f"Pop {e['out']}, the smallest: {K} numbers beat it, so throw it away for good.", "", STEP
    else:
        cap = f"Done. The heap holds the {K} largest, {sorted(e['heap'])}; its top, the {nth(K)} largest, is {e['ans']}."
        sub, hold = "", END
    if notes is None:
        return cap, sub, hold
    note = notes.get(k if e['i'] is None else (k, e['i']))
    if note:
        sub, hold = note, (END if k == 'done' else KEY)
    return cap, sub, hold


def _words(e, K):
    k = e['kind']
    if k == 'start':
        return (f"Keep a min-heap of the {K} largest numbers seen so far.",
                "Min-heap: its top is the smallest it holds. That top will be the answer.", STEP)
    if k == 'push':
        if e['over']:
            return (f"Push {e['num']}. Now the heap holds {K + 1}, one too many.", "", STEP)
        return (f"Push {e['num']}. The heap holds {len(e['heap'])}, not more than {K}: keep everything.", "", STEP)
    if k == 'pop':
        if e['out'] == e['num']:
            return (f"Pop the smallest: {e['out']}, the number that just came in.",
                    f"It's smaller than both {e['heap'][0]} and {max(e['heap'])}, so it can't be in the top {K}.", KEY)
        if len(e['gone']) == 1:
            return (f"Pop the smallest: {e['out']}. Two numbers already beat it,",
                    f"so it can never be the {K}nd largest. Throw it away for good.", KEY)
        return (f"Pop the smallest: {e['out']}. It has {K} bigger numbers now.", "", STEP)
    return (f"Done. The heap holds the {K} largest, {sorted(e['heap'])}; its top is {e['ans']}.",
            "Each number cost one push and at most one pop, about log k steps each: O(n log k).", END)


def build(NUMS, K, notes=None):
    sc = Scene('#215 Kth Largest: a min-heap capped at k',
               f'nums = {NUMS}, k = {K}. The heap is drawn as a tree over its array; its top is the smallest.')
    legend = [(ACTIVE, 'number being added'), (style('good')[1], 'heap top'), (style('muted')[1], 'thrown out')]
    for e in trace(NUMS, K):
        styles = {j: 'muted' for j in e['gone']}
        ptr = {}
        if e['i'] is not None:
            ptr = {'next': e['i']}
            if e['i'] not in e['gone']:
                styles[e['i']] = 'active'
        arr = ArrayView(NUMS, styles=styles, pointers=ptr, title='nums', cell=52)
        h = e['heap']
        hst = {0: 'good'} if h else {}
        rings = []
        if e['kind'] == 'push' and 'num' in e:
            j = h.index(e['num'])
            if j != 0:
                hst[j] = 'active'
            rings = [(j, ACTIVE)]
        tree = Narrow(TreeView(h, styles=hst, rings=rings) if h else TextView(['(empty heap)']), 220, 150)
        harr = ArrayView(h, styles=hst, title='heap', cell=52)
        cap, sub, hold = words(e, K, notes)
        side_rows = [(str(v), 'out' if j in e['gone'] else 'kept') for j, v in enumerate(NUMS[:(e['i'] + 1) if e['i'] is not None else len(NUMS)])]
        side = MapView([(f'nums[{j}] = {v}', s, 'muted' if s == 'out' else None) for j, (v, s) in enumerate(side_rows)],
                       'Seen so far', headers=('number', 'status'), empty='(nothing yet)')
        sc.frame([arr, tree, harr], cap, sub, hold, side=side,
                 counters={'heap top': h[0] if h else '-'}, legend=legend)
    return sc


def running_max(nums, k):
    """First attempt: note every new (or equal) maximum, then take the kth from the end."""
    seen = []
    for n in nums:
        if not seen or n >= seen[-1]:
            seen.append(n)
    return seen[-k]


def from_zeros(nums, k):
    """First attempt: start with k zeros as the largest so far."""
    top = [0] * k
    for n in nums:
        if n > min(top):
            top[top.index(min(top))] = n
    return min(top)


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    answer = lambda nums, k: trace(nums, k)[-1]['ans']
    for nums, k, ans in ((NUMS, K, 5), ([3, 2, 3, 1, 2, 4, 5, 5, 6], 4, 4)):
        assert answer(nums, k) == running_max(nums, k) == from_zeros(nums, k) == ans
    assert answer(*HARD1) == 7 and running_max(*HARD1) == 1
    assert sorted(set(HARD1[0]))[-HARD1[1]] == 5
    assert answer(*HARD2) == -3 and from_zeros(*HARD2) == 0


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1, HARD1_NOTES),
             "The biggest number arrives early and there are two 7s. Noting each new maximum and taking the 4th from "
             "last passes both LeetCode samples and gives 1 here. Counting the 7s as one gives 5. The answer is 7."),
            (build(*HARD2, HARD2_NOTES),
             "Every number is negative. Start with zeros as the largest so far and both LeetCode samples pass, but "
             "here you get 0, which isn't in the array. The answer is -3.")]


def main():
    args = cli()
    sc = build(NUMS, K)
    finish(sc, 215, "Watch the last number, 4: it goes in and comes straight back out, because the heap "
                    "already holds two bigger numbers, 5 and 6. The top of what's left, 5, is the answer.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
