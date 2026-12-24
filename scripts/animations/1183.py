#!/usr/bin/env python3
"""#1183 Maximum Number of Ones: every square of the matrix has a place in a small tile, so fill the places that repeat most often.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The frames with a sliding window are checks on the finished matrix.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, 3, 2, 2)                                              # LeetCode example 2: width, height, sideLength, maxOnes
SAMPLES = [((3, 3, 2, 1), 4), (MAIN, 6)]

# Hard examples (interactive page only). The first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind, number or name of the place), or by the kind, and hold the frame.
# 1) The first places of the tile, row by row.
HARD_ROWS = (5, 5, 3, 3)
NOTES_ROWS = {
    ('count', 'C'): "C is in the first row of the tile, but it only fits into the matrix twice. That's what makes it a bad third choice.",
    ('pick', 3): "Not C, which comes next in the row. D is on the matrix four times, and C only twice.",
    'done': "Fill the tile row by row, with A, B and C, and you'd get 10.",
}
# 2) The places that are nearest to the tile's corner.
HARD_CORNER = (7, 4, 3, 3)
NOTES_CORNER = {
    ('count', 'D'): "D is right below A. But the matrix isn't very high, so D is there only 3 times.",
    ('pick', 3): "C is further from the corner than D. It still wins, 4 against 3, because the matrix is wide and not high.",
    'done': "Go outwards from the corner, with A, B and D, and you'd get 13.",
}
NAMES = 'ABCDEFGHI'


def by_trying(width, height, side, most):
    """The slow, certain answer: every set of places in the tile, counted on the full matrix."""
    from itertools import combinations
    spots = [(r, c) for r in range(side) for c in range(side)]
    return max(count(width, height, side, set(pick)) for pick in combinations(spots, most))


def count(width, height, side, places):
    return sum((r % side, c % side) in places for r in range(height) for c in range(width))


def in_order(width, height, side, most, key):
    """A first attempt: take the places of the tile in a fixed order, without counting them."""
    spots = sorted(((r, c) for r in range(side) for c in range(side)), key=key)
    return count(width, height, side, set(spots[:most]))


def by_row(p):
    return p


def from_corner(p):
    return p[0] + p[1], p


def trace(width, height, sideLength, maxOnes):
    events = []
    want = by_trying(width, height, sideLength, maxOnes)
    st = dict(counts={}, ones=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, counts=dict(st['counts']), ones=list(st['ones']), **kw))

    rec('start', window=(0, 0))                                  # display only
    rec('slide', window=(0, 1))                                  # display only

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maximumNumberOfOnes(self, width, height, sideLength, maxOnes):
            freq = []
            for r in range(sideLength):
                for c in range(sideLength):
                    rows = height // sideLength + (1 if r < height % sideLength else 0)
                    cols = width // sideLength + (1 if c < width % sideLength else 0)
                    freq.append(rows * cols)
                    st['counts'][r, c] = rows * cols             # display only
                    rec('count', at=(r, c), rows=rows, cols=cols)
            freq.sort(reverse=True)
            ranked = sorted(st['counts'], key=lambda p: (-st['counts'][p], p))      # display only
            assert [st['counts'][p] for p in ranked] == freq     # display only
            rec('sort', freq=list(freq))
            try:                                                # so the steps are tied to the return line
                return sum(freq[:maxOnes])
            finally:
                for p in ranked[:maxOnes]:                      # display only
                    st['ones'].append(p)
                    rec('pick', at=p)
                rec('done')

    assert Solution().maximumNumberOfOnes(width, height, sideLength, maxOnes) == want
    rec('check', window=(height - sideLength, width - sideLength), last=True)
    events[-2], events[-1] = events[-1], events[-2]             # show the check before the answer
    return events


def times(x):
    return 'once' if x == 1 else 'twice' if x == 2 else f'{x} times'


def words(e, run):
    width, height, side, most = run
    k = e['kind']
    name = lambda p: NAMES[p[0] * side + p[1]]
    if k == 'start':
        return (f"The window is {side} by {side}. Name its places {NAMES[0]} to {NAMES[side * side - 1]}, and repeat the names all over the matrix.",
                f"However you place the window, it may hold {'a single 1' if most == 1 else f'at most {most} ones'}.", KEY)
    if k == 'slide':
        gone = [NAMES[r * side] for r in range(side)]
        return ("Move the window one step to the right. It still has every name exactly once.",
                f"It loses {', '.join(gone[:-1])} and {gone[-1]} on the left, and gets {', '.join(gone[:-1])} and {gone[-1]} back on the right.", KEY)
    if k == 'count':
        n = e['rows'] * e['cols']
        return (f"{name(e['at'])} is in {e['rows']} row{'' if e['rows'] == 1 else 's'} and {e['cols']} column{'' if e['cols'] == 1 else 's'}, so it's on the matrix {times(n)}.", '', 1.5)
    if k == 'sort':
        return (f"Sort the counts: {', '.join(map(str, e['freq']))}.", f"We may fill {most} of the {side * side} names. Which ones are worth it?", KEY)
    if k == 'pick':
        n = e['counts'][e['at']]
        return (f"Fill {name(e['at'])}. That's one 1 per window, but {n} ones in the matrix.",
                f"So far: {' + '.join(str(e['counts'][p]) for p in e['ones'])}{'' if len(e['ones']) == 1 else f' = {sum(e['counts'][p] for p in e['ones'])}'}.", 1.8)
    if k == 'check':
        return (f"Check the window in the last corner: it holds {', '.join(name(p) for p in e['ones'][:-1])} and {name(e['ones'][-1])}, so {most} ones." if most > 1 else
                f"Check the window in the last corner: it holds {name(e['ones'][0])}, so a single 1.", "It's the same for every other window, because each one has every name exactly once.", KEY)
    total = sum(e['counts'][p] for p in e['ones'])
    return f"The matrix has {total} ones, and no window has more than {most}. The answer is {total}.", "We never had to try out a matrix. Counting the names was enough.", END


def build(run, subtitle, notes=None):
    width, height, side, most = run
    sc = Scene('#1183 Maximum Number of Ones: which places repeat most often?', subtitle, side_width=270)
    legend = [(ACTIVE, 'the window'), (style('good')[1], 'filled with a 1')]
    for e in trace(*run):
        k = e['kind']
        cells = []
        for r in range(height):
            row = []
            for c in range(width):
                p = (r % side, c % side)
                name = NAMES[p[0] * side + p[1]]
                look = 'good' if p in e['ones'] else 'active' if k == 'count' and p == e['at'] else 'muted' if k == 'done' else 'plain'
                row.append(dict(style=look, label='1' if p in e['ones'] and k in ('check', 'done') else '0' if k == 'done' else name))
            cells.append(row)
        rings = []
        if 'window' in e:
            a, b = e['window']
            rings = [((r, c), ACTIVE, 4) for r in range(a, a + side) for c in range(b, b + side)]
        tile = [[NAMES[r * side + c] + (f": {e['counts'][r, c]}" if (r, c) in e['counts'] else '') for c in range(side)] for r in range(side)]
        looks = {p: 'good' for p in e['ones']}
        if k == 'count':
            looks[e['at']] = 'active'
        cap, sub, hold = words(e, run)
        key = k
        if k == 'count':
            key = k, NAMES[e['at'][0] * side + e['at'][1]]
        if k == 'pick':
            key = k, len(e['ones'])
        note = (notes or {}).get(key)
        if note:
            sub, hold = note, max(hold, KEY)
        sc.frame([GridView(cells, outlines=rings, bridges=False)], cap, sub, hold, legend=legend,
                 side=TableView(tile, styles=looks, title='How often each place occurs'), counters={'ones': sum(e['counts'][p] for p in e['ones'])} if e['ones'] else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for x, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_trying(*x) == in_order(*x, by_row) == in_order(*x, from_corner) == want
    assert by_trying(*HARD_ROWS) == 12 and in_order(*HARD_ROWS, by_row) == 10
    assert by_trying(*HARD_CORNER) == 14 and in_order(*HARD_CORNER, from_corner) == 13
    return [
        (build(HARD_ROWS, 'Hard example: width = 5, height = 5, sideLength = 3, maxOnes = 3. Answer: 12.', NOTES_ROWS),
         "Repeat a tile, but fill it row by row, from the top left. That passes both of LeetCode's examples. Here the third place in the first row "
         "only fits into the matrix twice, and you'd get 10. The place below the corner fits four times. Count first, and it's 12."),
        (build(HARD_CORNER, 'Hard example: width = 7, height = 4, sideLength = 3, maxOnes = 3. Answer: 14.', NOTES_CORNER),
         "The top left corner of the tile repeats most often, so fill the places nearest to it. That passes both examples as well. But this matrix is wide and low: "
         "going right pays more than going down. Nearest first gives 13, and counting gives 14."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: width = 3, height = 3, sideLength = 2, maxOnes = 2')
    finish(sc, 1183, "Watch the window move one step: what it loses on the left, it gets back on the right.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
