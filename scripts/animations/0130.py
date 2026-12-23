#!/usr/bin/env python3
"""#130 Surrounded Regions: save what touches the border, capture everything else.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

BOARD = [list("XXXX"), list("XOOX"), list("XXOX"), list("XOXX")]          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, square) or 'start' /
# 'scan' / 'done' and replace that frame's second caption line, or both lines if it's a
# pair (held as a KEY moment).
# 1) One corridor of O's enters at the bottom, climbs, turns and comes back down, with a
#    lone O beside its far end. Flipping every O that isn't on the edge itself passes both
#    LeetCode samples and flips 8 squares here. One sweep that looks only up and left for a
#    safe neighbour passes them too, and also flips 8. Answer: flip 1.
HARD1 = ["XXXXXX", "XOOOOX", "XOXXOX", "XOXOXX", "XOXXXX"]
HARD1_NOTES = {
    'start': ("Seven of these O's aren't on the edge, but are linked to an O that is. Only one O is truly fenced in.",
              "So start from the edge and walk inwards, marking every O you can reach."),
    ('safe', (4, 1)): "The only O on the edge. Everything linked to it, however far away, has to survive.",
    ('safe', (1, 1)): "The path turns here. A single sweep from the top would have judged this square before the edge O was even seen.",
    ('safe', (2, 4)): "This is the eighth square of the path, and it's still safe. Distance doesn't matter, only being linked.",
    ('capture', (3, 3)): "It touches the safe path only at a corner, and corners don't connect.",
    'done': ("Done: only one O is captured, and the whole winding path survives.",
             "Flipping every O that isn't on the edge itself would have flipped eight squares."),
}
# 2) A region that reaches the edge along one branch while another branch leads away from
#    it. Checking each region with "down or up or right or left" stops looking as soon as
#    one direction finds the edge. The far branch is then met later as a region of its own,
#    fenced in by visited squares, and wrongly flipped. Answer: flip 1; that way flips 4.
HARD2 = ["XXXXX", "XOOOX", "OOXOX", "XXOXX", "XXXXX"]
HARD2_NOTES = {
    'start': ("One region here reaches the edge at (2,0), and also has a branch that leads away from it.",
              "The search has to follow both branches, even after it knows the region is safe."),
    ('safe', (2, 0)): "The region is known to be safe already. What's left is to mark every square of it.",
    ('safe', (1, 2)): "Stop at the first sign of the edge, and this branch is never marked. Later it looks like a fenced-in region.",
    ('safe', (2, 3)): "The end of the far branch. Every square of the region is marked now.",
    ('capture', (3, 2)): "Its four neighbours are all X. The safe squares above touch it only at corners.",
    'done': ("Done: one O is captured, and all six linked to the edge survive.",
             "Stopping the search once it had found the edge would have flipped three safe squares too."),
}


def trace(board):
    events, calls = [], []
    st = {'phase': 'border'}

    def rec(kind, **kw):
        events.append(dict(kind=kind, board=[r[:] for r in board], calls=list(calls), **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    m, n = len(board), len(board[0])

    def dfs(r, c):
        if r < 0 or r >= m or c < 0 or c >= n or board[r][c] != 'O':
            if 0 <= r < m and 0 <= c < n:
                rec('stop', cell=(r, c), seed=not calls)
            return
        board[r][c] = 'S'
        calls.append((r, c))
        rec('safe', cell=(r, c))
        dfs(r+1,c); dfs(r-1,c); dfs(r,c+1); dfs(r,c-1)
        calls.pop()

    rec('start')
    for i in range(m):
        dfs(i, 0); dfs(i, n-1)
    for j in range(n):
        dfs(0, j); dfs(m-1, j)
    st['phase'] = 'scan'
    rec('scan')
    for r in range(m):
        for c in range(n):
            was = board[r][c]                              # recorder only
            if board[r][c] == 'O': board[r][c] = 'X'
            elif board[r][c] == 'S': board[r][c] = 'O'
            if was == 'O':
                rec('capture', cell=(r, c))
            elif was == 'S':
                rec('restore', cell=(r, c))
    rec('done')
    return events


def words(e, first, notes=None):
    k = e['kind']
    cap, sub, hold = _words(e, first)
    if notes is None:
        return cap, sub, hold
    if k == 'stop' and not e['seed'] and e['board'][e['cell'][0]][e['cell'][1]] == 'S':
        (r, c), (pr, pc) = e['cell'], e['calls'][-1]
        cap = f"({pr},{pc}) looks at ({r},{c}): it's already marked safe, so return straight away."
    note = notes.get((k, e['cell']) if 'cell' in e else k)
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        return cap, sub, (END if k == 'done' else KEY)
    return cap, sub, (hold if k == 'scan' else min(hold, STEP))


def _words(e, first):
    k = e['kind']
    if k == 'start':
        return ("Don't look for surrounded O's. Find the O's that CAN'T be surrounded: those linked to the edge.",
                "Start a search from every edge square; whatever O's it reaches are safe.", KEY)
    if k == 'stop':
        r, c = e['cell']
        if e['seed']:
            return (f"Edge square ({r},{c}) is {'X' if e['board'][r][c] == 'X' else 'already safe'}: nothing to start from.",
                    "", QUICK * 0.8)
        pr, pc = e['calls'][-1]
        if first.get('stop') == id(e):
            return (f"({pr},{pc}) looks up at ({r},{c}): it's X, so the safe region can't grow that way.",
                    "(2,2) touches (3,1) only at a corner, and corners don't connect, so it isn't saved.", KEY)
        return (f"({pr},{pc}) looks at ({r},{c}): it's X, so no growth that way either.", "", QUICK * 1.6)
    if k == 'safe':
        r, c = e['cell']
        if len(e['calls']) == 1:
            return (f"({r},{c}) is an O on the edge. Mark it S (safe) and spread to its neighbours.",
                    "It touches the outside, so nothing can surround it, or any O linked to it.", KEY)
        return (f"({r},{c}) is an O linked to a safe one: mark it S too.", "", STEP)
    if k == 'scan':
        return ("Edge searches done. Now one sweep: any O still left is cut off from the edge.",
                "O → X (captured). S → O (it was safe, so put it back).", KEY)
    if k == 'capture':
        r, c = e['cell']
        return (f"({r},{c}) is still O: no edge search reached it, so it's surrounded. Flip to X.", "",
                KEY if first.get('capture') == id(e) else STEP)
    if k == 'restore':
        r, c = e['cell']
        return (f"({r},{c}) is S: it was safe all along. Turn it back into O.", "", STEP)
    return ("Done: the three enclosed O's are captured; the edge O survives.",
            "Each square is marked at most once and swept once, so the work grows with the number of squares.", END)


def cells(e):
    out = []
    for row in e['board']:
        out.append([])
        for v in row:
            if v == 'X':
                out[-1].append({'style': 'muted', 'label': 'X'})
            elif v == 'S':
                out[-1].append({'style': 'good', 'label': 'S', 'sub': 'safe'})
            else:
                out[-1].append({'style': 'window', 'label': 'O'})
    return out


def build(board, notes=None):
    events = trace([list(r) for r in board])
    first = {}
    for e in events:
        if notes is None and e['kind'] == 'stop' and not e['seed'] and 'stop' not in first:
            first['stop'] = id(e)
        if e['kind'] == 'capture' and 'capture' not in first:
            first['capture'] = id(e)
    sc = Scene('#130 Surrounded Regions: save from the edge, capture the rest',
               'Only up/down/left/right count as connected. S = safe (linked to the edge).')
    legend = [(ACTIVE, 'being looked at'), (style('good')[1], 'safe'), (REJECT, 'stops the search')]
    for e in events:
        rings, marks = [], {}
        k = e['kind']
        if k in ('safe', 'capture', 'restore'):
            rings.append((e['cell'], ACTIVE, 5))
        if k == 'stop':
            rings.append((e['cell'], REJECT if not e['seed'] else CURSOR, 3))
            if not e['seed']:
                marks[e['cell']] = '×'
        stack = [f'dfs({r},{c})' for r, c in e['calls']]
        cap, sub, hold = words(e, first, notes)
        phase = 'edge searches' if e['phase'] == 'border' else 'final sweep'
        sc.frame([GridView(cells(e), outlines=rings, marks=marks, bridges=False, cell=76 if len(board) <= 4 else 56)], cap, sub, hold,
                 side=StackView(stack, 'Call stack', base=f'solve  ({phase})', empty='(no search running)'),
                 counters={'safe': sum(v == 'S' for r in e['board'] for v in r)}, legend=legend)
    return sc


def solved(board):
    """The board after the notebook's solution, as rows of text."""
    return [''.join(r) for r in trace([list(r) for r in board])[-1]['board']]


def not_on_edge(board):
    """First attempt: flip every O that isn't on the edge itself."""
    m, n = len(board), len(board[0])
    return [''.join('X' if v == 'O' and 0 < r < m - 1 and 0 < c < n - 1 else v for c, v in enumerate(row))
            for r, row in enumerate(board)]


def one_sweep(board):
    """First attempt: one pass, safe if on the edge or if the square above or to the left is safe."""
    m, n = len(board), len(board[0])
    b = [list(r) for r in board]
    for r in range(m):
        for c in range(n):
            if b[r][c] == 'O' and 0 < r < m - 1 and 0 < c < n - 1 and b[r-1][c] != 'O' and b[r][c-1] != 'O':
                b[r][c] = 'X'
    return [''.join(r) for r in b]


def stop_at_edge(board):
    """First attempt: check each region, but `or` stops at the first direction that finds the edge."""
    m, n = len(board), len(board[0])
    b, seen = [list(r) for r in board], set()

    def reaches(r, c, group):
        if r < 0 or r >= m or c < 0 or c >= n:
            return True
        if b[r][c] != 'O' or (r, c) in seen:
            return False
        seen.add((r, c))
        group.append((r, c))
        return (reaches(r+1, c, group) or reaches(r-1, c, group)
                or reaches(r, c+1, group) or reaches(r, c-1, group))
    for r in range(m):
        for c in range(n):
            group = []
            if b[r][c] == 'O' and (r, c) not in seen and not reaches(r, c, group):
                for x, y in group:
                    b[x][y] = 'X'
    return [''.join(r) for r in b]


def prove():
    """The first attempts pass LeetCode's samples and get the hard examples wrong."""
    flips = lambda a, b: sum(x != y for p, q in zip(a, b) for x, y in zip(p, q))
    for board in ([''.join(r) for r in BOARD], ["X"]):
        assert solved(board) == not_on_edge(board) == one_sweep(board) == stop_at_edge(board)
    assert flips(HARD1, solved(HARD1)) == 1
    assert flips(HARD1, not_on_edge(HARD1)) == flips(HARD1, one_sweep(HARD1)) == 8
    assert flips(HARD2, solved(HARD2)) == 1 and flips(HARD2, stop_at_edge(HARD2)) == 4


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, HARD1_NOTES),
             "A winding path of O's enters at the bottom edge, so all of it survives. Flipping every O that isn't "
             "on the edge itself passes both LeetCode samples, then flips 8 squares here. The answer flips just 1."),
            (build(HARD2, HARD2_NOTES),
             "Check region by region, stop looking as soon as you find the edge, and the far branch of this region "
             "is flipped by mistake: 4 squares instead of 1. The search has to finish marking the whole region.")]


def main():
    args = cli()
    sc = build(BOARD)
    finish(sc, 130, "Watch the search start from the edge O at (3,1) and stop at once: the O's in the middle "
                    "are never reached, so the final sweep captures them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
