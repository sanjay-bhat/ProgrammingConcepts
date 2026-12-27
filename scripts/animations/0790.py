#!/usr/bin/env python3
"""#790 Domino and Tromino Tiling: count the boards with a straight end, and those with one corner missing.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Beside the counts, the trace lays the real boards, tile by
tile, and checks that there are as many of them as the solution says.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 3                                                         # LeetCode example 1
HARD = 4                                                         # hard example (interactive page only)
SAMPLES = {3: 5, 1: 1}
NEW = 'region6'                                                  # colour of the tile that was laid last
OLD = ['region1', 'region0', 'region4', 'region3']

# Notes are keyed by (kind of step, column), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('fill', 3): "Exactly one tromino fits into each notch. These are the two boards that dominoes alone can't give us.",
    ('corner', 2): "The open corner can be at the top or at the bottom. That's why this part counts twice.",
    'done': "We never listed all the boards. Three numbers were enough.",
}
NOTES_HARD = {
    ('slide', 3): "This is the step that's easy to miss. A lying domino keeps the notch open, and moves it one column on.",
    ('fill', 4): "Two of these four have a lying domino between their trominoes. Join trominoes only in touching pairs, and you'd never lay those two.",
    'done': "Count trominoes only as touching pairs, and you'd get 5 plus 2 plus 2, which is 9.",
}


def by_laying(n):
    """The slow, certain answer: cover the first empty square with every tile that fits, and go on."""
    shapes = [[(0, 0), (1, 0)], [(0, 0), (0, 1)], [(0, 0), (1, 0), (0, 1)], [(0, 0), (1, 0), (1, 1)],
              [(0, 0), (0, 1), (1, 1)], [(0, 0), (0, 1), (-1, 1)]]

    def go(used):
        spot = next(((r, c) for c in range(n) for r in (0, 1) if (r, c) not in used), None)
        if spot is None:
            return 1
        tiles = [{(spot[0] + a, spot[1] + b) for a, b in s} for s in shapes]
        return sum(go(used | t) for t in tiles if all(0 <= r < 2 and c < n for r, c in t) and not t & used)
    return go(frozenset())


def touching_pairs(n):
    """First attempt: dominoes as usual, and trominoes only as two touching ones, a block of 3 columns."""
    f = [1, 1, 2]
    for c in range(3, n + 1):
        f.append(f[c - 1] + f[c - 2] + 2 * f[c - 3])
    return f[n]


class Boards(View):
    """Several boards side by side, on as many lines as they need."""

    def __init__(self, views, titles):
        self.views, self.titles = views, titles

    def draw(self, p, box):
        x0, y0, x1, _ = box
        x, y, tall = x0, y0, 0
        for v, t in zip(self.views, self.titles):
            w = len(v.cells[0]) * (v.cell + 5) + 20
            if x > x0 and x + w - 20 > x1:
                x, y = x0, y + tall + 16
            p.text((x, y + 7), t, 'bold', 13, MUTED, 'lm')
            v.draw(p, (x, y + 20, x + w - 20, y + 200))
            tall = v.used + 20
            x += w
        self.used = y + tall - y0


def picture(board, columns, fresh=True, cell=30):
    """A board is a list of tiles, and a tile is a list of squares."""
    cells = [[dict(style='muted', label='') for _ in range(columns)] for _ in range(2)]
    for k, tile in enumerate(board):
        st = NEW if fresh and k == len(board) - 1 else OLD[k % len(OLD)]
        for r, c in tile:
            cells[r][c] = dict(style=st, label=k + 1)
    return GridView(cells, indices=False, cell=cell)


def trace(n):
    events = []
    # The real boards, by number of columns. Only for the pictures and for checking the counts.
    straight, open_corner = {0: [[]], 1: [[[(0, 0), (1, 0)]]]}, {0: [], 1: []}

    def rec(kind, column, new=(), **kw):
        events.append(dict(kind=kind, column=column, new=list(new), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numTilings(self, n: int) -> int:
            MOD = 1_000_000_007
            before = 1
            full = 1
            notched = 0
            rec('start', 1, straight[1], f={0: 1, 1: 1}, h={1: 0})
            f, h = {0: 1, 1: 1}, {0: 0, 1: 0}                    # display only

            for column in range(2, n + 1):
                c = column - 1                                   # display only
                upright = [b + [[(0, c), (1, c)]] for b in straight[c]]  # display only
                lying = [b + [[(0, c - 1), (0, c)], [(1, c - 1), (1, c)]] for b in straight[c - 1]]  # display only
                filled = [b + [[(1 - r, c - 1), (0, c), (1, c)]] for b, r in open_corner[c]]  # display only
                straight[column] = upright + lying + filled      # display only
                corner = [(b + [[(0, c - 1), (1, c - 1), (r, c)]], r) for b in straight[c - 1] for r in (0, 1)]  # display only
                slide = [(b + [[(1 - r, c - 1), (1 - r, c)]], 1 - r) for b, r in open_corner[c]]  # display only
                open_corner[column] = corner + slide             # display only
                next_full = (full + before + notched) % MOD
                kw = dict(before=before, full=full, notched=notched, f=dict(f), h=dict(h))  # display only
                rec('upright', column, upright, sum=full, **kw)
                rec('lying', column, lying, sum=full + before, **kw)
                if notched:
                    rec('fill', column, filled, sum=full + before + notched, **kw)
                next_notched = (2 * before + notched) % MOD
                f[column], h[column] = next_full, next_notched   # display only
                assert next_full == len(straight[column]) and next_notched == len(open_corner[column])  # display only
                kw.update(f=dict(f), h={k: v for k, v in h.items() if k < column})  # display only
                if column == n:
                    rec('spare', column, [], sum=next_notched, **{**kw, 'h': dict(h)})
                else:
                    rec('corner', column, [b for b, _ in corner], sum=2 * before, **kw)
                    if notched:
                        rec('slide', column, [b for b, _ in slide], sum=next_notched, **kw)

                before = full
                full = next_full
                notched = next_notched
            try:                                                 # so the last step is tied to the return line
                return full
            finally:
                rec('done', n, straight[n], f=dict(f), h=dict(h))

    assert Solution().numTilings(n) == by_laying(n)
    return events


def words(e, n, note):
    k, c = e['kind'], e['column']
    cols = lambda x: 'the empty board' if x == 0 else f"{x} column{'' if x == 1 else 's'}"
    if k == 'start':
        return "With one column, there's only one way: an upright domino.", note or "The empty board counts as one way, too. A corner can't be missing yet, because no tromino fits.", KEY
    if k == 'done':
        return f"With {n} columns, there are {e['f'][n]} ways to cover the board.", note, END
    if k == 'spare':
        return "The number of notched boards is worked out here, too.", note or "But we've reached the last column, so nobody needs it any more.", 1.0
    head = f"{c} columns, {'straight end' if k in ('upright', 'lying', 'fill') else 'one corner missing'}: "
    if k == 'upright':
        cap = head + f"an upright domino behind {'the' if e['full'] == 1 else 'each'} board with {cols(c - 1)}. That gives {e['full']}."
    elif k == 'lying':
        where = 'on the empty board' if c == 2 else f"behind {'the' if e['before'] == 1 else 'each'} board with {cols(c - 2)}"
        cap = head + f"two lying dominoes {where}. That's {e['before']} more, so {e['sum']}."
    elif k == 'fill':
        cap = head + f"a tromino in the open corner of each notched board. That's {e['notched']} more, so {e['sum']}."
    elif k == 'corner':
        where = 'on the empty board' if c == 2 else f"behind {'the' if e['before'] == 1 else 'each'} board with {cols(c - 2)}"
        cap = head + f"a tromino {where}. That gives {e['sum']}."
    else:
        cap = head + f"a lying domino in the open corner of each notched board. That's {e['notched']} more, so {e['sum']}."
    return cap, note, KEY if note else STEP


def build(n, subtitle, notes):
    sc = Scene('#790 Domino and Tromino Tiling: straight end or notch?', subtitle, side_width=265, height=640)
    legend = [(ACTIVE, 'count being worked out'), (style(NEW)[1], 'tile laid last'), (style('gold')[1], 'boards it was laid on')]
    for e in trace(n):
        k, c = e['kind'], e['column']
        note = notes.get(k) or notes.get((k, c), '')
        rowf = [e['f'].get(x) for x in range(n + 1)]
        rowh = [e['h'].get(x) if x else None for x in range(n + 1)]
        st = {(r, x): 'plain' if (rowf, rowh)[r][x] is not None else 'muted' for r in (0, 1) for x in range(n + 1)}
        links = []
        if k in ('upright', 'lying', 'fill', 'corner', 'slide'):
            src = {'upright': (0, c - 1), 'lying': (0, c - 2), 'fill': (1, c - 1), 'corner': (0, c - 2), 'slide': (1, c - 1)}[k]
            dst = (0, c) if k in ('upright', 'lying', 'fill') else (1, c)
            (rowf, rowh)[dst[0]][c] = e['sum']
            st[dst], st[src] = 'active', 'gold'
            links = [dict(src=src, dst=dst, lift=26 if k == 'lying' else 0, color=ACTIVE)]
        elif k == 'spare':
            st[(1, c)] = 'active'
        elif k == 'done':
            st[(0, n)] = 'good'
        else:
            st[(0, 0)] = st[(0, 1)] = 'active'
        if k in ('upright', 'lying', 'fill'):
            rows = [('upright', e['full'], 'active' if k == 'upright' else None)]
            rows += [('two lying', e['before'], 'active' if k == 'lying' else None)] if k != 'upright' else []
            rows += [('tromino', e['notched'], 'active')] if k == 'fill' else []
        elif k in ('corner', 'slide', 'spare'):
            rows = [('tromino', f"2 × {e['before']} = {2 * e['before']}", 'active' if k == 'corner' else None)]
            rows += [('lying', e['notched'], 'active' if k == 'slide' else None)] if k != 'corner' and e['notched'] else []
        else:
            rows = [('straight', e['f'][c], None)] + [('notched', 0)]
        table = DPTableView([rowf, rowh], row_labels=['straight', 'notched'], col_labels=[f'{x} col' for x in range(n + 1)],
                            styles=st, links=links, max_cell=58, gap=22)
        shown, views = e['new'], [table]
        if shown:
            views.append(Boards([picture(b, c, k != 'done', 25 if k == 'done' else 30) for b in shown], [f'board {i + 1}' for i in range(len(shown))]))
        cap, sub, hold = words(e, n, note)
        title = '1 column' if k in ('start', 'done') else f"{c} columns, {'straight' if k in ('upright', 'lying', 'fill') else 'notched'}"
        sc.frame(views, cap, sub, hold, legend=legend, side=None if k == 'done' else MapView(rows, title, headers=('end' if k == 'start' else 'last tile', 'boards')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert all(by_laying(n) == touching_pairs(n) == want for n, want in SAMPLES.items())      # the first attempt passes both examples
    assert by_laying(HARD) == 11 and touching_pairs(HARD) == 9
    return (build(HARD, 'Hard example: n = 4. Two trominoes don\'t have to touch each other. Answer: 11.', NOTES_HARD),
            "Count trominoes only as two touching ones, a block of three columns. That passes both of LeetCode's examples. With four columns, a lying domino fits "
            "between them, and you'd miss two boards. You'd return 9. The right answer is 11.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: n = 3. A tromino is an L-shaped tile that covers three squares.', NOTES_MAIN)
    finish(sc, 790, "Watch the notched boards: a tromino leaves one corner open, and in the next column, another one closes it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
