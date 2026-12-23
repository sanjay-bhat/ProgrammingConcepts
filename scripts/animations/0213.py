#!/usr/bin/env python3
"""#213 House Robber II: close the last house, then close the first, and keep the better result.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [2, 3, 2]                                      # LeetCode example 1: 3
SAMPLES = [(NUMS, 3), ([1, 2, 3, 1], 4), ([1, 2, 3], 3)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, run, house), replace the second caption line and hold the frame.
# 1) Doing one run only, with the poorer end closed: here the poorer end is the one worth having.
HARD_ENDS = [5, 1, 9, 2, 3, 6]
NOTES_ENDS = {
    'start': "House 5 holds 6 and house 0 holds 5. It's tempting to close the poorer one and run just once.",
    ('step', 1, 4): "The 5 at the start goes well with the 9 and the 3, so this run does better than you'd guess.",
    ('end', 2, None): "The run with the richer end gets only 15. The 6 is worth more than the 5, but it blocks the 3.",
    'done': "Close only the poorer end, house 0, and you'd return 15.",
}
# 2) Comparing even and odd positions inside each run: the best plan walks past two houses in a row.
HARD_GAP = [2, 9, 1, 1, 8, 3]
NOTES_GAP = {
    ('step', 1, 4): "The 9 and the 8 have two houses between them. The gap doesn't have to be exactly one.",
    ('end', 1, None): "Taking every other house in this run would give 11 or 10.",
    'done': "Cut the circle correctly, but then take every other house, and the best you'd get is 13.",
}


def rob_straight(nums):
    prev = curr = 0
    for x in nums:
        prev, curr = curr, max(curr, prev + x)
    return curr


def plain_solution(nums):
    """The notebook's solution, to cross-check the traced run."""
    if len(nums) == 1:
        return nums[0]
    return max(rob_straight(nums[:-1]), rob_straight(nums[1:]))


def close_poorer_end(nums):
    """First attempt 1: close whichever end holds less, and run once."""
    if len(nums) == 1:
        return nums[0]
    return rob_straight(nums[:-1]) if nums[0] >= nums[-1] else rob_straight(nums[1:])


def every_other(nums):
    """First attempt 2: the right two runs, but each only compares every other house."""
    if len(nums) == 1:
        return nums[0]
    return max(sum(run[k::2]) for run in (nums[:-1], nums[1:]) for k in (0, 1))


def trace(nums):
    events = []
    st = {'run': 0, 'lo': None, 'hi': None, 'best': {}, 'totals': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, run=st['run'], lo=st['lo'], hi=st['hi'], best=dict(st['best']), totals=list(st['totals']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def rob(self, nums: list[int]) -> int:
            rec('start')
            if len(nums) == 1:
                return nums[0]

            def rob_range(lo: int, hi: int) -> int:
                st.update(run=st['run'] + 1, lo=lo, hi=hi, best={})    # display only
                prev = curr = 0
                rec('begin', prev=prev, curr=curr)
                for i in range(lo, hi + 1):
                    walk, rob = curr, prev + nums[i]                   # display only
                    st['best'][i] = max(walk, rob)                     # display only
                    prev, curr = curr, max(curr, prev + nums[i])
                    rec('step', i=i, walk=walk, rob=rob, prev=prev, curr=curr)
                st['totals'].append(curr)                              # display only
                try:                                                   # so the step is tied to the return line
                    return curr
                finally:
                    rec('end', prev=prev, curr=curr)

            answer = 0                                                 # display only
            try:
                answer = plain_solution(nums)                          # display only
                return max(rob_range(0, len(nums) - 2), rob_range(1, len(nums) - 1))
            finally:
                rec('done', answer=answer)

    assert Solution().rob(nums) == plain_solution(nums) == events[-1]['answer']
    return events


def robbed(nums, lo, hi, best):
    """The houses behind a run's total: a total equal to the one before it means 'walked past'."""
    out, i = [], hi
    while i >= lo:
        if best[i] == (best[i - 1] if i > lo else 0):
            i -= 1
        else:
            out.append(i)
            i -= 2
    return sorted(out)


def words(e, nums, notes):
    k, n, run = e['kind'], len(nums), e['run']
    own = notes is None
    note = (notes or {}).get(k if k in ('start', 'done') else (k, run, e.get('i')))
    hold = KEY if note else STEP
    if k == 'start':
        return (f"The houses stand in a circle, so house {n - 1} is next door to house 0.",
                note or "At most one of those two can be robbed. So every plan leaves at least one of them out.", KEY)
    if k == 'begin':
        shut = n - 1 if run == 1 else 0
        return (f"Run {run}: close house {shut}. What's left is a straight street, from house {e['lo']} to house {e['hi']}.",
                note or ("Now it's the ordinary House Robber problem." if run == 1 else "The totals start again from 0. Nothing is carried over from run 1."), hold)
    if k == 'step':
        cap = f"House {e['i']}: walk past and keep {e['walk']}, or rob it for {e['rob'] - nums[e['i']]} plus {nums[e['i']]}, which is {e['rob']}. "
        cap += "Rob it." if e['rob'] > e['walk'] else "It's a tie, so walk past." if e['rob'] == e['walk'] else "Walk past."
        return cap, note or '', KEY if note else 1.2
    if k == 'end':
        ids = robbed(nums, e['lo'], e['hi'], e['best'])
        return (f"Run {run} makes {e['curr']}, from " + ' plus '.join(str(nums[x]) for x in ids) + ".", note or '', hold)
    a, b = e['totals']
    cap = f"Both runs make {a}, so the answer is {a}." if a == b else f"The two runs made {a} and {b}. The bigger one is the answer: {max(a, b)}."
    return (cap, note or ("On a straight street the two 2s would have made 4. The circle rules that out." if own else "Two runs, one step per house."), END)


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#213 House Robber II: cut the circle twice', subtitle, side_width=270)
    legend = [(ACTIVE, 'this house'), (style('window')[1], 'passed'), (style('bad')[1], 'closed'), (style('good')[1], 'robbed')]
    # house 0 just right of the top, going clockwise, so the first and last houses sit side by side
    at = {i: (0.5 + 0.40 * math.sin(2 * math.pi * (i + .5) / n), 0.47 - 0.42 * math.cos(2 * math.pi * (i + .5) / n)) for i in range(n)}
    edges = [(i, i + 1) for i in range(n - 1)] + [(n - 1, 0)]
    best_run = None
    for e in trace(nums):
        k, lo, hi = e['kind'], e['lo'], e['hi']
        st, lab, rings = {}, {i: f'house {i}' for i in range(n)}, []
        es = {(n - 1, 0): 'bad'}
        if k == 'end' and (best_run is None or e['curr'] > best_run[0]):
            best_run = (e['curr'], robbed(nums, lo, hi, e['best']))
        if k == 'start':
            st = {0: 'active', n - 1: 'active'}
        elif k != 'done':
            shut = n - 1 if e['run'] == 1 else 0
            st = {i: 'window' for i in e['best']}
            st[shut] = 'bad'
            lab[shut] = 'closed'
            for i, b in e['best'].items():
                lab[i] = f'best {b}'
            if k == 'step':
                st[e['i']] = 'active'
            if k == 'end':
                st = {i: 'good' if i in robbed(nums, lo, hi, e['best']) else 'muted' for i in range(n)}
                st[shut] = 'bad'
        else:
            st = {i: 'good' if i in best_run[1] else 'muted' for i in range(n)}
        graph = GraphView(at, edges, styles=st, edge_styles=es, labels=lab, text={i: str(v) for i, v in enumerate(nums)}, height=370)
        rows = []
        if k == 'step':
            rows = [('walk past', e['walk'], None if e['rob'] > e['walk'] else 'active'),
                    ('rob it', f"{e['rob'] - nums[e['i']]} + {nums[e['i']]} = {e['rob']}", 'active' if e['rob'] > e['walk'] else None)]
        if k in ('begin', 'step', 'end'):
            rows += [('prev', e['prev'], 'gold'), ('curr', e['curr'], 'window')]
        t = e['totals']
        rows += [('run 1 total', t[0] if t else '-', 'good' if t else None), ('run 2 total', t[1] if len(t) > 1 else '-', 'good' if len(t) > 1 else None)]
        cap, sub, hold = words(e, nums, notes)
        sc.frame([graph], cap, sub, hold, side=MapView(rows, 'What we remember', headers=('name', 'value')),
                 counters={'run': e['run']} if k not in ('start', 'done') else {'answer': e['answer'] if k == 'done' else '?'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                 # both shortcuts pass all three samples
        assert plain_solution(nums) == close_poorer_end(nums) == every_other(nums) == want
    assert plain_solution(HARD_ENDS) == 17 and close_poorer_end(HARD_ENDS) == 15
    assert plain_solution(HARD_GAP) == 17 and every_other(HARD_GAP) == 13
    return [
        (build(HARD_ENDS, f'Hard example: nums = {HARD_ENDS}. The poorer end is the one worth having. Answer 17.', NOTES_ENDS),
         "The last house holds more than the first, but the first is the one worth having. Closing the poorer end and running once "
         "passes all three samples and gives 15 here. The answer is 17."),
        (build(HARD_GAP, f'Hard example: nums = {HARD_GAP}. The best plan walks past two houses in a row. Answer 17.', NOTES_GAP),
         "The best plan walks past two houses in a row. Cutting the circle correctly but then taking every other house passes all "
         "three samples and gives 13 here. The answer is 17."),
    ]


def main():
    args = cli()
    sc = build(NUMS, f'nums = {NUMS}. The houses are in a circle: the first and last are neighbours.')
    finish(sc, 213, "Watch which house gets closed in each run: with one end gone, the circle is an ordinary street, and the best "
                    "plan has to be in one of the two.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
