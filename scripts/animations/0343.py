#!/usr/bin/env python3
"""#343 Integer Break: cut off 3s as long as more than 4 is left.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 10                                              # LeetCode example 2
SAMPLES = [(2, 1), (10, 36)]
# Notes are keyed by (kind of step, what's left) or by the kind, and hold the frame.
NOTES_MAIN = {
    'start': "Look at the small table: a piece of 5 or more gets better if it's cut. A piece of 4 or less doesn't.",
    ('more', 10): "And a 3 is the best piece to cut off: two 3s give 9, but three 2s only give 8.",
    'stop': "One more 3 would leave a 1, and 3 · 1 is less than 4.",
    'done': "For comparison: 5 · 5 is 25, and 3 · 3 · 3 · 1 is only 27.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Cut in half, again and again, as long as a piece is longer than 4.
HARD_HALF = 16
NOTES_HALF = {
    ('more', 16): "Cut in half again and again, it would be 4 · 4 · 4 · 4 = 256.",
    'done': "It's 324, not 256. A 4 is worth as much as two 2s, and three 2s should always be two 3s.",
}
# 2) Make as many pieces as each piece is long.
HARD_SQUARE = 23
NOTES_SQUARE = {
    ('more', 23): "As a square, it would be four pieces: 6 · 6 · 6 · 5 = 1,080.",
    'stop': "Here, 2 is left. A 2 is a fine last piece.",
    'done': "That's more than four times as much as 1,080. The best length of a piece doesn't grow with n.",
}


def best(n):
    """The slow, certain answer: a table of the best products, for every first piece."""
    table = [0, 1]
    for m in range(2, n + 1):
        table.append(max(max(j, table[j]) * max(m - j, table[m - j]) for j in range(1, m)))
    return table[n]


def halves(n, must=True):
    """First attempt 1: cut in half as long as a piece is longer than 4 (and at least once)."""
    return n if n <= 4 and not must else halves(n // 2, False) * halves(n - n // 2, False)


def square(n):
    """First attempt 2: about as many pieces as each piece is long, all as equal as possible."""
    k = max(2, math.isqrt(n))
    return math.prod(n // k + (t < n % k) for t in range(k))


def trace(n):
    events, pieces = [], []

    def rec(kind, n, product):
        events.append(dict(kind=kind, left=n, product=product, pieces=list(pieces)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def integerBreak(self, n: int) -> int:
            if n <= 3:
                return n - 1
            product = 1
            rec('start', n, product)
            while n > 4:
                rec('more', n, product)
                product *= 3
                n -= 3
                pieces.append(3)                                         # display only
                rec('cut', n, product)
            rec('stop', n, product)
            try:                                                         # so this step is tied to the return line
                return product * n
            finally:
                pieces.append(n)                                         # display only
                rec('done', 0, product * n)

    assert Solution().integerBreak(n) == best(n) == math.prod(pieces)
    return events


def words(e, n, note):
    kind, left, product, pieces = e['kind'], e['left'], e['product'], e['pieces']
    if kind == 'start':
        return f"We have a rope of {n}, and the product starts at 1.", note, KEY
    if kind == 'more':
        return f"{left} is left. That's more than 4, so it's worth cutting.", note, KEY if note else STEP - .2
    if kind == 'cut':
        return f"Cut off a 3. {product // 3:,} · 3 = {product:,}, and {left} is left.", note, STEP
    if kind == 'stop':
        return f"{left} is left. That's not more than 4, so we keep it in one piece.", note, KEY
    return f"Multiply by the last piece: {product // pieces[-1]:,} · {pieces[-1]} = {product:,}. That's the answer.", note, END


def build(n, subtitle, notes=None):
    sc = Scene('#343 Integer Break: cut off 3s', subtitle, height=600, side_width=230)
    notes = notes or {}
    legend = [(style('gold')[1], 'piece of 3'), (ACTIVE, 'what is left'), (style('window')[1], 'last piece')]
    # What happens to a piece if it's cut once more in the best way.
    small = [['1·1=1', '1·2=2', '2·2=4', '2·3=6', '3·3=9'], ['no', 'no', 'no', 'yes', 'yes']]
    for e in trace(n):
        kind, left, pieces = e['kind'], e['left'], e['pieces']
        owner = [k for k, x in enumerate(pieces) for _ in range(x)]
        done = kind == 'done'
        look, cells = {}, []
        for t in range(n):
            if t < len(owner):
                look[t] = 'window' if done and owner[t] == len(pieces) - 1 else 'gold'
                size, at = pieces[owner[t]], t - sum(pieces[:owner[t]])
                cells.append(str(size) if at == (size - 1) // 2 else '')
            else:
                look[t] = 'active'
                cells.append('')
        tint = {}
        if kind in ('more', 'stop'):
            tint = {(r, left - 2): 'good' if left > 4 else 'bad' for r in range(2)} if left <= 6 else {(1, 3): 'good', (1, 4): 'good'}
        chips = [(str(x), 'window' if done and t == len(pieces) - 1 else 'gold') for t, x in enumerate(pieces)]
        views = [ArrayView(cells, look, title='rope', indices=False, cell=min(48, 510 // n - 3)),
                 ChipsView(chips, 'Pieces so far'),
                 TableView(small, row_labels=['cut again', 'worth it?'], col_labels=[2, 3, 4, 5, 6], styles=tint, title='Is it worth cutting a piece of this length?')]
        side = MapView([('left', str(left), 'active' if left else 'muted'), ('product', f"{e['product']:,}", 'good' if done else None)], 'So far', ('', ''))
        cap, sub, hold = words(e, n, notes.get((kind, left) if kind in ('more', 'cut') else kind, ''))
        sc.frame(views, cap, sub, hold, legend=legend, side=side, counters={'product': f"{e['product']:,}"})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert halves(n) == square(n) == best(n) == want
    assert halves(HARD_HALF) == 256 and best(HARD_HALF) == 324
    assert square(HARD_SQUARE) == 1080 and best(HARD_SQUARE) == 4374
    return [
        (build(HARD_HALF, 'Hard example: a power of 2. n = 16. Answer: 324.', NOTES_HALF),
         "Cut in half, and cut the halves in half, as long as they're longer than 4. That passes both of LeetCode's examples: 10 becomes 5 and 5, and then 2 · 3 · 2 · 3 = 36. "
         "But 16 becomes four 4s. You'd return 256."),
        (build(HARD_SQUARE, 'Hard example: a longer rope. n = 23. Answer: 4374.', NOTES_SQUARE),
         "Think of a square: make as many pieces as each piece is long. That passes both of LeetCode's examples, because 10 becomes 4 + 3 + 3. "
         "For 23, that's only four pieces. You'd return 1080."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'n = 10', NOTES_MAIN)
    finish(sc, 343, "Watch the orange part of the rope: as long as it's longer than 4, we cut off a 3. The last piece stays as it is.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
