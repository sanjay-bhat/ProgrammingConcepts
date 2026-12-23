#!/usr/bin/env python3
"""#254 Factor Combinations: split off a factor, keep the rest, and split the rest again.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Every circle below the top is one call,
and also one answer: the numbers on the lines down to it, times the number in it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 12                                                       # LeetCode example 2
SAMPLES = {1: [], 12: [[2, 2, 3], [2, 6], [3, 4]], 37: []}

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, id of the circle, factor being tried) and hold the frame.
# 1) f * f < n in place of <=: a number that splits into two equal factors is missed.
HARD_SQUARE = 16
NOTES_SQUARE = {
    ('found', '2.2.4', 2): "Here 2 times 2 is exactly 4. With a strict less than, the loop would have stopped before this.",
    ('found', '16', 4): "And again: 4 times 4 is exactly 16. Two equal factors are fine.",
    'done': "With a strict less than, both of the answers that end in two equal numbers are lost. You'd return only two.",
}
# 2) Split into primes, then join neighbours: 2 and 5 aren't neighbours in 2, 2, 3, 5.
HARD_PRIMES = 60
NOTES_PRIMES = {
    ('found', '2.30', 3): "The primes of 60 are 2, 2, 3 and 5. This answer joins a 2 with the 5, and those two aren't next to each other.",
    ('found', '60', 3): "The 20 is 2 times 2 times 5. That jumps over the 3 in the list of primes.",
    ('found', '60', 6): "6 is 2 times 3, and 10 is 2 times 5. No way of cutting the list of primes gives this one.",
    'done': "Write out the primes and join only neighbours, and you'd find 7 of these 10.",
}


def every_split(n):
    """The slow, certain answer: every rising list of factors from 2 to n - 1 with product n."""
    out = []

    def go(left, lo, path):
        if left == 1 and len(path) > 1:
            out.append(path)
        for d in range(lo, left + 1):
            if left % d == 0:
                go(left // d, d, path + [d])

    if n > 1:
        go(n, 2, [])
    return sorted(out)


def strict_less(n):
    """First attempt 1: the notebook's code with f * f < n."""
    out = []

    def go(n, start, path):
        f = start
        while f * f < n:
            if n % f == 0:
                out.append(path + [f, n // f])
                go(n // f, f, path + [f])
            f += 1

    go(n, 2, [])
    return sorted(out)


def join_neighbours(n):
    """First attempt 2: list the primes in order, and cut the list into groups in every possible way."""
    primes, f = [], 2
    while n > 1:
        while n % f == 0:
            primes.append(f)
            n //= f
        f += 1
    found = set()

    def cut(i, path):
        if i == len(primes):
            if len(path) > 1:
                found.add(tuple(sorted(path)))
            return
        p = 1
        for j in range(i, len(primes)):
            p *= primes[j]
            cut(j + 1, path + [p])

    if primes:
        cut(0, [])
    return sorted(map(list, found))


def name(path, n):
    return '.'.join(map(str, path + [n]))


def trace(n):
    events, calls, tree = [], [], []

    def rec(kind, n, start, path, f, **kw):
        events.append(dict(kind=kind, n=n, start=start, path=list(path), f=f, at=name(path, n),
                           calls=list(calls), tree=list(tree), result=[r[:] for r in result], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    result = []

    def backtrack(n, start, path):
        calls.append(name(path, n))
        f = start
        if f * f <= n:                                         # recorder only: a call that stops at once gets one step
            rec('enter', n, start, path, f)
        while f * f <= n:
            if n % f == 0:
                result.append(path + [f, n // f])
                tree.append((name(path, n), name(path + [f], n // f), f, n // f))
                rec('found', n, start, path, f)
                backtrack(n // f, f, path + [f])
            else:
                rec('miss', n, start, path, f)
            f += 1
        rec('stop', n, start, path, f)
        calls.pop()

    backtrack(n, 2, [])
    rec('done', n, 2, [], None)
    assert sorted(result) == every_split(n)
    return events


def layout(n, tree):
    """Fixed places for all the circles, so nothing moves when a new one appears."""
    kids = {}
    for a, b, *_ in tree:
        kids.setdefault(a, []).append(b)
    pos, leaves = {}, [0]

    def place(v, d):
        for c in kids.get(v, []):
            place(c, d + 1)
        cs = kids.get(v, [])
        if cs:
            x = (pos[cs[0]][0] + pos[cs[-1]][0]) / 2
        else:
            x = leaves[0]
            leaves[0] += 1
        pos[v] = (x, d)

    place(str(n), 0)
    w, h = max(1, leaves[0] - 1), max(1, max(d for _, d in pos.values()))
    return {v: ((x / w) if leaves[0] > 1 else 0.5, d / h) for v, (x, d) in pos.items()}


def times(xs):
    return ' × '.join(map(str, xs))


class Panel(View):
    """A titled panel in the side area."""

    def __init__(self, title, inner):
        self.title, self.inner = title, inner

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        p.box(box, PANEL, PANEL_BORDER, 2, 12)
        p.text((x0 + 16, y0 + 14), self.title, 'bold', 18)
        self.inner.draw(p, (x0 + 16, y0 + 50, x1 - 16, y1 - 12))
        self.used = y1 - y0


def words(e, whole, notes, seen):
    k, n, f, st = e['kind'], e['n'], e['f'], e['start']
    own = notes is None
    note = (notes or {}).get('done' if k == 'done' else (k, e['at'], f))
    hold = KEY if note else STEP
    if k == 'enter':
        if not e['path']:
            return (f"Split {n} into factors. Try every number from {st} up.",
                    "Whenever one divides it, we've found an answer, and we try to split the rest again.", STEP)
        return f"Can {n} be split again? Start trying from {st}, not lower.", note or '', hold if note else STEP * 0.8
    if k == 'found':
        ans = times(e['path'] + [f, n // f])
        first = own and 'found' not in seen
        seen.add('found')
        return (f"{f} divides {n}, and {n // f} is left. That's an answer: {ans}.",
                note or ("Keep it, and then see whether the 6 can be split as well." if first else ''), KEY if note or first else STEP)
    if k == 'miss':
        return f"{f} doesn't divide {n}. Try the next one.", note or '', KEY if note else 0.8
    if k == 'stop':
        cap = f"{f} times {f} is {f * f}, more than {n}. So stop: there's nothing left to try for {n}."
        if own and st > 2 and n % 2 == 0:
            return cap, f"{n} is 2 times 2, but we may not go back below {st}. That would give us 2, 2 and 3 a second time.", KEY
        first = own and 'stop' not in seen
        seen.add('stop')
        return cap, note or ("Two factors can't both be bigger than the square root. We'd only find the same pairs again, turned round." if first and st == 2 else ''), KEY if note else STEP if first else 1.1
    m = len(e['result'])
    return (f"Every number has been tried. There are {m} answers, one for every circle below the {whole}.",
            note or "They come out in rising order, so no answer can turn up twice.", END)


def build(n, subtitle, notes=None):
    sc = Scene('#254 Factor Combinations: split the rest again', subtitle, side_width=230)
    legend = [(ACTIVE, 'being split'), (style('good')[1], 'an answer: the lines down to it, times the number in it')]
    evs, seen = trace(n), set()
    full = evs[-1]['tree']
    pos = layout(n, full)
    depth = len({y for _, y in pos.values()})
    for e in evs:
        k = e['kind']
        shown = {str(n)} | {b for _, b, *_ in e['tree']}
        text = {str(n): str(n), **{b: str(r) for _, b, _, r in e['tree']}}
        st = {v: 'plain' if v == str(n) else 'good' for v in shown}
        line = {}
        if k != 'done':
            for a, b in zip(e['calls'], e['calls'][1:]):
                line[(a, b)] = 'active'
            st[e['at']] = 'active'
        new = e['tree'][-1][1] if k == 'found' else None
        g = GraphView({v: pos[v] for v in pos if v in shown}, [(a, b, f'{f}') for a, b, f, _ in e['tree']],
                      styles=st, edge_styles=line, text=text, rings=[(new, style('good')[1])] if new else (), height=56 + 78 * (depth - 1))
        views = [g]
        if k != 'done':
            top = max(e['f'], int(e['n'] ** 0.5))
            tried = list(range(e['start'], top + 1))
            cs = {i: 'muted' for i, v in enumerate(tried) if v < e['f']}
            cs.update({i: 'good' for i, v in enumerate(tried) if v < e['f'] and e['n'] % v == 0})
            cs[e['f'] - e['start']] = {'found': 'good', 'stop': 'bad', 'miss': 'muted'}.get(k, 'active')
            views.append(ArrayView(tried, cs, pointers={'f': e['f'] - e['start']}, title=f"factors of {e['n']}?", indices=False, cell=40))
        chips = [(times(r), 'active' if k == 'found' and i == len(e['result']) - 1 else 'good') for i, r in enumerate(e['result'])]
        cap, sub, hold = words(e, n, notes, seen)
        sc.frame(views, cap, sub, hold, side=Panel('Answers so far', ChipsView(chips, size=14)),
                 counters={'answers': len(e['result'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES.items():                            # both first attempts pass all three samples
        assert every_split(n) == strict_less(n) == join_neighbours(n) == want
    assert every_split(16) == [[2, 2, 2, 2], [2, 2, 4], [2, 8], [4, 4]] and strict_less(16) == [[2, 2, 4], [2, 8]]
    assert len(every_split(60)) == 10 and len(join_neighbours(60)) == 7
    assert [r for r in every_split(60) if r not in join_neighbours(60)] == [[2, 3, 10], [3, 20], [6, 10]]
    return [
        (build(HARD_SQUARE, 'Hard example: n = 16, where the two factors can be equal. 4 answers.', NOTES_SQUARE),
         "Some of the splits have two equal factors. Stop the loop with a strict less than and all three samples pass, but here "
         "[4,4] and [2,2,2,2] are lost, and you'd return 2 of the 4 answers."),
        (build(HARD_PRIMES, 'Hard example: n = 60, with four primes: 2, 2, 3 and 5. 10 answers.', NOTES_PRIMES),
         "Writing out the primes and joining neighbours sounds like a shortcut, and it passes all three samples. But it can't join a 2 "
         "with the 5, so here it misses [2,3,10], [3,20] and [6,10] and returns 7 of the 10 answers."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'n = 12. Find every way to write it as a product of factors from 2 to 11.')
    finish(sc, 254, "Watch the 4 in 3 times 4: it could be split into 2 times 2, but the code won't go back below 3, because that answer is already there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
