#!/usr/bin/env python3
"""#419 Battleships in a Board: count only the square that has nothing above it and nothing to its left.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['X..X', '...X', '...X']                                  # LeetCode example 1
SAMPLES = [(MAIN, 2), (['.'], 0)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by the square, or by the kind of step, and hold the frame.
# 1) Look only at the square above.
HARD_ACROSS = ['XXX..X', '.....X', 'X.XX.X', 'X.....']
NOTES_ACROSS = {
    'start': "Now there are ships that run across as well. LeetCode's examples have none.",
    (0, 1): "Whoever looks only at the square above would count this as a second ship.",
    (2, 2): "This is a single ship with two squares, but only this one is its front.",
    'done': "Look only at the square above, and each square of the ships that run across would count. You'd get 7.",
}
# 2) Follow a ship in all eight directions, so ships that touch at a corner become one.
HARD_CORNERS = ['XX...', '..XX.', '....X', 'X...X', '..X..']
NOTES_CORNERS = {
    'start': "Three of these ships touch each other at the corners. That's allowed, because only neighbours at the sides are forbidden.",
    (1, 2): "The X at (0,1) touches it only at the corner. We don't even look there.",
    (2, 4): "The same again: (1,3) is diagonally in front of it, and that doesn't matter.",
    'done': "Follow the ships in all eight directions, and the three that touch would melt into one. You'd get 3.",
}


def by_following(board, steps=((0, 1), (1, 0), (0, -1), (-1, 0))):
    """The slow, certain answer: follow each ship and mark its squares."""
    left = {(i, j) for i, row in enumerate(board) for j, c in enumerate(row) if c == 'X'}
    ships = 0
    while left:
        ships += 1
        todo = [left.pop()]
        while todo:
            i, j = todo.pop()
            for a, b in steps:
                if (i + a, j + b) in left:
                    left.remove((i + a, j + b))
                    todo.append((i + a, j + b))
    return ships


def only_above(board):
    """First attempt 1: a new ship is an X with no X above it."""
    return sum(c == 'X' and (i == 0 or board[i - 1][j] != 'X') for i, row in enumerate(board) for j, c in enumerate(row))


def eight_directions(board):
    """First attempt 2: follow each ship in all eight directions."""
    return by_following(board, [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b])


def trace(rows):
    board = [list(r) for r in rows]
    events, ship = [], {}                                        # ship: square -> number of its ship (display only)
    st = dict(count=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, ship=dict(ship), count=st['count'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countBattleships(self, board: list[list[str]]) -> int:
            count = 0
            rec('start')
            for i in range(len(board)):
                for j in range(len(board[i])):
                    if board[i][j] == '.':
                        rec('water', at=(i, j))
                        continue
                    if i > 0 and board[i - 1][j] == 'X':
                        ship[i, j] = ship[i - 1, j]              # display only
                        rec('above', at=(i, j))
                        continue
                    if j > 0 and board[i][j - 1] == 'X':
                        ship[i, j] = ship[i, j - 1]              # display only
                        rec('left', at=(i, j))
                        continue
                    count += 1
                    st['count'] = ship[i, j] = count             # display only
                    rec('new', at=(i, j))
            try:                                                 # so the last step is tied to the return line
                return count
            finally:
                rec('done')

    assert Solution().countBattleships(board) == by_following(rows)
    return events


def words(e, rows, notes, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Go over the board from left to right, and from top to bottom. Each X belongs to a ship.",
                notes.get(k) or "We want to count each ship once, not each X.", KEY)
    if k == 'done':
        n = sum(r.count('X') for r in rows)
        return (f"That was the last square. There are {n} X's, but only {e['count']} of them are the front of a ship.",
                notes.get(k) or "We never marked a square, and the board is unchanged.", END)
    i, j = e['at']
    note = notes.get((i, j), '')
    if k == 'water':
        return f"({i},{j}) is water, so go on.", note, QUICK
    if k == 'new':
        if i == 0 and j == 0:
            why = "It's in the corner, so there's nothing above it and nothing to its left."
        elif i == 0:
            why = "Nothing is above the first row, and to its left, there's water."
        elif j == 0:
            why = "There's water above it, and nothing is to the left of the first column."
        else:
            why = "There's water above it, and water to its left."
        return f"({i},{j}) is an X. {why}", note or f"So a new ship starts here. That's number {e['count']}.", KEY
    where = 'above it' if k == 'above' else 'to its left'
    return (f"({i},{j}) is an X, but there's another X {where}. It's the same ship, so skip it.", note or
            (f"We counted this ship when we met its {'upper' if k == 'above' else 'left'} end." if first else ''), KEY if first or note else STEP)


def build(rows, subtitle, notes=None):
    m, n = len(rows), len(rows[0])
    sc = Scene('#419 Battleships in a Board: count the front of each ship', subtitle, width=860, height=320 + 66 * m, side_width=230)
    legend = [(ACTIVE, 'this square'), (style('good')[1], 'nothing in front'), (REJECT, 'X in front of it')]
    seen = set()
    for e in trace(rows):
        k, at = e['kind'], e.get('at')
        cells = [[{'water': True} if c == '.' else {'style': f"region{e['ship'][i, j] - 1}" if (i, j) in e['ship'] else 'plain', 'label': 'X'}
                  for j, c in enumerate(row)] for i, row in enumerate(rows)]
        rings, facts = [], []
        if at:
            i, j = at
            facts.append(('this square', 'water' if rows[i][j] == '.' else 'X', 'active'))
            if k != 'water':
                look = [('above', i - 1, j)] + ([('to the left', i, j - 1)] if k != 'above' else [])
                for name, a, b in look:
                    if a < 0 or b < 0:
                        facts.append((name, 'edge', 'good'))
                    else:
                        hit = rows[a][b] == 'X'
                        facts.append((name, 'X' if hit else 'water', 'bad' if hit else 'good'))
                        rings.append(((a, b), REJECT if hit else style('good')[1], 3))
            rings.append((at, ACTIVE, 5))
        cap, sub, hold = words(e, rows, notes or {}, seen)
        sc.frame(GridView(cells, outlines=rings, cell=54), cap, sub, hold, legend=legend, counters={'ships': e['count']},
                 side=MapView(facts, 'What we look at', headers=('where', 'what'), empty='(nothing yet)' if k == 'start' else '(done)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for rows, want in SAMPLES:
        assert by_following(rows) == only_above(rows) == eight_directions(rows) == want
    assert by_following(HARD_ACROSS) == 4 and only_above(HARD_ACROSS) == 7
    assert by_following(HARD_CORNERS) == 5 and eight_directions(HARD_CORNERS) == 3
    return [
        (build(HARD_ACROSS, 'Hard example: ships in both directions. Answer: 4.', NOTES_ACROSS),
         "Count each X with no X above it. That passes both of LeetCode's examples, because their only long ship runs down. "
         "Here, some ships run across, and each of their squares would count. You'd get 7. The right answer is 4."),
        (build(HARD_CORNERS, 'Hard example: three ships touch each other at the corners. Answer: 5.', NOTES_CORNERS),
         "Follow each ship in all eight directions. In LeetCode's examples, no ships touch, so that passes. Here, three ships touch at the corners, "
         "and you'd count them as one. You'd get 3. The right answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. X = a piece of a ship, slashed = water.')
    finish(sc, 419, "Watch (1,3) and (2,3). They're X's as well, but there's an X above them, so their ship has been counted already.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
