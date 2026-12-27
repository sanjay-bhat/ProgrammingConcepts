#!/usr/bin/env python3
"""#289 Game of Life: add 2 for "alive next", so the old state stays readable.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import copy
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 1, 0], [0, 0, 1], [1, 1, 1], [0, 0, 0]]              # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind of step, square), or by
# the kind alone, and hold the frame.
# 1) Writing the new state straight into the board.
HARD_TOAD = [[0, 0, 0, 0], [0, 1, 1, 1], [1, 1, 1, 0], [0, 0, 0, 0]]
NOTES_TOAD = {
    'start': "Six squares, very close together. Each one that changes too early would mislead several others.",
    ('write', (0, 2)): "Write a 1 here at once, and the squares below would count a neighbour that isn't alive yet.",
    ('look', (1, 1)): "Two of its neighbours hold a 2. They're even, so they're still dead for now. With a plain 1 in both, we'd count six.",
    ('look', (1, 2)): "The square to the left will die, but it still says 1, so it still counts. That's what 'at the same moment' means.",
    'done': "Four squares were born and four died, without a second board. One round later, it's back to the start.",
}
# 2) Checking only the lower and the right edge.
HARD_CORNERS = [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
NOTES_CORNERS = {
    'start': "Four living corners, far apart. Do they know about each other?",
    ('look', (0, 0)): "Forget to stop at the top and the left, and Python reads board[-1], the last row. Then this corner sees the three others.",
    ('look', (1, 1)): "The middle does see all four corners, but four neighbours are one too many.",
    'done': "Everything is dead. With index -1 let through, the first corner would've counted three neighbours and stayed alive.",
}


def by_copy(board):
    """The slow, certain answer: count in a copy."""
    old, m, n = copy.deepcopy(board), len(board), len(board[0])
    out = [[0] * n for _ in range(m)]
    for r in range(m):
        for c in range(n):
            k = sum(old[i][j] for i in range(m) for j in range(n) if (i, j) != (r, c) and abs(i - r) < 2 and abs(j - c) < 2)
            out[r][c] = int(k == 3 or (k == 2 and old[r][c] == 1))
    return out


def straight_in(board):
    """First attempt 1: write the new state over the old one at once."""
    b, m, n = copy.deepcopy(board), len(board), len(board[0])
    for r in range(m):
        for c in range(n):
            k = sum(b[i][j] for i in range(m) for j in range(n) if (i, j) != (r, c) and abs(i - r) < 2 and abs(j - c) < 2)
            b[r][c] = int(k == 3 or (k == 2 and b[r][c] == 1))
    return b


def no_lower_check(board):
    """First attempt 2: only checks i < m and j < n, so index -1 reads the other side of the board."""
    m, n = len(board), len(board[0])
    out = [[0] * n for _ in range(m)]
    for r in range(m):
        for c in range(n):
            k = 0
            for i in range(r - 1, r + 2):
                for j in range(c - 1, c + 2):
                    if i < m and j < n and (i, j) != (r, c):
                        k += board[i][j]
            out[r][c] = int(k == 3 or (k == 2 and board[r][c] == 1))
    return out


def trace(given):
    board = copy.deepcopy(given)
    events = []
    st = dict(turn=0, halved=0)

    def rec(kind, at=None, live=None):
        events.append(dict(kind=kind, at=at, live=live, board=[row[:] for row in board], **st))

    rec('start')

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def gameOfLife(self, board: list[list[int]]) -> None:
            m, n = len(board), len(board[0])

            for r in range(m):
                for c in range(n):
                    live = 0
                    for i in range(max(r - 1, 0), min(r + 2, m)):
                        for j in range(max(c - 1, 0), min(c + 2, n)):
                            live += board[i][j] & 1
                    live -= board[r][c] & 1
                    st['turn'] += 1                              # display only
                    rec('look', (r, c), live)

                    if live == 3 or (live == 2 and board[r][c] & 1):
                        board[r][c] += 2
                        rec('write', (r, c), live)

            rec('ready')
            for r in range(m):
                for c in range(n):
                    board[r][c] >>= 1
                    st['halved'] += 1                            # display only
                    if c == n - 1:                               # display only: one step per row
                        rec('halve' if r < m - 1 else 'done', (r, c))

    Solution().gameOfLife(board)
    assert board == by_copy(given)
    return events


NUM = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight']


def words(e, note, seen):
    kind, b = e['kind'], e['board']
    if kind == 'start':
        return ("All squares change at the same moment. But we can only visit one after the other.",
                note or "So we'll write the new state beside the old one: add 2 if a square will be alive.", KEY)
    if kind == 'ready':
        return ("Every square has had its turn. Now nobody needs the old state any more.", note, KEY)
    if kind == 'halve':
        r = e['at'][0]
        return (f"Halve every number in row {r}: 0 and 1 become 0, 2 and 3 become 1.",
                "That throws the old state away, and only the new one is left." if r == 0 else '', STEP)
    if kind == 'done':
        return ("The last row is halved, too. The board shows the next state.", note or "Each square was visited twice, and there was never a second board.", END)
    (r, c), k = e['at'], e['live']
    v = b[r][c]
    if kind == 'write':
        if v == 2:
            return (f"Exactly three, so ({r},{c}) is born. Add 2, and the 0 becomes a 2.",
                    note or ("Dead now, alive next. The 2 is even, so its neighbours still see a dead square." if 'born' not in seen else ''),
                    KEY if note or 'born' not in seen else STEP)
        return (f"With {NUM[k]}, ({r},{c}) lives on. Add 2, and the 1 becomes a 3.",
                note or ("Alive now, alive next. The 3 is odd, so its neighbours still see a living square." if 'stay' not in seen else ''),
                KEY if note or 'stay' not in seen else STEP)
    state = 'alive' if v & 1 else 'dead'
    cap = f"({r},{c}) is {state}, and has {NUM[k]} living neighbour{'' if k == 1 else 's'}."
    if k == 3 or (k == 2 and v & 1):
        return cap, note, KEY if note else STEP
    if v & 1:
        cap += f" It'll die {'alone' if k < 2 else 'in the crowd'}, so nothing is added."
    else:
        cap += " It stays dead."
    trap = any(b[i][j] == 2 for i, j in near(b, r, c)) and 'two' not in seen
    if trap:
        note = note or "The orange 2 next to it doesn't count. It's even, so that square is dead for now."
    return cap, note, KEY if note else 1.4


def near(b, r, c):
    return [(i, j) for i in range(max(r - 1, 0), min(r + 2, len(b))) for j in range(max(c - 1, 0), min(c + 2, len(b[0]))) if (i, j) != (r, c)]


def build(given, subtitle, notes=None):
    sc = Scene('#289 Game of Life: the new state beside the old one', subtitle, side_width=290)
    notes, seen = notes or {}, set()
    n = len(given[0])
    legend = [(ACTIVE, 'this square'), (CURSOR, 'neighbour that is alive now')]
    for e in trace(given):
        kind, b, at = e['kind'], e['board'], e['at']
        note = notes.get(kind) or notes.get((kind, at), '')
        cells = []
        for r, row in enumerate(b):
            cells.append([])
            for c, v in enumerate(row):
                k = r * n + c
                if k < e['halved'] or kind == 'start':
                    cells[-1].append({'style': 'land' if v else 'muted', 'label': str(v), 'sub': 'alive' if v else 'dead'})
                else:
                    passed = k < e['turn'] - (kind == 'look')
                    sub = {0: 'stays dead', 1: 'dies', 2: 'is born', 3: 'lives on'}[v] if passed else 'alive' if v else 'dead'
                    look = {0: 'muted', 1: 'land', 2: 'active', 3: 'good'}[v]
                    cells[-1].append({'style': look, 'label': str(v), 'sub': sub})
        rings = []
        if kind == 'look':
            rings = [((i, j), CURSOR, 3) for i, j in near(b, *at) if b[i][j] & 1]
        if kind in ('look', 'write'):
            rings.append((at, ACTIVE, 5))
        cap, sub, hold = words(e, note, seen)
        if kind == 'write':
            seen.add('born' if b[at[0]][at[1]] == 2 else 'stay')
        if 'orange 2' in sub:
            seen.add('two')
        codes = [('0', 'dead, stays dead', 'muted'), ('1', 'alive, dies', 'land'), ('2', 'dead, is born', 'active'), ('3', 'alive, lives on', 'good')]
        sc.frame(GridView(cells, outlines=rings, bridges=False), cap, sub, hold, legend=legend,
                 side=MapView(codes, 'What the numbers mean', headers=('number', 'now, next')),
                 counters={'living neighbours': '-' if e['live'] is None else e['live']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_copy(HARD_TOAD) == [[0, 0, 1, 0], [1, 0, 0, 1], [1, 0, 0, 1], [0, 1, 0, 0]]
    assert straight_in(HARD_TOAD) == [[0, 0, 1, 1], [1, 0, 0, 1], [1, 1, 1, 0], [0, 1, 1, 0]]
    assert by_copy(HARD_CORNERS) == [[0] * 3] * 3 and no_lower_check(HARD_CORNERS) == [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
    return [
        (build(HARD_TOAD, 'Hard example: two short lines side by side. Answer: [[0,0,1,0],[1,0,0,1],[1,0,0,1],[0,1,0,0]].', NOTES_TOAD),
         "Write each new 0 or 1 straight into the board, and LeetCode's second example still comes out right. Here, the squares stand close together, and "
         "each early change misleads the next ones. You'd end up with nine living squares. The right answer has six."),
        (build(HARD_CORNERS, 'Hard example: only the four corners are alive. Answer: everything dies.', NOTES_CORNERS),
         "Check only that the index isn't too large, and forget that it can be too small. In Python, that doesn't crash, because index -1 is the last row or "
         "column. The first corner would count three neighbours and stay alive. The right answer is an empty board."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. Each number says what the square is now, and what it will be.')
    finish(sc, 289, "Watch (2,0) count its neighbours. One of them already holds a 2, but 2 is even, so it still counts as dead.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
