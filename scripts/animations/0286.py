#!/usr/bin/env python3
"""#286 Walls and Gates: start the BFS from every gate at once.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Which gate's wave reached a room is
display-only bookkeeping (it isn't part of the algorithm).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403
from collections import deque  # noqa: E402

INF = 2 ** 31 - 1
ROOMS = [[INF, -1, 0, INF], [INF, INF, INF, -1], [INF, -1, INF, -1], [0, -1, INF, INF]]   # LeetCode example 1

# The hard example (interactive page only): the room at (3,0) can only be reached by going
# down, then left, then down again, and (0,4) can't be reached at all. Two sweeps over the
# grid (one from the top left, one from the bottom right) pass both LeetCode samples and
# leave (3,0) at infinity here. Notes are keyed by the square taken off the queue or
# 'seed' / 'done' and replace that frame's second caption line, or both lines if it's a
# pair (held as a KEY moment).
HARD = [[0, INF, INF, -1, INF], [-1, -1, INF, -1, -1], [INF, INF, INF, INF, INF], [INF, -1, -1, -1, 0]]
HARD_NOTES = {
    'seed': "The room at (3,0) sits at the end of a winding corridor. Keep an eye on when its number arrives.",
    (0, 2): "This wave has come from the top left. The other one is on its way from the bottom right.",
    (2, 3): "The second gate's wave wins this room. Finishing the first gate's wave alone would have written 4 here, not 3.",
    (1, 2): "The two waves meet here. (2,2) already holds 3, which is better than the 4 this wave could offer.",
    (2, 0): "This wave went up, left, then down. Two sweeps do the down moves before the left ones, so they miss that last turn.",
    'done': ("Queue empty. (3,0) got its 6, and (0,4) stays at infinity because walls close it in.",
             "Two sweeps over the grid would have left (3,0) at infinity as well."),
}


def trace(rooms):
    m, n = len(rooms), len(rooms[0])
    src = [[None] * n for _ in range(m)]
    events = []

    def rec(kind, queue, **kw):
        events.append(dict(kind=kind, rooms=[r[:] for r in rooms], src=[r[:] for r in src],
                           queue=list(queue), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    queue = deque()
    for i in range(m):
        for j in range(n):
            if rooms[i][j] == 0:
                queue.append((i, j))
                src[i][j] = len(queue) - 1
    rec('seed', queue)
    while queue:
        r, c = queue.popleft()
        looked = []
        for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and rooms[nr][nc] == INF:
                rooms[nr][nc] = rooms[r][c] + 1
                queue.append((nr, nc))
                src[nr][nc] = src[r][c]
                looked.append(((nr, nc), 'fill'))
            elif 0 <= nr < m and 0 <= nc < n:
                looked.append(((nr, nc), 'wall' if rooms[nr][nc] == -1 else
                               'gate' if rooms[nr][nc] == 0 else 'done'))
        rec('pop', queue, cell=(r, c), looked=looked)
    rec('done', queue)
    return events


def words(e, first, notes=None):
    cap, sub, hold = _words(e, first)
    if notes is None:
        return cap, sub, hold
    k = e['kind']
    if first.get('pop') == id(e):
        to = next(p for p, o in e['looked'] if o == 'fill')
        cap = f"Take gate {e['cell']} off the queue: {to} gets distance 1."
    note = notes.get(e['cell'] if k == 'pop' else k)
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e, first):
    k = e['kind']
    if k == 'seed':
        gates = [(i, j) for i, row in enumerate(e['rooms']) for j, v in enumerate(row) if v == 0]
        return (f"Put BOTH gates, {gates[0]} and {gates[1]}, in the queue before anything else.",
                "Their waves now grow one step at a time, together, so the closer gate always arrives first.", KEY)
    if k == 'pop':
        (r, c), d = e['cell'], e['rooms'][e['cell'][0]][e['cell'][1]]
        fills = [p for p, o in e['looked'] if o == 'fill']
        done = [p for p, o in e['looked'] if o == 'done']
        if first.get('done') == id(e):
            mine = e['src'][r][c]
            p = next((q for q in done if e['src'][q[0]][q[1]] != mine), done[0])
            return (f"From {(r, c)} (distance {d}): {p} already holds {e['rooms'][p[0]][p[1]]}. Leave it alone.",
                    "A wave got there first, and waves arrive in distance order, so that number is already the smallest.", KEY)
        if not fills:
            return (f"Take {(r, c)} (distance {d}): no empty rooms next to it.", "", QUICK * 1.6)
        names = ', '.join(str(p) for p in fills)
        if first.get('second') == id(e):
            return (f"Now the other gate, {(r, c)}: {names} get{'s' if len(fills) == 1 else ''} distance 1.",
                    "Both waves are one step out before either takes a second step. That's why sharing one queue works.", KEY)
        if first.get('pop') == id(e):
            return (f"Take gate {(r, c)} off the queue. Its empty neighbours {names} are 1 step away.",
                    "Write the distance the moment a room is reached, and queue it: it'll never be reached sooner.", KEY)
        return (f"Take {(r, c)} (distance {d}): {names} get{'s' if len(fills) == 1 else ''} distance {d + 1}.", "", STEP)
    left = sum(v == INF for row in e['rooms'] for v in row)
    return ("Queue empty: every reachable room holds its distance to the nearest gate.",
            "Each room was written once and queued once, so the work grows with the number of squares."
            if not left else f"{left} rooms stay at infinity: no gate can reach them.", END)


def cells(e):
    out = []
    for i, row in enumerate(e['rooms']):
        out.append([])
        for j, v in enumerate(row):
            if v == -1:
                out[-1].append({'water': True})
            elif v == 0:
                out[-1].append({'style': f'region{e["src"][i][j]}', 'label': 'G', 'sub': 'gate'})
            elif v == INF:
                out[-1].append({'style': 'plain', 'label': '∞'})
            else:
                out[-1].append({'style': f'region{e["src"][i][j]}', 'label': str(v)})
    return out


def build(rooms, notes=None):
    events = trace([r[:] for r in rooms])
    first = {}
    for e in events:
        if e['kind'] == 'pop':
            if 'pop' not in first:
                first['pop'] = id(e)
            elif 'second' not in first:
                first['second'] = id(e)
            if notes is None and 'done' not in first and any(o == 'done' for _, o in e['looked']):
                first['done'] = id(e)
    sc = Scene('#286 Walls and Gates: one BFS from every gate at once',
               'Slashed = wall. ∞ = empty room not reached yet. Colour = which gate\'s wave got there first.')
    legend = [(ACTIVE, 'taken off the queue'), (style('good')[1], 'just filled'), (REJECT, 'already has a distance')]
    for e in events:
        rings, marks = [], {}
        if e['kind'] == 'pop':
            rings.append((e['cell'], ACTIVE, 5))
            for p, o in e['looked']:
                if o == 'fill':
                    rings.append((p, style('good')[1], 4))
                elif o == 'done':
                    rings.append((p, REJECT, 3))
                    marks[p] = '×'
        q = [(f'({r},{c}) d={e["rooms"][r][c]}', f'region{e["src"][r][c]}') for r, c in e['queue']]
        cap, sub, hold = words(e, first, notes)
        sc.frame([GridView(cells(e), outlines=rings, marks=marks, bridges=False, cell=72)], cap, sub, hold,
                 side=StackView(list(reversed(q)), 'Queue', note='front on top', empty='(empty)'),
                 counters={'in queue': len(e['queue'])}, legend=legend)
    return sc


def two_sweeps(rooms):
    """First attempt: sweep from the top left using up and left, then back using down and right."""
    g = [r[:] for r in rooms]
    m, n = len(g), len(g[0])

    def better(i, j, near):
        if g[i][j] > 0:
            g[i][j] = min([g[i][j]] + [g[a][b] + 1 for a, b in near
                                       if 0 <= a < m and 0 <= b < n and 0 <= g[a][b] < INF])
    for i in range(m):
        for j in range(n):
            better(i, j, ((i - 1, j), (i, j - 1)))
    for i in reversed(range(m)):
        for j in reversed(range(n)):
            better(i, j, ((i + 1, j), (i, j + 1)))
    return g


def prove():
    """Two sweeps pass LeetCode's samples and get the hard example wrong."""
    answer = lambda rooms: trace([r[:] for r in rooms])[-1]['rooms']
    for rooms in (ROOMS, [[-1]]):
        assert answer(rooms) == two_sweeps(rooms)
    right, wrong = answer(HARD), two_sweeps(HARD)
    assert right == [[0, 1, 2, -1, INF], [-1, -1, 3, -1, -1], [5, 4, 3, 2, 1], [6, -1, -1, -1, 0]]
    assert wrong[3][0] == INF


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    prove()
    return build(HARD, HARD_NOTES), (
        "The room at (3,0) is at the end of a winding corridor. Sweep the grid once from each corner, carrying "
        "distances along, and both LeetCode samples pass, but here that room stays at infinity. Its answer is 6.")


def main():
    args = cli()
    sc = build(ROOMS)
    finish(sc, 286, "Watch both gates start in the queue together: the room at (2,0) is reached from the "
                    "bottom-left gate in one step, before the far gate's wave could ever get there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
