#!/usr/bin/env python3
"""#302 Smallest Rectangle Enclosing Black Pixels: four binary searches over whole rows and columns.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (['0010', '0110', '0100'], 0, 2)                          # LeetCode example 1
SAMPLES = [(MAIN, 6), ((['1'], 0, 0), 1)]

# Hard example (interactive page only). The first attempt passes LeetCode's two examples.
# Notes are keyed by (kind of step, side, line), or by (kind, side), or by the kind alone, and hold the frame.
HARD = (['000000000000',
         '011111000000',
         '010001000000',
         '010101000000',
         '010111000000',
         '010000000000',
         '011110000000',
         '000000000000'], 3, 3)
NOTES = {
    'start': "The shape winds around, and it's on the left side of the image. The given pixel is at its inner end.",
    ('range', 'left'): "In all 12 columns, we'd check column 6 first. It's white, and we'd go on in the wrong direction.",
    ('look', 'left', 1): "In the row of the given pixel, there's a gap before it. That's why we check the whole column.",
    ('found', 'right'): "We've checked only 5 of the 12 columns: 0, 1, 5, 6 and 8.",
    'done': "If you search all columns for the left edge, you get 12, and an area of -36.",
}


def by_looking(image, x, y):
    """The certain answer for the check: look at every pixel."""
    black = [(r, c) for r, line in enumerate(image) for c, v in enumerate(line) if v == '1']
    rows, cols = zip(*black)
    return (max(rows) - min(rows) + 1) * (max(cols) - min(cols) + 1)


def whole_range(image, x, y):
    """First attempt: look for the top and the left edge in all rows and columns, without stopping at the given pixel."""
    m, n = len(image), len(image[0])
    row = lambda r: '1' in image[r]
    col = lambda c: any(line[c] == '1' for line in image)

    def first(lo, hi, yes):
        while lo < hi:
            mid = (lo + hi) // 2
            lo, hi = (lo, mid) if yes(mid) else (mid + 1, hi)
        return lo
    return (first(x + 1, m, lambda r: not row(r)) - first(0, m, row)) * (first(y + 1, n, lambda c: not col(c)) - first(0, n, col))


def trace(image, x, y):
    image = [list(line) for line in image]
    events = []
    sides = iter(['top', 'bottom', 'left', 'right'])
    st = dict(side=None, lo=None, hi=None, edges={})

    def rec(kind, **more):
        events.append(dict(kind=kind, **{**st, 'edges': dict(st['edges'])}, **more))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minArea(self, image: list[list[str]], x: int, y: int) -> int:
            m, n = len(image), len(image[0])
            rec('start')

            def row_black(r):
                return '1' in image[r]

            def col_black(c):
                return any(image[r][c] == '1' for r in range(m))

            def first(lo, hi, yes):
                st.update(side=next(sides), lo=lo, hi=hi)        # display only
                rec('range')
                while lo < hi:
                    mid = (lo + hi) // 2
                    if yes(mid):
                        hi = mid
                        rec('look', mid=mid, yes=True, new=(lo, hi))
                    else:
                        lo = mid + 1
                        rec('look', mid=mid, yes=False, new=(lo, hi))
                    st.update(lo=lo, hi=hi)                      # display only
                st['edges'][st['side']] = lo                     # display only
                rec('found')
                return lo

            top = first(0, x, row_black)
            bottom = first(x + 1, m, lambda r: not row_black(r))
            left = first(0, y, col_black)
            right = first(y + 1, n, lambda c: not col_black(c))
            try:                                                 # so the last step is tied to the return line
                return (bottom - top) * (right - left)
            finally:
                rec('done')

    assert Solution().minArea(image, x, y) == by_looking(image, x, y)
    return events


def span(lo, hi, line):
    """'row 2', 'rows 2 and 3', 'rows 2 to 5' for lo..hi-1."""
    return f"{line} {lo}" if hi - lo == 1 else f"{line}s {lo} and {lo + 1}" if hi - lo == 2 else f"{line}s {lo} to {hi - 1}"


def words(e, m, n, x, y, note):
    kind, side, lo, hi = e['kind'], e['side'], e['lo'], e['hi']
    line = 'row' if side in ('top', 'bottom') else 'column'
    given = x if line == 'row' else y
    before = side in ('top', 'left')
    if kind == 'start':
        return f"The shape hangs together. We know one black pixel, in row {x} and column {y}.", note or "So all rows with black in them are next to each other, and the same goes for the columns.", KEY
    if kind == 'range':
        if lo == hi:
            text = f"{side.capitalize()} edge: there's no {line} {'before' if before else 'after'} {line} {given}, so there's nothing to look for."
            return text, note, KEY if note else STEP
        want = 'black' if before else 'white'
        return f"{side.capitalize()} edge: find the first {want} {line}. We look in {span(lo, hi, line)}.", note or (f"{line.capitalize()} {given} has the given pixel, so we know that it's black." if side in ('top', 'left') else ''), KEY
    if kind == 'look':
        mid, (a, b) = e['mid'], e['new']
        black = e['yes'] == before
        what = f"{line.capitalize()} {mid} has {'a black pixel in it' if black else 'only white pixels'}."
        if e['yes']:
            then = f"The edge is here{' or before it' if a < b else ''}."
        else:
            then = f"The edge is after it{', so ' + span(a, b, line) + (' is' if b - a == 1 else ' are') + ' left' if a < b else ''}."
        skipped = ''
        if not e['yes'] and not before and mid - lo:
            skipped = f"No need to check {span(lo, mid, line)}. The shape has no gaps, so there's black in there, too."
        if not e['yes'] and before and mid - lo:
            skipped = f"No need to check {span(lo, mid, line)}. The shape has no gaps, so it can't be there."
        return f"{what} {then}", note or skipped, KEY if note or skipped else STEP
    if kind == 'found':
        v = e['edges'][side]
        text = f"The shape starts at {line} {v}." if before else f"{line.capitalize()} {v} is the first one after the shape." if v < (m if line == 'row' else n) else f"The shape goes to the border. So the edge is {v}, one after the last {line}."
        return text, note, KEY if note else STEP
    s = e['edges']
    h, w = s['bottom'] - s['top'], s['right'] - s['left']
    return f"{s['bottom']} - {s['top']} is {h} rows, and {s['right']} - {s['left']} is {w} columns. The area is {h * w}.", note, END


def build(example, subtitle, notes=None):
    image, x, y = example
    m, n = len(image), len(image[0])
    sc = Scene('#302 Smallest Rectangle: find four edges by halving', subtitle, height=665 if m > 4 else 520)
    notes = notes or {}
    legend = [(style('window')[1], 'black pixel'), (style('gold')[1], 'the edge may be here'), (ACTIVE, 'checked now'), (style('good')[1], 'rectangle')]
    for e in trace(image, x, y):
        kind, side, edges = e['kind'], e['side'], e['edges']
        keys = [(kind, side, e.get('mid')), (kind, side), kind]
        cap, sub, hold = words(e, m, n, x, y, next((notes[k] for k in keys if k in notes), ''))
        cells = []
        for r in range(m):
            cells.append([])
            for c in range(n):
                black = image[r][c] == '1'
                line = r if side in ('top', 'bottom') else c
                look = 'window' if black else 'plain'
                if kind == 'done':
                    look = 'good' if edges['top'] <= r < edges['bottom'] and edges['left'] <= c < edges['right'] else 'muted'
                elif kind == 'look' and line == e['mid']:
                    look = 'active'
                elif kind in ('range', 'look') and e['lo'] <= line < e['hi']:
                    look = 'window' if black else 'gold'
                elif not black and (r < edges.get('top', 0) or r >= edges.get('bottom', m) or c < edges.get('left', 0) or c >= edges.get('right', n)):
                    look = 'muted'
                cells[-1].append({'style': look, 'label': '1' if black else ''})
        sc.frame([GridView(cells, bridges=False, cell=40 if m > 4 else 58, outlines=[((x, y), CURSOR, 4)])], cap, sub, hold,
                 legend=legend + [(CURSOR, 'given pixel')], counters=dict(edges))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for example, want in SAMPLES:                                # the first attempt passes LeetCode's examples
        assert by_looking(*example) == whole_range(*example) == want
    assert by_looking(*HARD) == 30 and whole_range(*HARD) == -36
    return [
        (build(HARD, 'Hard example: a shape that winds around, on the left side of the image. Answer: 30.', NOTES),
         "Look for the first black row and the first black column in the whole image, without stopping at the given pixel. That passes both of LeetCode's examples. "
         "Here, the first look is at a white column to the right of the shape. The search goes on to the right and never finds it. You'd return -36. The answer is 30."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: a 3 × 4 image, x = 0, y = 2')
    finish(sc, 302, "Watch which rows and columns are never checked. Because the shape has no gaps, it's clear what's in them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
