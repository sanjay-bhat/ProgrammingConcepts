#!/usr/bin/env python3
"""#1301 Number of Paths with Max Score: for every cell, the best score and the number of ways to get it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ["E12", "1X1", "21S"]                                     # LeetCode example 2
SAMPLES = [(["E23", "2X2", "12S"], [7, 1]), (MAIN, [4, 2]), (["E11", "XXX", "11S"], [0, 0])]

# Hard examples (interactive page only). The first attempts below pass all three of LeetCode's examples.
# Notes are keyed by (kind, row, column) or by 'start' / 'done', and hold the frame.
# 1) Letting the digits of unreachable cells count.
HARD_ISLAND = ["E11", "9X1", "9XS"]
NOTES_ISLAND = {
    'start': "The two 9s look tempting. But can we ever get there?",
    ('cut off', 2, 0): "Its score isn't 9, and it isn't 0. It has no score at all, and that's what the -1 says.",
    ('cell', 0, 0): "Both 9s are ignored, because of the -1. With a score of 0 plus 9 plus 9, they'd have won.",
    'done': "Give unreachable cells a score of 0, and E gets 18 points with 0 ways. You'd return 0 and 0.",
}
# 2) Forgetting that a diagonal step is allowed.
HARD_DIAGONAL = ["E241", "4X22", "X941", "343S"]
NOTES_DIAGONAL = {
    ('cell', 2, 1): "There's a wall above the 9, and a wall to its left. So how do we ever get out of here?",
    ('cell', 1, 0): "Right and below are walls. But the 9 is one step away diagonally, and that's allowed.",
    'done': "Without the diagonal step, the 9 is a dead end. You'd return 15 with 1 way.",
}


def by_all_paths(board):
    """The slow, certain answer: walk every path."""
    found = []

    def walk(r, c, score):
        if (r, c) == (0, 0):
            found.append(score)
            return
        for a, b in ((r - 1, c), (r, c - 1), (r - 1, c - 1)):
            if a >= 0 and b >= 0 and board[a][b] != 'X':
                walk(a, b, score + (0 if board[a][b] == 'E' else int(board[a][b])))
    walk(len(board) - 1, len(board) - 1, 0)
    return [max(found), found.count(max(found)) % (10 ** 9 + 7)] if found else [0, 0]


def first_attempt(board, unreachable=-1, steps=((0, 1), (1, 0), (1, 1))):
    """The same table, but with a score of 0 for unreachable cells, or without the diagonal step."""
    n = len(board)
    score = [[unreachable] * (n + 1) for _ in range(n + 1)]
    ways = [[0] * (n + 1) for _ in range(n + 1)]
    score[n - 1][n - 1], ways[n - 1][n - 1] = 0, 1
    for r in reversed(range(n)):
        for c in reversed(range(n)):
            best = max(score[r + a][c + b] for a, b in steps)
            if board[r][c] not in 'XS' and best >= 0:
                score[r][c] = best + (0 if board[r][c] == 'E' else int(board[r][c]))
                ways[r][c] = sum(ways[r + a][c + b] for a, b in steps if score[r + a][c + b] == best)
    return [score[0][0], ways[0][0]] if ways[0][0] else [0, 0]


def trace(board):
    events = []

    def rec(kind, r=None, c=None, **kw):
        events.append(dict(kind=kind, r=r, c=c, score=[x[:] for x in st['score']], count=[x[:] for x in st['count']], done=set(seen), **kw))
    st, seen = {}, set()

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def pathsWithMaxScore(self, board: list[str]) -> list[int]:
            MOD = 10**9 + 7
            n = len(board)
            score = [[-1] * (n + 1) for _ in range(n + 1)]
            count = [[0] * (n + 1) for _ in range(n + 1)]
            score[n-1][n-1] = 0
            count[n-1][n-1] = 1
            st.update(score=score, count=count)                  # display only
            seen.add((n - 1, n - 1))                             # display only
            rec('start')

            for r in range(n - 1, -1, -1):
                for c in range(n - 1, -1, -1):
                    seen.add((r, c))                             # display only
                    if board[r][c] == 'X' or board[r][c] == 'S':
                        if board[r][c] == 'X':                   # display only
                            rec('wall', r, c)
                        continue
                    best = max(score[r][c+1], score[r+1][c], score[r+1][c+1])
                    if best == -1:
                        rec('cut off', r, c)
                        continue
                    paths = 0
                    for nr, nc in ((r, c + 1), (r + 1, c), (r + 1, c + 1)):
                        if score[nr][nc] == best:
                            paths += count[nr][nc]
                    digit = 0 if board[r][c] == 'E' else int(board[r][c])
                    score[r][c] = best + digit
                    count[r][c] = paths % MOD
                    rec('cell', r, c, best=best, digit=digit)

            if score[0][0] == -1:
                rec('none')
                return [0, 0]
            try:                                                 # so the step is tied to the return line
                return [score[0][0], count[0][0]]
            finally:
                rec('done')

    got = Solution().pathsWithMaxScore(board)
    assert got == by_all_paths(board)
    return events


NAMES = {(0, 1): 'on the right', (1, 0): 'below', (1, 1): 'on the diagonal'}


def words(e, board, notes, seen):
    k, r, c, S, N = e['kind'], e['r'], e['c'], e['score'], e['count']
    note = (notes or {}).get(k if r is None else (k, r, c), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Go from S to E: up, left, or diagonally up and left. Collect as many points as possible.",
                note or "For each cell, we'll note the best score, and in how many ways we can get it. For S, that's 0 points and 1 way.", KEY if note else 3.4)
    if k == 'wall':
        return f"Row {r}, column {c} is a wall. Nobody gets here, so its score stays at -1.", note, 1.4 if first else 1.0
    if k == 'cut off':
        return f"Row {r}, column {c}: no way leads here, neither from the right, nor from below, nor diagonally.", note, KEY if note else 2.0
    if k == 'none':
        return "No way leads to E, so the answer is 0 and 0.", note, END
    if k == 'done':
        return f"The best score is {S[0][0]}, and there {'is 1 way' if N[0][0] == 1 else f'are {N[0][0]} ways'} to get it.", note or "One pass over the board, and nobody ever had to walk a whole path.", END
    open_ = [(a, b) for a, b in NAMES if S[r + a][c + b] >= 0]
    win = [(a, b) for a, b in open_ if S[r + a][c + b] == e['best']]
    what = 'E' if board[r][c] == 'E' else f"The {board[r][c]} in row {r}, column {c}"
    ways = lambda x: '1 way' if x == 1 else f'{x} ways'
    if len(win) > 1:
        both = ' and '.join(NAMES[x] for x in win)
        return (f"{what}: the cells {both} both have {e['best']} points.",
                note or f"A tie, so the ways add up: {' plus '.join(str(N[r + a][c + b]) for a, b in win)} is {N[r][c]}." + ('' if first else ''), KEY)
    src = NAMES[win[0]]
    plus = f"It has {e['best']}, and E itself adds nothing." if board[r][c] == 'E' else f"{e['best']} plus {e['digit']} is {S[r][c]}."
    if len(open_) == 1:
        head = f"{what}: only the cell {src} can be reached. {plus}"
    else:
        head = f"{what}: the best score is {src}, with {e['best']}. {'E itself adds nothing.' if board[r][c] == 'E' else plus}"
    lose = len(open_) > 1
    return head, note or (f"Only the ways of the winner count, so it's {ways(N[r][c])}." if lose and 'lose' not in seen and not seen.add('lose') else ''), KEY if note else 2.4 if lose else 1.7


class Column(View):
    """Views stacked top to bottom."""

    def __init__(self, items, gap=16):
        self.items, self.gap = items, gap

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y, room = y0, (y1 - y0 - self.gap * (len(self.items) - 1)) / len(self.items)
        for v in self.items:
            v.draw(p, (x0, y, x1, y + room))
            y += v.used + self.gap
        self.used = y - y0 - self.gap


def on_best_path(board, S):
    """All cells that lie on a best path from E back to S."""
    todo, got = [(0, 0)], set()
    while todo:
        r, c = todo.pop()
        if (r, c) in got:
            continue
        got.add((r, c))
        near = [(r + a, c + b) for a, b in NAMES if S[r + a][c + b] >= 0]
        todo += [x for x in near if S[x[0]][x[1]] == max(S[a][b] for a, b in near)] if board[r][c] != 'S' else []
    return got


def build(board, subtitle, notes=None):
    n = len(board)
    sc = Scene('#1301 Number of Paths with Max Score: score and count', subtitle, side_width=250)
    legend = [(ACTIVE, 'we are here'), (style('good')[1], 'best score around'), (style('region3')[1], 'reachable, but worse')]
    seen = set()
    for e in trace(board):
        k, r, c, S, N = e['kind'], e['r'], e['c'], e['score'], e['count']
        cells = [[{'water': True} if ch == 'X' else {'style': 'plain', 'label': ch} for ch in row] for row in board]
        st, rings = {}, []
        for a, b in e['done']:
            if S[a][b] >= 0:
                cells[a][b]['style'] = 'window'
        if r is not None:
            if k == 'wall':
                rings.append(((r, c), CURSOR, 4))
            else:
                cells[r][c]['style'] = 'active'
            st[r, c] = 'active'
        if k == 'cell':
            for a, b in NAMES:
                if S[r + a][c + b] >= 0:
                    cells[r + a][c + b]['style'] = st[r + a, c + b] = 'good' if S[r + a][c + b] == e['best'] else 'region3'
        if k == 'done':
            for a, b in on_best_path(board, S):
                cells[a][b]['style'] = 'good'
            st[0, 0] = 'good'
        show = lambda T: [[T[a][b] if (a, b) in e['done'] else None for b in range(n)] for a in range(n)]
        side = Column([TableView(show(S), styles=st, title='Best score'), TableView(show(N), styles=st, title='Number of ways')])
        cap, sub, hold = words(e, board, notes, seen)
        sc.frame([GridView(cells, outlines=rings, bridges=False)], cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    straight = ((0, 1), (1, 0))
    for b, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_all_paths(b) == first_attempt(b) == first_attempt(b, unreachable=0) == first_attempt(b, steps=straight) == want
    assert by_all_paths(HARD_ISLAND) == [3, 1] and first_attempt(HARD_ISLAND, unreachable=0) == [0, 0]
    assert by_all_paths(HARD_DIAGONAL) == [20, 2] and first_attempt(HARD_DIAGONAL, steps=straight) == [15, 1]
    return [
        (build(HARD_ISLAND, 'Hard example: board = ["E11","9X1","9XS"]. Answer: [3,1].', NOTES_ISLAND),
         "Start every cell with a score of 0, and check at the end if there's a way. That passes all three of LeetCode's examples. Here, two 9s are cut off from S, but their "
         "18 points still win against the real path. Nobody can get there, so you'd have 0 ways and return [0,0]. The right answer is [3,1]."),
        (build(HARD_DIAGONAL, 'Hard example: board = ["E241","4X22","X941","343S"]. Answer: [20,2].', NOTES_DIAGONAL),
         "In LeetCode's examples, the diagonal step is never needed. Leave it out, and all three pass. Here, the 9 has walls above and to the left, so the diagonal is the only "
         "way out. Without it, you'd return [15,1], not [20,2]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: board = ["E12","1X1","21S"]')
    finish(sc, 1301, "Watch the last cell, E. Two neighbors have the same best score, so their ways add up.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
