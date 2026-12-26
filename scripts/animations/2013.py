#!/usr/bin/env python3
"""#2013 Detect Squares: the corner across the diagonal decides where the other two are.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import combinations
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [('add', (3, 10)), ('add', (11, 2)), ('add', (3, 2)), ('count', (11, 10)), ('count', (14, 8)),
        ('add', (11, 2)), ('count', (11, 10))]                   # LeetCode's example
SAMPLES = [(MAIN, [1, 0, 2])]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (kind of step, point), or by the kind alone, and hold the frame.
# 1) Not multiplying by the copies of the opposite corner.
HARD_COPIES = [('add', p) for p in ((1, 1), (1, 6), (6, 1), (6, 1), (1, 1), (8, 8), (6, 1), (8, 6), (6, 8))] + [('count', (6, 6))]
NOTES_COPIES = {
    'ask': "(1,1) was added twice, and (6,1) three times. In how many ways can you pick the corners?",
    ('found', (1, 1)): "There are two ways to pick (1,1), and three ways to pick (6,1). All of them count.",
    ('found', (8, 8)): "There's another square on the other side. It's found in the same loop.",
    'answer': "Forget the copies of the opposite corner, and you'd say 4.",
}
# 2) Not leaving out the point itself.
HARD_SELF = [('add', p) for p in ((5, 5), (2, 8), (2, 5), (5, 8), (8, 8), (5, 5), (8, 5), (7, 3), (7, 5))] + [('count', (5, 5))]
NOTES_SELF = {
    'ask': "This time, the point we're asked about is stored itself, and it's even there twice.",
    ('skip', (5, 5)): "The distances are equal, because both are 0. But that would be a square without any size.",
    ('corner', (7, 3)): "This one would lie to the bottom right. Look at what's missing.",
    'answer': "Count the point itself as an opposite corner, and you'd add 2 times 2 times 2. You'd say 10.",
}


def by_trying(calls):
    """The slow, certain answer: every group of three points."""
    points, out = [], []
    for what, p in calls:
        if what == 'add':
            points.append(p)
            continue
        n = 0
        for three in combinations(points, 3):
            four = set(three) | {p}
            xs, ys = sorted({a for a, _ in four}), sorted({b for _, b in four})
            n += len(four) == 4 and len(xs) == len(ys) == 2 and xs[1] - xs[0] == ys[1] - ys[0]
        out.append(n)
    return out


def first_attempt(calls, mistake):
    copies, out = {}, []
    for what, (x, y) in calls:
        if what == 'add':
            copies[(x, y)] = copies.get((x, y), 0) + 1
            continue
        n = 0
        for (cx, cy), times in copies.items():
            if abs(cx - x) != abs(cy - y) or (cx == x and mistake != 'self'):
                continue
            n += (1 if mistake == 'copies' else times) * copies.get((x, cy), 0) * copies.get((cx, y), 0)
        out.append(n)
    return out


def trace(calls):
    events = []
    st = dict(copies={}, squares=0, ask=None, found=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, copies=dict(st['copies']), squares=st['squares'], ask=st['ask'], found=list(st['found']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class DetectSquares:
        def __init__(self):
            self.copies = {}
            st['copies'] = self.copies                           # display only

        def add(self, point: List[int]) -> None:
            x, y = point
            self.copies[(x, y)] = self.copies.get((x, y), 0) + 1
            rec('add', at=(x, y))

        def count(self, point: List[int]) -> int:
            x, y = point
            squares = 0
            st.update(squares=0, ask=(x, y), found=[])           # display only
            rec('ask', at=(x, y))
            for (cx, cy), times in self.copies.items():
                if cx != x and abs(cx - x) == abs(cy - y):       # display only
                    rec('corner', at=(cx, cy))
                if cx == x or abs(cx - x) != abs(cy - y):
                    rec('skip', at=(cx, cy))
                    continue
                squares += times * self.copies.get((x, cy), 0) * self.copies.get((cx, y), 0)
                more = squares - st['squares']                   # display only
                st['squares'] = squares
                if more:
                    st['found'].append((cx, cy))
                rec('found' if more else 'missing', at=(cx, cy), more=more)
            try:                                                 # so the last step is tied to the return line
                return squares
            finally:
                rec('answer', at=(x, y))
                st.update(ask=None, found=[], squares=0)

    d = DetectSquares()
    out = [d.count(list(p)) for what, p in calls if what == 'count' or d.add(list(p))]
    assert out == by_trying(calls)
    return events


def show(p):
    return f'({p[0]},{p[1]})'


def words(e, note, seen, last):
    k, at, ask, copies = e['kind'], e['at'], e['ask'], e['copies']
    first = k not in seen
    if k == 'add':
        n = copies[at]
        if n > 1:
            return f"{show(at)} is added again. Now it's there {'twice' if n == 2 else f'{n} times'}.", note, STEP
        return f"Store the point {show(at)}.", note or ("We only remember how often each point was added." if first else ''), STEP if first else QUICK
    if k == 'ask':
        return f"How many squares have a corner at {show(at)}?", note or "Try each stored point as the opposite corner, across the diagonal." if first or note else '', KEY if first or note else STEP
    dx, dy = abs(at[0] - ask[0]), abs(at[1] - ask[1])
    if k == 'skip':
        if at == ask:
            return f"{show(at)} is the point itself. Skip it.", note, KEY
        return (f"{show(at)} is {dx} to the side and {dy} up or down. Skip it.",
                note or ("In a square, the diagonal goes as far to the side as it goes up or down." if first else ''), STEP if first or note else QUICK)
    others = (ask[0], at[1]), (at[0], ask[1])
    if k == 'corner':
        return (f"{show(at)} is {dx} to the side and {dy} {'down' if at[1] < ask[1] else 'up'}. It can be the opposite corner.",
                note or f"Then the other two must be at {show(others[0])} and {show(others[1])}. Are they there?", KEY if first or note else STEP)
    a, b, c = copies.get(at, 0), copies.get(others[0], 0), copies.get(others[1], 0)
    if k == 'missing':
        gone = [show(p) for p, n in zip(others, (b, c)) if not n]
        return f"{' and '.join(gone)} {'was' if len(gone) == 1 else 'were'} never added. So there's no square.", note or "A missing corner counts as 0, and that makes the product 0.", KEY
    if k == 'found':
        n = e['more']
        return (f"Both are there. {a} times {b} times {c} makes {n} square{'s' if n > 1 else ''}.",
                note or ("Multiply how often each of the three corners is stored." if first else "Each copy can be picked as the corner, so it's a square of its own." if n > 1 else ''), KEY)
    return f"The answer is {e['squares']}.", note or ("One loop over the points is enough, because each square has only one opposite corner." if last else ''), END if last else STEP


def build(calls, subtitle, notes=None):
    sc = Scene('#2013 Detect Squares: look for the opposite corner', subtitle, side_width=230)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('gold')[1], 'the point of the question'), (style('good')[1], 'part of a square')]
    events = trace(calls)
    every = {p for _, p in calls}
    for e in events:                                             # a missing corner needs a place in the picture, too
        if e['kind'] == 'missing':
            every |= {(e['ask'][0], e['at'][1]), (e['at'][0], e['ask'][1])}
    xs, ys = [p[0] for p in every], [p[1] for p in every]
    wide, high = 554, 318                                        # the same scale in both directions, so squares look square
    scale = min(0.92 * wide / (max(xs) - min(xs)), 0.94 * high / (max(ys) - min(ys)))
    spot = lambda p: (0.5 + (p[0] - (min(xs) + max(xs)) / 2) * scale / wide, 0.5 - (p[1] - (min(ys) + max(ys)) / 2) * scale / high)
    name = lambda p: f'{p[0]},{p[1]}'
    spot_y = lambda tag: int(tag.split(',')[1])
    for i, e in enumerate(events):
        k, at, ask, copies = e['kind'], e['at'], e['ask'], e['copies']
        note = notes.get((k, at)) or notes.get(k, '')
        nodes, looks, tags = set(copies), {}, {name(p): f'x{n}' for p, n in copies.items() if n > 1}
        lines, line_looks = [], {}

        def square(corner, look):
            a, b = (ask[0], corner[1]), (corner[0], ask[1])
            for u, v in ((ask, a), (a, corner), (corner, b), (b, ask)):
                lines.append((name(u), name(v)))
                line_looks[(name(u), name(v))] = look
            return a, b
        for corner in e['found']:
            for p in (corner, *square(corner, 'good')):
                looks[name(p)] = 'good'
        if k in ('corner', 'missing'):
            for p in square(at, 'window'):
                if p not in copies:
                    nodes.add(p)
                    looks[name(p)], tags[name(p)] = 'bad', 'missing'
        for u, v in lines:                                       # a line going down would cross the tag, and the panel shows the copies anyway
            tags.pop(u if spot_y(u) > spot_y(v) else v if spot_y(v) > spot_y(u) else None, None)
        if ask:
            nodes.add(ask)
            looks[name(ask)] = 'gold'
        if k in ('add', 'corner', 'missing') or (k == 'skip' and at != ask):
            looks[name(at)] = 'active'
        used = (at, (ask[0], at[1]), (at[0], ask[1])) if k == 'found' else ()
        rows = [(show(p), f'x{n}', 'good' if p in used else 'active' if p == at and k not in ('ask', 'answer') else 'plain') for p, n in copies.items()]
        cap, sub, hold = words(e, note, seen, i == len(events) - 1)
        seen.add(k)
        sc.frame(GraphView({name(p): spot(p) for p in sorted(nodes)}, lines, styles=looks, edge_styles=line_looks, labels=tags,
                           rings=[(name(at), ACTIVE)] if k in ('add', 'corner', 'skip', 'found', 'missing') else []),
                 cap, sub, hold, legend=legend, counters={'squares': e['squares'] if ask else '-'},
                 side=MapView(rows, 'Stored points', headers=('point', 'copies'), empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for calls, want in SAMPLES:                                  # both first attempts pass LeetCode's example
        assert by_trying(calls) == first_attempt(calls, 'copies') == first_attempt(calls, 'self') == want
    assert by_trying(HARD_COPIES) == [7] and first_attempt(HARD_COPIES, 'copies') == [4]
    assert by_trying(HARD_SELF) == [2] and first_attempt(HARD_SELF, 'self') == [10]
    return [
        (build(HARD_COPIES, 'Hard example: (1,1) is added twice and (6,1) three times, then count (6,6). Answer: 7.', NOTES_COPIES),
         "Go through the different points, and multiply only the copies of the other two corners. That passes LeetCode's example, because the opposite "
         "corner is there only once. Here, it's there twice. You'd return 4, and the right answer is 7."),
        (build(HARD_SELF, 'Hard example: (5,5) is added twice, together with seven other points, then count (5,5). Answer: 2.', NOTES_SELF),
         "Check only that both distances are equal. That passes LeetCode's example, because the point of the question is never stored there. Here, "
         "it's stored twice. Both distances are 0, and you'd count squares without any size. You'd return 10, and the right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: add (3,10), (11,2), (3,2), count (11,10), (14,8), add (11,2), count (11,10)")
    finish(sc, 2013, "Watch how the opposite corner is found, and how the other two places follow from it. At the end, one corner is there twice, so there are two squares.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
