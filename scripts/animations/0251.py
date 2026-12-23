#!/usr/bin/env python3
"""#251 Flatten 2D Vector: two indices walk the rows, and a loop skips the finished and the empty ones.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

N, H = 'next', 'hasNext'
MAIN = ([[1, 2], [3], [4]], [N, N, N, H, H, N, H])            # LeetCode's example
MAIN_ANSWERS = [1, 2, 3, True, True, 4, False]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's sample.
# Notes are keyed by (kind, number of the call, outer) and hold the frame.
# 1) "if" where the loop should be: one call can only step over one row.
HARD_IF = ([[], [], [4], [], [], [7]], [H, N, H, N, H])
NOTES_IF = {
    ('skip', 0, 1): "Row 1 is empty as well, so one step isn't enough. The loop checks again.",
    ('skip', 2, 4): "Two more empty rows. Keep going until a row has something in it.",
    ('has', 2, 5): "With an if here, you'd have stopped at row 3, and you'd say yes while pointing at an empty row.",
    ('take', 3, 5): "With an if, this call would read from an empty row, and the program would crash.",
}
# 2) "There's another row, so there must be another value."
HARD_ROWS = ([[1, 2], [], []], [N, H, N, H, H])
NOTES_ROWS = {
    ('has', 1, 0): "Row 0 still has the 2. So far, counting rows would say the same.",
    ('skip', 3, 1): "There are two more rows, but a row isn't a value. This one's empty.",
    ('has', 3, 3): "Say yes because more rows are coming, and the caller asks for a value that doesn't exist.",
    ('has', 4, 3): "Asking again is harmless. It's still no.",
}


def flat(vec, ops):
    """The slow, certain answer: copy everything into one list first."""
    vals, out = [v for row in vec for v in row], []
    for op in ops:
        out.append(vals.pop(0) if op == N else bool(vals))
    return out


def run(cls, vec, ops):
    it, out = cls(vec), []
    try:
        for op in ops:
            out.append(getattr(it, op)())
    except IndexError:
        out.append('crash')
    return out


class IfOnly:
    """First attempt 1: the notebook's code with 'if' where it has 'while'."""

    def __init__(self, vec):
        self.vec, self.outer, self.inner = vec, 0, 0

    def next(self):
        self.hasNext()
        val = self.vec[self.outer][self.inner]
        self.inner += 1
        return val

    def hasNext(self):
        if self.outer < len(self.vec) and self.inner >= len(self.vec[self.outer]):
            self.outer += 1
            self.inner = 0
        return self.outer < len(self.vec)


class CountsRows:
    """First attempt 2: next() skips properly, but hasNext() says yes if any row is left."""

    def __init__(self, vec):
        self.vec, self.outer, self.inner = vec, 0, 0

    def next(self):
        while self.inner >= len(self.vec[self.outer]):
            self.outer += 1
            self.inner = 0
        val = self.vec[self.outer][self.inner]
        self.inner += 1
        return val

    def hasNext(self):
        return self.outer + 1 < len(self.vec) or (self.outer < len(self.vec) and self.inner < len(self.vec[self.outer]))


def trace(vec, ops):
    events, given = [], []
    at = {'n': 0, 'op': None}

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, outer=obj.outer, inner=obj.inner, given=list(given), **at, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Vector2D:
        def __init__(self, vec: list[list[int]]):
            self.vec = vec
            self.outer = 0
            self.inner = 0
            rec('start', self)

        def next(self) -> int:
            self.hasNext()
            val = self.vec[self.outer][self.inner]
            self.inner += 1
            given.append(val)
            rec('take', self, val=val)
            return val

        def hasNext(self) -> bool:
            while self.outer < len(self.vec) and self.inner >= len(self.vec[self.outer]):
                self.outer += 1
                self.inner = 0
                rec('skip', self)
            try:
                return self.outer < len(self.vec)
            finally:                                       # recorder only: keeps the return line lit
                if at['op'] == H:
                    rec('has', self, yes=self.outer < len(self.vec))

    it, out = Vector2D(vec), []
    for n, op in enumerate(ops):
        at.update(n=n, op=op)
        out.append(getattr(it, op)())
    rec('done', it, out=out)
    assert out == flat(vec, ops)
    return events


class Rows(View):
    """The rows of the input under each other."""

    def __init__(self, *views):
        self.views = list(views)

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.views:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + 5
        self.used = y - y0 - 5


def words(e, vec, notes, seen):
    k, o, i = e['kind'], e['outer'], e['inner']
    note = (notes or {}).get((k, e['n'], o))
    again = (k, e['op']) in seen
    seen.add((k, e['op']))
    if k == 'start':
        return ("Two numbers remember our place: outer is the row, and inner is the position in that row.",
                "Nothing is copied. Both start at 0, and we wait to be asked.", STEP)
    if k == 'skip':
        was = o - 1
        why = f"row {was} is empty" if not vec[was] else f"row {was} is finished"
        to = f"Go to row {o}, position 0." if o < len(vec) else "Go past it, and there are no rows left."
        first = ('skip', None) not in seen
        seen.add(('skip', None))
        own = "Before anything else, step over rows that have nothing left." if notes is None and first else ''
        return f"{e['op']}: {why}. {to}", note or own, KEY if note or own else STEP
    if k == 'take':
        return f"next: hand out {e['val']}, then move inner to {i}.", note or '', KEY if note else STEP
    if k == 'has':
        if e['yes']:
            cap = f"hasNext: row {o} has a value at position {i}, so the answer is true."
            own = "Asking twice changes nothing. It never moves past a value." if notes is None and again else ''
        else:
            cap = "hasNext: every row is used up, so the answer is false."
            own = ''
        return cap, note or own, KEY if note or own else STEP
    return ("That's every call answered, with two numbers of memory and no copy of the data.",
            "Every value is handed out once and every row is left once, however the calls are mixed.", END)


def build(vec, ops, subtitle, notes=None):
    sc = Scene('#251 Flatten 2D Vector: two indices', subtitle, side_width=250)
    legend = [(ACTIVE, 'handed out just now'), (style('window')[1], 'comes next'), (style('muted')[1], 'done')]
    evs, seen, holes = trace(vec, ops), set(), any(not r for r in vec)
    cell = 44 if len(vec) < 5 else 36
    for e in evs:
        k, o, i = e['kind'], e['outer'], e['inner']
        rows = []
        for r, row in enumerate(vec):
            vals, st, ptr = list(row), {}, {}
            for c in range(len(row)):
                if r < o or (r == o and c < i):
                    st[c] = 'muted'
            if r == o:
                if i == len(row):
                    vals.append('end')
                    st[len(row)] = 'muted'
                else:
                    st[i] = 'window'
                if k == 'take':
                    st[i - 1] = 'active'
                ptr = {'inner': i}
            name = f'row {r}' + ((' (empty)' if not row else ' ' * 8) if holes else '')
            rows.append(ArrayView(vals, st, pointers=ptr, title=('▶ ' if r == o else '  ') + name, indices=False, cell=cell))
        chips = [(str(v), 'active' if k == 'take' and j == len(e['given']) - 1 else 'good') for j, v in enumerate(e['given'])]
        cap, sub, hold = words(e, vec, notes, seen)
        sc.frame([Rows(*rows), ChipsView(chips, 'handed out so far', empty='(nothing yet)')], cap, sub, hold,
                 side=MapView([('outer', str(o)), ('inner', str(i))], 'All it remembers', headers=('name', 'value')),
                 counters={'call': f"{min(e['n'] + 1, len(ops))} of {len(ops)}"} if k not in ('start', 'done') else None, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert flat(*MAIN) == run(IfOnly, *MAIN) == run(CountsRows, *MAIN) == MAIN_ANSWERS         # both shortcuts pass the sample
    assert flat(*HARD_IF) == [True, 4, True, 7, False] and run(IfOnly, *HARD_IF) == [True, 4, True, 'crash']
    assert flat(*HARD_ROWS) == [1, True, 2, False, False] and run(CountsRows, *HARD_ROWS) == [1, True, 2, True, True]
    return [
        (build(*HARD_IF, 'Hard example: several empty rows next to each other. The values are 4 and 7.', NOTES_IF),
         "Several empty rows come one after another. Write if where the loop should be and LeetCode's sample passes, because it has "
         "no empty rows. Here the second next reads from an empty row and crashes. The answers are 4 and 7."),
        (build(*HARD_ROWS, 'Hard example: the last two rows are empty. After the 2, hasNext must say false.', NOTES_ROWS),
         "The list ends with two empty rows. Answering true because more rows are coming passes LeetCode's sample, but here it "
         "promises a value after the 2, and there isn't one. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'vec = [[1,2],[3],[4]]. The calls: next, next, next, hasNext, hasNext, next, hasNext.')
    finish(sc, 251, "Watch the third call to next: row 0 is finished, so it steps to row 1 before it reads anything.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
