#!/usr/bin/env python3
"""#1029 Two City Scheduling: sort by the difference between the two prices, cut in the middle.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[259, 770], [448, 54], [926, 667], [184, 139], [840, 118], [577, 469]]        # LeetCode example 2
SAMPLES = [([[10, 20], [30, 200], [400, 50], [30, 20]], 110), (MAIN, 1859),
           ([[515, 563], [451, 713], [537, 709], [343, 819], [855, 779], [457, 60], [650, 359], [631, 42]], 3086)]

# Hard examples (interactive page only), each breaking a first attempt.
# Notes are keyed by (step, person) or 'start' / 'sorted' / 'done', and hold the frame.
# 1) Comparing the prices with a ratio. It passes all three of LeetCode's examples.
HARD_RATIO = [[10, 30], [20, 40], [400, 500], [300, 500]]
NOTES_RATIO = {
    'start': "Person 1 pays a third in A, and person 3 pays 80 percent. So person 1 needs the seat more. Or not?",
    ('diff', 3): "80 percent doesn't sound like a bargain, but it saves 100. For person 1, A only saves 20.",
    'sorted': "Persons 4 and 3 come first, although their ratios are the worst of all.",
    'done': "Sort by A divided by B, and persons 1 and 2 get the seats in A. That costs 1030.",
}
# 2) First come, first served: everyone takes the cheaper city while there's room.
HARD_FIRST = [[10, 30], [20, 50], [30, 500], [40, 600]]
NOTES_FIRST = {
    'start': "Everyone is cheaper in A, but there are only two seats. If they choose in this order, persons 1 and 2 get them.",
    'sorted': "Persons 4 and 3 have the most to lose, so they go first. The order in the list doesn't matter.",
    ('b', 1): "This person would like A better, but the detour to B costs only 20 more.",
    'done': "First come, first served would cost 1130, because the last two would have to pay 500 and 600.",
}


def by_trying(costs):
    """The slow, certain answer: every way to choose half of the people for A."""
    m = len(costs)
    return min(sum(costs[i][0] if i in half else costs[i][1] for i in range(m)) for half in combinations(range(m), m // 2))


def by_ratio(costs):
    """First attempt 1: the right idea with the wrong comparison, A divided by B."""
    order, n = sorted(costs, key=lambda c: c[0] / c[1]), len(costs) // 2
    return sum(c[0] for c in order[:n]) + sum(c[1] for c in order[n:])


def first_come(costs):
    """First attempt 2: everyone takes the cheaper city while there's room."""
    room, total = [len(costs) // 2] * 2, 0
    for c in costs:
        city = 0 if c[0] <= c[1] else 1
        if not room[city]:
            city = 1 - city
        room[city] -= 1
        total += c[city]
    return total


def trace(costs):
    events = []
    costs = [c[:] for c in costs]
    number = {id(c): k + 1 for k, c in enumerate(costs)}         # recorder only: who is who after sorting
    want = by_trying(costs)

    def rec(kind, order, total=0, **kw):
        events.append(dict(kind=kind, order=[(number[id(c)], *c) for c in order], total=total, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def twoCitySchedCost(self, costs):
            before = costs[:]
            costs.sort(key=lambda c: c[0] - c[1])
            rec('start', before)
            for k in range(len(before)):
                rec('diff', before, k=k)
            rec('sorted', costs)
            n = len(costs) // 2
            total = 0

            for i in range(n):
                total += costs[i][0]
                rec('a', costs, total, k=i)
            for i in range(n, 2 * n):
                total += costs[i][1]
                rec('b', costs, total, k=i)

            rec('done', costs, total)
            return total

    assert Solution().twoCitySchedCost(costs) == want
    return events


def words(e, note):
    k, m = e['kind'], len(e['order'])
    if k == 'start':
        return (f"{m} people, and {m // 2} have to go to each city. Everyone has a price for A and one for B.",
                note or "Don't ask which ticket is cheap. Ask what's at stake for each person.", KEY)
    if k == 'diff':
        p, a, b = e['order'][e['k']]
        d = a - b
        what = f"A saves {-d}" if d < 0 else f"A costs {d} more" if d else "it makes no difference"
        return f"Person {p}: {a} for A and {b} for B. For this person, {what}.", note, KEY if note else 1.2
    if k == 'sorted':
        return ("Sort by that difference. The people who gain the most from A, or lose the least, come first.",
                note or f"Now cut in the middle: the first {m // 2} go to A, the others to B.", KEY)
    if k in 'ab':
        p, a, b = e['order'][e['k']]
        sub = note
        if k == 'a' and a > b and not note:
            sub = f"B would be {a - b} cheaper, but somebody has to go to A, and the others would lose even more."
        return f"Person {p} goes to {k.upper()} for {a if k == 'a' else b}. The total is {e['total']}.", sub, KEY if sub else 1.3
    return f"Everyone has a ticket. The smallest total is {e['total']}.", note or "One sort and one pass, and nobody could swap and make it cheaper.", END


def build(costs, subtitle, notes=None):
    sc = Scene('#1029 Two City Scheduling: sort by what is at stake', subtitle, side_width=250)
    legend = [(style('good')[1], 'goes to A'), (style('region1')[1], 'goes to B'), (ACTIVE, 'being looked at')]
    n = len(costs) // 2
    for e in trace(costs):
        k = e['kind']
        who = e['order'][e['k']][0] if 'k' in e else None
        note = (notes or {}).get((k, who) if who else k, '')
        known = e['k'] + 1 if k == 'diff' else 0 if k == 'start' else len(costs)
        assigned = e['k'] + 1 if k in ('a', 'b') else len(costs) if k == 'done' else 0
        table = [[a for _, a, _ in e['order']], [b for _, _, b in e['order']],
                 [(f'{a - b:+d}' if a != b else '0') if x < known else None for x, (_, a, b) in enumerate(e['order'])]]
        styles = {}
        for x in range(assigned):
            styles[(0 if x < n else 1, x)] = 'good' if x < n else 'region1'
            styles[(1 if x < n else 0, x)] = 'muted'
        if k == 'diff':
            styles[(2, e['k'])] = 'active'
        if k == 'sorted':
            styles.update({(2, x): 'active' for x in range(len(costs))})
        rings = [((0 if k == 'a' else 1, e['k']), ACTIVE)] if k in ('a', 'b') else []
        rows = [(f'person {p}', f'{"A" if x < n else "B"}, {a if x < n else b}', 'good' if x < n else 'region1')
                for x, (p, a, b) in enumerate(e['order'][:assigned])]
        cap, sub, hold = words(e, note)
        sc.frame(DPTableView(table, row_labels=['to A', 'to B', 'A - B'], col_labels=[f"#{p}" for p, _, _ in e['order']],
                             styles=styles, rings=rings, max_cell=76, gap=6), cap, sub, hold,
                 side=MapView(rows, 'Tickets', headers=('who', 'city, price'), empty='(none yet)'),
                 counters={'total': e['total']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for costs, want in SAMPLES:
        assert by_ratio(costs) == by_trying(costs) == want
    assert [first_come(c) == want for c, want in SAMPLES] == [True, False, True]
    assert by_trying(HARD_RATIO) == 770 and by_ratio(HARD_RATIO) == 1030
    assert by_trying(HARD_FIRST) == 150 and first_come(HARD_FIRST) == 1130
    return [
        (build(HARD_RATIO, 'Hard example: two cheap pairs of tickets and two expensive ones. Answer: 770.', NOTES_RATIO),
         "Sort by A divided by B instead of A minus B, and all three of LeetCode's examples come out right. But you pay in amounts and not in "
         "ratios. Here the ratio gives the seats in A to the people who save 20, and you'd pay 1030. The answer is 770."),
        (build(HARD_FIRST, 'Hard example: everyone prefers A, and the last two need it most. Answer: 150.', NOTES_FIRST),
         "Let everyone take the cheaper city while there's room, and two of LeetCode's three examples come out right. Here, the last two people are "
         "left with tickets for 500 and 600, and you'd pay 1130. The answer is 150."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'costs = {str(MAIN).replace(" ", "")}')
    finish(sc, 1029, "Watch the bottom row: once the people are sorted by A minus B, the prices themselves don't decide anything any more.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
