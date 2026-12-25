#!/usr/bin/env python3
"""#1462 Course Schedule IV: let each course be the middle of a chain once, then look up the answers.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# None of LeetCode's examples has a pair that only follows from others, so the main example is our own.
MAIN_TAB = 'Main example'
MAIN = (5, [[0, 1], [1, 2], [2, 3], [1, 4]], [[0, 3], [3, 0], [4, 3]])
SPOT_MAIN = {0: (0.04, 0.05), 1: (0.35, 0.05), 2: (0.66, 0.05), 3: (0.97, 0.05), 4: (0.66, 1)}
SAMPLES = [((2, [[1, 0]], [[0, 1], [1, 0]]), [False, True]), ((2, [], [[1, 0], [0, 1]]), [False, False]),
           ((3, [[1, 2], [1, 0], [2, 0]], [[1, 0], [1, 2]]), [True, True])]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by ('new', k, i, j), ('open', k), ('nothing', k), ('ask', question number) or by 'start' / 'done',
# and hold the frame.
# 1) Semesters: an earlier one doesn't mean that the course is needed.
HARD_SEMESTER = (5, [[0, 1], [1, 2], [3, 4]], [[0, 2], [3, 2], [3, 4]])
SPOT_SEMESTER = {0: (0.04, 0.05), 1: (0.5, 0.05), 2: (0.96, 0.05), 3: (0.04, 1), 4: (0.5, 1)}
NOTES_SEMESTER = {
    'start': "0 and 3 can be taken in the first semester, 1 and 4 in the second one, and 2 in the third.",
    ('ask', 1): "3 is two semesters earlier than 2. But they're from different subjects, and nothing leads from one to the other.",
    'done': "Compare the semesters, and you'd say yes to all three questions.",
}
# 2) The middle in the innermost loop.
HARD_ORDER = (4, [[0, 2], [2, 3], [3, 1]], [[0, 1], [1, 0], [2, 1]])
SPOT_ORDER = {0: (0.04, 0.4), 2: (0.35, 0.4), 3: (0.66, 0.4), 1: (0.97, 0.4)}
NOTES_ORDER = {
    'start': "The chain goes from 0 through 2 and 3 to 1. The middle courses have the larger numbers.",
    ('new', 2, 0, 3): "That's the first half of the way from 0 to 1. It wasn't known before.",
    ('new', 3, 0, 1): "With the middle in the inner loop, the pair 0 and 1 was finished long before its first half was found.",
    'done': "With the loops in the wrong order, the first answer would be no.",
}


def by_searching(n, pairs, questions):
    """The slow, certain answer: follow the arrows, for each question."""
    out = []
    for u, v in questions:
        seen, todo = {u}, [u]
        while todo:
            x = todo.pop()
            for a, b in pairs:
                if a == x and b not in seen:
                    seen.add(b)
                    todo.append(b)
        out.append(v in seen and u != v)
    return out


def by_semester(n, pairs, questions):
    """First attempt 1: the longest chain in front of each course is its semester. Earlier means needed."""
    sem = [0] * n
    for _ in range(n):
        for a, b in pairs:
            sem[b] = max(sem[b], sem[a] + 1)
    return [sem[u] < sem[v] for u, v in questions]


def middle_inside(n, pairs, questions):
    """First attempt 2: for each pair, try all the middles."""
    reach = [[[i, j] in pairs for j in range(n)] for i in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                if reach[i][k] and reach[k][j]:
                    reach[i][j] = True
    return [reach[u][v] for u, v in questions]


def trace(numCourses, prerequisites, queries):
    events = []
    way = {}                                                    # the courses of each known chain, only for the drawing
    st = dict(reach=[], answers=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, reach=[r[:] for r in st['reach']], answers=list(st['answers']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def checkIfPrerequisite(self, numCourses: int, prerequisites: list[list[int]], queries: list[list[int]]) -> list[bool]:
            n = numCourses
            reach = [[False] * n for _ in range(n)]
            st['reach'] = reach                                 # display only
            for u, v in prerequisites:
                reach[u][v] = True
                way[u, v] = [u, v]                              # display only
            rec('start')

            for k in range(n):
                found = 0                                       # display only
                rec('open', k=k)
                for i in range(n):
                    for j in range(n):
                        known = reach[i][j]                     # display only
                        if reach[i][k] and reach[k][j]:
                            reach[i][j] = True
                            if not known:                       # display only: a pair that wasn't marked yet
                                found += 1
                                way[i, j] = way[i, k] + way[k, j][1:]
                                rec('new', k=k, i=i, j=j, way=way[i, j])
                if not found:                                   # display only
                    rec('nothing', k=k)

            try:                                                # so the steps are tied to the return line
                return [reach[u][v] for u, v in queries]
            finally:
                for x, (u, v) in enumerate(queries):
                    st['answers'].append(reach[u][v])
                    rec('ask', x=x, u=u, v=v, way=way.get((u, v), []))
                rec('done')

    assert Solution().checkIfPrerequisite(numCourses, prerequisites, queries) == by_searching(numCourses, prerequisites, queries)
    return events


def words(e, case, note):
    n, _, questions = case
    k = e['kind']
    if k == 'start':
        return ("An arrow means: this course comes first. The table starts with the given pairs.",
                note or "Next, each course gets one turn as the middle of a chain.", KEY)
    if k == 'open':
        c = e['k']
        before = [i for i in range(n) if e['reach'][i][c]]
        after = [j for j in range(n) if e['reach'][c][j]]
        told = lambda xs: 'nobody' if not xs else ' and '.join(map(str, xs)) if len(xs) < 3 else ', '.join(map(str, xs[:-1])) + f' and {xs[-1]}'
        return f"Course {c} in the middle. Before it: {told(before)}. After it: {told(after)}.", note, KEY if note else 1.8
    if k == 'nothing':
        c = e['k']
        some = any(e['reach'][i][c] for i in range(n)) and any(e['reach'][c])
        return ("All of these pairs are marked already." if some else f"A middle needs both sides. So course {c} doesn't give us anything new."), note, KEY if note else 1.2
    if k == 'new':
        i, j, c, long = e['i'], e['j'], e['k'], len(e['way']) > 3
        return (f"{i} comes before {c}, and {c} comes before {j}. So {i} comes before {j}.",
                note or (f"The whole chain is {', '.join(map(str, e['way']))}. We only had to join two pieces from the table." if long else ''), KEY if note or long else 1.8)
    if k == 'ask':
        u, v = e['u'], e['v']
        if e['answers'][-1]:
            return f"Question {e['x'] + 1}: is {u} needed for {v}? The table says yes.", note, KEY if note else 1.9
        back = e['reach'][v][u]
        return (f"Question {e['x'] + 1}: is {u} needed for {v}? No, that entry is empty.",
                note or ("It's the other way round." if back else "Neither of them is needed for the other one."), KEY if note or not back else 1.9)
    return f"The answers are {', '.join('yes' if a else 'no' for a in e['answers'])}.", note or 'Each answer was only one look into the table.', END


def build(case, spots, subtitle, notes=None):
    n, pairs, questions = case
    sc = Scene('#1462 Course Schedule IV: each course is the middle once', subtitle, side_width=220)
    legend = [(style('window')[1], 'in the middle'), (ACTIVE, 'new pair'), (style('good')[1], 'yes'), (REJECT, 'no')]
    for e in trace(*case):
        k = e['kind']
        key = {'new': ('new', e.get('k'), e.get('i'), e.get('j')), 'ask': ('ask', e.get('x'))}.get(k, (k, e['k']) if 'k' in e else k)
        note = (notes or {}).get(key, '')
        looks = {(c, c): 'muted' for c in range(n)}
        nodes, lines, rings = {}, {}, []
        if 'k' in e:
            nodes[e['k']] = 'window'
            rings = [(e['k'], style('window')[1])]
            for x in range(n):
                if e['reach'][x][e['k']]:
                    looks[x, e['k']] = 'window'
                if e['reach'][e['k']][x]:
                    looks[e['k'], x] = 'window'
        if k == 'new':                                          # only the two halves, and the pair they make
            looks = {(c, c): 'muted' for c in range(n)}
            looks.update({(e['i'], e['k']): 'window', (e['k'], e['j']): 'window', (e['i'], e['j']): 'active'})
            nodes.update({e['i']: 'active', e['j']: 'active'})
            lines = {(a, b): 'active' for a, b in zip(e['way'], e['way'][1:])}
        if k == 'ask':
            st = 'good' if e['answers'][-1] else 'bad'
            looks[e['u'], e['v']] = st
            nodes = {e['u']: st, e['v']: st}
            lines = {(a, b): 'good' for a, b in zip(e['way'], e['way'][1:])}
        rows = []
        for x, (u, v) in enumerate(questions):
            if x < len(e['answers']):
                rows.append((f'{u} for {v}?', 'yes' if e['answers'][x] else 'no', 'good' if e['answers'][x] else 'bad'))
            else:
                rows.append((f'{u} for {v}?', ''))
        shown = [['yes' if x else None for x in row] for row in e['reach']]
        cap, sub, hold = words(e, case, note)
        table = TableView(shown, row_labels=[f'{c} before' for c in range(n)], col_labels=[str(c) for c in range(n)], styles=looks)
        sc.frame([GraphView(spots, [tuple(p) for p in pairs], directed=True, styles=nodes, edge_styles=lines, rings=rings, height=140), table],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'Questions', headers=('needed', 'answer')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_searching(*case) == by_semester(*case) == middle_inside(*case) == want
    assert by_searching(*HARD_SEMESTER) == [True, False, True] and by_semester(*HARD_SEMESTER) == [True, True, True]
    assert by_searching(*HARD_ORDER) == [True, False, True] and middle_inside(*HARD_ORDER) == [False, False, True]
    return [
        (build(HARD_SEMESTER, SPOT_SEMESTER, 'Hard example: 5 courses, two separate subjects. Is 3 needed for 2? No.', NOTES_SEMESTER),
         "Work out the earliest semester for each course, and say that an earlier semester means \"needed\". That passes all three of LeetCode's examples. "
         "Here there are two subjects. Course 3 is in the first semester and course 2 in the third, but 3 isn't needed for 2."),
        (build(HARD_ORDER, SPOT_ORDER, 'Hard example: prerequisites = [[0,2],[2,3],[3,1]]. Is 0 needed for 1? Yes.', NOTES_ORDER),
         "For each pair, try all the courses as the middle. That puts the middle in the innermost loop, and it passes all three examples too. Here, the pair "
         "0 and 1 is checked before its two halves are known, and you'd answer no. With the middle in the outer loop, it's yes."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'prerequisites = [[0,1],[1,2],[2,3],[1,4]], queries = [[0,3],[3,0],[4,3]]')
    finish(sc, 1462, "Watch course 2 in the middle: the pair 0 and 2 was only found a moment ago, and now it's one half of the chain from 0 to 3.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
