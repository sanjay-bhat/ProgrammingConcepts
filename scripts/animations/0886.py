#!/usr/bin/env python3
"""#886 Possible Bipartition: the enemies of one person belong together.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (4, [[1, 2], [1, 3], [2, 4]])                             # LeetCode example 1
SAMPLES = [(MAIN, True), ((3, [[1, 2], [1, 3], [2, 3]]), False)]
SPOT_MAIN = {1: (0.15, 0.1), 2: (0.85, 0.1), 3: (0.15, 0.9), 4: (0.85, 0.9)}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, person, person), or by the kind alone, and hold the frame.
# 1) Handing out the two teams while reading the pairs.
HARD_LATE = (6, [[1, 2], [3, 4], [5, 6], [1, 3], [4, 6]])
SPOT_LATE = {1: (0.1, 0.1), 2: (0.1, 0.9), 3: (0.5, 0.1), 4: (0.5, 0.9), 5: (0.9, 0.1), 6: (0.9, 0.9)}
NOTES_LATE = {
    'start': "The first three pairs have nobody in common. It's tempting to put 1, 3 and 5 into one team, and 2, 4 and 6 into the other.",
    ('look', 3, 4): "Which team does 3 go to? Nothing tells us, so we don't decide it. We only remember that 3 and 4 are apart.",
    ('look', 1, 3): "If both of them were in the first team already, this pair would look like the end. But nobody has forced them together.",
    ('join', 3, 1): "3 is with 2, and 1 is with 4. So the pair 3 and 4 has simply switched sides.",
    'done': "Give out teams as you read the pairs, and 1 and 3 end up in the same one. You'd say false.",
}
# 2) Joining the enemies of the first person of each pair, but not those of the second one.
HARD_RING = (5, [[1, 2], [2, 3], [3, 4], [4, 5], [1, 5]])
SPOT_RING = {1: (0.5, 0.0), 2: (0.95, 0.38), 3: (0.78, 1.0), 4: (0.22, 1.0), 5: (0.05, 0.38)}
NOTES_RING = {
    'start': "Five people in a ring. In every pair, the smaller number comes first. That's only the way it's written down.",
    ('join', 2, 3): "In the pair 1 and 2, person 2 came second. If you only write down enemies for the first person, 1 and 3 never get joined.",
    ('clash', 1, 5): "Read the pairs from one side only, and you'd miss it. 1, 3 and 5 are together: each of them shares an enemy with the next one.",
}


def by_trying(n, dislikes):
    """The slow, certain answer: try every split."""
    return any(all(s[a - 1] != s[b - 1] for a, b in dislikes) for s in product((0, 1), repeat=n))


def teams_at_once(n, dislikes):
    """First attempt 1: put people into team 1 or -1 as soon as they show up."""
    team = {}
    for a, b in dislikes:
        if a not in team:
            team[a] = -team.get(b, -1)
        if team.setdefault(b, -team[a]) == team[a]:
            return False
    return True


def one_sided(n, dislikes):
    """First attempt 2: union-find, but only the first person of a pair gets their enemies joined."""
    group, enemy = {x: x for x in range(n + 1)}, {}
    for a, b in dislikes:
        if group[a] == group[b]:
            return False
        if a in enemy:
            old, new = group[b], group[enemy[a]]
            group = {x: new if g == old else g for x, g in group.items()}
        enemy.setdefault(a, b)
    return True


def trace(n, dislikes):
    events = []
    st = dict(parent=list(range(n + 1)), enemy=[0] * (n + 1), drawn=0)

    def leader(x):                                               # display only: find() without its shortcut
        while st['parent'][x] != x:
            x = st['parent'][x]
        return x

    def rec(kind, a=0, b=0):
        events.append(dict(kind=kind, a=a, b=b, enemy=list(st['enemy']), drawn=st['drawn'], head=[leader(x) for x in range(n + 1)]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def possibleBipartition(self, n: int, dislikes: list[list[int]]) -> bool:
            parent = list(range(n + 1))
            enemy = [0] * (n + 1)
            st.update(parent=parent, enemy=enemy)                # display only
            rec('start')

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            for a, b in dislikes:
                st['drawn'] += 1                                 # display only
                if find(a) == find(b):
                    try:                                         # so the last step is tied to the return line
                        return False
                    finally:
                        rec('clash', a, b)
                rec('look', a, b)
                if enemy[a] == 0:
                    enemy[a] = b
                    rec('enemy', a, b)
                else:
                    known = find(b) == find(enemy[a])            # display only
                    parent[find(b)] = find(enemy[a])
                    rec('known' if known else 'join', a, b)
                if enemy[b] == 0:
                    enemy[b] = a
                    rec('enemy', b, a)
                else:
                    known = find(a) == find(enemy[b])            # display only
                    parent[find(a)] = find(enemy[b])
                    rec('known' if known else 'join', b, a)
            try:                                                 # so the last step is tied to the return line
                return True
            finally:
                rec('done')

    assert Solution().possibleBipartition(n, dislikes) == by_trying(n, dislikes)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, n, note, seen):
    kind, a, b, enemy = e['kind'], e['a'], e['b'], e['enemy']
    together = lambda x: [y for y in range(1, n + 1) if e['head'][y] == e['head'][x]]
    if kind == 'start':
        return "Nobody has been joined yet. Everybody is a group of one.", note or "We won't give out teams. We only write down who has to be together.", KEY
    if kind == 'look':
        return (f"Next pair: {a} and {b} can't be together. They're in different groups, so that's still possible.", note, KEY if note else STEP)
    if kind == 'enemy':
        return (f"{a} had no enemy yet. Write down {b}.", note or ("One name is enough. Whoever else can't be with this person will be joined with that one." if 'enemy' not in seen else ''),
                KEY if note or 'enemy' not in seen else STEP)
    if kind == 'join':
        return (f"{a} has an enemy already: {enemy[a]}. So {b} has to be together with {enemy[a]}. The group is now {listed(together(b))}.",
                note or ("There are only two teams, and both of them are in the one where this person isn't." if 'join' not in seen else ''), KEY if note or 'join' not in seen else STEP)
    if kind == 'known':
        return f"{a} has the enemy {enemy[a]}, and {b} is in that group already. Nothing changes.", note, STEP
    if kind == 'clash':
        return f"{a} and {b} can't be together. But they're in the same group already, and they were forced into it. The answer is false.", note, END
    return "Every pair is apart. The answer is true.", note or "Lines only run between different colours.", END


def build(case, spots, subtitle, notes=None, height=200):
    n, dislikes = case
    sc = Scene('#886 Possible Bipartition: who has to be together?', subtitle, height=400 + height, side_width=240)
    notes, seen = notes or {}, set()
    f = lambda x: f'p{x}'
    legend = [(ACTIVE, 'this pair'), (style('region1')[1], 'same colour = has to be together')]
    for e in trace(n, dislikes):
        kind, a, b, head = e['kind'], e['a'], e['b'], e['head']
        note = notes.get(kind) or notes.get((kind, a, b), '')
        colour = {x: f'region{head[x] - 1}' for x in range(1, n + 1)}
        lines = [(f(x), f(y)) for x, y in dislikes[:e['drawn']]]
        hot, rings = {}, []
        if a:
            hot = {(f(a), f(b)): 'bad' if kind == 'clash' else 'active', (f(b), f(a)): 'bad' if kind == 'clash' else 'active'}
            rings = [(f(a), REJECT if kind == 'clash' else ACTIVE), (f(b), REJECT if kind == 'clash' else ACTIVE)]
        groups = {}
        for x in range(1, n + 1):
            groups.setdefault(head[x], []).append(str(x))
        rows = [(str(x), str(e['enemy'][x] or '-'), 'active' if x == a and kind in ('enemy', 'join', 'known') else None) for x in range(1, n + 1)]
        cap, sub, hold = words(e, n, note, seen)
        seen.add(kind)
        sc.frame([GraphView({f(x): p for x, p in spots.items()}, lines, styles={f(x): colour[x] for x in colour}, edge_styles=hot,
                            text={f(x): x for x in spots}, rings=rings, height=height),
                  ChipsView([(', '.join(g), colour[int(g[0])]) for g in groups.values()], 'Has to be together')],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'One enemy each', headers=('person', 'not with')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_trying(*case) == teams_at_once(*case) == one_sided(*case) == want
    assert by_trying(*HARD_LATE) is True and teams_at_once(*HARD_LATE) is False
    assert by_trying(*HARD_RING) is False and one_sided(*HARD_RING) is True
    return [
        (build(HARD_LATE, SPOT_LATE, 'Hard example: n = 6, dislikes = [[1,2],[3,4],[5,6],[1,3],[4,6]]. Answer: true.', NOTES_LATE),
         "Read the pairs, and put everybody into a team right away. That passes both of LeetCode's examples. Here, you'd put 1 and 3 into the same team before you "
         "know that they can't be together, and say false. The answer is true."),
        (build(HARD_RING, SPOT_RING, 'Hard example: n = 5, dislikes = [[1,2],[2,3],[3,4],[4,5],[1,5]]. Answer: false.', NOTES_RING, 230),
         "Join only the enemies of the first person in each pair. That passes both of LeetCode's examples, too. Here, most people have one enemy "
         "before them and one after them. You'd miss half of that, and say true. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: n = 4, dislikes = [[1,2],[1,3],[2,4]]')
    finish(sc, 886, "Watch what happens when somebody gets a second enemy. The two enemies have to be together, so they get the same colour.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
