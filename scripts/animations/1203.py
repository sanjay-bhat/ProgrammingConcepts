#!/usr/bin/env python3
"""#1203 Sort Items by Groups Respecting Dependencies: sort the items, sort the groups, then put them together.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from collections import deque, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# (n, m, group, beforeItems), where each item is drawn, and the groups from left to right
MAIN = ((8, 2, [-1, -1, 1, 0, 0, 1, 0, -1], [[], [6], [5], [6], [3, 6], [], [], []]),        # LeetCode example 1
        {6: (0.0, 0.5), 3: (0.2, 0.0), 4: (0.4, 0.5), 1: (0.2, 1.0), 5: (0.6, 0.15), 2: (0.82, 0.15), 0: (0.66, 0.95), 7: (0.94, 0.95)},
        [0, 3, 1, 2, 4])
SAMPLES = [(MAIN[0], True), ((8, 2, [-1, -1, 1, 0, 0, 1, 0, -1], [[], [6], [5], [6], [3], [], [4], []]), False)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind, item or group), or by the kind of step alone, and hold the frame.
# 1) Sorting the items only, and taking the groups as they come up.
HARD_ORDER = ((5, 2, [0, 1, 1, 0, -1], [[], [], [1], [2], [0]]),
              {1: (0.0, 0.1), 2: (0.33, 0.1), 3: (0.66, 0.1), 0: (0.66, 0.95), 4: (1.0, 0.95)}, [1, 0, 2])
NOTES_ORDER = {
    'start': "Item 0 needs nothing, so it's an early one. But its group has another item, and that one has to wait.",
    ('item', 0): "Item 0 comes first here. That doesn't mean that group g0 comes first.",
    ('group', 1): "Group g1 is the only one that isn't waiting for anything. So it goes first, although item 0 came before its items.",
    'done': "If the groups came in the order of their first items, you'd get 0, 3, 1, 2, 4. Then 3 stands before 2, and it needs 2.",
}
# 2) Treating all the items without a group as one group.
HARD_LONERS = ((5, 1, [-1, 0, 0, -1, -1], [[], [0], [1], [2], []]),
               {0: (0.0, 0.2), 1: (0.33, 0.2), 2: (0.66, 0.2), 3: (1.0, 0.2), 4: (0.5, 1.0)}, [1, 0, 2, 3])
NOTES_LONERS = {
    'start': "Items 0, 3 and 4 have no group. One of them has to come before group g0, and one after it.",
    ('loner', 3): "Items 0 and 3 don't belong together. If both were in one group, that group would have to come before and after g0.",
    'done': "If all the items without a group shared one, g0 and that group would wait for each other, and you'd return an empty list.",
}


def fits(problem, order):
    """Is this a correct answer? Checks both rules directly."""
    n, _, group, before = problem
    if sorted(order) != list(range(n)):
        return False
    at = {item: i for i, item in enumerate(order)}
    spans = defaultdict(list)
    for item, g in enumerate(group):
        spans[g].append(at[item])
    return (all(at[b] < at[i] for i in range(n) for b in before[i])
            and all(max(s) - min(s) + 1 == len(s) for g, s in spans.items() if g != -1))


def solvable(problem):
    """The slow, certain answer: try every order."""
    return any(fits(problem, p) for p in itertools.permutations(range(problem[0])))


def topo(ids, arrows):
    """Take whatever has nothing left to wait for, in the order it gets ready. None if there's a circle."""
    need = {i: sum(b == i for _, b in arrows) for i in ids}
    line = [i for i in ids if not need[i]]
    for u in line:
        for a, b in arrows:
            if a == u:
                need[b] -= 1
                if not need[b]:
                    line.append(b)
    return line if len(line) == len(ids) else None


def first_attempt(problem, one_sort=False, loners_share=False):
    """The notebook's idea with one slip: groups in order of their first item, or one group for all the loners."""
    n, m, group, before = problem
    group = [g if g != -1 else m if loners_share else m + i for i, g in enumerate(group)]
    arrows = [(b, i) for i in range(n) for b in before[i]]
    items = topo(range(n), arrows)
    if items is None:
        return []
    groups = (list(dict.fromkeys(group[i] for i in items)) if one_sort else
              topo(sorted(set(group)), [(group[a], group[b]) for a, b in arrows if group[a] != group[b]]))
    return [i for g in groups for i in items if group[i] == g] if groups else []


def trace(problem):
    events = []
    n, m, group, before = problem
    st = dict(group=list(group), arrows=[], garrows=[], need={}, gneed={}, items=[], groups=[], answer=[], phase='items')

    def rec(kind, **kw):
        events.append(dict(kind=kind, group=list(st['group']), arrows=list(st['arrows']), garrows=list(st['garrows']),
                           need=list(st['need']), gneed=list(st['gneed']), items=list(st['items']), groups=list(st['groups']),
                           answer=list(st['answer']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def sortItems(self, n, m, group, beforeItems):
            rec('start')
            group_count = m
            st['group'] = group                                 # display only
            for i in range(n):
                if group[i] == -1:
                    group[i] = group_count
                    rec('loner', at=i)
                    group_count += 1

            item_adj   = [[] for _ in range(n)]
            group_adj  = [[] for _ in range(group_count)]
            item_in    = [0] * n
            group_in   = [0] * group_count
            st.update(need=item_in, gneed=group_in)             # display only

            for item in range(n):
                for pre in beforeItems[item]:
                    item_adj[pre].append(item)
                    item_in[item] += 1
                    st['arrows'].append((pre, item))            # display only
                    if group[pre] == group[item]:               # display only
                        rec('arrow', at=(pre, item))
                    if group[pre] != group[item]:
                        group_adj[group[pre]].append(group[item])
                        group_in[group[item]] += 1
                        st['garrows'].append((group[pre], group[item]))     # display only
                        rec('arrow', at=(pre, item), between=(group[pre], group[item]))

            def topo_sort(in_deg, adj, total):
                q = deque(i for i in range(total) if in_deg[i] == 0)
                rec(st['phase'] + '_ready', ready=list(q))
                order = []
                st[st['phase']] = order                         # display only
                while q:
                    u = q.popleft()
                    order.append(u)
                    freed = []                                  # display only
                    for v in adj[u]:
                        in_deg[v] -= 1
                        if in_deg[v] == 0:
                            q.append(v)
                            freed.append(v)                     # display only
                    rec(st['phase'][:-1], at=u, freed=freed, more=len(adj[u]))
                return order if len(order) == total else None  # None = cycle

            item_order  = topo_sort(item_in, item_adj, n)
            st['phase'] = 'groups'                              # display only
            group_order = topo_sort(group_in, group_adj, group_count)
            if item_order is None or group_order is None:
                return []

            group_items = defaultdict(list)
            for item in item_order:
                group_items[group[item]].append(item)
            rec('sorted', lists={g: list(v) for g, v in group_items.items()})

            try:                                                # so the steps are tied to the return line
                return [item for g in group_order for item in group_items[g]]
            finally:
                for g in group_order:
                    if group_items[g]:
                        st['answer'] += group_items[g]
                        rec('put', at=g, lists={g: list(group_items[g])})
                rec('done')

    answer = Solution().sortItems(n, m, list(group), before)
    assert fits(problem, answer)
    return events


class Column(View):
    """Views stacked top to bottom."""

    def __init__(self, items, gap=22):
        self.items, self.gap = items, gap

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.items:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + self.gap
        self.used = y - y0 - self.gap


def listed(xs, name=''):
    xs = [f'{name}{x}' for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, note):
    k, at = e['kind'], e.get('at')
    if k == 'start':
        return ('Put the items in a row, so that each group stands together. An arrow means "comes before".',
                note or 'Same color, same group. The grey items have no group.', KEY)
    if k == 'loner':
        return f"Item {at} has no group. So it gets one of its own, g{e['group'][at]}.", note or 'A group with a single item is always together, so the rule costs it nothing.', KEY if note else 1.4
    if k == 'arrow':
        a, b = at
        if 'between' in e:
            return (f"Item {a} comes before {b}, and they're in different groups. So all of g{e['between'][0]} comes before all of g{e['between'][1]}.",
                    "That's an arrow between the groups. If a group has to stand together, it can't let another one in halfway.", KEY)
        return f"Item {a} comes before {b}. Both are in the same group, so the groups don't care.", '', 1.5
    if k == 'items_ready':
        return f"Sort the items first. {'Item' if len(e['ready']) == 1 else 'Items'} {listed(e['ready'])} {'needs' if len(e['ready']) == 1 else 'need'} nothing.", "For now, we don't look at the groups at all.", STEP
    if k == 'groups_ready':
        return (f"Now the same for the groups. {'Group' if len(e['ready']) == 1 else 'Groups'} {listed(e['ready'], 'g')} {'needs' if len(e['ready']) == 1 else 'need'} nothing.",
                "It's the same sorting as before, only with the arrows between the groups.", KEY)
    if k in ('item', 'group'):
        name = 'g' if k == 'group' else ''
        what = f"{listed(e['freed'], name)} {'is' if len(e['freed']) == 1 else 'are'} ready now." if e['freed'] else ''
        return (f"Next in line: {k} {name}{at}. {what}".strip(),
                note or ('' if e['freed'] else 'Nobody is waiting for it.' if not e['more'] else 'The next one still needs something else.'), KEY if note else 1.2)
    if k == 'sorted':
        return ('Go through the sorted items, and give each one to its group.',
                'Inside each group, the items are in the right order now: ' + ', '.join(f"g{g} has {' '.join(map(str, v))}" for g, v in sorted(e['lists'].items()) if len(v) > 1) + '.', KEY)
    if k == 'put':
        return f"Group g{at} is next. It brings {listed(e['lists'][at])}.", '', 1.4
    return f"The answer is {', '.join(map(str, e['answer']))}.", note or 'Each group stands together, and every arrow points to the right.', END


def build(example, subtitle, notes=None):
    problem, spots, row = example
    n, m, given, _ = problem
    sc = Scene('#1203 Sort Items by Groups: two sorts, one for each level', subtitle, side_width=262)
    for e in trace(problem):
        k, at = e['kind'], e.get('at')
        note = (notes or {}).get((k, at) if not isinstance(at, tuple) and at is not None else k, '')
        color = lambda i: f"region{e['group'][i]}" if e['group'][i] != -1 else 'muted'
        labels, glabels, rings, grings = {}, {}, [], []
        for i in range(n):
            if i in e['items']:
                labels[i] = 'done'
            elif e['need'] and k != 'arrow':
                labels[i] = f"needs {e['need'][i]}"
        in_groups = k in ('groups_ready', 'group', 'sorted', 'put', 'done')
        if in_groups:
            for g in row:
                glabels[g] = 'done' if g in e['groups'] else f"needs {e['gneed'][g]}"
            labels = {}
        lit, glit = {}, {}
        if k in ('loner', 'item'):
            rings = [(at, ACTIVE)]
        if k == 'item':
            lit = {(a, b): 'active' for a, b in e['arrows'] if a == at}
        if k == 'group':
            grings = [(at, ACTIVE)]
            glit = {(a, b): 'active' for a, b in e['garrows'] if a == at}
        if k == 'put':
            grings, rings = [(at, ACTIVE)], [(i, ACTIVE) for i in range(n) if e['group'][i] == at]
        if k == 'arrow':
            lit = {at: 'active'}
            if 'between' in e:
                glit = {e['between']: 'active'}
        items = GraphView(spots, e['arrows'], directed=True, styles={i: color(i) for i in range(n)}, labels=labels, rings=rings,
                          edge_styles=lit, height=240)
        have = [g for g in row if g in e['group']]
        x = {g: (0.02 + 0.96 * row.index(g) / max(1, len(row) - 1), 0.4) for g in have}
        groups = GraphView(x, sorted(set(e['garrows'])), directed=True, styles={g: f'region{g}' for g in have}, labels=glabels, rings=grings,
                           edge_styles=glit, text={g: f'g{g}' for g in have}, height=110)
        chips = lambda xs, name='': [(f'{name}{v}', f'region{v}' if name else color(v)) for v in xs]
        side = [ChipsView(chips(e['items']), 'Items, sorted', empty='(not yet)')]
        if in_groups:
            side.append(ChipsView(chips(e['groups'], 'g'), 'Groups, sorted', empty='(not yet)'))
        if k in ('put', 'done'):
            side = [side[1], ChipsView(chips(e['answer']), 'Answer')]
        cap, sub, hold = words(e, note)
        sc.frame([items, groups], cap, sub, hold, side=Column(side))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for p, can in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert solvable(p) == can
        for slip in ('one_sort', 'loners_share'):
            got = first_attempt(p, **{slip: True})
            assert fits(p, got) if can else got == []
    order, loners = HARD_ORDER[0], HARD_LONERS[0]
    assert solvable(order) and first_attempt(order, one_sort=True) == [0, 3, 1, 2, 4] and not fits(order, [0, 3, 1, 2, 4])
    assert solvable(loners) and first_attempt(loners, loners_share=True) == []
    return [
        (build(HARD_ORDER, 'Hard example: group = [0,1,1,0,-1]. The first item is not in the first group.', NOTES_ORDER),
         "Sort the items once, and take the groups in the order in which their first items come up. That passes both of LeetCode's examples. "
         "Here item 0 is ready right away, so its group would go first: 0, 3, 1, 2, 4. But 3 needs 2. The groups need a sort of their own, and then you get 1, 2, 0, 3, 4."),
        (build(HARD_LONERS, 'Hard example: group = [-1,0,0,-1,-1]. Loners on both sides of a group.', NOTES_LONERS),
         "Treat -1 as a normal group number, so that all the items without a group share one. That passes both examples too. Here 0 has to come before the group "
         "and 3 after it, so the two groups would wait for each other. You'd return an empty list, but there is an answer."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 8, m = 2, group = [-1,-1,1,0,0,1,0,-1], beforeItems = [[],[6],[5],[6],[3,6],[],[],[]]')
    finish(sc, 1203, "Watch the arrow from 6 to 1: the two items are in different groups, so it turns into an arrow between the groups as well.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
