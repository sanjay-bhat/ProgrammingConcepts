#!/usr/bin/env python3
"""#368 Largest Divisible Subset: each number stands on the longest chain whose last number divides it.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 4, 8]                                       # LeetCode example 2

# Notes are keyed by (number, smaller number) or by a kind of step; they replace the second line and hold the frame.
MAIN_NOTES = {
    'sort': "In sorted order, a number only has to fit on the one right below it. The rest follows by itself.",
    (4, 2): "4 leaves the 1 and stands on the 2. Nothing is lost, because the 1 is still in the chain, below the 2.",
    (8, 4): "One check is enough here. Everything below 4 divides 4, so it divides 8 as well.",
    'done': "Each number looked at every smaller one: that's n squared, about 500,000 looks for 1,000 numbers.",
}
# Hard examples (interactive page only), each breaking first attempts that pass both of LeetCode's examples.
# 1) Taking every number that fits the last one kept gives [2, 4]. Leaving out the sort gives [27, 81].
HARD1 = [27, 2, 9, 81, 4, 3]
NOTES1 = {
    'sort': "The numbers came in as 27, 2, 9, 81, 4, 3. Without the sort, 9 would come too late to go under 27.",
    (4, 2): "This is the trap. Taking whatever fits next, you'd have 2 and 4 now, and nothing would ever fit on the 4.",
    (9, 3): "A second chain starts from the 3. It's as long as the first one now, and it can still grow.",
    (81, 27): "The chain through 3 has four numbers. The one that started with 2 stopped at two.",
    'done': "Taking whatever fits next would answer 2 and 4. Leaving out the sort would answer 27 and 81.",
}
# 2) Collecting all the divisors of one number gives six numbers, but 3 and 4 don't fit each other.
HARD2 = [1, 2, 3, 4, 6, 12]
NOTES2 = {
    'sort': "Everything here divides 12. So it's tempting to return all six numbers, but look at 3 and 4.",
    (4, 3): "Here's the pair that breaks it. 3 and 4 both divide 12, but they don't fit each other.",
    (6, 3): "3 offers a chain that's just as long as the one through 2. It isn't longer, so nothing changes.",
    (12, 4): "This makes a chain of four: 1, 2, 4 and 12.",
    (12, 6): "6 offers four numbers as well: 1, 2, 6 and 12. That isn't longer, so the 12 stays on the 4.",
    'done': "Collecting the divisors of 12 would return six numbers, and 3 and 4 in the same group break the rule.",
}


def takes_what_fits(nums):
    """First attempt 1: walk up and keep every number that the last kept one divides."""
    kept = []
    for x in sorted(nums):
        if not kept or x % kept[-1] == 0:
            kept.append(x)
    return kept


def without_sorting(nums):
    """First attempt 2: the right loops on the list as it came."""
    n = len(nums)
    size, prev, best = [1] * n, [-1] * n, 0
    for i in range(n):
        for j in range(i):
            if nums[i] % nums[j] == 0 and size[j] + 1 > size[i]:
                size[i], prev[i] = size[j] + 1, j
        if size[i] > size[best]:
            best = i
    answer = []
    while best != -1:
        answer.append(nums[best])
        best = prev[best]
    return answer[::-1]


def all_divisors(nums):
    """First attempt 3: the number with the most divisors in the list, together with those divisors."""
    return max(([d for d in nums if x % d == 0] for x in nums), key=len)


def trace(nums):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def largestDivisibleSubset(self, nums: list[int]) -> list[int]:
            nums = sorted(nums)
            rec('sort', nums=nums, i=None, j=None, size=[1] * len(nums), prev=[-1] * len(nums), best=None, seen=0)
            n = len(nums)
            size = [1] * n
            prev = [-1] * n
            best = 0
            now = lambda: dict(nums=nums, i=i, size=size[:], prev=prev[:], best=best, seen=i + 1)   # display only
            for i in range(n):
                if i == 0:                                                                       # display only
                    rec('first', j=None, **now())
                for j in range(i):
                    fits = nums[i] % nums[j] == 0                                                # display only
                    had = size[i]                                                                # display only
                    if nums[i] % nums[j] == 0 and size[j] + 1 > size[i]:
                        size[i] = size[j] + 1
                        prev[i] = j
                        rec('stand', j=j, had=had, **now())
                    else:                                                                        # display only
                        rec('no', j=j, fits=fits, had=had, **now())
                if size[i] > size[best]:
                    best = i
                    rec('best', j=None, **now())
            answer = []
            while best != -1:
                answer.append(nums[best])
                rec('back', nums=nums, i=best, j=None, size=size[:], prev=prev[:], best=best, seen=n, answer=answer[:])
                best = prev[best]
            rec('done', nums=nums, i=None, j=None, size=size[:], prev=prev[:], best=None, seen=n, answer=answer[::-1])
            return answer[::-1]

    result = Solution().largestDivisibleSubset(nums)
    assert events[-1]['answer'] == result
    return events


def chain(e, i):
    """Positions of the chain that ends at i, smallest number first."""
    out = []
    while i != -1:
        out.append(i)
        i = e['prev'][i]
    return out[::-1]


def words(e, notes):
    k, i, j, nums, size = e['kind'], e['i'], e['j'], e['nums'], e['size']
    if k == 'sort':
        return "Sort the numbers first, from small to large.", notes['sort'], KEY
    if k == 'first':
        return f"{nums[i]} is the smallest. It stands on the ground, as a chain of one.", '', STEP
    if k == 'no':
        if not e['fits']:
            text = f"Does {nums[j]} divide {nums[i]}? No, so {nums[i]} can't stand on it."
        else:
            text = f"{nums[j]} divides {nums[i]}, but it would only make a chain of {size[j] + 1}. {nums[i]} already has {size[i]}."
        note = notes.get((nums[i], nums[j]))
        return text, note or '', KEY if note else 0.8
    if k == 'stand':
        note = notes.get((nums[i], nums[j]))
        return (f"{nums[j]} divides {nums[i]}, and its chain has length {size[j]}. So {nums[i]} stands on it and gets {size[i]}.",
                note or '', KEY if note else STEP)
    if k == 'best':
        return f"The longest chain so far ends at {nums[i]} and has {size[i]} numbers.", '', 1.0
    if k == 'back':
        if len(e['answer']) == 1:
            return f"Now collect the longest chain. It ends at {nums[i]}.", "Each number remembers which one it stands on, so we can walk down.", STEP
        end = ' It stands on the ground, so the chain is complete.' if e['prev'][i] == -1 else ''
        return f"Below it is {nums[i]}.{end}", '', 1.0
    return f"The answer is {', '.join(map(str, e['answer']))}.", notes['done'], END


def build(nums, subtitle, notes):
    sc = Scene('#368 Largest Divisible Subset: stand on the longest chain', subtitle, side_width=230, height=530)
    legend = [(ACTIVE, 'number being placed'), (style('window')[1], 'smaller number it looks at'), (style('good')[1], 'fits, or the answer')]
    for e in trace(nums):
        k, i, j, n = e['kind'], e['i'], e['j'], len(e['nums'])
        seen = e['seen']
        size = [e['size'][c] if c < seen else '' for c in range(n)]
        on = [('' if c >= seen else '-' if e['prev'][c] == -1 else e['nums'][e['prev'][c]]) for c in range(n)]
        st = {(r, c): 'plain' if c < seen or r == 0 else 'muted' for r in range(3) for c in range(n)}
        links, rings, panel, title = [], [], [], 'Chain'
        if k in ('first', 'no', 'stand', 'best'):
            st[(0, i)] = 'active'
            rings = [((0, i), ACTIVE)]
            panel, title = chain(e, i), f"Chain up to {e['nums'][i]}"
        if k in ('no', 'stand'):
            st[(0, j)] = 'good' if k == 'stand' else 'window' if e['fits'] else 'bad'
            links = [dict(src=(0, j), dst=(0, i), lift=-40, cross=k == 'no', color=style('good')[1],
                          label='fits' if k == 'stand' else 'not longer' if e['fits'] else 'no')]
        if k == 'stand':
            st[(1, i)] = st[(2, i)] = 'good'
        if k == 'best':
            for c in chain(e, i):
                st[(0, c)] = st[(1, c)] = 'good'
        if k in ('back', 'done'):
            got = [e['nums'].index(v) for v in e['answer']]
            for c in got:
                st[(0, c)] = 'good'
            if k == 'back':
                rings = [((0, i), ACTIVE)]
                st[(2, i)] = 'active'
            panel, title = sorted(got), 'Answer'
        cap, sub, hold = words(e, notes)
        top = DPTableView([e['nums']], row_labels=['number   '], styles={c: s for c, s in st.items() if c[0] == 0},
                          links=links, rings=rings, max_cell=62, gap=10)
        low = DPTableView([size, on], row_labels=['length   ', 'stands on'],
                          styles={(r - 1, c): s for (r, c), s in st.items() if r}, max_cell=62, gap=10)
        rows = [(str(e['nums'][c]), 'good' if k in ('back', 'done', 'best') else 'active' if c == i else None) for c in panel]
        sc.frame([low, top], cap, sub, hold, side=StackView(rows, title, note='largest on top', empty='nothing yet'),
                 legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    solve = lambda a: trace(a)[-1]['answer']
    for wrong in (takes_what_fits, without_sorting, all_divisors):          # they all pass LeetCode's examples
        assert wrong([1, 2, 3]) in ([1, 2], [1, 3]) and wrong(MAIN) == MAIN
    assert solve(HARD1) == [3, 9, 27, 81] and takes_what_fits(HARD1) == [2, 4] and without_sorting(HARD1) == [27, 81]
    assert solve(HARD2) == [1, 2, 4, 12] and all_divisors(HARD2) == HARD2
    return [
        (build(HARD1, 'Hard example: [27, 2, 9, 81, 4, 3]. The first chain you find leads nowhere. Answer 3, 9, 27, 81.', NOTES1),
         "The numbers aren't sorted, and the smallest ones lead into a dead end. Taking every number that fits the last one "
         "answers 2 and 4. Leaving out the sort answers 27 and 81. Both pass LeetCode's own examples."),
        (build(HARD2, 'Hard example: [1, 2, 3, 4, 6, 12]. Everything divides 12, but not each other. Four numbers fit.', NOTES2),
         "All six numbers divide 12, so collecting its divisors returns all of them. But 3 doesn't divide 4. "
         "The largest group has four numbers."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'nums = [1, 2, 4, 8]. In the group, every pair has to fit: one divides the other.', MAIN_NOTES)
    finish(sc, 368, "Watch 4 leave the 1 and stand on the 2: it always takes the longest chain that fits, and one check covers everything below.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
