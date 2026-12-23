#!/usr/bin/env python3
"""#174 Dungeon Game: from the princess backwards, the least health needed to walk into each room.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

GRID = [[-2, -3, 3], [-5, -10, 1], [10, 30, -5]]      # LeetCode example 1: 7
SAMPLES = [(GRID, 7), ([[0]], 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, room) or a kind; they replace the second caption line and hold the frame.
# 1) Filling the table forwards, keeping the route that has needed least so far.
HARD_FORWARD = [[0, -6, 10], [-2, -3, 0], [-3, -2, -8]]
NOTES_FORWARD = {
    ('need', (1, 2)): "Two routes meet here. One has needed 6 so far and is 5 down. The other needed 7 and is 4 up.",
    ('clamp', (0, 2)): "The orb gives him 10, more than he needs. But he still has to be alive to reach it.",
    ('need', (0, 1)): "Going right costs 6 at once. It looks like the bad route, and it's the one that leads past the orb.",
    ('need', (0, 0)): "Down needs 14, right needs 7. From the end, the choice is easy.",
    'walk': "He falls to 1 on the second room, and the orb brings him back up in time for the last demon.",
    'done': "Go forwards and keep whichever route has needed less so far, and you'd get 14.",
}
# 2) Always stepping into the nicer of the two next rooms.
HARD_GREEDY = [[-3, 4, -6], [-3, -8, -8], [4, 0, -6]]
NOTES_GREEDY = {
    ('need', (1, 1)): "There's no cheap way through the middle.",
    ('need', (0, 1)): "This room gives him 4, and he still needs 11 to walk in. Every way out of it is terrible.",
    ('need', (0, 0)): "The room to the right is worth 4, and the one below is worth -3. But right needs 11, and down needs only 6.",
    'walk': "Down looked worse at the first step. It's the better way by far.",
    'done': "Always step into the nicer room, and he takes the 4, gets stuck among demons, and needs 20.",
}


def plain_solution(dungeon):
    """The notebook's solution, to cross-check the traced run."""
    m, n = len(dungeon), len(dungeon[0])
    dp = [[float('inf')] * (n + 1) for _ in range(m + 1)]
    dp[m][n - 1] = dp[m - 1][n] = 1
    for i in range(m - 1, -1, -1):
        for j in range(n - 1, -1, -1):
            dp[i][j] = max(1, min(dp[i + 1][j], dp[i][j + 1]) - dungeon[i][j])
    return dp[0][0]


def forwards(dungeon):
    """First attempt 1: from the start, keep the route that has needed least so far (more health breaks ties)."""
    m, n = len(dungeon), len(dungeon[0])
    best = {}
    for i in range(m):
        for j in range(n):
            came = [best[p] for p in ((i - 1, j), (i, j - 1)) if p in best] or [(1, 0)]
            here = [(max(need, 1 - now - dungeon[i][j]), now + dungeon[i][j]) for need, now in came]
            best[(i, j)] = min(here, key=lambda t: (t[0], -t[1]))
    return best[(m - 1, n - 1)][0]


def nicer_room(dungeon):
    """First attempt 2: always step into the better of the two next rooms."""
    m, n = len(dungeon), len(dungeon[0])
    i = j = 0
    now = low = dungeon[0][0]
    while (i, j) != (m - 1, n - 1):
        if j == n - 1 or (i < m - 1 and dungeon[i + 1][j] > dungeon[i][j + 1]):
            i += 1
        else:
            j += 1
        now += dungeon[i][j]
        low = min(low, now)
    return max(1, 1 - low)


def trace(dungeon):
    events = []

    def rec(kind, dp, at=None, **kw):
        events.append(dict(kind=kind, dp=[r[:] for r in dp], at=at, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def calculateMinimumHP(self, dungeon) -> int:
            m, n = len(dungeon), len(dungeon[0])
            INF = float('inf')
            dp = [[INF] * (n + 1) for _ in range(m + 1)]
            rec('start', dp)
            dp[m][n - 1] = dp[m - 1][n] = 1
            rec('border', dp)
            for i in range(m - 1, -1, -1):
                for j in range(n - 1, -1, -1):
                    down, right = dp[i + 1][j], dp[i][j + 1]          # display only
                    need = min(dp[i + 1][j], dp[i][j + 1]) - dungeon[i][j]
                    dp[i][j] = max(1, need)
                    rec('need' if need >= 1 else 'clamp', dp, (i, j), need=need, down=down, right=right)
            try:                                                      # so the last step is tied to the return line
                return dp[0][0]
            finally:
                path, i, j, hp = [], 0, 0, dp[0][0]                   # follow the smaller need (display only)
                while True:
                    hp += dungeon[i][j]
                    path.append((i, j, hp))
                    if (i, j) == (m - 1, n - 1):
                        break
                    i, j = (i + 1, j) if dp[i + 1][j] < dp[i][j + 1] else (i, j + 1)
                rec('walk', dp, path=path)
                rec('done', dp, path=path)

    got = Solution().calculateMinimumHP(dungeon)
    assert got == plain_solution(dungeon) and min(h for *_, h in events[-1]['path']) >= 1
    events[-1]['answer'] = got
    return events


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.46):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 10, y1))
        self.right.draw(p, (mid + 10, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


def words(e, dungeon, notes):
    k, at, dp = e['kind'], e['at'], e['dp']
    m, n = len(dungeon), len(dungeon[0])
    own = notes is None
    note = (notes or {}).get(k) or (notes or {}).get((k, at))
    if k == 'start':
        return ("What's the least health he can start with? He may never drop below 1 on the way.",
                "We'll fill the right-hand table: how much he needs as he walks into each room.", STEP)
    if k == 'border':
        return ("Start at the end. After the princess's room, he must have at least 1 left.",
                "The other edge boxes stay at infinity: there's no way through there.", STEP)
    if k in ('need', 'clamp'):
        i, j = at
        v, down, right = dungeon[i][j], e['down'], e['right']
        end = at == (m - 1, n - 1)
        if end:
            cap = f"The princess's room is {v}. He must leave with 1, so he needs {e['need']} on the way in."
            if k == 'clamp':
                cap = f"The princess's room gives {v}. He still has to be alive to walk in, so he needs 1."
            return cap, note or '', KEY if note else STEP
        low = min(down, right)
        both = down != float('inf') and right != float('inf')
        way = ('either way' if down == right else 'down' if down < right else 'right') if both else ('down' if right == float('inf') else 'right')
        first = f"The cheaper way out is {way}, needing {low}. " if both and down != right else f"Going {way}, he needs {low}. " if both is False else f"Both ways out need {low}. "
        if k == 'need':
            room = f"This room takes {-v}" if v < 0 else f"This room gives {v}" if v else "This room changes nothing"
            sub, hold = note or '', KEY if note else STEP
            if own and at == (0, 0):
                sub, hold = "The room below needs 6 and the room to the right needs 5, so he goes right.", KEY
            return f"{first}{room}, so he needs {e['need']}.", sub, hold
        sub, hold = note or '', KEY if note else STEP
        if own and at == (m - 1, 1):
            sub, hold = "He can't walk in with less than 1, however much is waiting inside. So write 1, not -24.", KEY
        return f"{first}This room gives {v}, more than enough. He needs 1.", sub, hold
    if k == 'walk':
        return (f"Check it: start with {dp[0][0]}, and always go where less is needed.",
                note or "His lowest point is exactly 1. With one less at the start, he'd die.", KEY if note else STEP)
    return (f"The answer is {e['answer']}: what he needs as he walks into the first room.",
            note or "Each room was filled in once: O(m × n) time.", END)


def build(dungeon, subtitle, notes=None):
    sc = Scene('#174 Dungeon Game: how much health does each room need?', subtitle)
    legend = [(ACTIVE, 'this room'), (style('window')[1], 'the way out that needs less'), (style('good')[1], 'his route')]
    m, n = len(dungeon), len(dungeon[0])
    show = lambda v: None if v is None else '∞' if v == float('inf') else v
    for e in trace(dungeon):
        k, at, dp = e['kind'], e['at'], e['dp']
        ds, ns = {}, {(m, j): 'muted' for j in range(n + 1)}
        ns.update({(i, n): 'muted' for i in range(m)})
        table = [[show(v) for v in r] for r in dp]
        done = {(m - 1 - t // n, n - 1 - t % n) for t in range(m * n)}
        if k in ('need', 'clamp'):
            i, j = at
            done = {(r, c) for r, c in done if (r, c) >= at and (r > i or c >= j)}
            ds[at] = ns[at] = 'active'
            ns[(i + 1, j) if e['down'] <= e['right'] else (i, j + 1)] = 'window'
        elif k in ('start', 'border'):
            done = set()
            if k == 'border':
                ns[(m, n - 1)] = ns[(m - 1, n)] = 'window'
        for r in range(m):
            for c in range(n):
                if (r, c) not in done:
                    table[r][c] = None
        if k in ('walk', 'done'):
            for i, j, _ in e['path']:
                ds[(i, j)] = ns[(i, j)] = 'good'
        views = [Row(DPTableView(dungeon, col_labels=list(range(n)), styles=ds, title='the rooms', max_cell=56),
                     DPTableView(table, col_labels=[*range(n), ''], styles=ns, title='health needed on the way in', max_cell=56))]
        if k == 'need' or k == 'clamp':
            i, j = at
            v = dungeon[i][j]
            low = min(e['down'], e['right'])
            line = f"min({show(e['down'])}, {show(e['right'])}) - ({v}) = {e['need']}" if v < 0 else f"min({show(e['down'])}, {show(e['right'])}) - {v} = {e['need']}"
            views.append(TextView([line + ('' if k == 'need' else f',  so max(1, {e["need"]}) = 1')], title='this room: min(below, right) - room', size=19))
        elif k in ('walk', 'done'):
            views.append(TextView([(' → '.join([str(dp[0][0])] + [str(h) for *_, h in e['path']]), 'good')], title='his health along the route', size=19))
        cap, sub, hold = words(e, dungeon, notes)
        sc.frame(views, cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                    # both first attempts pass both samples
        assert plain_solution(g) == forwards(g) == nicer_room(g) == want
    assert plain_solution(HARD_FORWARD) == 7 and forwards(HARD_FORWARD) == 14
    assert plain_solution(HARD_GREEDY) == 9 and nicer_room(HARD_GREEDY) == 20
    return [
        (build(HARD_FORWARD, 'Hard example: the route that starts badly is the one that survives the last demon. Answer 7.', NOTES_FORWARD),
         "Two routes meet just before a big demon. Fill the table forwards, keeping the route that has needed less so far, and "
         "both samples pass, but here you'd say 14. The answer is 7."),
        (build(HARD_GREEDY, 'Hard example: the 4 next to the start is bait. Answer 9.', NOTES_GREEDY),
         "The nicest first step leads into the worst part of the grid. Always step into the better room and both samples pass, "
         "but here you'd say 20. The answer is 9."),
    ]


def main():
    args = cli()
    sc = build(GRID, 'dungeon = [[-2,-3,3],[-5,-10,1],[10,30,-5]]')
    finish(sc, 174, "Watch the room with 30: it would let him walk in with -24 health, so the table says 1. He has to be alive to get there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
