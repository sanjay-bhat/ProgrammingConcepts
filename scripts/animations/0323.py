#!/usr/bin/env python3
"""#323 Number of Connected Components: start with n groups, and count down when a line joins two.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (5, [[0, 1], [1, 2], [3, 4]])                             # LeetCode example 1
SAMPLES = [(MAIN, 2), ((5, [[0, 1], [1, 2], [2, 3], [3, 4]]), 1)]
SPOT_MAIN = {0: (0.05, 0.1), 1: (0.35, 0.1), 2: (0.35, 0.95), 3: (0.7, 0.1), 4: (0.95, 0.95)}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, line), or by the kind alone, and hold the frame.
# 1) n minus the number of lines. Leaving out the dot without a line goes wrong here, too.
HARD_CIRCLE = (7, [[0, 1], [1, 2], [2, 3], [3, 0], [0, 2], [4, 5]])
SPOT_CIRCLE = {0: (0.05, 0.05), 1: (0.4, 0.05), 2: (0.4, 0.95), 3: (0.05, 0.95), 4: (0.65, 0.05), 5: (0.65, 0.95), 6: (0.95, 0.5)}
NOTES_CIRCLE = {
    'start': "The 6 isn't in any of the lines. It's in the picture all the same, and it's one of the 7 groups.",
    ('same', (3, 0)): "This line closes a circle. Those four were connected already, so nobody new comes in.",
    ('same', (0, 2)): "And this one is a shortcut through the circle. It doesn't change anything either.",
    'done': "Seven dots minus six lines would be 1. And if you only look at dots that have a line, you'd miss the 6.",
}
# 2) Comparing the pointers of the two dots, and not the leaders.
HARD_TALL = (8, [[0, 1], [2, 3], [4, 5], [6, 7], [1, 3], [5, 7], [3, 7], [1, 6]])
SPOT_TALL = {0: (0.02, 0.05), 1: (0.3, 0.05), 3: (0.3, 0.95), 2: (0.02, 0.95), 6: (0.7, 0.05), 7: (0.7, 0.95), 4: (0.98, 0.05), 5: (0.98, 0.95)}
NOTES_TALL = {
    'start': "The lines come in an order that makes pairs first, then groups of four, and then one group of eight.",
    ('join', (1, 3)): "3 still points to 2, and 2 now points to 0. So 3 has moved along without being touched.",
    ('look', (3, 7)): "Both had to go up two steps. On the way they got a shortcut, and now they point straight at their leaders.",
    ('same', (1, 6)): "Before the shortcut, 1 pointed to 0, and 6 pointed to 4. That looks like two groups, but one step further up, they meet.",
    'done': "Work with the pointers of the two dots only, and somebody always stays behind. You'd count down once too often, and return 0 groups.",
}


def by_spreading(n, edges):
    """The slow, certain answer: let the smallest number of each group spread along the lines."""
    name = list(range(n))
    for _ in range(n):
        for a, b in edges:
            name[a] = name[b] = min(name[a], name[b])
    return len(set(name))


def minus_lines(n, edges):
    """First attempt 1: every line makes one group less."""
    return n - len(edges)


def pointers_only(n, edges):
    """First attempt 2: compare and change the pointers of the two dots themselves."""
    parent, groups = list(range(n)), n
    for a, b in edges:
        if parent[a] != parent[b]:
            parent[b] = parent[a]
            groups -= 1
    return groups


def trace(n, edges):
    events = []
    st = dict(parent=list(range(n)), groups=n, line=None, drawn=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, parent=list(st['parent']), groups=st['groups'], line=st['line'], drawn=st['drawn'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countComponents(self, n: int, edges: list[list[int]]) -> int:
            parent = list(range(n))
            size = [1] * n
            st['parent'] = parent                                # display only

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            groups = n
            rec('start')
            for a, b in edges:
                st['line'] = (a, b)                              # display only
                old = list(parent)                               # display only
                root_a, root_b = find(a), find(b)
                rec('look', roots=(root_a, root_b), up=[x for x in range(n) if parent[x] != old[x]])
                st['drawn'] += 1                                 # display only
                if root_a == root_b:
                    rec('same', roots=(root_a, root_b))
                    continue
                if size[root_a] < size[root_b]:
                    root_a, root_b = root_b, root_a
                parent[root_b] = root_a
                sizes = size[root_a], size[root_b]               # display only
                size[root_a] += size[root_b]
                groups -= 1
                st['groups'] = groups                            # display only
                rec('join', roots=(root_a, root_b), sizes=sizes)
            st['line'] = None                                    # display only
            try:                                                 # so the last step is tied to the return line
                return groups
            finally:
                rec('done')

    assert Solution().countComponents(n, edges) == by_spreading(n, edges)
    return events


def leader(parent, x):
    while parent[x] != x:
        x = parent[x]
    return x


def forest(parent):
    """Columns and rows for the pointer picture: leaders on top, everybody else below the dot they point to."""
    below = {x: [y for y, p in enumerate(parent) if p == x and y != x] for x in range(len(parent))}
    spot, column = {}, [0]

    def place(x, depth):
        if not below[x]:
            spot[x] = [column[0], depth]
            column[0] += 1
            return
        for y in below[x]:
            place(y, depth + 1)
        spot[x] = [sum(spot[y][0] for y in below[x]) / len(below[x]), depth]

    for x, p in enumerate(parent):
        if p == x:
            place(x, 0)
    return {x: ((c + 0.5) / column[0], d) for x, (c, d) in spot.items()}


def words(e, n, note, seen):
    kind = e['kind']
    left = f"{e['groups']} group{'s' if e['groups'] > 1 else ''}"
    if kind == 'start':
        return (f"No line has been drawn yet. Every dot is alone, so there are {left}.",
                note or "Below, you see the pointers. Every dot points to nobody but itself, so everybody is a leader.", KEY)
    if kind == 'done':
        return (f"All the lines are drawn, and {left} {'are' if e['groups'] > 1 else 'is'} left. The answer is {e['groups']}.",
                note or "Each time a line joined two groups, we counted one down.", END)
    a, b = e['line']
    if kind == 'look':
        ra, rb = e['roots']
        sub = ''
        if e['up']:
            x = e['up'][0]
            sub = f"On the way up, {x} got a shortcut. It points to {e['parent'][x]} now."
        elif 'look' not in seen:
            sub = "Different leaders mean different groups."
        return (f"The line from {a} to {b}. " + (f"Both have the same leader, {ra}." if ra == rb else f"The leader of {a} is {ra}, and the leader of {b} is {rb}."),
                note or sub, KEY if note else STEP)
    if kind == 'join':
        top, low = e['roots']
        moved = e['sizes'][0] > e['sizes'][1] and 'moved' not in seen
        return (f"Two groups become one. {low} now points to {top}, and {left} {'are' if e['groups'] > 1 else 'is'} left.",
                note or ("Only the leader of the smaller group gets a new pointer." if moved else ''), KEY if note or 'join' not in seen else STEP)
    return (f"So they're in one group already. The count stays at {e['groups']}.", note or "A line inside a group doesn't join anything.", KEY)


def build(case, spots, subtitle, notes=None):
    n, edges = case
    events = trace(n, edges)
    deep = max(max(d for _, d in forest(e['parent']).values()) for e in events)
    tall = 66 + 75 * deep
    sc = Scene('#323 Number of Connected Components: count down', subtitle, height=486 + tall)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this line'), (CURSOR, 'leader'), (style('region1')[1], 'colour = group')]
    for e in events:
        kind, parent = e['kind'], e['parent']
        note = notes.get(kind) or notes.get((kind, e['line']), '')
        heads = [leader(parent, x) for x in range(n)]
        colour = {x: f'region{heads[x]}' for x in range(n)}
        lines = {tuple(line): 'gold' for line in edges[:e['drawn']]}
        lines = {k: colour[k[0]] for k in lines}
        shown = [tuple(line) for line in edges[:e['drawn'] + (kind == 'look')]]
        if e['line']:
            lines[e['line']] = 'active'
        f = lambda x: f'p{x}'
        hot = {(f(e['roots'][1]), f(e['roots'][0])): 'active'} if kind == 'join' else {}
        if kind in ('look', 'same'):
            for x in e['line']:
                while parent[x] != x:
                    hot[(f(x), f(parent[x]))] = 'active'
                    x = parent[x]
        cap, sub, hold = words(e, n, note, seen)
        seen.add(kind)
        if 'smaller group' in sub:
            seen.add('moved')
        sc.frame([GraphView(spots, shown, styles=colour, edge_styles=lines, height=150),
                  TextView([], title='Who points to whom'),
                  GraphView({f(x): (c, d / deep) for x, (c, d) in forest(parent).items()}, [(f(x), f(p)) for x, p in enumerate(parent) if p != x],
                            directed=True, styles={f(x): colour[x] for x in range(n)}, edge_styles=hot,
                            rings=[(f(x), CURSOR) for x in range(n) if parent[x] == x], text={f(x): x for x in range(n)},
                            height=tall)],
                 cap, sub, hold, legend=legend, counters={'groups': e['groups']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_spreading(*case) == minus_lines(*case) == pointers_only(*case) == want
    assert by_spreading(*HARD_CIRCLE) == 3 and minus_lines(*HARD_CIRCLE) == 1
    assert by_spreading(*HARD_TALL) == 1 and pointers_only(*HARD_TALL) == 0
    return [
        (build(HARD_CIRCLE, SPOT_CIRCLE, 'Hard example: n = 7, edges = [[0,1],[1,2],[2,3],[3,0],[0,2],[4,5]]. Answer: 3.', NOTES_CIRCLE),
         "Take the number of dots minus the number of lines. That passes both of LeetCode's examples, because every line there joins two groups. "
         "Here, two of the lines are inside a group, and you'd return 1. The right answer is 3, and one of the three is a dot without any line."),
        (build(HARD_TALL, SPOT_TALL, 'Hard example: n = 8, edges = [[0,1],[2,3],[4,5],[6,7],[1,3],[5,7],[3,7],[1,6]]. Answer: 1.', NOTES_TALL),
         "Compare and change the pointers of the two dots themselves, without walking up to their leaders. That also passes both of LeetCode's examples. Here, some leaders "
         "are two steps away, and you'd count down once too often and return 0. The right answer is 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: n = 5, edges = [[0,1],[1,2],[3,4]]')
    finish(sc, 323, "Watch the number of groups. It begins with one group for each dot, and every line that joins two groups takes one off.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
