#!/usr/bin/env python3
"""#490 The Maze: a ball that only stops at walls, and every place where it can stop.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def rows(*lines):
    """'.#.' -> [0, 1, 0]"""
    return [[int(x == '#') for x in line] for line in lines]


FIRST = rows('..#..', '.....', '...#.', '##.##', '.....')
SAMPLES = [((FIRST, [0, 4], [4, 4]), True), ((FIRST, [0, 4], [3, 2]), False),       # the examples from the problem
           ((rows('.....', '##..#', '.....', '.#..#', '.#...'), [4, 3], [0, 1]), False)]
SAMPLE = SAMPLES[0][0]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (square, kind) or by kind, replace the second caption line and hold the frame.
# 1) The goal is right next to the start, but the way there is long and crosses itself.
NEXT_DOOR = (rows('.#..#.', '....##', '.#....', '......', '...#.#'), [3, 2], [3, 3])
NOTES_NEXT = {
    ((3, 5), 'stop'): "It rolled right over the goal. That doesn't count, and it doesn't make the goal a visited square either.",
    ((3, 3), 'stop'): "Now it comes from above, and the wall below the goal stops it.",
    'done': "Mark every square that the ball rolls over as visited, and the goal is crossed off early. Then you get false.",
}
# 2) There is a wall in the right place to stop the ball, but the ball never gets onto that line.
WRONG_LINE = (rows('......', '#.....', '..###.', '......', '......'), [2, 0], [1, 2])
NOTES_LINE = {
    'start': "There's a wall right below the goal. A ball that comes down this column would stop there.",
    'done': "It would have to stop at the top of column 2 first, and nothing stops it there. Walk square by square and you'd say true.",
}
MOVES = {(0, 1): 'right', (0, -1): 'left', (1, 0): 'down', (-1, 0): 'up'}


def all_stops(maze, start):
    """The definition: keep adding places where a roll from a known place ends, until there are no new ones."""
    m, n = len(maze), len(maze[0])
    known = {tuple(start)}
    while True:
        new = set()
        for r, c in known:
            for dr, dc in MOVES:
                k = 0
                while 0 <= r + (k + 1) * dr < m and 0 <= c + (k + 1) * dc < n and not maze[r + (k + 1) * dr][c + (k + 1) * dc]:
                    k += 1
                new.add((r + k * dr, c + k * dc))
        if new <= known:
            return known
        known |= new


def right_answer(maze, start, goal):
    return tuple(goal) in all_stops(maze, start)


def mark_the_path(maze, start, goal):
    """First attempt: mark every square that the ball rolls over as visited."""
    m, n = len(maze), len(maze[0])
    seen, queue = {tuple(start)}, deque([tuple(start)])
    while queue:
        r, c = queue.popleft()
        if [r, c] == goal:
            return True
        for dr, dc in MOVES:
            x, y, path = r, c, []
            while 0 <= x + dr < m and 0 <= y + dc < n and maze[x + dr][y + dc] == 0:
                x, y = x + dr, y + dc
                path.append((x, y))
            if (x, y) not in seen:
                queue.append((x, y))
            seen.update(path)
    return False


def walk_and_check(maze, start, goal):
    """First attempt: walk square by square, then ask if a ball rolling into the goal would be stopped there."""
    m, n = len(maze), len(maze[0])
    free = lambda r, c: 0 <= r < m and 0 <= c < n and maze[r][c] == 0
    seen, todo = {tuple(start)}, [tuple(start)]
    for r, c in todo:
        for dr, dc in MOVES:
            if free(r + dr, c + dc) and (r + dr, c + dc) not in seen:
                seen.add((r + dr, c + dc))
                todo.append((r + dr, c + dc))
    r, c = goal
    return (r, c) in seen and any(free(r - dr, c - dc) and not free(r + dr, c + dc) for dr, dc in MOVES)


def trace(maze, start, destination):
    events = []

    def rec(kind, at, visited, queue, **kw):
        events.append(dict(kind=kind, at=at, visited=set(visited), queue=list(queue), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def hasPath(self, maze: list[list[int]], start: list[int], destination: list[int]) -> bool:
            m, n = len(maze), len(maze[0])
            visited = set()
            visited.add((start[0], start[1]))
            queue = deque([(start[0], start[1])])
            rec('start', tuple(start), visited, queue)
            while queue:
                r, c = queue.popleft()
                rec('take', (r, c), visited, queue)
                if [r, c] == destination:
                    try:                                             # so the step is tied to the return line
                        return True
                    finally:
                        rec('done', (r, c), visited, queue, answer=True)
                for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    nr, nc = r, c
                    path = []                                        # display only
                    while 0 <= nr + dr < m and 0 <= nc + dc < n and maze[nr + dr][nc + dc] == 0:
                        nr += dr
                        nc += dc
                        path.append((nr, nc))                        # display only
                    if (nr, nc) not in visited:
                        visited.add((nr, nc))
                        queue.append((nr, nc))
                        rec('stop', (nr, nc), visited, queue, origin=(r, c), move=MOVES[dr, dc], path=path)
            try:                                                     # so the step is tied to the return line
                return False
            finally:
                rec('done', None, visited, queue, answer=False)

    assert Solution().hasPath(maze, start, destination) == right_answer(maze, start, destination)
    return events


def words(e, fresh, long_roll, goal, notes):
    k, at = e['kind'], e['at']
    note = (notes or {}).get((at, k)) or (notes or {}).get(k)
    if k == 'start':
        return ("The ball rolls until a wall stops it. Can it come to a stop on the goal?",
                note or "Only the places where it stops matter, because only there can we choose a new direction.", KEY if note else STEP)
    if k == 'take':
        if list(at) == goal:
            return f"Next in the queue is {at}. That's the goal.", "", STEP
        if not fresh:
            return f"Next in the queue is {at}.", "Every roll from here ends in a place we know already.", 0.8
        return (f"Next in the queue is {at}. Roll in all four directions from here.",
                f"{'One of the rolls ends' if fresh == 1 else f'{fresh} of the rolls end'} in a new place.", 1.1)
    if k == 'stop':
        n = len(e['path'])
        cap = f"It rolls {e['move']} and stops at {at}."
        if long_roll and notes is None:
            return cap, f"It crossed {n - 1} other square{'s' if n > 2 else ''} on the way, but it couldn't stop there. So only the end goes into the queue.", KEY
        return cap, note or ("That's the goal." if list(at) == goal else "That's a new place, so it goes into the queue."), KEY if note else STEP
    if e['answer']:
        return "The ball can stop on the goal, so the answer is true.", note or "It rolled over many squares, but it only ever chose a direction where it stopped.", END
    return "The queue is empty, and the ball never stopped on the goal. The answer is false.", note or "", END


def build(problem, subtitle, notes=None):
    maze, start, goal = problem
    events = trace(*problem)
    sc = Scene('#490 The Maze', subtitle, side_width=190)
    legend = [(ACTIVE, 'the ball'), (style('window')[1], 'rolls over'), (style('good')[1], 'can stop here'), (CURSOR, 'goal')]
    seen_long = False
    for i, e in enumerate(events):
        k = e['kind']
        fresh = 0
        if k == 'take':
            while i + fresh + 1 < len(events) and events[i + fresh + 1]['kind'] == 'stop':
                fresh += 1
        long_roll = k == 'stop' and len(e['path']) > 1 and not seen_long
        seen_long = seen_long or long_roll
        cells = []
        for r, line in enumerate(maze):
            cells.append([])
            for c, wall in enumerate(line):
                p = (r, c)
                if wall:
                    cells[-1].append({'water': True})
                    continue
                st = 'good' if p in e['visited'] else 'plain'
                if k == 'stop' and p in e['path']:
                    st = 'window'
                if p == e['at']:
                    st = 'active'
                label = 'O' if p == e['at'] else 'G' if [r, c] == goal else ''
                cells[-1].append({'style': st, 'label': label})
        cap, sub, hold = words(e, fresh, long_roll, goal, notes)
        waiting = [(str(p), 'good' if list(p) == goal else None) for p in e['queue']]
        sc.frame(GridView(cells, outlines=[(tuple(goal), CURSOR, 4)], bridges=False, cell=60), cap, sub, hold,
                 side=StackView(list(reversed(waiting)), 'Queue', note='front on top', empty='(empty)'),
                 counters={'places to stop': len(e['visited'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for problem, want in SAMPLES:                               # both slips pass all three samples
        assert right_answer(*problem) == mark_the_path(*problem) == walk_and_check(*problem) == want
    assert right_answer(*NEXT_DOOR) is True and mark_the_path(*NEXT_DOOR) is False
    assert right_answer(*WRONG_LINE) is False and walk_and_check(*WRONG_LINE) is True
    return [
        (build(NEXT_DOOR, 'Hard example: the goal is right next to the ball.', NOTES_NEXT),
         "The goal is only one square away, but the ball rolls over it and has to take a long way round. If you mark every square it rolls "
         "over as visited, you get false. The answer is true."),
        (build(WRONG_LINE, 'Hard example: a wall could stop the ball at the goal.', NOTES_LINE),
         "There's a path to the goal, and a wall that could stop the ball there. But the ball never gets onto the right line. If you walk square "
         "by square, you get true. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, 'Slashed squares are walls, and there are walls all around as well.')
    finish(sc, 490, "Watch where the ball stops: it rolls over free squares without stopping, so only the end of each roll counts.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
