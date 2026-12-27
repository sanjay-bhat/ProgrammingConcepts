#!/usr/bin/env python3
"""#542 01 Matrix: ask the finished neighbours, once forwards and once backwards.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 0, 0], [0, 1, 0], [1, 1, 1]]                         # LeetCode example 2
SAMPLES = [([[0, 0, 0], [0, 1, 0], [0, 0, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]]), (MAIN, [[0, 0, 0], [0, 1, 0], [1, 2, 1]])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (sweep, square), or by the kind of step alone, and hold the frame.
# 1) One single sweep that asks all four neighbours.
HARD_LAST = [[1, 1, 1], [1, 1, 1], [1, 1, 0]]
NOTES_LAST = {
    'start': "The only zero is the very last square. Whoever comes before it in the reading order can't know about it.",
    (1, (1, 2)): "The zero is right below. But below is still unfinished in this sweep, so we don't ask there.",
    (1, (2, 1)): "The same here: the zero is next to it, on the right. In a grid like this one, the first sweep finds nothing at all.",
    'second': "Now we start at the zero itself, and carry its distance through the whole grid.",
    'done': "One sweep that asks all four neighbours gives a distance to the two squares next to the zero, and to nobody else.",
}
# 2) Looking only along the row and the column.
HARD_CORNER = [[1, 1, 1, 0], [1, 1, 1, 1], [0, 1, 1, 1]]
NOTES_CORNER = {
    'start': "The two zeros are in opposite corners. Two squares have no zero in their row, and none in their column.",
    (1, (1, 3)): "The distance goes straight down from the zero at the top right. That's the first half of the way for everybody in this row.",
    (2, (1, 2)): "No zero in its row, and none in its column. But the square on the right knows the way, and that's enough: the way goes round a corner.",
    (2, (1, 1)): "In the first sweep, this square didn't learn anything. Now both of its neighbours have an answer.",
    'done': "Look only along the row and the column, and the two squares in the middle of the grid would find no zero at all.",
}


def by_measuring(mat):
    """The slow, certain answer: measure the way to every zero. Nothing is in the way, so it's rows apart plus columns apart."""
    zeros = [(r, c) for r, row in enumerate(mat) for c, v in enumerate(row) if v == 0]
    return [[min(abs(r - a) + abs(c - b) for a, b in zeros) for c in range(len(mat[0]))] for r in range(len(mat))]


def one_sweep(mat):
    """First attempt 1: a single sweep that asks all four neighbours."""
    m, n = len(mat), len(mat[0])
    dist = [[0 if v == 0 else m + n for v in row] for row in mat]
    for r in range(m):
        for c in range(n):
            for a, b in ((r - 1, c), (r, c - 1), (r + 1, c), (r, c + 1)):
                if 0 <= a < m and 0 <= b < n:
                    dist[r][c] = min(dist[r][c], dist[a][b] + 1)
    return dist


def row_and_column(mat):
    """First attempt 2: the nearest zero in the same row or the same column (None if there isn't any)."""
    return [[min([abs(c - b) for b, w in enumerate(row) if w == 0] + [abs(r - a) for a in range(len(mat)) if mat[a][c] == 0], default=None)
             for c in range(len(row))] for r, row in enumerate(mat)]


def trace(mat):
    events = []
    st = dict(dist=(), sweep=0, seen=set())

    def rec(kind, **kw):
        events.append(dict(kind=kind, dist=[list(row) for row in st['dist']], sweep=st['sweep'], seen=set(st['seen']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def updateMatrix(self, mat: list[list[int]]) -> list[list[int]]:
            m, n = len(mat), len(mat[0])
            far = m + n
            dist = [[0 if value == 0 else far for value in row] for row in mat]
            st['dist'] = dist                                    # display only
            rec('start')

            st['sweep'] = 1                                      # display only
            for r in range(m):
                if r == 0:                                       # display only
                    rec('first')
                for c in range(n):
                    old = dist[r][c]                             # display only
                    if r > 0:
                        dist[r][c] = min(dist[r][c], dist[r - 1][c] + 1)
                    if c > 0:
                        dist[r][c] = min(dist[r][c], dist[r][c - 1] + 1)
                    st['seen'].add((r, c))                       # display only
                    if mat[r][c]:                                # display only
                        rec('ask', at=(r, c), old=old)

            st.update(sweep=2, seen=set())                       # display only
            for r in range(m - 1, -1, -1):
                if r == m - 1:                                   # display only
                    rec('second')
                for c in range(n - 1, -1, -1):
                    old = dist[r][c]                             # display only
                    if r < m - 1:
                        dist[r][c] = min(dist[r][c], dist[r + 1][c] + 1)
                    if c < n - 1:
                        dist[r][c] = min(dist[r][c], dist[r][c + 1] + 1)
                    st['seen'].add((r, c))                       # display only
                    if mat[r][c]:                                # display only
                        rec('ask', at=(r, c), old=old)
            st['sweep'] = 0                                      # display only
            try:                                                 # so the last step is tied to the return line
                return dist
            finally:
                rec('done')

    assert Solution().updateMatrix(mat) == by_measuring(mat)
    return events


def asked(e, far):
    """[(name, square, its distance or None)] of the two neighbours that are asked. Outside the grid: left out."""
    (r, c), dist = e['at'], e['dist']
    pairs = [('above', (r - 1, c)), ('left', (r, c - 1))] if e['sweep'] == 1 else [('below', (r + 1, c)), ('right', (r, c + 1))]
    return [(name, (a, b), None if dist[a][b] == far else dist[a][b]) for name, (a, b) in pairs if 0 <= a < len(dist) and 0 <= b < len(dist[0])]


PLACE = {'above': 'above', 'left': 'on the left', 'below': 'below', 'right': 'on the right'}


def words(e, far, note, seen):
    kind = e['kind']
    if kind == 'start':
        return ("Every 0 is at distance 0. For the others, we don't know anything yet.", note or "A question mark stands for a number that's larger than any real distance.", KEY)
    if kind == 'first':
        return ("First sweep: from the top left to the bottom right, like reading a page.",
                "Each square only asks the one above and the one on the left, because those two are finished.", KEY)
    if kind == 'second':
        return ("Second sweep: the same way back, from the bottom right to the top left.",
                note or "This time, each square asks below and on the right. It keeps its old number if that's better.", KEY)
    if kind == 'done':
        return "Both sweeps are finished, and every distance is right.", note or "Two looks at every square, and no search anywhere.", END
    (r, c), now = e['at'], e['dist'][e['at'][0]][e['at'][1]]
    told = asked(e, far)
    known = [(name, d) for name, _, d in told if d is not None]
    hold = KEY if note else STEP
    if not told:
        return f"({r},{c}) has nobody to ask in this sweep.", note, hold
    if not known:
        who = ' and '.join(PLACE[name] for name, _, _ in told)
        return f"({r},{c}) asks {who}, but nobody there knows a zero yet.", note, hold
    who = ', and '.join(f"{PLACE[name]} it's {d}" for name, d in known)
    who = who[0].upper() + who[1:]
    if now < e['old']:
        end = f"{'The smaller one, plus one step,' if len({d for _, d in known}) > 1 else 'One more step'} makes {now}."
    else:
        end = f"That's no better than the {now} we have."
    return f"({r},{c}): {who}. {end}", note, KEY if note or 'told' not in seen else STEP


def build(mat, subtitle, notes=None):
    m, n = len(mat), len(mat[0])
    far = m + n
    sc = Scene('#542 01 Matrix: two sweeps', subtitle, height=590, side_width=300)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this square'), (CURSOR, 'neighbours it asks'), (style('good')[1], 'done in this sweep')]
    for e in trace([row[:] for row in mat]):
        kind = e['kind']
        note = notes.get(kind) or notes.get((e['sweep'], e.get('at')), '')
        cells = [[{'style': 'window' if mat[r][c] == 0 else 'good' if (r, c) in e['seen'] or kind == 'done' else 'plain' if d == far else 'gold',
                   'label': '?' if d == far else str(d)} for c, d in enumerate(row)] for r, row in enumerate(e['dist'])]
        rings, rows = [], []
        if kind == 'ask':
            rings = [(q, CURSOR, 3) for _, q, _ in asked(e, far)] + [(e['at'], ACTIVE, 5)]
            rows = [('before', '?' if e['old'] == far else str(e['old']))]
            rows += [(name, '?' if d is None else f'{d} + 1 = {d + 1}') for name, _, d in asked(e, far)]
            now = e['dist'][e['at'][0]][e['at'][1]]
            rows += [('smallest', '?' if now == far else str(now), 'active')]
        cap, sub, hold = words(e, far, note, seen)
        seen.add(kind)
        if kind == 'ask' and ' makes ' in cap:
            seen.add('told')
        sc.frame(GridView(cells, outlines=rings, cell=72), cap, sub, hold, legend=legend,
                 side=MapView(rows, 'What it hears', headers=('from', 'distance'), empty='(nobody is asking)'),
                 counters={'sweep': f"{e['sweep']} of 2" if e['sweep'] else 'none' if kind == 'start' else 'done'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for mat, want in SAMPLES:                                    # both first attempts pass LeetCode's examples
        assert by_measuring(mat) == one_sweep(mat) == row_and_column(mat) == want
    assert by_measuring(HARD_LAST) == [[4, 3, 2], [3, 2, 1], [2, 1, 0]] and one_sweep(HARD_LAST) == [[6, 6, 6], [6, 6, 1], [6, 1, 0]]
    assert by_measuring(HARD_CORNER) == [[2, 2, 1, 0], [1, 2, 2, 1], [0, 1, 2, 2]] and row_and_column(HARD_CORNER)[1] == [1, None, None, 1]
    return [
        (build(HARD_LAST, 'Hard example: the only zero is in the last corner. Answer: [[4,3,2],[3,2,1],[2,1,0]].', NOTES_LAST),
         "Go through the grid once, and let every square ask all four neighbours. That passes both of LeetCode's examples. Here, almost everybody asks before the "
         "zero has had its turn, and only the two squares next to it get a distance."),
        (build(HARD_CORNER, 'Hard example: zeros in opposite corners. Answer: [[2,2,1,0],[1,2,2,1],[0,1,2,2]].', NOTES_CORNER),
         "Look for the nearest zero in the same row and the same column. That passes both of LeetCode's examples, too. Here, two squares have no zero in either of them, "
         "although one is only two steps away."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: mat = [[0,0,0],[0,1,0],[1,1,1]]. Each square shows its distance to the nearest zero.')
    finish(sc, 542, "Watch which neighbours a square asks. In the first sweep, it's only the ones above and on the left, because the others aren't finished.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
