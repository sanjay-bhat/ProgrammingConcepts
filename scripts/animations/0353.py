#!/usr/bin/env python3
"""#353 Design Snake Game: a queue and a set with the squares of the snake.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The snake on the picture is read from the live queue.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, 2, [[1, 2], [0, 1]], 'RDRULU')                        # LeetCode's only example
MAIN_ANSWER = [0, 0, 1, 1, 2, -1]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (number of the move, kind of step), or by the kind alone, and hold the frame.
# 1) Looking for a crash before the tail has moved.
HARD_CIRCLE = (2, 2, [[0, 1], [1, 1], [1, 0]], 'RDLURD')
NOTES_CIRCLE = {
    (4, 'aim'): "The tail is on that square right now. If you looked for a crash here, the game would be over.",
    (4, 'tail'): "Head and tail move at the same time. So the tail has to be gone before we look.",
    (4, 'step'): "The snake fills the whole screen, and it can still go round and round.",
    'done': "If you check first and move the tail later, the fourth move returns -1 instead of 3.",
}
# 2) Never looking for a crash with the body.
HARD_BODY = (4, 3, [[0, 1], [0, 2], [0, 3], [1, 3]], 'RRRDLU')
NOTES_BODY = {
    (4, 'step'): "The snake has five squares now. That's the shortest one that can run into itself.",
    (5, 'step'): "The snake has turned back under itself. Look at the square above its head.",
    (6, 'tail'): "One square is free now, but it isn't the one that the head wants.",
    (6, 'crash'): "LeetCode's example ends at a wall. So if you forget this check, you won't notice there.",
}
STEPS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
WAY = {'U': 'up', 'D': 'down', 'L': 'to the left', 'R': 'to the right'}


def by_path(problem, check_first=False, check_body=True):
    """The slow, certain answer: remember where the head has been. The snake is the end of that path.
    check_first and check_body turn it into the two first attempts."""
    width, height, food, moves = problem
    path, score, out = [(0, 0)], 0, []
    for m in moves:
        new = (path[-1][0] + STEPS[m][0], path[-1][1] + STEPS[m][1])
        eats = score < len(food) and tuple(food[score]) == new
        length = score + 1
        blocked = path[-length:] if check_first or eats else path[-length:][1:]
        if not (0 <= new[0] < height and 0 <= new[1] < width) or (check_body and new in blocked):
            return out + [-1]
        path.append(new)
        score += eats
        out.append(score)
    return out


def trace(problem):
    width, height, food, moves = problem
    events = []
    st = dict(number=0, calls=[])

    def rec(kind, game, **kw):
        events.append(dict(kind=kind, snake=list(game.snake), body=set(game.body), score=game.score, number=st['number'],
                           calls=[tuple(c) for c in st['calls']], **kw))

    # ---- the notebook's class, with rec() calls added ----
    class SnakeGame:
        def __init__(self, width: int, height: int, food):
            self.width = width
            self.height = height
            self.food = food
            self.score = 0
            self.snake = deque([(0, 0)])
            self.body = {(0, 0)}
            rec('start', self)

        def move(self, direction: str) -> int:
            row, col = self.snake[-1]
            if direction == 'U':
                row -= 1
            elif direction == 'D':
                row += 1
            elif direction == 'L':
                col -= 1
            else:
                col += 1
            rec('aim', self, to=(row, col))
            if not (0 <= row < self.height and 0 <= col < self.width):
                st['calls'][-1][1] = -1                             # display only
                rec('wall', self, to=(row, col))
                return -1
            if self.score < len(self.food) and self.food[self.score] == [row, col]:
                self.score += 1
                rec('eat', self, to=(row, col))
            else:
                gone = self.snake[0]                                # display only
                self.body.remove(self.snake.popleft())
                rec('tail', self, to=(row, col), gone=gone)
            if (row, col) in self.body:
                st['calls'][-1][1] = -1                             # display only
                rec('crash', self, to=(row, col))
                return -1
            self.snake.append((row, col))
            self.body.add((row, col))
            st['calls'][-1][1] = self.score                         # display only
            rec('step', self, to=(row, col))
            return self.score

    game, out = SnakeGame(width, height, food), []
    for number, m in enumerate(moves, 1):
        st['number'] = number
        st['calls'].append([m, '...'])
        out.append(game.move(m))
    assert out == by_path(problem)
    if out[-1] != -1:
        events.append(dict(events[-1], kind='done', to=None))
    return events


def words(e, m, notes, seen):
    k, to = e['kind'], e.get('to')
    note = notes.get((e['number'], k)) or notes.get(k)
    new = k not in seen
    at = f"({to[0]}, {to[1]})" if to else ''
    if k == 'start':
        return ("The snake starts as one square, in the top left corner.",
                "The queue has its squares from tail to head. A set has the same squares, to find one quickly.", KEY)
    if k == 'aim':
        return f"Move {m}: the head wants to go {WAY[m]}, to {at}.", note or "", KEY if note else STEP
    if k == 'wall':
        return f"There's no square {at}. The snake has hit the wall, so we return -1.", note or "The game is over.", END
    if k == 'eat':
        return f"The food is at {at}. The score is {e['score']} now, and the tail stays where it is.", note or "That's how the snake gets longer.", KEY if new or note else STEP
    if k == 'tail':
        a, b = e['gone']
        sub = note or ("We do that first, because the head may go to the square that the tail leaves." if new else "")
        return f"There's no food at {at}. So the tail leaves its square, ({a}, {b}).", sub, KEY if new or note else STEP
    if k == 'crash':
        return f"The body is still at {at}. The snake has run into itself, so we return -1.", note or "The game is over.", END
    if k == 'step':
        return f"{at} is free, so the head goes there. We return {e['score']}.", note or "", KEY if note else 1.2
    return f"All the moves are done, and the score is {e['score']}.", note or "", END


def build(problem, subtitle, notes=None):
    width, height, food, moves = problem
    notes, seen = notes or {}, set()
    sc = Scene('#353 Design Snake Game: a queue and a set', subtitle, side_width=230, height=390 + 85 * height)
    legend = [(style('good')[1], 'head'), (style('window')[1], 'body'), (style('gold')[1], 'food'), (CURSOR, 'where the head wants to go')]
    for e in trace(problem):
        k, to, snake = e['kind'], e.get('to'), e['snake']
        cap, sub, hold = words(e, moves[e['number'] - 1] if e['number'] else '', notes, seen)
        seen.add(k)
        cells = [[{'style': 'plain'} for _ in range(width)] for _ in range(height)]
        if e['score'] < len(food):
            r, c = food[e['score']]
            cells[r][c] = {'style': 'gold', 'label': 'food'}
        # while the head is on its way, it's still drawn on its old square
        for i, (r, c) in enumerate(snake):
            head = i == len(snake) - 1
            cells[r][c] = {'style': 'good' if head else 'window', 'label': 'head' if head else 'tail' if i == 0 else ''}
        rings = []
        if to and 0 <= to[0] < height and 0 <= to[1] < width and k != 'step':
            rings = [(to, REJECT if k == 'crash' else CURSOR, 5)]
            if k == 'crash':
                cells[to[0]][to[1]]['style'] = 'bad'
        row = [(f'({r},{c})', 'good' if i == len(snake) - 1 else 'window') for i, (r, c) in enumerate(snake)]
        calls = [(m, str(a), 'active' if i == len(e['calls']) - 1 and k != 'done' else None) for i, (m, a) in enumerate(e['calls'])]
        sc.frame([GridView(cells, outlines=rings, bridges=False, cell=76), QueueView(row, 'The snake: tail to head', empty='(empty for a moment)')],
                 cap, sub, hold, side=MapView(calls, 'The moves', headers=('move', 'returns'), empty='(none yet)'),
                 counters={'score': e['score']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_path(MAIN) == by_path(MAIN, check_first=True) == by_path(MAIN, check_body=False) == MAIN_ANSWER
    assert by_path(HARD_CIRCLE) == [1, 2, 3, 3, 3, 3] and by_path(HARD_CIRCLE, check_first=True) == [1, 2, 3, -1]
    assert by_path(HARD_BODY) == [1, 2, 3, 4, 4, -1] and by_path(HARD_BODY, check_body=False) == [1, 2, 3, 4, 4, 4]
    return [
        (build(HARD_CIRCLE, 'Hard example: a snake of four squares follows its own tail, on a screen of 2 by 2', NOTES_CIRCLE),
         "The head goes to the square that the tail is just leaving. If you look for a crash before the tail has moved, LeetCode's example "
         "still passes. Here, the fourth move would return -1 instead of 3."),
        (build(HARD_BODY, 'Hard example: five squares, and a turn back into the body. Width 4, height 3', NOTES_BODY),
         "LeetCode's example ends at a wall, so it passes without any check for the body. Here, the snake turns back into itself. "
         "Without the check, the last move would return 4 instead of -1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Width 3, height 2. The food is at row 1, column 2, and then at row 0, column 1.')
    finish(sc, 353, "Watch the two ends. The tail leaves its square first, and only when the snake eats does it stay.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
