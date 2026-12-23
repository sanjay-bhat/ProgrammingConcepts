#!/usr/bin/env python3
"""#276 Paint Fence: keep two counts, fences whose last two posts match and fences whose last two differ.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N, K = 4, 3                                           # the notebook's scenario 2
SAMPLES = [((3, 2), 6), ((1, 1), 1), ((7, 2), 42)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, post), replace the second caption line and hold the frame.
# 1) Adding the two totals before, which is only right with two colors.
HARD_COLORS = (5, 4)
NOTES_COLORS = {
    ('diff', 3): "Times 3, one for each other color. With 2 colors this is times 1, which is why it's so easy to miss.",
    'done': "Add the two totals before it each time and you get 4, 16, 20, 36, 56. That only works for 2 colors.",
}
# 2) One color: "there's only one way to paint it".
HARD_ONE = (4, 1)
NOTES_ONE = {
    ('base', 2): "Two posts are fine: a pair of the same color is allowed.",
    ('diff', 3): "The third post can't match, and there's no other color to use. So nothing works.",
    'done': "With one color you might say there's always 1 way. That's true for one or two posts, and never for more.",
}

COLORS = [('R', 'region8'), ('B', 'region1'), ('G', 'region0'), ('Y', 'region3')]


def plain_solution(n, k):
    """Paint every possible fence and throw out the bad ones."""
    return sum(all(len({f[i], f[i + 1], f[i + 2]}) > 1 for i in range(n - 2)) for f in itertools.product(range(k), repeat=n))


def adds_totals(n, k):
    """The first attempt that spots 2, 4, 6, 10, 16 and adds the two totals before."""
    a, b = k, k * k
    for _ in range(n - 1):
        a, b = b, a + b
    return a


def one_way(n, k):
    """The first attempt that says one color always means one way."""
    return 1 if k == 1 else plain_solution(n, k)


def trace(n_posts, colors):
    events, now = [], {'post': 1}

    def rec(kind, **kw):
        events.append(dict(kind=kind, **now, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numWays(self, n: int, k: int) -> int:
            if n == 0: return 0
            if n == 1: return k
            rec('start')
            same, diff = k, k * (k - 1)
            now['post'] = 2                                     # display only
            rec('base', same=same, diff=diff)
            for _ in range(3, n + 1):
                old = (same, diff)                              # display only
                same, diff = diff, (same + diff) * (k - 1)
                now['post'] += 1                                # display only
                rec('same', same=same, diff=None, old=old)
                rec('diff', same=same, diff=diff, old=old)
            try:                                                # so the step is tied to the return line
                return same + diff
            finally:
                rec('done', same=same, diff=diff)

    assert Solution().numWays(n_posts, colors) == plain_solution(n_posts, colors)
    return events


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 12, y1))
        self.right.draw(p, (mid + 12, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


class Column(View):
    """Views stacked top to bottom."""

    def __init__(self, items, gap=2):
        self.items, self.gap = items, gap

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.items:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + self.gap
        self.used = y - y0 - self.gap


def words(e, n, k, notes):
    kind, i = e['kind'], e['post']
    note = (notes or {}).get('done' if kind == 'done' else (kind, i))
    others = f"{k - 1} other color" + ('' if k == 2 else 's')
    if kind == 'start':
        return (f"One post can be any of the {k} colors." if k > 1 else "One post, one color: 1 way.",
                "The rule is about three in a row, so nothing can go wrong yet.", STEP)
    if kind == 'base':
        cap = (f"Two posts: {k} ways to match, and {k} times {k - 1}, which is {k * (k - 1)}, to differ." if k > 1 else
               "Two posts: 1 way to match, and no way to differ.")
        return cap, note or "Count them separately, because the next post depends on which one it is.", KEY if note else STEP
    if kind == 'same':
        s, d = e['old']
        return (f"Post {i} the same color as post {i - 1}: only if the two before it differ. That's {d}.",
                note or ("A pair that already matches can't take a third." if i == 3 else "So the old 'differ' count becomes the new 'match' count."),
                KEY if note or (notes is None and i == 3) else STEP)
    if kind == 'diff':
        s, d = e['old']
        if k == 1:
            return (f"Post {i} a different color: there isn't one. That's 0.", note or "", KEY if note else STEP)
        return (f"Post {i} a different color: always allowed, with {others}. {s + d} times {k - 1} is {e['diff']}.",
                note or "Every fence so far can take it, whether its last two match or not.", KEY if note or (notes is None and i == 3) else STEP)
    t = e['same'] + e['diff']
    return (f"{e['same']} plus {e['diff']}: there are {t} ways to paint {n} posts." if t else f"0 plus 0: there's no way to paint {n} posts.",
            note or f"Painting every fence with {k} colors would mean checking {k ** n}. We needed two numbers.", END)


def fences(kind, k):
    """The two kinds of fence, and what the next post can be."""
    def strip(cs, bad=False):
        vals = [COLORS[c][0] for c in cs]
        st = {x: COLORS[c][1] for x, c in enumerate(cs)}
        if bad:
            vals[2], st[2] = 'no', 'bad'
        return ArrayView(vals, styles=st, cell=22, indices=False)
    left, right = [TextView(['last two match'], size=14)], [TextView(['last two differ'], size=14)]
    if kind == 'same':
        left.append(strip((0, 0, 0), bad=True))
        right.append(strip((0, 1, 1)) if k > 1 else TextView(['(no such fence)'], size=14))
    else:
        left += [strip((0, 0, c)) for c in range(1, k)] or [TextView(['(no other color)'], size=14)]
        right += [strip((0, 1, c)) for c in range(k) if c != 1] if k > 1 else [TextView(['(no such fence)'], size=14)]
    return Row(Column(left), Column(right), 0.45)


def build(n, k, subtitle, notes=None):
    sc = Scene('#276 Paint Fence: do the last two posts match?', subtitle, side_width=250)
    legend = [(ACTIVE, 'being worked out'), (style('window')[1], 'used for it'), (style('good')[1], 'answer')]
    table = [[None] * n for _ in range(3)]
    table[2][0] = k
    for e in trace(n, k):
        kind, c = e['kind'], e['post'] - 1
        if kind != 'start':
            table[0][c] = e['same']
            if e['diff'] is not None:
                table[1][c] = e['diff']
                table[2][c] = e['same'] + e['diff']
        st, links = {(0, 0): 'muted', (1, 0): 'muted'}, []
        if kind == 'start':
            st[(2, 0)] = 'active'
        elif kind == 'base':
            st[(0, 1)] = st[(1, 1)] = 'active'
        elif kind == 'same':
            st[(0, c)], st[(1, c - 1)] = 'active', 'window'
            links = [dict(src=(1, c - 1), dst=(0, c))]
        elif kind == 'diff':
            st[(1, c)], st[(0, c - 1)], st[(1, c - 1)] = 'active', 'window', 'window'
            links = [dict(src=(0, c - 1), dst=(1, c)), dict(src=(1, c - 1), dst=(1, c))]
        else:
            st[(0, c)] = st[(1, c)] = 'window'
            st[(2, c)] = 'good'
        main = [DPTableView([r[:] for r in table], row_labels=['match', 'differ', 'total'], col_labels=[f'post {x + 1}' for x in range(n)],
                            styles=st, links=links, max_cell=50, gap=16)]
        if kind in ('same', 'diff'):
            main.append(fences(kind, k))
        if kind == 'start':
            rows = [('posts', n, None), ('colors', k, None)]
        elif kind in ('same', 'diff'):
            s, d = e['old']
            rows = [('match', s, 'window' if kind == 'diff' else None), ('differ', d, 'window'),
                    ('new match', d, 'active' if kind == 'same' else None)]
            if kind == 'diff':
                rows.append(('new differ', e['diff'], 'active'))
        else:
            rows = [('match', e['same'], None), ('differ', e['diff'], None)]
        cap, sub, hold = words(e, n, k, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'The two counts' if kind != 'start' else 'The fence', headers=('name', 'value')),
                 counters={'posts': e['post'], 'ways': table[2][c] if table[2][c] is not None else '?'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (n, k), want in SAMPLES:                               # both first attempts pass all three samples
        assert plain_solution(n, k) == adds_totals(n, k) == one_way(n, k) == want
    assert plain_solution(*HARD_COLORS) == 864 and adds_totals(*HARD_COLORS) == 56
    assert plain_solution(*HARD_ONE) == 0 and one_way(*HARD_ONE) == 1
    return [
        (build(*HARD_COLORS, 'n = 5 posts, k = 4 colors. Hard example: more than two colors.', NOTES_COLORS),
         "With 2 colors the answers go 2, 4, 6, 10, 16, 26, 42, each one the sum of the two before. That passes all three samples, "
         "but with 4 colors it gives 56. The answer is 864."),
        (build(*HARD_ONE, 'n = 4 posts, k = 1 color. Hard example: only one color.', NOTES_ONE),
         "Only one color. Saying \"one color, so one way\" passes all three samples, but four posts would all match, and that "
         "isn't allowed. The answer is 0."),
    ]


def main():
    args = cli()
    sc = build(N, K, f'n = {N} posts, k = {K} colors, never three in a row the same. How many ways?')
    finish(sc, 276, "Watch post 3: it can only copy post 2 when posts 1 and 2 are different, so the old 'differ' count moves up.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
