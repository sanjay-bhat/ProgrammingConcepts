#!/usr/bin/env python3
"""#305 Number of Islands II: a new square is one more island, minus one for each other island it touches.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, 3, [(0, 0), (0, 1), (1, 2), (2, 1)])                  # LeetCode example 1
SAMPLES = [(MAIN, [1, 1, 2, 3]), ((1, 1, [(0, 0)]), [1])]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, number of the position), or by the kind alone, and hold the frame.
# 1) A ring: the square that closes it touches the same island twice.
HARD_RING = (3, 4, [(0, 0), (0, 2), (0, 1), (1, 0), (1, 2), (2, 0), (2, 2), (2, 1), (1, 1), (1, 3)])
NOTES_RING = {
    'start': "The first eight squares make a ring. Then we fill the hole.",
    ('same', 7): "This square closes the ring. If you take off 1 for each neighbor, you get 0 islands here.",
    ('same', 8): "The hole in the ring has four neighbors, and all of them belong to the same island.",
}
# 2) Positions that come up again.
HARD_AGAIN = (3, 5, [(0, 1), (1, 0), (1, 2), (2, 1), (1, 0), (1, 1), (1, 1), (2, 4)])
NOTES_AGAIN = {
    'start': "Two of these positions come up twice.",
    ('again', 4): "If you set it up again, you count an island that isn't there. You'd get 5.",
    ('new', 5): "It touches four different islands.",
    ('again', 6): "It's already the leader of the large island. Nothing must be changed here.",
}


def by_counting(m, n, positions):
    """The certain answer for the check: count all islands again after each step."""
    land, answer = set(), []
    for position in positions:
        land.add(position)
        left, count = set(land), 0
        while left:
            count += 1
            todo = [left.pop()]
            while todo:
                r, c = todo.pop()
                near = {(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)} & left
                left -= near
                todo += near
        answer.append(count)
    return answer


def per_neighbor(m, n, positions):
    """First attempt 1: take off one for each neighbor that's land."""
    land, count, answer = set(), 0, []
    for r, c in positions:
        if (r, c) not in land:
            land.add((r, c))
            count += 1 - len({(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)} & land)
        answer.append(count)
    return answer


def without_check(m, n, positions):
    """First attempt 2: the right counting, but every position is treated as new."""
    leader, count, answer = {}, 0, []

    def find(p):
        while leader[p] != p:
            p = leader[p]
        return p
    for r, c in positions:
        leader[r, c] = (r, c)
        count += 1
        for q in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if q in leader and find(q) != (r, c):
                leader[find(q)] = (r, c)
                count -= 1
        answer.append(count)
    return answer


def trace(m, n, positions):
    events = []
    st = dict(leader=[], count=0, answer=[], step=-1, p=None, q=None)
    colors = {}                                                  # leader -> number of its color

    def rec(kind, **more):
        events.append(dict(kind=kind, **{**st, 'leader': list(st['leader']), 'answer': list(st['answer'])}, colors=dict(colors), **more))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numIslands2(self, m: int, n: int, positions: list[list[int]]) -> list[int]:
            WATER = -1
            leader = [WATER] * (m * n)
            count = 0
            answer = []
            st.update(leader=leader, answer=answer)              # display only
            rec('start')

            def find(p):
                while leader[p] != p:
                    leader[p] = leader[leader[p]]
                    p = leader[p]
                return p

            for r, c in positions:
                p = r * n + c
                st.update(step=st['step'] + 1, p=p, q=None)      # display only
                if leader[p] == WATER:
                    leader[p] = p
                    count += 1
                    st['count'] = count                          # display only
                    colors[p] = next(k for k in range(99) if k not in colors.values())       # display only
                    rec('new', was=count - 1)
                    for a, b in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                        if not (0 <= a < m and 0 <= b < n) or leader[a * n + b] == WATER:
                            continue
                        other = find(a * n + b)
                        st['q'] = a * n + b                      # display only
                        if other != p:
                            leader[other] = p
                            count -= 1
                            st['count'] = count                  # display only
                            colors[p] = min(colors[p], colors.pop(other))                    # display only
                            rec('join', other=other)
                        else:
                            rec('same')
                else:
                    rec('again')
                answer.append(count)
            st.update(p=None, q=None)                            # display only
            rec('done')
            return answer

    assert Solution().numIslands2(m, n, positions) == by_counting(m, n, positions)
    return events


def islands(k):
    return f"{k} island{'' if k == 1 else 's'}"


def words(e, note, seen):
    kind, p, q, count = e['kind'], e['p'], e['q'], e['count']
    hold = KEY if note else STEP
    if kind == 'start':
        return "At first, there's only water, and no island.", note or "Each square has a number, and land points to a square of its own island.", KEY
    if kind == 'new':
        if 'new' not in seen:
            return f"Square {p} becomes land. It's an island of its own, and it points to itself. That's 1 island.", note, KEY
        return f"Square {p} becomes land. At first, it counts as one more island, so {e['was']} goes up to {count}.", note, hold
    if kind == 'join':
        via = f"Neighbor {q} belongs to another island." if q == e['other'] else f"Neighbor {q} belongs to another island, with {e['other']} as its leader."
        return f"{via} {e['other']} points to {p} now, and the two are one. That's {islands(count)}.", note or ('Only one pointer had to be changed.' if 'join' not in seen else ''), KEY if note or 'join' not in seen else STEP
    if kind == 'same':
        return f"Neighbor {q} leads to {p}, so it's in the same island already. It stays at {islands(count)}.", note, hold
    if kind == 'again':
        return f"Square {p} is land already. Nothing changes, and we write down {count} once more.", note, hold
    return f"That was the last position. At the end, there {'is' if count == 1 else 'are'} {islands(count)}.", note or "We return the count after each step.", END


def build(example, subtitle, notes=None):
    m, n, positions = example
    sc = Scene('#305 Number of Islands II: plus one, minus one per island', subtitle, height=610)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'new square'), (CURSOR, 'neighbor we look at'), (REGIONS[0][1], 'one color per island')]
    for e in trace(m, n, positions):
        kind, leader = e['kind'], e['leader']
        cap, sub, hold = words(e, notes.get((kind, e['step'])) or notes.get(kind, ''), seen)
        seen.add(kind)

        def top(p):
            while leader[p] != p:
                p = leader[p]
            return p
        cells = [[{'style': 'plain', 'label': '', 'water': True} if leader[r * n + c] < 0 else
                  {'style': f"region{e['colors'][top(r * n + c)]}", 'label': str(r * n + c),
                   'sub': 'leader' if leader[r * n + c] == r * n + c else f'to {leader[r * n + c]}'}
                  for c in range(n)] for r in range(m)]
        rings = [((x // n, x % n), color, 4) for x, color in ((e['p'], ACTIVE), (e['q'], CURSOR)) if x is not None]
        views = [GridView(cells, outlines=rings, cell=72, indices=True)]
        if e['answer']:
            views.append(ArrayView(e['answer'], {len(e['answer']) - 1: 'good'} if kind != 'done' else {k: 'good' for k in range(len(e['answer']))},
                                   title='answer', indices=False, cell=40))
        sc.frame(views, cap, sub, hold, legend=legend, counters={'islands': e['count']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for example, want in SAMPLES:                                # both first attempts pass LeetCode's examples
        assert by_counting(*example) == per_neighbor(*example) == without_check(*example) == want
    assert by_counting(*HARD_RING) == [1, 2, 1, 1, 1, 1, 1, 1, 1, 1] and per_neighbor(*HARD_RING) == [1, 2, 1, 1, 1, 1, 1, 0, -3, -3]
    assert by_counting(*HARD_AGAIN) == [1, 2, 3, 4, 4, 1, 1, 2] and without_check(*HARD_AGAIN) == [1, 2, 3, 4, 5, 2, 3, 4]
    return [
        (build(HARD_RING, 'Hard example: a ring that closes, and then fills up. Answer: [1,2,1,1,1,1,1,1,1,1].', NOTES_RING),
         "Take off one island for each neighbor that's land. That passes both of LeetCode's examples. But the square that closes the ring has two neighbors "
         "on the same island. You'd go down to 0 islands there, and to -3 in the middle. The answer stays at 1."),
        (build(HARD_AGAIN, 'Hard example: four islands, a bridge, and two repeated positions. Answer: [1,2,3,4,4,1,1,2].', NOTES_AGAIN),
         "Treat each position as new land. That passes both of LeetCode's examples, because all of their positions are different. "
         "Here, two positions come up again. You'd return [1,2,3,4,5,2,3,4]. The answer is [1,2,3,4,4,1,1,2]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: m = 3, n = 3, positions = [[0,0],[0,1],[1,2],[2,1]]')
    finish(sc, 305, "Watch the number of islands in the corner. Each new square adds one, and takes one off for every other island that it touches.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
