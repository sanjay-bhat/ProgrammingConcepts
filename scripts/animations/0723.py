#!/usr/bin/env python3
"""#723 Candy Crush: mark every line of three with a minus sign, let the columns fall, repeat.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import copy
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

BOARD = [[1, 3, 5, 5, 2], [3, 4, 3, 3, 1], [3, 2, 4, 5, 2], [2, 4, 4, 5, 5], [1, 4, 4, 1, 1]]          # LeetCode example 2
WANT = [[1, 3, 0, 0, 0], [3, 4, 0, 5, 2], [3, 2, 0, 3, 1], [2, 4, 0, 5, 2], [1, 4, 3, 1, 1]]
LARGE = [[110, 5, 112, 113, 114], [210, 211, 5, 213, 214], [310, 311, 3, 313, 314], [410, 411, 412, 5, 414], [5, 1, 512, 3, 3],
         [610, 4, 1, 613, 614], [710, 1, 2, 713, 714], [810, 1, 2, 1, 1], [1, 1, 2, 2, 2], [4, 1, 4, 4, 1014]]         # LeetCode example 1
LARGE_WANT = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [110, 0, 0, 0, 114], [210, 0, 0, 0, 214], [310, 0, 0, 113, 314],
              [410, 0, 0, 213, 414], [610, 211, 112, 313, 614], [710, 311, 412, 613, 714], [810, 411, 512, 713, 1014]]

# Hard examples (interactive page only). Notes are keyed by (kind, round, row, column), replace the second
# caption line and hold the frame.
# 1) Crushing the rows at once, before looking at the columns (LeetCode's short example passes).
HARD_SHARE = [[3, 3, 2, 1, 4], [1, 3, 3, 3, 3], [4, 1, 3, 2, 4], [2, 2, 3, 1, 3], [1, 2, 1, 3, 1]]
NOTES_SHARE = {
    ('column', 1, 1, 2): "The top one is already marked, but it still counts as a 3. Had we crushed the row at once, this column would have only two.",
    'done': "Crush each row as soon as you find it, and two 3s would stay on the board.",
}
# 2) Overwriting "found something" with the result of the column check (both of LeetCode's examples pass).
HARD_FLAG = [[1, 2, 1, 2, 3], [2, 3, 1, 1, 1], [2, 3, 3, 1, 2], [3, 2, 2, 1, 4]]
NOTES_FLAG = {
    ('row', 2, 3, 1): "This round finds a row, but there'll be no column. One of them is enough to go on.",
    ('row', 3, 3, 0): "And here's the next one. We only see it because we didn't stop.",
    'done': "Let the column check overwrite what the row check found, and you'd stop with three 3s in the bottom row.",
}


def by_the_rules(board, rows_at_once=False, last_check_wins=False):
    """The definition with a set of positions, and the two first attempts as options."""
    b, rows, cols = copy.deepcopy(board), len(board), len(board[0])
    found = True
    while found:
        gone, found = set(), False
        for dr, dc in ((0, 1), (1, 0)):
            here = set()
            for r in range(rows - 2 * dr):
                for c in range(cols - 2 * dc):
                    line = [(r + i * dr, c + i * dc) for i in range(3)]
                    if b[r][c] and len({b[x][y] for x, y in line}) == 1:
                        here |= set(line)
            gone |= here
            found = bool(here) if last_check_wins else found or bool(here)
            for r, c in here if rows_at_once else ():
                b[r][c] = 0
        for r, c in gone:
            b[r][c] = 0
        for c in range(cols):
            left = [b[r][c] for r in range(rows) if b[r][c]]
            for r, x in enumerate([0] * (rows - len(left)) + left):
                b[r][c] = x
    return b


def trace(board):
    events, rounds = [], []

    def rec(kind, r=None, c=None):
        events.append(dict(kind=kind, r=r, c=c, board=copy.deepcopy(board), round=len(rounds), rounds=list(rounds)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def candyCrush(self, board: List[List[int]]) -> List[List[int]]:
            rows, cols = len(board), len(board[0])
            rec('start')
            stable = False

            while not stable:
                stable = True
                rounds.append(0)                                # display only
                rec('round')

                for r in range(rows):
                    for c in range(cols - 2):
                        v = abs(board[r][c])
                        if v and v == abs(board[r][c+1]) == abs(board[r][c+2]):
                            stable = False
                            board[r][c]   = -abs(board[r][c])
                            board[r][c+1] = -abs(board[r][c+1])
                            board[r][c+2] = -abs(board[r][c+2])
                            rounds[-1] = sum(x < 0 for row in board for x in row)      # display only
                            rec('row', r, c)

                for r in range(rows - 2):
                    for c in range(cols):
                        v = abs(board[r][c])
                        if v and v == abs(board[r+1][c]) == abs(board[r+2][c]):
                            stable = False
                            board[r][c]   = -abs(board[r][c])
                            board[r+1][c] = -abs(board[r+1][c])
                            board[r+2][c] = -abs(board[r+2][c])
                            rounds[-1] = sum(x < 0 for row in board for x in row)      # display only
                            rec('column', r, c)

                if not stable:
                    for c in range(cols):
                        marked = any(board[r][c] < 0 for r in range(rows))             # display only
                        write = rows - 1
                        for r in range(rows - 1, -1, -1):
                            if board[r][c] > 0:
                                board[write][c] = board[r][c]
                                write -= 1
                        for r in range(write, -1, -1):
                            board[r][c] = 0
                        if marked:
                            rec('drop', write, c)

            try:                                                # so the step is tied to the return line
                return board
            finally:
                rec('done')

    assert Solution().candyCrush(board) == by_the_rules(events[0]['board'])
    return events


NTH = ('first', 'second', 'third', 'fourth', 'fifth')


def listed(xs):
    xs = [f'the {x}' for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, before, notes):
    kind, r, c, b, turn = (e[x] for x in ('kind', 'r', 'c', 'board', 'round'))
    note = (notes or {}).get('done' if kind == 'done' else (kind, turn, r, c))
    if kind == 'start':
        return "Three or more equal candies in a line disappear. Then the ones above them fall.", "Mark first, crush later: a candy can be in two lines at once.", STEP
    if kind == 'round':
        if turn == 1:
            return "Round 1. Look for lines, first along the rows, then along the columns.", "Whatever has to go only gets a mark for now.", STEP
        return f"Round {turn}. Something has fallen, so look at the whole board again.", "Is there a new line of three somewhere, or was that all?", KEY if notes is None and e['rounds'][-2] else STEP
    if kind in ('row', 'column'):
        line = [(r, c + i) if kind == 'row' else (r + i, c) for i in range(3)]
        old = [before[x][y] < 0 for x, y in line]
        place = f"In the {NTH[r]} row" if kind == 'row' else f"In the {NTH[c]} column"
        v = abs(b[r][c])
        if old[0] and old[1] and not old[2]:
            first = f"{place}, the next three overlap with these. So the fourth {v} gets a mark as well."
        else:
            first = f"{place}, there are three {v}s. Mark them."
        return first, note or "A marked candy keeps its number, so other lines can still use it.", KEY if note else STEP
    if kind == 'drop':
        fell = [b[x][c] for x in range(len(b)) if b[x][c] and before[x][c] != b[x][c]]
        up = [before[x][c] for x in range(len(b)) if before[x][c] > 0 and any(before[y][c] < 0 for y in range(x + 1, len(b)))]
        assert bool(up) == bool(fell)
        what = f"{listed(up).capitalize()} {'falls' if len(up) == 1 else 'fall'} down." if up else "Nothing was above them, so nothing falls."
        return f"In the {NTH[c]} column, the marked ones disappear. {what}", note or "The places at the top stay empty.", STEP
    return f"Round {turn} finds nothing, so the board is finished.", note or "No new candies come in. A grey field is empty.", END


def build(board, subtitle, notes=None):
    rows, cols = len(board), len(board[0])
    sc = Scene('#723 Candy Crush', subtitle, side_width=220)
    legend = [(style('gold')[1], 'just found'), (ACTIVE, 'marked, has to go'), (style('good')[1], 'just fallen, or finished')]
    before = board
    for e in trace(copy.deepcopy(board)):
        kind, r, c, b = e['kind'], e['r'], e['c'], e['board']
        st = {(x, y): 'active' if b[x][y] < 0 else 'muted' if not b[x][y] else 'plain' for x in range(rows) for y in range(cols)}
        if kind in ('row', 'column'):
            st.update({(r, c + i) if kind == 'row' else (r + i, c): 'gold' for i in range(3)})
        elif kind == 'drop':
            st.update({(x, c): 'good' for x in range(rows) if b[x][c] and before[x][c] != b[x][c]})
        elif kind == 'done':
            st = {k: 'good' if v == 'plain' else v for k, v in st.items()}
        cap, sub, hold = words(e, before, notes)
        rounds = [(str(i + 1), n or 'none', 'good' if i + 1 == e['round'] and kind == 'done' else 'plain')
                  for i, n in enumerate(e['rounds'])]
        cells = [[{'style': st[x, y], 'label': str(abs(v)) if v else ''} for y, v in enumerate(row)] for x, row in enumerate(b)]
        sc.frame([GridView(cells, cell=52)], cap, sub, hold,
                 side=MapView(rounds, 'Candies marked', headers=('round', 'marked'), empty='(not started)'),
                 counters={'round': e['round']} if e['round'] else {}, legend=legend)
        before = b
    return sc


def hard():
    """Harder boards for the interactive page (scripts/motion_build.py)."""
    assert by_the_rules(BOARD) == by_the_rules(BOARD, rows_at_once=True) == by_the_rules(BOARD, last_check_wins=True) == WANT
    assert by_the_rules(LARGE) == by_the_rules(LARGE, last_check_wins=True) == LARGE_WANT
    assert by_the_rules(LARGE, rows_at_once=True) != LARGE_WANT          # LeetCode's long example does catch the first one
    assert by_the_rules(HARD_SHARE) == [[0, 0, 0, 0, 0], [3, 0, 0, 1, 4], [1, 3, 0, 2, 4], [4, 1, 0, 1, 3], [1, 2, 1, 3, 1]]
    assert by_the_rules(HARD_SHARE, rows_at_once=True) == [[3, 0, 0, 0, 0], [1, 3, 2, 1, 4], [4, 1, 3, 2, 4], [2, 2, 3, 1, 3], [1, 2, 1, 3, 1]]
    assert by_the_rules(HARD_FLAG) == [[0, 0, 0, 0, 0], [1, 0, 0, 0, 3], [2, 2, 0, 0, 2], [2, 3, 1, 0, 4]]
    assert by_the_rules(HARD_FLAG, last_check_wins=True) == [[1, 0, 0, 0, 0], [2, 2, 0, 0, 3], [2, 3, 1, 0, 2], [3, 3, 3, 0, 4]]
    return [
        (build(HARD_SHARE, 'Hard example: a row of four and a column of three share a candy.', NOTES_SHARE),
         "One 3 is in a row of four and in a column of three. If you crush the row before you look at the column, two 3s stay on the board. "
         "LeetCode's short example doesn't notice, only its long one does."),
        (build(HARD_FLAG, 'Hard example: the second round has a row, but no column.', NOTES_FLAG),
         "The second round finds a line in the rows and none in the columns. If the column check overwrites the flag, the game stops one "
         "round too early, with three 3s in the bottom row. Both of LeetCode's examples would still pass."),
    ]


def main():
    args = cli()
    sc = build(BOARD, 'Crush every line of three or more, let the rest fall, and repeat.')
    finish(sc, 723, "Watch the second round: the first crush puts three 5s in a line that weren't in one before.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
