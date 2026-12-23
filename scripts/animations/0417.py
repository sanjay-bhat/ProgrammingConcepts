#!/usr/bin/env python3
"""#417 Pacific Atlantic Water Flow: flood UPHILL from each ocean, keep the overlap.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Only the first "too low" rejection
is shown as its own frame; the rest are folded into the visit frames.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

HEIGHTS = [[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]]   # LeetCode ex. 1

# Hard examples (interactive page only). Notes are keyed by (square, ocean) for the first
# time a flood reaches it, or 'start' / 'done', and replace that frame's second caption
# line, or both lines if it's a pair (held as a KEY moment).
# 1) The only way from (2,3) down to the Pacific goes up, left, left, down and left. Two
#    sweeps over the grid (safe if the square above or to the left is, and the same from the
#    other corner) pass both LeetCode samples and miss 4 of the 12 squares here.
HARD1 = [[9, 9, 9, 9], [9, 5, 6, 7], [1, 4, 9, 8], [9, 3, 2, 1]]
HARD1_NOTES = {
    'start': ("Flood uphill from each ocean. Pacific = top and left edges, Atlantic = bottom and right.",
              "There's a winding staircase here: 1, 4, 5, 6, 7, 8. Water can run all the way down it."),
    ((1, 1), 'P'): "The flood turns upwards here. A single sweep from the top left has already gone past this square.",
    ((2, 3), 'P'): "Five steps up the staircase from the left edge. The flood follows every turn on the way.",
    'done': "Two sweeps over the grid would have missed the four squares from (1,1) round to (2,3).",
}
# 2) Four 3s side by side, with one way out on each side. Walking downhill from every square
#    and remembering each result passes both samples, but on flat ground a square's result
#    gets saved while its neighbour's is only half worked out. It loses 4 of 14 squares.
#    Flooding only to strictly higher squares loses all four 3s.
HARD2 = [[9, 9, 9, 9], [9, 3, 3, 1], [1, 3, 3, 9], [9, 9, 9, 9]]
HARD2_NOTES = {
    'start': ("Four 3s form a flat patch. Water leaves it through the 1 on the left and the 1 on the right.",
              "Water can cross flat ground in either direction, so all four should reach both oceans."),
    ((1, 1), 'A'): "It's 3 next to 3. Equal heights count, so the flood walks across the flat patch. Asking for strictly higher would stop it here.",
    ((2, 1), 'P'): "Now the other ocean enters the same flat patch, from the 1 on the left. This square turns green.",
    ((1, 1), 'P'): "All four 3s are green now. It didn't matter which square each flood came in by.",
    'done': "Walking downhill from each square and saving the results as you go would have lost four of these.",
}


def trace(heights):
    events, calls = [], []
    m, n = len(heights), len(heights[0])
    pacific, atlantic = set(), set()

    def rec(kind, **kw):
        events.append(dict(kind=kind, P=set(pacific), A=set(atlantic), calls=list(calls), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    def dfs(r, c, visited):
        ocean = 'P' if visited is pacific else 'A'
        new = (r, c) not in visited
        visited.add((r, c))
        calls.append((r, c, ocean))
        rec('visit', cell=(r, c), ocean=ocean, new=new)
        for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and (nr, nc) not in visited and heights[nr][nc] >= heights[r][c]:
                dfs(nr, nc, visited)
            elif 0 <= nr < m and 0 <= nc < n and (nr, nc) not in visited:
                rec('low', cell=(r, c), nb=(nr, nc), ocean=ocean)
        calls.pop()

    rec('start')
    for i in range(m):
        dfs(i, 0, pacific)
        dfs(i, n - 1, atlantic)
    for j in range(n):
        dfs(0, j, pacific)
        dfs(m - 1, j, atlantic)
    result = [[r, c] for r, c in pacific & atlantic]
    rec('done', result=sorted(result))
    return events


NAME = {'P': 'Pacific', 'A': 'Atlantic'}


def words(e, first, HEIGHTS, notes=None):
    k = e['kind']
    cap, sub, hold = _words(e, first, HEIGHTS)
    note = (notes or {}).get((e['cell'], e['ocean']) if k == 'visit' and e['new'] else k)
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e, first, HEIGHTS):
    k = e['kind']
    if k == 'start':
        return ("Don't follow water down from every square. Flood UPHILL from each ocean instead.",
                "Pacific = top and left edges, Atlantic = bottom and right. A square that both floods reach drains to both.", KEY)
    if k == 'visit':
        (r, c), o = e['cell'], e['ocean']
        h = HEIGHTS[r][c]
        if first.get('both') == id(e):
            return (f"The {NAME[o]} flood reaches ({r},{c}), which the other flood already holds. It turns green.",
                    "Water from this square can run down to the Pacific AND to the Atlantic: it's part of the answer.", KEY)
        if not e['calls'][:-1]:
            if not e['new']:
                return (f"Start the {NAME[o]} flood at edge square ({r},{c}): already reached, nothing new.", "", QUICK)
            return (f"{NAME[o]} flood starts at edge square ({r},{c}), height {h}: it touches that ocean.", "", STEP)
        pr, pc, _ = e['calls'][-2]
        if first.get('climb') == id(e):
            return (f"({r},{c}) is {h}, at least as high as ({pr},{pc}) at {HEIGHTS[pr][pc]}. The {NAME[o]} flood climbs in.",
                    f"Water at ({r},{c}) could run down to ({pr},{pc}) and on to the ocean, so mark it.", KEY)
        return (f"{NAME[o]} flood climbs to ({r},{c}), height {h}.", "", QUICK * 1.6)
    if k == 'low':
        (r, c), (a, b) = e['cell'], e['nb']
        return (f"({a},{b}) is {HEIGHTS[a][b]}, lower than ({r},{c}) at {HEIGHTS[r][c]}: the flood can't climb there.",
                f"Water can't run uphill from ({a},{b}) to ({r},{c}), so this route doesn't help it reach the {NAME[e['ocean']]}.", KEY)
    return (f"Answer: the {len(e['result'])} green squares both floods reached.",
            "Each flood adds a square at most once, so the work grows with the number of squares.", END)


def cells(e, HEIGHTS):
    out = []
    for i, row in enumerate(HEIGHTS):
        out.append([])
        for j, h in enumerate(row):
            p, a = (i, j) in e['P'], (i, j) in e['A']
            st = 'good' if p and a else 'region1' if p else 'region3' if a else 'plain'
            sub = 'both' if p and a else 'Pacific' if p else 'Atlantic' if a else ''
            out[-1].append({'style': st, 'label': str(h), 'sub': sub})
    return out


def build(HEIGHTS, notes=None):
    events = trace([r[:] for r in HEIGHTS])
    first = {}
    shown = []
    for e in events:
        if e['kind'] == 'visit' and len(e['calls']) > 1 and 'climb' not in first:
            first['climb'] = id(e)
        if e['kind'] == 'visit' and e['new'] and e['cell'] in e['P'] & e['A'] and 'both' not in first:
            first['both'] = id(e)
        if e['kind'] == 'low':
            if 'low' in first:
                continue
            first['low'] = id(e)
        shown.append(e)
    sc = Scene('#417 Pacific Atlantic: flood uphill from both oceans',
               'Numbers are heights. Water flows to a neighbour that is equal or lower.')
    legend = [(style('region1')[1], 'Pacific reaches'), (style('region3')[1], 'Atlantic reaches'),
              (style('good')[1], 'both'), (ACTIVE, 'current square')]
    for e in shown:
        rings, marks = [], {}
        if e['kind'] == 'visit':
            rings.append((e['cell'], ACTIVE, 5))
        if e['kind'] == 'low':
            rings.append((e['cell'], ACTIVE, 5))
            rings.append((e['nb'], REJECT, 4))
            marks[e['nb']] = '×'
        stack = [(f'dfs({r},{c}) {NAME[o]}', 'region1' if o == 'P' else 'region3') for r, c, o in e['calls']]
        cap, sub, hold = words(e, first, HEIGHTS, notes)
        sc.frame([GridView(cells(e, HEIGHTS), outlines=rings, marks=marks, bridges=False, cell=64)], cap, sub, hold,
                 side=StackView(stack, 'Call stack', base='pacificAtlantic', empty='(between floods)'),
                 counters={'Pacific': len(e['P']), 'Atlantic': len(e['A']), 'both': len(e['P'] & e['A'])},
                 legend=legend)
    return sc


def two_sweeps(h):
    """First attempt: sweep from the top left for the Pacific and from the bottom right for the Atlantic."""
    m, n = len(h), len(h[0])
    P, A = set(), set()
    for rows, cols, d, ocean in ((range(m), range(n), -1, P), (range(m)[::-1], range(n)[::-1], 1, A)):
        for r in rows:
            for c in cols:
                near = ((r + d, c), (r, c + d))
                if any(not (0 <= x < m and 0 <= y < n) or ((x, y) in ocean and h[x][y] <= h[r][c]) for x, y in near):
                    ocean.add((r, c))
    return sorted(map(list, P & A))


def downhill_memo(h):
    """First attempt: walk downhill from every square, saving each square's result."""
    m, n, memo = len(h), len(h[0]), {}

    def dfs(r, c):
        if (r, c) not in memo:
            memo[r, c] = (False, False)                    # stops two equal squares calling each other forever
            p, a = r == 0 or c == 0, r == m - 1 or c == n - 1
            for x, y in ((r, c + 1), (r, c - 1), (r + 1, c), (r - 1, c)):
                if 0 <= x < m and 0 <= y < n and h[x][y] <= h[r][c]:
                    p2, a2 = dfs(x, y)
                    p, a = p or p2, a or a2
            memo[r, c] = (p, a)
        return memo[r, c]
    return [[r, c] for r in range(m) for c in range(n) if all(dfs(r, c))]


def strictly_higher(h):
    """First attempt: the notebook's flood, but climbing only to strictly higher squares."""
    m, n, P, A = len(h), len(h[0]), set(), set()

    def dfs(r, c, seen):
        seen.add((r, c))
        for x, y in ((r, c + 1), (r, c - 1), (r + 1, c), (r - 1, c)):
            if 0 <= x < m and 0 <= y < n and (x, y) not in seen and h[x][y] > h[r][c]:
                dfs(x, y, seen)
    for r in range(m):
        for c in range(n):
            if r == 0 or c == 0:
                dfs(r, c, P)
            if r == m - 1 or c == n - 1:
                dfs(r, c, A)
    return P & A


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    answer = lambda h: trace(h)[-1]['result']
    for h in (HEIGHTS, [[1]]):
        assert answer(h) == two_sweeps(h) == downhill_memo(h)
    assert len(answer(HARD1)) == 12
    assert [c for c in answer(HARD1) if c not in two_sweeps(HARD1)] == [[1, 1], [1, 2], [1, 3], [2, 3]]
    assert len(answer(HARD2)) == 14 and len(downhill_memo(HARD2)) == 10
    assert not strictly_higher(HARD2) & {(1, 1), (1, 2), (2, 1), (2, 2)}


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, HARD1_NOTES),
             "The way down to the Pacific turns several times. Sweep the grid once from each corner and both LeetCode "
             "samples pass, but here you miss 4 of the 12 squares. A flood follows every turn."),
            (build(HARD2, HARD2_NOTES),
             "Four equal heights form a flat patch. Walk downhill from every square, saving results as you go, and "
             "both LeetCode samples pass, but here you miss 4 of the 14 squares.")]


def main():
    args = cli()
    sc = build(HEIGHTS)
    finish(sc, 417, "Watch the floods climb inward from the edges: a square goes green only when both the "
                    "Pacific and the Atlantic flood have reached it, which means its water can run down to both.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
