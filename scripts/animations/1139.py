#!/usr/bin/env python3
"""#1139 Largest 1-Bordered Square: let each cell remember its line, then four looks per frame.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]                         # LeetCode example 1
SAMPLES = [(MAIN, 9), ([[1, 1, 0, 0]], 1)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the kind of step, or by (side length, row, column) of a check, and hold the frame.
# 1) Asking only the bottom right corner.
HARD_TWO_SIDES = [[0, 0, 0, 1], [0, 1, 1, 1], [0, 1, 0, 1], [1, 1, 1, 1]]
NOTES_TWO_SIDES = {
    'start': "The last row and the last column are full of 1s. Is there a frame with side 4?",
    (4, 3, 3): "The bottom right corner reaches 4 to the left and 4 up. But that's only two of the four sides.",
    'done': "Ask only the bottom right corner, and you'd return 16.",
}
# 2) At each corner, trying only the largest size that it allows.
HARD_ONE_TRY = [[1, 1, 0, 1, 1], [1, 1, 1, 1, 1], [0, 1, 0, 1, 1], [1, 1, 1, 1, 1]]
NOTES_ONE_TRY = {
    'start': "Keep an eye on the square at row 3, column 3. It reaches 4 to the left and 4 up.",
    (4, 3, 3): "A frame with side 4 doesn't work here. But that doesn't mean that this corner is useless.",
    (3, 3, 3): "The same corner as before, only one size smaller. Now the top side runs one row further down.",
    'done': "Give up on a corner after its largest size, and you'd find nothing better than 4.",
}


def by_walking(grid):
    """The slow, certain answer: walk around every square."""
    m, n = len(grid), len(grid[0])
    return max([s * s for r in range(m) for c in range(n) for s in range(1, min(m - r, n - c) + 1)
                if all(grid[r][c + k] and grid[r + s - 1][c + k] and grid[r + k][c] and grid[r + k][c + s - 1]
                       for k in range(s))], default=0)


def tables(grid):
    m, n = len(grid), len(grid[0])
    H, V = [[0] * n for _ in range(m)], [[0] * n for _ in range(m)]
    for r in range(m):
        for c in range(n):
            if grid[r][c]:
                H[r][c] = (H[r][c - 1] if c else 0) + 1
                V[r][c] = (V[r - 1][c] if r else 0) + 1
    return H, V


def first_attempt(grid, two_sides=False):
    """At each corner, only the largest size it allows: checked fully, or by its own two sides."""
    H, V = tables(grid)
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            s = min(H[r][c], V[r][c])
            if s and (two_sides or (H[r - s + 1][c] >= s and V[r][c - s + 1] >= s)):
                best = max(best, s)
    return best * best


def trace(grid):
    events = []
    want = by_walking(grid)
    st = dict(H=[], V=[], rows=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, H=[x[:] for x in st['H']], V=[x[:] for x in st['V']], rows=st['rows'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def largest1BorderedSquare(self, grid):
            m, n = len(grid), len(grid[0])
            H = [[0]*n for _ in range(m)]
            V = [[0]*n for _ in range(m)]
            st.update(H=H, V=V)                                 # display only
            rec('start')
            for r in range(m):
                for c in range(n):
                    if grid[r][c]:
                        H[r][c] = (H[r][c-1] if c > 0 else 0) + 1
                        V[r][c] = (V[r-1][c] if r > 0 else 0) + 1
                    if c == n - 1:                              # display only
                        st['rows'] = r + 1
                        rec('row', r=r)
            for s in range(min(m, n), 0, -1):
                rec('size', s=s)
                for r in range(s-1, m):
                    for c in range(s-1, n):
                        sides = dict(bottom=H[r][c] >= s, right=V[r][c] >= s, top=H[r-s+1][c] >= s, left=V[r][c-s+1] >= s)
                        if (H[r][c] >= s and V[r][c] >= s and
                                H[r-s+1][c] >= s and V[r][c-s+1] >= s):
                            rec('fits', s=s, r=r, c=c, sides=sides)
                            try:                                # so the step is tied to the return line
                                return s * s
                            finally:
                                rec('done', s=s, r=r, c=c, sides=sides)
                        rec('no', s=s, r=r, c=c, sides=sides)
            return 0

    assert Solution().largest1BorderedSquare(grid) == want
    return events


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


def words(e, grid, note):
    k = e['kind']
    if k == 'start':
        return ("Find the largest frame made of 1s. What's inside it doesn't matter.",
                note or "For each cell, we'll note how many 1s in a row end there: from the left, and from above.", KEY)
    if k == 'row':
        r = e['r']
        left, up = [', '.join(map(str, tab[r])) for tab in (e['H'], e['V'])]
        return (f"Row {r}. From the left: {left}. From above: {up}.",
                "A 1 adds one to its neighbor's number. A 0 starts again at 0." if r < 2 else '', STEP)
    s = e['s']
    if k == 'size':
        places = (len(grid) - s + 1) * (len(grid[0]) - s + 1)
        where = "There's only one place for it." if places == 1 else f'There are {places} places for it.'
        return f'Now try the frames with side {s}. {where}', 'We start with the largest size, so the first frame that fits is the answer.' if s == min(len(grid), len(grid[0])) else '', STEP
    r, c = e['r'], e['c']
    if k == 'done':
        return (f"Side {s} covers {s} times {s} cells, so the answer is {s * s}.",
                note or "A larger frame would've been found earlier, so we can stop here.", END)
    if k == 'fits':
        return (f"Bottom right corner at ({r},{c}): all four sides are at least {s} long. The frame is complete!",
                note or "Two sides end at this corner. The other two are stored at the top right and at the bottom left.", KEY)
    bad = [x for x, ok in e['sides'].items() if not ok]
    if len(bad) == 4:
        return f"Bottom right corner at ({r},{c}): not one of the four sides is long enough.", note, KEY if note else 1.2
    what = f'The {bad[0]} side is' if len(bad) == 1 else f"The {' and '.join([', '.join(bad[:-1]), bad[-1]])} sides are"
    return f"Bottom right corner at ({r},{c}): {what[0].lower() + what[1:]} too short.", note, KEY if note else 1.2


def build(grid, subtitle, notes=None):
    m, n = len(grid), len(grid[0])
    sc = Scene('#1139 Largest 1-Bordered Square: four looks per frame', subtitle, side_width=270)
    legend = [(style('good')[1], 'side is complete'), (REJECT, 'side is too short')]
    for e in trace(grid):
        k = e['kind']
        note = (notes or {}).get((e['s'], e['r'], e['c']) if k in ('no', 'fits') else k, '')
        cells = [[{'water': True} if not v else {'style': 'plain', 'label': '1'} for v in row] for row in grid]
        marks_h, marks_v, rings = {}, {}, []
        if k == 'row':
            for c in range(n):
                if grid[e['r']][c]:
                    cells[e['r']][c]['style'] = 'active'
                marks_h[e['r'], c] = marks_v[e['r'], c] = 'active'
        if k in ('no', 'fits', 'done'):
            r, c, s, sides = e['r'], e['c'], e['s'], e['sides']
            t, l = r - s + 1, c - s + 1
            lines = dict(bottom=[(r, x) for x in range(l, c + 1)], right=[(x, c) for x in range(t, r + 1)],
                         top=[(t, x) for x in range(l, c + 1)], left=[(x, l) for x in range(t, r + 1)])
            for ok in (False, True):                            # a complete side wins over a broken one, except at its 0s
                for name, line in lines.items():
                    if sides[name] == ok:
                        for a, b in line:
                            if grid[a][b]:
                                cells[a][b]['style'] = 'good' if ok else 'bad'
                            else:
                                rings.append(((a, b), REJECT, 4))
            for table, name, at in ((marks_h, 'bottom', (r, c)), (marks_h, 'top', (t, c)), (marks_v, 'right', (r, c)), (marks_v, 'left', (r, l))):
                if table.get(at) != 'bad':
                    table[at] = 'good' if sides[name] else 'bad'
            rings.append(((r, c), CURSOR, 4))
        show = lambda tab: [[x if a < e['rows'] else None for x in row] for a, row in enumerate(tab)]
        side = Column([TableView(show(e['H']), col_labels=[str(c) for c in range(n)], styles=marks_h, title='H: from the left'),
                       TableView(show(e['V']), col_labels=[str(c) for c in range(n)], styles=marks_v, title='V: from above')])
        cap, sub, hold = words(e, grid, note)
        sc.frame([GridView(cells, outlines=rings, bridges=False)], cap, sub, hold, side=side, legend=legend,
                 counters={'side': e['s']} if 's' in e else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for g, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_walking(g) == first_attempt(g) == first_attempt(g, two_sides=True) == want
    assert by_walking(HARD_TWO_SIDES) == 9 and first_attempt(HARD_TWO_SIDES, two_sides=True) == 16
    assert by_walking(HARD_ONE_TRY) == 9 and first_attempt(HARD_ONE_TRY) == 4
    return [
        (build(HARD_TWO_SIDES, 'Hard example: a corner with two long sides, and nothing opposite. Answer: 9.', NOTES_TWO_SIDES),
         "Take the bottom right corner, see how far it reaches to the left and up, and use the smaller number. That passes both of LeetCode's examples. "
         "Here it says side 4, so 16. But the top row and the left column are almost empty. The largest real frame has side 3: the answer is 9."),
        (build(HARD_ONE_TRY, 'Hard example: a corner where side 4 fails, but side 3 works. Answer: 9.', NOTES_ONE_TRY),
         "Check all four sides, but at each corner only for the largest size it allows. That passes both examples too. Here the corner at row 3, column 3 "
         "allows side 4, and that frame is broken. Side 3 works at the same corner. If you don't go back and try it, you return 4 and not 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: grid = [[1,1,1],[1,0,1],[1,1,1]]')
    finish(sc, 1139, "Watch the last check: three corners know everything about the four sides, and nobody has to look at the 0 in the middle.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
