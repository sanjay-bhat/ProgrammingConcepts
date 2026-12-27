#!/usr/bin/env python3
"""#529 Minesweeper: spread out from the click with a queue, and stop at the numbers.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (['EEEEE', 'EEMEE', 'EEEEE', 'EEEEE'], (3, 0))            # LeetCode example 1
AFTER = ['B1E1B', 'B1M1B', 'B111B', 'BBBBB']
SAMPLES = [(MAIN, AFTER), ((AFTER, (1, 2)), ['B1E1B', 'B1X1B', 'B111B', 'BBBBB'])]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, square), or by the kind alone, and hold the frame.
# 1) Spreading in four directions only.
HARD_FOUR = (['EMEE', 'EEEE', 'EEEE', 'EEEM'], (3, 0))
NOTES_FOUR = {
    'start': "Keep an eye on the square in row 1, column 2.",
    ('spread', (2, 1)): "The square in row 1, column 2 is one of them. It touches this one only at the corner.",
    'done': "Spread in four directions only, and the square in row 1, column 2 would stay hidden.",
}
# 2) No lower limit, so that Python's index -1 looks at the other side of the board.
HARD_WRAP = (['EEEEM', 'EEEEE', 'EEEEE', 'MEEEE'], (1, 1))
NOTES_WRAP = {
    'start': "The two mines are far away from the top left corner. Or are they?",
    ('quiet', (0, 0)): "Forget the lower limit in Python, and row -1 is the last row, and column -1 the last column. You'd count two mines here.",
    'done': "Without the lower limits, the top left corner would show a 2, and there'd be no error at all.",
}
EIGHT = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]


def by_sweeps(board, click):
    """The slow, certain answer: go over the whole board until nothing changes any more."""
    b = [list(row) for row in board]
    m, n = len(b), len(b[0])
    if b[click[0]][click[1]] == 'M':
        b[click[0]][click[1]] = 'X'
        return [''.join(row) for row in b]

    def near(r, c):
        return [(r + x, c + y) for x, y in EIGHT if 0 <= r + x < m and 0 <= c + y < n]
    new, more = set(), {click}
    while more:
        for r, c in more:
            b[r][c] = str(sum(b[x][y] == 'M' for x, y in near(r, c))).replace('0', 'B')
        new |= more
        more = {(r, c) for r in range(m) for c in range(n) if b[r][c] == 'E' and any(q in new and b[q[0]][q[1]] == 'B' for q in near(r, c))}
    return [''.join(row) for row in b]


def first_attempt(board, click, spread=EIGHT, lower_limit=True):
    """Both first attempts: spread=four directions only, or no check that an index isn't below 0."""
    b = [list(row) for row in board]
    m, n = len(b), len(b[0])
    if b[click[0]][click[1]] == 'M':
        b[click[0]][click[1]] = 'X'
        return [''.join(row) for row in b]

    def ok(x, y):
        return x < m and y < n and (min(x, y) >= 0 or not lower_limit)
    waiting = deque([click])
    b[click[0]][click[1]] = 'B'
    while waiting:
        r, c = waiting.popleft()
        mines = sum(b[r + x][c + y] == 'M' for x, y in EIGHT if ok(r + x, c + y))
        if mines:
            b[r][c] = str(mines)
            continue
        for x, y in spread:
            if ok(r + x, c + y) and b[r + x][c + y] == 'E':
                b[r + x][c + y] = 'B'
                waiting.append(((r + x) % m, (c + y) % n))
    return [''.join(row) for row in b]


def four(board, click):
    return first_attempt(board, click, spread=[(0, 1), (1, 0), (0, -1), (-1, 0)])


def wraps(board, click):
    return first_attempt(board, click, lower_limit=False)


def trace(board, click):
    events = []
    grid = [list(row) for row in board]
    st = dict(waiting=[], here=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, board=[row[:] for row in grid], waiting=list(st['waiting']), here=st['here'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def updateBoard(self, board: list[list[str]], click: list[int]) -> list[list[str]]:
            rows, cols = len(board), len(board[0])
            r, c = click
            rec('start', click=(r, c))
            if board[r][c] == 'M':
                board[r][c] = 'X'
                return board
            board[r][c] = 'B'
            waiting = deque([(r, c)])
            st['waiting'] = waiting                              # display only
            rec('click', click=(r, c))
            while waiting:
                r, c = waiting.popleft()
                st['here'] = (r, c)                              # display only
                around = [(x, y) for x in range(max(r - 1, 0), min(r + 2, rows))
                          for y in range(max(c - 1, 0), min(c + 2, cols))]
                mines = sum(board[x][y] == 'M' for x, y in around)
                if mines > 0:
                    board[r][c] = str(mines)
                    rec('number', mines=mines)
                    continue
                new = []                                         # display only
                for x, y in around:
                    if board[x][y] == 'E':
                        board[x][y] = 'B'
                        waiting.append((x, y))
                        new.append((x, y))                       # display only
                rec('spread' if new else 'quiet', new=new)
            st['here'] = None                                    # display only
            try:                                                 # so the last step is tied to the return line
                return board
            finally:
                rec('done')

    got = Solution().updateBoard(grid, list(click))
    assert [''.join(row) for row in got] == by_sweeps(board, click)
    return events


def spot(q):
    return f'row {q[0]}, column {q[1]}'


def words(e, notes, seen):
    k, q = e['kind'], e['here']
    note = notes.get((k, q), notes.get(k, ''))
    if k == 'start':
        return f"We click on {spot(e['click'])}. It's no mine, so something will open.", note or "All the squares are still hidden. M is a mine, but the player can't see it.", KEY
    if k == 'click':
        return "The clicked square goes into the queue. We mark it with B right away.", "The mark says: this one is taken care of. It can't go in twice.", STEP
    if k == 'number':
        n = e['mines']
        return (f"The square in {spot(q)} touches {'one mine' if n == 1 else f'{n} mines'}. So it shows a {n}, and nothing spreads from here.",
                note or ("The numbers are the border of the open area." if k not in seen else ''), KEY if k not in seen or note else STEP)
    if k == 'spread':
        n = len(e['new'])
        return (f"There are no mines around {spot(q)}. It stays blank, and {'one hidden neighbor goes' if n == 1 else f'{n} hidden neighbors go'} into the queue.",
                note or ("All eight directions count, the corners too." if k not in seen else ''), KEY if k not in seen or note else STEP)
    if k == 'quiet':
        return f"There are no mines around {spot(q)} either. But all its neighbors are taken care of already.", note, KEY if note else STEP if k not in seen else QUICK * 1.8
    left = sum(row.count('E') for row in e['board'])
    tail = '' if not left else " One square stays hidden, because no blank square touches it." if left == 1 else f" The other {left} hidden squares stay, because no blank square touches them."
    return f"The queue is empty, so we're done.{tail}", note, END


def build(case, subtitle, notes=None):
    board, click = case
    sc = Scene('#529 Minesweeper: spread out with a queue', subtitle, width=860, height=650, side_width=300)
    legend = [(ACTIVE, 'looking here'), (style('window')[1], 'in the queue'), (style('good')[1], 'done'), (style('bad')[1], 'mine')]
    seen = set()
    for e in trace(board, click):
        cap, sub, hold = words(e, notes or {}, seen)
        seen.add(e['kind'])
        b, waiting = e['board'], e['waiting']
        cells = []
        for r, row in enumerate(b):
            line = []
            for c, v in enumerate(row):
                look = 'bad' if v in 'MX' else 'window' if (r, c) in waiting else 'plain' if v == 'E' else 'good'
                if (r, c) == e['here']:
                    look = 'active'
                line.append({'style': look, 'label': v})
            cells.append(line)
        rings = [(e['click'], ACTIVE, 4)] if e['kind'] in ('start', 'click') else []
        rows = [(f'{r}, {c}', 'new' if (r, c) in e.get('new', ()) else '', 'window') for r, c in waiting]
        room = 8
        side = MapView(rows[:room], 'Queue: next on top' if len(rows) <= room else f'Queue: {room} of {len(rows)}', headers=('row, column', ''))
        sc.frame(GridView(cells, outlines=rings, cell=64), cap, sub, hold, side=side, legend=legend,
                 counters={'in the queue': len(waiting)} if e['kind'] != 'start' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_sweeps(*case) == four(*case) == wraps(*case) == want
    assert by_sweeps(*HARD_FOUR)[1] == '111E' and four(*HARD_FOUR)[1] == '11EE'
    assert by_sweeps(*HARD_WRAP)[0] == 'BBB1M' and wraps(*HARD_WRAP)[0][0] == '2'
    return [
        (build(HARD_FOUR, 'Hard example: 4 × 4 squares, two mines, and a click at the bottom left.', NOTES_FOUR),
         "Spread from a blank square only up, down, left and right. That passes both of LeetCode's examples. "
         "Here, the square in row 1, column 2 touches a blank square only at the corner, and it would stay hidden."),
        (build(HARD_WRAP, 'Hard example: two mines in opposite corners, and a click in row 1, column 1.', NOTES_WRAP),
         "Check only that the row and the column aren't too large, and forget that they can go below 0. That passes both of LeetCode's examples in Python. "
         "Here, index -1 leads to the other side of the board, and the top left corner would show a 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: one mine, and a click at the bottom left')
    finish(sc, 529, "Watch the square above the mine. Only numbers are next to it, so it stays hidden.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
