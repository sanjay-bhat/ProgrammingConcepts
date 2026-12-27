#!/usr/bin/env python3
"""#909 Snakes and Ladders: list the squares roll by roll, and check where you end up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[-1] * 6, [-1] * 6, [-1] * 6, [-1, 35, -1, -1, 13, -1], [-1] * 6, [-1, 15, -1, -1, -1, -1]]   # LeetCode example 1
SAMPLES = [(MAIN, 4), ([[-1, -1], [-1, 3]], 1)]

# Hard examples (interactive page only). All the first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, square), or by the kind alone, and hold the frame.
# 1) Taking the direction from the row number in the board.
HARD_ODD = [[-1] * 5, [-1] * 5, [-1] * 5, [-1, 24, -1, 15, -1], [-1, -1, -1, -1, 2]]
NOTES_ODD = {
    'start': "Five rows. The bottom one has the number 4 in the board, so it's an even row. And it still runs to the right.",
    ('jump', 7): "Read the row the wrong way round, and you'd find the 24 here instead. You'd be at the end with 2 rolls.",
    ('jump', 9): "This is where the 24 really is: the second row from the bottom runs to the left.",
    'done': "Take the direction from the row number in the board, and you'd say 2. That only works if the board has an even number of rows.",
}
# 2) Skipping the square on the die because somebody stood there. Riding on is wrong here as well.
HARD_SKIP = [[-1] * 4, [-1] * 4, [16, -1, 2, -1], [-1, -1, -1, 8]]
NOTES_SKIP = {
    'start': "The ladder on 4 ends on 8, and that's where another ladder starts.",
    ('jump', 4): "We stay on 8. One ladder per roll. Ride on to 16, and you'd say 1.",
    ('known', 6): "This snake brings nothing. We'd have been on 2 with the same roll.",
    ('jump', 8): "We've stood on 8 before, but we came by ladder, and didn't use the one that starts here. Now the die shows 8.",
    'done': "Skip the 8 because it's been visited, and you'd miss that ladder and say 3.",
}


def by_path(board):
    """The slow, certain answer: walk the winding path to number the squares, then follow all places roll by roll."""
    n, step = len(board), 1
    r, c, at = n - 1, 0, {}
    for k in range(1, n * n + 1):
        at[k] = board[r][c]
        if 0 <= c + step < n:
            c += step
        else:
            r, step = r - 1, -step
    here = {1}
    for k in range(n * n + 1):
        if n * n in here:
            return k
        here = {x if at[x] == -1 else at[x] for s in here for x in range(s + 1, min(s + 6, n * n) + 1)}
    return -1


def attempt(board, top=False, skip=False, ride_on=False):
    """The first attempts. top: direction from the board's own row number. skip: leave out the
    square on the die if it's been visited. ride_on: follow snakes and ladders until they stop."""
    n = len(board)

    def jump(x):
        row, col = divmod(x - 1, n)
        r = n - 1 - row
        return board[r][col if (r % 2 == 1 if top else row % 2 == 0) else n - 1 - col]

    rolls, queue = {1: 0}, deque([1])
    while queue:
        s = queue.popleft()
        for x in range(s + 1, min(s + 6, n * n) + 1):
            if skip and x in rolls:
                continue
            end, rides = x, 0
            while jump(end) != -1 and rides < (99 if ride_on else 1):
                end, rides = jump(end), rides + 1
            if end not in rolls:
                rolls[end] = rolls[s] + 1
                queue.append(end)
    return rolls.get(n * n, -1)


def trace(board):
    events = []
    st = dict(rolls=[], queue=(), square=1)

    def rec(kind, **kw):
        events.append(dict(kind=kind, rolls=list(st['rolls']), queue=list(st['queue']), square=st['square'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def snakesAndLadders(self, board: list[list[int]]) -> int:
            n = len(board)

            def landing(square):
                row, col = divmod(square - 1, n)
                if row % 2 == 1:
                    col = n - 1 - col
                jump = board[n - 1 - row][col]
                return square if jump == -1 else jump

            rolls = [-1] * (n * n + 1)
            rolls[1] = 0
            queue = deque([1])
            st.update(rolls=rolls, queue=queue)                  # display only
            rec('start')
            while queue:
                square = queue.popleft()
                st['square'] = square                            # display only
                new, hit = [], False                             # display only
                for nxt in range(square + 1, min(square + 6, n * n) + 1):
                    end = landing(nxt)
                    if rolls[end] != -1:
                        if end != nxt:                           # display only
                            rec('known', die=nxt, end=end)
                        continue
                    rolls[end] = rolls[square] + 1
                    if end == n * n:
                        try:                                     # so the last step is tied to the return line
                            return rolls[end]
                        finally:
                            rec('done', die=nxt, end=end, answer=rolls[end])
                    queue.append(end)
                    if end != nxt:                               # display only
                        rec('jump', die=nxt, end=end)
                        hit = True                               # display only
                    else:                                        # display only
                        new.append(nxt)
                rec('turn' if new else 'nothing', new=new, hit=hit)
            try:                                                 # so the last step is tied to the return line
                return -1
            finally:
                rec('empty')

    assert Solution().snakesAndLadders(board) == by_path(board)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def count(k):
    return '1 roll' if k == 1 else f'{k} rolls'


def words(e, n, note, seen):
    kind, s = e['kind'], e['square']
    first = kind not in seen
    if kind == 'start':
        return "We stand on square 1, after 0 rolls. It's the only square in the queue.", note or "Below some numbers, an arrow shows where the snake or ladder goes.", KEY
    if kind == 'jump':
        up = e['end'] > e['die']
        k = e['rolls'][e['end']]
        return (f"From {s}, a {e['die'] - s} takes us to {e['die']}. There's a {'ladder' if up else 'snake'} to {e['end']}. That's {count(k)}.",
                note or ("Going back can be useful, too. This isn't about the largest number, it's about the fewest rolls." if not up else "We end up on the new square, and only that one goes into the queue."), KEY)
    if kind == 'known':
        return f"From {s}, a {e['die'] - s} takes us to {e['die']}, and from there to {e['end']}. We've been there already.", note, KEY if note else STEP
    if kind == 'turn':
        k = e['rolls'][e['new'][0]]
        return (f"From {s}, we get to {listed(e['new'])}. {'That is' if len(e['new']) == 1 else 'Those are'} new, with {count(k)}.",
                note or ("Each of them gets its own turn later, in the order in which they joined the queue." if first else ''), KEY if note or first else STEP)
    if kind == 'nothing':
        if e['hit']:
            return f"The other rolls from {s} bring nothing new.", note, 0.8
        return f"From {s}, there's nothing new. We've been to all of these squares with as few rolls, or fewer.", note, STEP if first else 0.8
    if kind == 'done':
        return f"From {s}, a {e['die'] - s} takes us to {e['die']}{', and the ladder there goes to ' + str(e['end']) if e['end'] != e['die'] else ''}. That's the last square, so the answer is {e['answer']}.", note or "The squares come up in the order of their rolls, so there can't be a faster way.", END
    return "The queue is empty, and the last square never came up. The answer is -1.", note, END


def build(board, subtitle, notes=None, cell=60):
    n = len(board)
    sc = Scene('#909 Snakes and Ladders: roll by roll', subtitle, height=(cell + 8) * n + 312, side_width=230)
    notes, seen = notes or {}, set()
    at = {k: (n - 1 - (k - 1) // n, (k - 1) % n if (k - 1) // n % 2 == 0 else n - 1 - (k - 1) % n) for k in range(1, n * n + 1)}
    legend = [(ACTIVE, 'this turn'), (REJECT, 'where we end up'), (style('region1')[1], 'colour = number of rolls')]
    for e in trace(board):
        kind, rolls = e['kind'], e['rolls']
        note = notes.get(kind) or notes.get((kind, e.get('die', e['square'])), '')
        cells = [[None] * n for _ in range(n)]
        for k, (r, c) in at.items():
            cells[r][c] = {'style': 'plain' if rolls[k] < 0 else f'region{rolls[k]}', 'label': str(k), 'sub': f'→ {board[r][c]}' if board[r][c] != -1 else ''}
        rings = [(at[e['square']], ACTIVE, 5)]
        if 'die' in e:
            rings += [(at[e['die']], ACTIVE, 3), (at[e['end']], REJECT, 5)]
        rings += [(at[x], REJECT, 3) for x in e.get('new', ())]
        items = [(f"{x}: {count(rolls[x])}", f'region{rolls[x]}') for x in e['queue']]
        room = max(3, ((cell + 8) * n - 60) // 38)
        if len(items) > room:
            items = items[:room - 1] + [(f'… {len(items) - room + 1} more', 'muted')]
        cap, sub, hold = words(e, n, note, seen)
        seen.add(kind)
        sc.frame(GridView(cells, outlines=rings, bridges=False, indices=False, cell=cell), cap, sub, hold, legend=legend,
                 counters={'roll': 0 if kind == 'start' else rolls[e['square']] + 1}, side=StackView(items[::-1], 'Queue', note='front on top', empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for board, want in SAMPLES:                                  # the first attempts pass LeetCode's examples
        assert by_path(board) == attempt(board, top=True) == attempt(board, skip=True) == attempt(board, ride_on=True) == want
    assert by_path(HARD_ODD) == 3 and attempt(HARD_ODD, top=True) == 2
    assert by_path(HARD_SKIP) == 2 and attempt(HARD_SKIP, skip=True) == 3 and attempt(HARD_SKIP, ride_on=True) == 1
    return [
        (build(HARD_ODD, 'Hard example: a 5 by 5 board. Answer: 3.', NOTES_ODD),
         "Take a row's direction from its number in the board: odd rows run to the right. That passes both of LeetCode's examples, because their boards have "
         "an even side. This one has 5 rows, so you'd find the best ladder on the wrong square and return 2. The answer is 3."),
        (build(HARD_SKIP, 'Hard example: a ladder ends where another one starts. Answer: 2.', NOTES_SKIP),
         "Skip every square you've been on before, as soon as the die shows it. That passes both of LeetCode's examples. Here, you've climbed to square 8, so you'd skip it "
         "later, although a ladder starts there. You'd return 3. And if you rode both ladders at once, you'd return 1. The answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode example 1: a 6 by 6 board with ladders from 2 and 14, and a snake from 17")
    finish(sc, 909, "Watch the snake on 17. It takes you back to 13, and that's what brings you to the ladder on 14.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
