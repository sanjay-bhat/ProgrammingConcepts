#!/usr/bin/env python3
"""#502 IPO: whatever is affordable goes into the heap, and the largest profit comes out.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
from itertools import permutations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (2, 0, [1, 2, 3], [0, 1, 1])                              # LeetCode example 1
SAMPLES = [(MAIN, 4), ((3, 0, [1, 2, 3], [0, 1, 2]), 6)]
# Notes are keyed by (kind of step, round), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    'start': "They're sorted by what they need. As our capital grows, they become affordable from left to right.",
    ('closed', 1): "It doesn't matter how good they are. First, we need the capital.",
    ('take', 2): "The needed 1 isn't spent. We only had to have it. So nothing is subtracted.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Choosing by profit minus needed capital.
HARD_NET = (2, 2, [4, 3, 6, 5], [5, 3, 2, 8])
NOTES_NET = {
    ('open', 2): "By \"profit minus need\", that's 0 for project 1, but minus 1 for project 0, and minus 3 for project 3.",
    ('take', 2): "Project 3 needs the most, and it's still the best. What a project needs only decides when it opens.",
    'done': "If you'd chosen by \"profit minus need\", project 1 would have won, and you'd end with 11.",
}
# 2) Comparing only the projects that have just opened up.
HARD_LEFT = (3, 0, [5, 4, 6, 1], [0, 0, 9, 5])
NOTES_LEFT = {
    ('take', 1): "The 4 stays in the heap. It remains affordable, because the capital never goes down.",
    ('take', 2): "The 4 has been waiting since round 1, and it beats the 1 that has just come in.",
    ('open', 3): "This project only opens because we took the 4, and not the 1. With the 1, we'd have 6.",
    'done': "Compare only the new ones each time, and you'd take 5 and 1. Nothing else opens with 6, so you'd stop there.",
}


def by_every_order(k, w, profits, capital):
    """The slow, certain answer: try every order in which up to k projects can be done."""
    best = w
    for order in permutations(range(len(profits)), min(k, len(profits))):
        own = w
        for i in order:
            if capital[i] > own:
                break
            own += profits[i]
        best = max(best, own)
    return best


def by_profit_minus_need(k, w, profits, capital):
    """First attempt 1: of the affordable projects, take the one with the largest profit minus needed capital."""
    left = set(range(len(profits)))
    for _ in range(k):
        can = [i for i in left if capital[i] <= w]
        if not can:
            break
        best = max(can, key=lambda i: (profits[i] - capital[i], profits[i]))
        left.remove(best)
        w += profits[best]
    return w


def only_the_new_ones(k, w, profits, capital):
    """First attempt 2: each round, compare the projects that have just opened up, and forget the others."""
    projects, i = sorted(zip(capital, profits)), 0
    for _ in range(k):
        new = []
        while i < len(projects) and projects[i][0] <= w:
            new.append(projects[i][1])
            i += 1
        if not new:
            break
        w += max(new)
    return w


def trace(k, w, profits, capital):
    events = []
    names = [j for _, _, j in sorted(zip(capital, profits, range(len(profits))))]
    st = dict(w=w, round=0, inside=(), taken=())                 # inside, taken: places in the sorted list

    def rec(kind, **kw):
        events.append({**st, 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMaximizedCapital(self, k: int, w: int, profits: list[int], capital: list[int]) -> int:
            projects = sorted(zip(capital, profits))
            open_profits = []
            i = 0
            rec('start')

            for _ in range(k):
                st['round'] += 1                                 # display only
                while i < len(projects) and projects[i][0] <= w:
                    heapq.heappush(open_profits, -projects[i][1])
                    st['inside'] += (i,)                         # display only
                    rec('open', at=i, need=projects[i][0], gain=projects[i][1])
                    i += 1
                if i < len(projects):                            # display only
                    rec('closed', at=i, need=projects[i][0])
                if not open_profits:
                    rec('stop')
                    break
                gain = -open_profits[0]                          # display only
                before = w                                       # display only
                w -= heapq.heappop(open_profits)
                at = next(j for j in st['inside'] if projects[j][1] == gain)  # display only
                st.update(w=w, taken=st['taken'] + (at,), inside=tuple(j for j in st['inside'] if j != at))  # display only
                rec('take', at=at, gain=gain, before=before)
            try:                                                 # so the last step is tied to the return line
                return w
            finally:
                rec('done')

    assert Solution().findMaximizedCapital(k, w, profits, capital) == by_every_order(k, w, profits, capital)
    return events, names


def words(e, k, w, names, note):
    kind, r = e['kind'], e['round']
    if kind == 'start':
        return f"We own {w}, and there's time for {k} projects. Each one needs some capital, and brings a profit.", note or "They're sorted by what they need, so they become affordable from left to right.", KEY
    if kind == 'done':
        return f"{'Both rounds are done' if r == k == 2 else f'All {k} rounds are done' if r == k else 'That is all we can do'}. We end with a capital of {e['w']}.", note or "In each round, we took the largest profit that was affordable. The rest is still in the heap.", END
    if kind == 'stop':
        return "The heap is empty. Without a project there's no profit, and without a profit nothing else opens up.", note, KEY
    p = f"project {names[e['at']]}"
    if kind == 'open':
        return f"Round {r}: {p} needs {e['need']}, and we own {e['w']}. It's affordable, so its profit of {e['gain']} goes into the heap.", note, KEY if note else STEP + .3
    if kind == 'closed':
        return f"P{p[1:]} needs {e['need']}, and we own {e['w']}. It has to wait, and so do all those behind it.", note, KEY if note else STEP
    return f"The largest profit in the heap is {e['gain']}. We take {p}, and now own {e['before']} plus {e['gain']}, which is {e['w']}.", note, KEY if note else STEP + .5


def build(case, subtitle, notes=None):
    k, w, profits, capital = case
    sc = Scene('#502 IPO: the best project you can afford', subtitle, height=560)
    notes = notes or {}
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'affordable, in the heap'), (style('good')[1], 'taken')]
    events, names = trace(*case)
    for e in events:
        kind, at, r = e['kind'], e.get('at'), e['round']
        note = notes.get(kind) or notes.get((kind, r), '')
        if kind == 'open' and e is not [x for x in events if x['kind'] == 'open' and x['round'] == r][-1]:
            note = ''                                            # the note belongs to the last one that opens in this round
        styles = {}
        for j in range(len(names)):
            s = 'good' if j in e['taken'] else 'window' if j in e['inside'] else 'plain'
            styles[0, j] = styles[1, j] = s
        if kind in ('open', 'take'):
            styles[0, at] = styles[1, at] = 'active'
        if kind == 'closed':
            styles[0, at] = 'bad'
        table = DPTableView([[str(capital[j]) for j in names], [str(profits[j]) for j in names]], row_labels=['needs', 'brings'],
                            col_labels=[f'project {j}' for j in names], styles=styles, max_cell=80, font=22, gap=10)
        waiting = sorted(e['inside'], key=lambda j: -profits[names[j]])
        items = [(str(profits[names[j]]), 'active' if kind == 'open' and j == at else 'window') for j in waiting]
        cap, sub, hold = words(e, k, w, names, note)
        sc.frame([table, QueueView(items, title='Affordable profits, largest first')], cap, sub, hold, legend=legend,
                 counters={'round': f"{r} of {k}", 'capital': e['w']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_order(*case) == by_profit_minus_need(*case) == only_the_new_ones(*case) == want
    assert by_every_order(*HARD_NET) == 13 and by_profit_minus_need(*HARD_NET) == 11
    assert by_every_order(*HARD_LEFT) == 15 and only_the_new_ones(*HARD_LEFT) == 6
    return [
        (build(HARD_NET, 'Hard example: k = 2, w = 2, profits = [4,3,6,5], capital = [5,3,2,8]. Answer: 13.', NOTES_NET),
         "Treat the needed capital as a cost, and choose by \"profit minus need\". That passes both of LeetCode's examples. Here, it makes the best project look like "
         "the worst one. You'd end with 11. The right answer is 13."),
        (build(HARD_LEFT, 'Hard example: k = 3, w = 0, profits = [5,4,6,1], capital = [0,0,9,5]. Answer: 15.', NOTES_LEFT),
         "In each round, compare only the projects that have just opened up. That also passes both examples. Here, a good one is left over from round 1, and you'd "
         "forget it. You'd end with 6. The right answer is 15."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: k = 2, w = 0, profits = [1,2,3], capital = [0,1,1]', NOTES_MAIN)
    finish(sc, 502, "Watch round 2: both projects become affordable at once, and the heap hands us the better one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
