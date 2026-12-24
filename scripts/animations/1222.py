#!/usr/bin/env python3
"""#1222 Queens That Can Attack the King: look out from the king, and stop at the first queen.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[0, 0], [1, 1], [2, 2], [3, 4], [3, 5], [4, 4], [4, 5]], [3, 3])     # LeetCode example 2
SAMPLES = [(([[0, 1], [1, 0], [4, 0], [0, 4], [3, 3], [2, 4]], [0, 0]), [[0, 1], [1, 0], [3, 3]]),
           (MAIN, [[2, 2], [3, 4], [4, 4]])]
NAMES = {(-1, -1): 'up-left', (-1, 0): 'up', (-1, 1): 'up-right', (0, -1): 'left',
         (0, 1): 'right', (1, -1): 'down-left', (1, 0): 'down', (1, 1): 'down-right'}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the kind of step, or by the square, and hold the frame.
# 1) Only the diagonal on which row - column stays the same.
HARD_DIAGONAL = ([[1, 0], [1, 6], [0, 7], [2, 4], [6, 1], [4, 7]], [4, 3])
NOTES_DIAGONAL = {
    'start': 'Two of the queens stand on the diagonal that runs from the bottom left to the top right.',
    (1, 6): "Row minus column is 1 for the king, and minus 5 for her. A test for equal differences doesn't find her.",
    (6, 1): 'The same diagonal, on the other side. What stays the same here is row plus column: it is 7 on every square.',
    'done': "Test only for equal differences, and you'd return just (1,0) and (4,7).",
}
# 2) Six steps instead of seven.
HARD_CORNER = ([[0, 0], [7, 0], [6, 7], [7, 7], [5, 3]], [0, 7])
NOTES_CORNER = {
    'start': 'The king is in the corner. How many steps is it to the opposite one?',
    (0, 0): "That was the seventh step. A loop over range(1, 7) would've stopped one square short of her.",
    (7, 0): 'Seven steps again. Nothing on this board is further away than that.',
    'done': "With only six steps per direction, you'd return just (6,7).",
}


def by_asking(board):
    """The slow, certain answer: ask each queen whether she's in line, and whether anybody is in between."""
    queens, (kr, kc) = {tuple(q) for q in board[0]}, board[1]
    out = []
    for r, c in queens:
        a, b = kr - r, kc - c
        if a == 0 or b == 0 or abs(a) == abs(b):
            far = max(abs(a), abs(b))
            if not any((r + a // far * k, c + b // far * k) in queens for k in range(1, far)):
                out.append([r, c])
    return sorted(out)


def first_attempt(board, steps=(1, 8), both_diagonals=True):
    """Walks out from the king, but in fewer directions or not far enough."""
    queens, (kr, kc) = {tuple(q) for q in board[0]}, board[1]
    out = []
    for dr, dc in NAMES:
        if both_diagonals or dr + dc != 0:
            for k in range(*steps):
                if (kr + dr * k, kc + dc * k) in queens:
                    out.append([kr + dr * k, kc + dc * k])
                    break
    return sorted(out)


def trace(queens, king):
    events = []
    found, looks, path = [], {}, []

    def rec(kind, **kw):
        events.append(dict(kind=kind, found=[tuple(x) for x in found], looks=dict(looks), path=list(path), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def queensAttacktheKing(self, queens, king):
            nonlocal found                                       # display only
            queen_set = {(q[0], q[1]) for q in queens}
            result = []
            found = result                                       # display only
            rec('start')
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == dc == 0:
                        continue
                    r, c = king[0] + dr, king[1] + dc
                    path.clear()                                 # display only
                    if not (0 <= r < 8 and 0 <= c < 8):          # display only
                        looks[dr, dc] = 'nobody'
                        rec('edge', d=(dr, dc), at=(r - dr, c - dc), far=0)
                    while 0 <= r < 8 and 0 <= c < 8:
                        path.append((r, c))                      # display only
                        if (r, c) in queen_set:
                            result.append([r, c])
                            looks[dr, dc] = f'({r},{c})'         # display only
                            rec('hit', d=(dr, dc), at=(r, c), far=len(path))
                            break
                        rec('empty', d=(dr, dc), at=(r, c), far=len(path))
                        r += dr
                        c += dc
                        if not (0 <= r < 8 and 0 <= c < 8):      # display only
                            looks[dr, dc] = 'nobody'
                            rec('edge', d=(dr, dc), at=(r - dr, c - dc), far=len(path))
            path.clear()                                         # display only
            try:                                                 # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert sorted(Solution().queensAttacktheKing(queens, king)) == by_asking((queens, king))
    return events


def spoken(squares):
    parts = [f'({r},{c})' for r, c in squares]
    return ' and '.join([', '.join(parts[:-1]), parts[-1]] if len(parts) > 1 else parts)


def words(e, queens, king, note):
    k = e['kind']
    if k == 'start':
        return (f'The king is at ({king[0]},{king[1]}). We look out from his square in all 8 directions.',
                note or "If a queen can reach him, he can see her. So we don't have to ask the queens.", KEY)
    if k == 'done':
        n = len(e['found'])
        return f"All 8 directions are done. {n} queens attack him: {spoken(e['found'])}.", note, END
    (dr, dc), (r, c) = e['d'], e['at']
    name = NAMES[dr, dc].replace('-', ' and ')
    if k == 'empty':
        return f"Looking {name}: ({r},{c}) is empty. Go on.", note, KEY if note else QUICK
    if k == 'edge':
        if e['far'] == 0:
            return f'Looking {name}: the board ends right here. Nobody can come from there.', note, 0.8
        return f'Looking {name}: the board ends after ({r},{c}). Nobody attacks from this side.', note, 1.0
    hidden = []
    a, b = r + dr, c + dc
    while 0 <= a < 8 and 0 <= b < 8:
        if [a, b] in queens:
            hidden.append((a, b))
        a, b = a + dr, b + dc
    sub = ''
    if hidden:
        sub = f"The {'queen' if len(hidden) == 1 else 'queens'} at {spoken(hidden)} {'is' if len(hidden) == 1 else 'are'} behind her, and can't get through."
    return f'Looking {name}: a queen at ({r},{c}). She attacks, and we stop here.', note or sub, KEY if note or hidden else STEP


def build(board, subtitle, notes=None):
    queens, king = board
    sc = Scene('#1222 Queens That Can Attack the King', subtitle, side_width=290)
    legend = [(style('good')[1], 'attacks the king'), (style('window')[1], 'squares he looks across'), (style('gold')[1], 'other queens')]
    for e in trace(queens, king):
        k = e['kind']
        note = (notes or {}).get(e['at'] if k == 'hit' else k, '')
        cap, sub, hold = words(e, queens, king, note)
        cells = [[{'style': 'plain'} for _ in range(8)] for _ in range(8)]
        for r, c in queens:
            cells[r][c] = {'style': 'gold', 'label': 'Q'}
        for r, c in e['path']:
            cells[r][c]['style'] = 'window'
        for r, c in e['found']:
            cells[r][c]['style'] = 'good'
        cells[king[0]][king[1]] = {'style': 'active', 'label': 'K'}
        rings = [(e['at'], CURSOR, 4)] if k in ('empty', 'hit') else []
        rows = []
        for d, name in NAMES.items():
            seen = e['looks'].get(d, '…' if e.get('d') == d else '')
            st = 'active' if e.get('d') == d and k == 'empty' else 'good' if seen.startswith('(') else 'muted' if seen == 'nobody' else None
            rows.append((name, seen, *([st] if st else [])))
        sc.frame([GridView(cells, outlines=rings, bridges=False)], cap, sub, hold,
                 side=MapView(rows, 'What he sees', headers=('direction', 'first queen')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for board, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_asking(board) == want
        assert first_attempt(board, both_diagonals=False) == want
        assert first_attempt(board, steps=(1, 7)) == want
    assert by_asking(HARD_DIAGONAL) == [[1, 0], [1, 6], [4, 7], [6, 1]]
    assert first_attempt(HARD_DIAGONAL, both_diagonals=False) == [[1, 0], [4, 7]]
    assert by_asking(HARD_CORNER) == [[0, 0], [6, 7], [7, 0]]
    assert first_attempt(HARD_CORNER, steps=(1, 7)) == [[6, 7]]
    return [
        (build(HARD_DIAGONAL, 'Hard example: attackers on both kinds of diagonals. Answer: (1,0), (1,6), (4,7), (6,1).', NOTES_DIAGONAL),
         "Two squares are on the same diagonal if row minus column is equal. That's true, but only for one of the two diagonals, and in both of LeetCode's examples, "
         "all the diagonal attackers happen to be on that one. Here you'd miss (1,6) and (6,1), and find 2 queens instead of 4."),
        (build(HARD_CORNER, 'Hard example: the king in one corner, queens in the others. Answer: (0,0), (6,7), (7,0).', NOTES_CORNER),
         "Walk with a counter, for k in range(1, 7), because the board goes from 0 to 7. That's only 6 steps, and it passes both of LeetCode's examples. "
         "From corner to corner, it takes 7. Here you'd stop one square too early twice, and find 1 queen instead of 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: king = [3,3], 7 queens. K = king, Q = queen.')
    finish(sc, 1222, "Watch the very first direction: he meets the queen at (2,2), and never even looks at the two behind her.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
