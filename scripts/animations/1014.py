#!/usr/bin/env python3
"""#1014 Best Sightseeing Pair: one walk along the row, with the best left spot remembered.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [8, 1, 5, 2, 6]                                           # LeetCode example 1
SAMPLES = [(MAIN, 11), ([1, 2], 2)]

# Notes are keyed by (kind of step, position), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('score', 1): "The left number has the position added, the right one has it taken away. Together, that's exactly the distance.",
    ('keep', 1): "We've moved on by one step, so every spot behind us is worth 1 less. Their order stays the same.",
    ('score', 2): "Two good spots, only two steps apart.",
    ('keep', 2): "The 5 is nearer to all that follows, but not by enough to make up for the 8.",
    ('score', 4): "The 6 is worth more than the 5, but it's two steps further away.",
    'done': "Each spot was looked at once, and we never went back.",
}
# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# 1) Remembering the spot with the highest value, not the best left part.
HARD_FAR = [9, 2, 1, 1, 7, 8]
NOTES_FAR = {
    ('better', 4): "The 9 has the higher value. But it's four steps back, so for the next spot, the 7 is the better partner.",
    ('score', 5): "With the 9, it'd only be 12, because it's five steps away.",
    'done': "Remember only the highest value, and the 9 stays your partner to the end. You'd get 12.",
}
# 2) Taking the highest value of all, and then its best partner.
HARD_TOP = [7, 8, 1, 1, 1, 1, 9]
NOTES_TOP = {
    ('score', 1): "Two good neighbours at the start. We don't know yet that nothing will beat them.",
    ('better', 1): "The 8 is also nearer to all that follows.",
    ('score', 6): "The 9 is the highest value of all. But its best partner is five steps away.",
    'done': "Start with the highest value, the 9, and look for its best partner. You'd get 12.",
}


def by_every_pair(v):
    """The slow, certain answer."""
    return max(v[i] + v[j] - (j - i) for i in range(len(v)) for j in range(i + 1, len(v)))


def highest_value_so_far(v):
    """First attempt 1: the partner is always the highest value seen so far (the later one, if two are equal)."""
    top, best = 0, 0
    for j in range(1, len(v)):
        best = max(best, v[top] + v[j] - (j - top))
        if v[j] >= v[top]:
            top = j
    return best


def partner_of_the_highest(v):
    """First attempt 2: one of the two spots has to be the highest value of all."""
    top = v.index(max(v))
    return max(v[top] + v[i] - abs(top - i) for i in range(len(v)) if i != top)


def trace(values):
    events = []
    st = dict(left=0, pair=None, best=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxScoreSightseeingPair(self, values: list[int]) -> int:
            best_left = values[0]
            best = 0
            rec('start', j=0)

            for j in range(1, len(values)):
                score, new = best_left + values[j] - j, False                    # display only
                if score > best:                                                 # display only
                    st['pair'], new = (st['left'], j), True                      # display only
                best = max(best, best_left + values[j] - j)
                st['best'] = best                                                # display only
                rec('score', j=j, score=score, new=new, old=best_left)
                kind = 'better' if values[j] + j > best_left else 'keep'         # display only
                before = st['left']                                              # display only
                st['left'] = j if kind == 'better' else before                   # display only
                best_left = max(best_left, values[j] + j)
                rec(kind, j=j, before=before)
            try:                                                 # so the last step is tied to the return line
                return best
            finally:
                rec('done', j=None)

    assert Solution().maxScoreSightseeingPair(list(values)) == by_every_pair(values)
    return events


def words(v, e, note):
    k, j, a = e['kind'], e['j'], e['left']
    if k == 'start':
        return (f"The first spot is the only one behind us, so it's the best left spot: {v[0]} + 0 = {v[0]}.",
                note or "Each spot can be the left one or the right one of a pair, so it gets two numbers.", KEY)
    if k == 'score':
        tail = 'the best so far.' if e['new'] else f"not better than {e['best']}."
        return f"Position {j} as the right spot: {e['old']} + {v[j] - j} = {e['score']}, {tail}".replace('+ -', '- '), note, KEY if note else STEP
    if k == 'better':
        return f"As a left spot, position {j} has {v[j] + j}. That beats {v[e['before']] + e['before']}, so it's the new best left spot.", note, KEY if note else STEP
    if k == 'keep':
        return f"As a left spot, position {j} has {v[j] + j}. That doesn't beat {v[a] + a}, so the {v[a]} stays.", note, KEY if note else STEP
    x, y = e['pair']
    steps = f"{y - x} step{'s' if y - x > 1 else ''}"
    return f"The best pair is {v[x]} and {v[y]}, {steps} apart: {v[x]} + {v[y]} - {y - x} = {e['best']}.", note, END


def build(v, subtitle, notes):
    n = len(v)
    sc = Scene('#1014 Best Sightseeing Pair: remember the best left spot', subtitle, side_width=270, height=500)
    green = style('good')[1]
    legend = [(ACTIVE, 'this spot'), (style('gold')[1], 'best left spot'), (green, 'best pair')]
    for e in trace(v):
        k, j, a = e['kind'], e['j'], e['left']
        note = notes.get(k) or notes.get((k, j), '')
        grid = [list(v), [x + i for i, x in enumerate(v)], [x - i for i, x in enumerate(v)]]
        here = n if j is None else j
        st = {(r, c): 'plain' if c <= here else 'muted' for r in range(3) for c in range(n)}
        links = []
        if k == 'done':
            x, y = e['pair']
            st = {(r, c): 'muted' for r in range(3) for c in range(n)}
            st.update({(0, x): 'good', (0, y): 'good', (1, x): 'good', (2, y): 'good'})
            rows = [(f'spot {x}', v[x], 'good'), (f'spot {y}', v[y], 'good'), ('distance', y - x), ('score', e['best'], 'good')]
            title = 'Best pair'
        else:
            st[(0, a)] = st[(1, a)] = 'gold'
            title = f'Position {j}'
            rows = [('best left', v[a] + a, 'gold')]
            if k == 'score':
                st[(0, j)] = st[(2, j)] = 'active'
                links = [dict(src=(1, a), dst=(2, j), color=green if e['new'] else '#a3abb8')] if j - a < 3 else []   # a longer arrow would cross numbers
                rows += [('this score', e['score'], 'active')]
            elif k == 'keep':
                st[(0, j)] = st[(1, j)] = 'active'
            rows += [('best score', e['best'] if e['pair'] else 'none yet', 'good' if e['pair'] else None)]
            if e['pair']:
                rows += [('its pair', f"{v[e['pair'][0]]} and {v[e['pair'][1]]}")]
        cap, sub, hold = words(v, e, note)
        table = DPTableView(grid, row_labels=['value', 'left: + position', 'right: - position'], col_labels=[str(i) for i in range(n)], styles=st, links=links, max_cell=54, gap=20 if n < 7 else 12)
        sc.frame([table], cap, sub, hold, legend=legend, side=MapView(rows, title, headers=('what', 'number')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for v, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_every_pair(v) == highest_value_so_far(v) == partner_of_the_highest(v) == want
    assert by_every_pair(HARD_FAR) == 14 and highest_value_so_far(HARD_FAR) == 12
    assert by_every_pair(HARD_TOP) == 14 and partner_of_the_highest(HARD_TOP) == 12
    return [
        (build(HARD_FAR, 'Hard example: values = [9,2,1,1,7,8]. The highest value is too far away. Answer: 14.', NOTES_FAR),
         "While you walk, remember the spot with the highest value. That passes both of LeetCode's examples. Here, the 9 is too far away from the good "
         "spots at the end, and you'd get 12. The right answer is 14."),
        (build(HARD_TOP, 'Hard example: values = [7,8,1,1,1,1,9]. The best pair doesn\'t contain the highest value. Answer: 14.', NOTES_TOP),
         "Take the spot with the highest value of all, and find its best partner. That passes both of LeetCode's examples. Here, the 9 is alone at the "
         "end, and you'd get 12. The right answer is 14."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: values = [8,1,5,2,6]. Two values count, minus the distance between them.', NOTES_MAIN)
    finish(sc, 1014, "Watch the yellow spot: it's the best partner for everything that comes later, so nothing else has to be remembered.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
