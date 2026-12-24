#!/usr/bin/env python3
"""#1240 Tiling a Rectangle with the Fewest Squares: fill the lowest spot, try every size, give up early.

The trace comes from running the notebook's Python solution with a recorder added; the algorithm
lines are unchanged. A square that leads to nothing better gets one step, however many tries it took.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (11, 13)                                                  # LeetCode example 3
SAMPLES = [((2, 3), 3), ((5, 8), 5), ((11, 13), 6)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the squares placed so far, as (side, side, ...), or by 'start' / 'done', and hold the frame.
# 1) Always the largest square, with 11 x 13 written in as the one exception.
HARD_GREEDY = (5, 6)
NOTES_GREEDY = {
    'start': 'It is well known that 11 by 13 is a special case. This one is not on any list of special cases.',
    (5, 1, 1, 1, 1, 1): 'Always taking the largest square ends here, with 6. The 5 by 5 leaves a strip that only fits single cells.',
    (3,): 'The first square is a lot smaller now. But it leaves a strip next to it that is three cells wide, too.',
    'done': "Take the largest square each time, with an exception for 11 by 13, and you'd return 6.",
}
# 2) Trying every size for the first square only, and then always the largest one.
HARD_FIRST = (5, 11)
NOTES_FIRST = {
    'start': 'Is it enough to try every size for the first square, and then always take the largest one?',
    (5, 5, 1, 1, 1, 1, 1): 'A 5 by 5, and then always the largest square: that takes 7. No other size for the first square does better that way.',
    (5, 3): "This is the step that's missing there. The first square stays, and the second one gets smaller.",
    'done': "Try all sizes only for the first square, and you'd return 7.",
}


def largest_first(n, m):
    """First attempt 1: cut off the largest square, again and again. 11 x 13 is written in by hand."""
    if (min(n, m), max(n, m)) == (11, 13):
        return 6
    count = 0
    while n and m:
        n, m = max(n, m), min(n, m)
        count += n // m
        n %= m
    return count


def fewest(n, m, sizes):
    """The search from scratch. `sizes(largest, placed)` says which sizes to try; returns the fewest squares."""
    best = [n * m]

    def go(sky, placed):
        low = min(sky)
        if placed >= best[0]:
            return
        if low == n:
            best[0] = placed
            return
        c = sky.index(low)
        flat = next((k for k in range(m - c) if sky[c + k] > low), m - c)
        for s in sizes(min(flat, n - low), placed):
            go(sky[:c] + [low + s] * s + sky[c + s:], placed + 1)

    go([0] * m, 0)
    return best[0]


def every_size(largest, placed):
    return range(1, largest + 1)


def first_only(largest, placed):
    """First attempt 2: all sizes for the first square, and the largest one from then on."""
    return range(1, largest + 1) if placed == 0 else [largest]


def trace(n, m):
    """The notebook's run as a tree: one node per square that was tried."""
    events, squares = [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, squares=list(squares), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def tilingRectangle(self, n: int, m: int) -> int:
            self.best = n * m

            def backtrack(sky: list, count: int) -> None:
                if count >= self.best:
                    rec('cut', best=self.best)
                    return

                min_h = min(sky)
                col = sky.index(min_h)

                if min_h == n:
                    old = self.best
                    self.best = count
                    rec('best', best=self.best, old=old)
                    return

                flat = 0
                while col + flat < m and sky[col + flat] <= min_h:
                    flat += 1
                max_side = min(n - min_h, flat)

                for s in range(max_side, 0, -1):
                    for j in range(col, col + s):
                        sky[j] += s
                    squares.append((min_h, col, s))
                    rec('place', best=self.best, largest=max_side)
                    backtrack(sky, count + 1)
                    for j in range(col, col + s):
                        sky[j] -= s
                    rec('undo', best=self.best)
                    squares.pop()

            rec('start', best=self.best)
            backtrack([0] * m, 0)
            try:                                                 # so the step is tied to the return line
                return self.best
            finally:
                rec('done', best=self.best)

    assert Solution().tilingRectangle(n, m) == fewest(n, m, every_size)
    return events


def shorten(events):
    """Keep the squares that lead to a better answer. The others get one step each, with the number of tries,
    and if there are several in a row for the same spot, all but the first one share a step."""
    out, i = [], 0
    while i < len(events):
        e = events[i]
        if e['kind'] == 'best':
            answer = e['squares']
        if e['kind'] == 'place':
            depth = len(e['squares'])
            end = next(j for j in range(i, len(events)) if events[j]['kind'] == 'undo' and len(events[j]['squares']) == depth)
            inside = events[i:end]
            if not any(x['kind'] == 'best' for x in inside):
                tries, x = sum(x['kind'] == 'place' for x in inside), events[end]
                if out[-1]['kind'] == 'no' and out[-1]['more'] and len(out[-1]['squares']) == depth:
                    out[-1]['more'].append(e['squares'][-1][2])
                    out[-1]['tries'] += tries
                else:
                    again = out[-1]['kind'] == 'no' and len(out[-1]['squares']) == depth
                    x.update(kind='no', tries=tries, largest=e['largest'], more=[e['squares'][-1][2]] if again else [])
                    out.append(x)
                i = end + 1
                continue
        if e['kind'] == 'done':
            e['squares'] = answer
        if e['kind'] != 'undo':
            out.append(e)
        i += 1
    return out


def words(e, before, n, m, notes, seen):
    k, sq = e['kind'], e['squares']
    full = sum(s * s for _, _, s in sq) == n * m
    note = '' if k == 'place' and full else notes.get(k if k in ('start', 'done') else tuple(s for _, _, s in sq), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f'Fill a rectangle that is {n} high and {m} wide with squares, and use as few as possible.',
                note or 'We always fill the lowest free spot, and if there are several, the leftmost one.', KEY)
    if k == 'done':
        return (f"Every other way has been ruled out. The answer is {e['best']}.", note or 'A single small square in the middle made it possible. Always taking the largest square gives 8.', END)
    s, largest = sq[-1][2], e.get('largest')
    if k == 'best':
        return (f"The rectangle is full, with {len(sq)} squares. That's the best so far.",
                note or ('From now on, any try that reaches this number can stop.' if first else f"The best one before had {e['old']}."), KEY)
    if k == 'no' and len(e['more']) > 1:
        sizes = [f'{x} by {x}' for x in e['more']]
        return (f"{', '.join(sizes[:-1])} and {sizes[-1]} don't help either. That's {e['tries']:,} more squares tried.",
                note or ('So for this spot, with these squares before it, every size has been tried.' if e['more'][-1] == 1 and 'all' not in seen and not seen.add('all') else ''), 1.8)
    if k == 'no':
        if e['tries'] == 1:
            return (f"Try {s} by {s}. That's square number {len(sq)}, and we already have a way with {e['best']}. Stop here.",
                    note or ('Even if this one filled the rectangle, it would not be better.' if first or 'one' not in seen and not seen.add('one') else ''), 1.8)
        return (f"Try {s} by {s}. {e['tries']:,} squares get tried from here on, and nothing beats {e['best']}. Take it back.",
                note or ('Each of these ways stops as soon as it has too many squares.' if first else ''), KEY if note else 2.4 if first else 1.6)
    back = before - len(sq) + 1
    if s == largest:
        again = len(sq) > 1 and sq[-2][2] == s
        head = (f'Again, {s} by {s} is the largest that fits into the lowest spot.' if again and s > 1 else 'Once more, only a single cell fits.' if again else
                'Only a single cell fits into the lowest spot.' if s == 1 else f'The largest square that fits into the lowest spot is {s} by {s}.')
        sub = 'We start with the largest one, because that quickly gives a good first answer.' if first else ''
    else:
        head = ('Go back to the empty rectangle. ' if len(sq) == 1 else f'Take back {back} squares. ' if back > 1 else '') + f'Now this spot gets {s} by {s}.'
        sub = 'The spot has to be filled by some square. So after the largest one, we try all the smaller ones, too.' if 'smaller' not in seen and not seen.add('smaller') else ''
    if s == 1 and largest > 1:
        sub, note = note or f"Only a single cell, although {largest} by {largest} would fit. This is the step that nobody expects.", 'x'
        return head, sub, KEY
    return head, note or sub, KEY if note else 2.2 if sub else 1.3


def build(size, subtitle, notes=None):
    n, m = size
    sc = Scene('#1240 Tiling a Rectangle with the Fewest Squares', subtitle, side_width=230)
    legend = [(ACTIVE, 'just placed'), (REJECT, 'leads to nothing better'), (CURSOR, 'lowest free spot')]
    before, seen = 0, set()
    for e in shorten(trace(n, m)):
        k, sq = e['kind'], e['squares']
        cells = [[None] * m for _ in range(n)]
        sky = [0] * m
        for i, (low, c, s) in enumerate(sq):
            last = i == len(sq) - 1
            look = 'bad' if last and k == 'no' else 'active' if last and k == 'place' else f'region{i}'
            for a in range(low, low + s):
                for b in range(c, c + s):
                    cells[n - 1 - a][b] = {'style': look, 'label': str(s) if (a, b) == (low + s - 1, c) else ''}
            sky[c:c + s] = [low + s] * s
        rings = []
        if k in ('start', 'place') and min(sky) < n:
            rings = [((n - 1 - min(sky), sky.index(min(sky))), CURSOR, 3)]
        cap, sub, hold = words(e, before, n, m, notes or {}, seen)
        rows = [(f'{s} x {s}', 'bad' if k == 'no' and i == len(sq) - 1 else f'region{i}') for i, (_, _, s) in enumerate(sq)]
        sc.frame([GridView(cells, outlines=rings, indices=False, cell=min(62, 385 // n - 5, 600 // m - 6))], cap, sub, hold, side=StackView(rows, 'Squares so far', empty='(none)'),
                 counters={'squares': len(sq), 'best': e['best'] if k != 'start' and e['best'] < n * m else '-'}, legend=legend)
        before = len(sq) - (k == 'no')
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for size, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert largest_first(*size) == fewest(*size, first_only) == fewest(*size, every_size) == want
    assert largest_first(*HARD_GREEDY) == 6 and fewest(*HARD_GREEDY, every_size) == 5
    assert fewest(*HARD_FIRST, first_only) == 7 and fewest(*HARD_FIRST, every_size) == 6
    return [
        (build(HARD_GREEDY, 'Hard example: n = 5, m = 6. A small rectangle where the largest square is a mistake. Answer: 5.', NOTES_GREEDY),
         "Always take the largest square that fits, and add an exception for 11 by 13. That passes all three of LeetCode's examples. Here, a 5 by 5 leaves five single cells, so you'd "
         "return 6. Two squares of 3 by 3 and three of 2 by 2 do it with 5."),
        (build(HARD_FIRST, 'Hard example: n = 5, m = 11. The first square is right, and the second one is not. Answer: 6.', NOTES_FIRST),
         "Try every size for the first square, and after that always take the largest one. That even finds the 6 for 11 by 13. Here, it's the second square that has to be smaller than possible, "
         "and you'd return 7, not 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: n = 11, m = 13. The famous one, where the obvious ways all give 8.')
    finish(sc, 1240, "Watch the spot next to the 6 by 6: a single cell goes there, although a 5 by 5 would fit. That's what gets the count from 8 down to 6.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
