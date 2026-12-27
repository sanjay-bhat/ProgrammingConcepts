#!/usr/bin/env python3
"""#356 Line Reflection: the edges give the only possible line, and a set knows the partners.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The picture has a column for every half step, so that a
line between two whole numbers can be drawn, too.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = [[1, 1], [5, 1], [2, 3], [4, 3], [3, 2]]
SAMPLES = [([[1, 1], [-1, 1]], True), ([[1, 1], [-1, -1]], False)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's examples.
# Notes are keyed by (kind of step, number of the point), or by the kind alone, and hold the frame.
# 1) Calculating the middle with whole numbers.
HARD_HALF = [[1, 1], [4, 1], [2, 3], [3, 3], [4, 2], [1, 2]]
NOTES_HALF = {
    'edges': "The line is at two and a half, between two whole numbers. We don't even need to know that.",
    ('ok', 0): "With 5 divided by 2, rounded down, the line would be at 2. Then the partner of 1 would be 3, and that isn't there.",
    ('ok', 2): "These two are right next to the line, one on each side.",
    'done': "No point is on the line, and that's fine. A rounded middle would have said false at the very first point.",
}
# 2) Taking the average of all x as the middle.
HARD_TWICE = [[1, 1], [5, 1], [1, 1], [3, 2], [1, 3], [5, 3]]
NOTES_TWICE = {
    'store': "The point 1, 1 is in the list twice. The set has it only once, so there are 5 points.",
    'edges': "The average of all six x would be 2.67, because 1 is counted three times. The edges don't care about that.",
    ('ok', 2): "It's the same point as before, so we get the same answer. It doesn't need a second partner.",
    'done': "If you use the average, or count how often each point is there, you'd say false.",
}


def by_folding(points):
    """The slow, certain answer: fold at every middle between two columns, and compare the sets."""
    s = {(2 * x, y) for x, y in points}                          # doubled, so that every middle is a whole number
    return any({(a + b - x, y) for x, y in s} == s for a, _ in s for b, _ in s)


def rounded(points):
    """First attempt 1: the middle as a whole number."""
    s = {(x, y) for x, y in points}
    middle = (min(x for x, _ in s) + max(x for x, _ in s)) // 2
    return all((2 * middle - x, y) in s for x, y in s)


def average(points):
    """First attempt 2: the average of all x as the middle, multiplied out so that nothing is rounded."""
    s, n, total = {(x, y) for x, y in points}, len(points), sum(x for x, _ in points)
    return all((2 * total - n * x) % n == 0 and ((2 * total - n * x) // n, y) in s for x, y in s)


def trace(points):
    events = []
    st = dict(total=None, k=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isReflected(self, points: list[list[int]]) -> bool:
            rec('start')
            seen = {(x, y) for x, y in points}
            rec('store', many=len(seen))
            smallest = min(x for x, y in points)
            largest = max(x for x, y in points)

            total = smallest + largest
            st['total'] = total                                  # display only
            rec('edges', smallest=smallest, largest=largest)

            for x, y in points:
                st['k'] = 0 if st['k'] is None else st['k'] + 1  # display only
                rec('ask', x=x, y=y)
                if (total - x, y) not in seen:
                    rec('missing', x=x, y=y)
                    return False
                rec('ok', x=x, y=y)                              # display only
            try:                                                 # so the last step is tied to the return line
                return True
            finally:
                rec('done')

    assert Solution().isReflected(points) == by_folding(points)
    return events


def words(e, points, notes):
    kind, k = e['kind'], e['k']
    note = notes.get((kind, k)) or notes.get(kind, '')
    if kind == 'start':
        return (f"{len(points)} points. Is there a vertical line to fold the paper at, so that each point lands on a point?",
                note or "We could try many lines. But only one of them can work, and we can find it without trying.", KEY)
    if kind == 'store':
        return ("Put all the points into a set. It answers \"is this point there?\" without a search.", note, KEY if note else STEP)
    if kind == 'edges':
        a, b = e['smallest'], e['largest']
        return (f"The left edge is {a} and the right edge is {b}. A mirror swaps them, so each pair has to add up to {a + b}.",
                note or "So the line is halfway between the edges. No other line can work.", KEY)
    x, y = e.get('x'), e.get('y')
    if kind == 'ask':
        return (f"The point {x}, {y}. Its partner is at {e['total']} minus {x}, so {e['total'] - x}, at the same height.", note, STEP)
    if kind == 'ok':
        p = e['total'] - x
        if p == x:
            return (f"It lands on itself, because it's right on the line. And it's in the set, of course.", note, KEY)
        return (f"Is {p}, {y} in the set? Yes, it's there.", note, KEY if note or k == 0 else STEP)
    if kind == 'missing':
        return (f"Is {e['total'] - x}, {y} in the set? No. So there's no such line.", note, END)
    return ("Every point has its partner. The answer is true.", note or "Two looks at each point were enough: one to store it, and one to ask for its partner.", END)


def build(points, subtitle, notes=None):
    sc = Scene('#356 Line Reflection: one line, and a set', subtitle, side_width=250)
    left, right = min(x for x, _ in points), max(x for x, _ in points)
    low, high = min(y for _, y in points), max(y for _, y in points)
    cols = [left + c / 2 for c in range(2 * (right - left) + 1)]
    at = lambda x, y: (high - y, 2 * (x - left))
    legend = [(style('window')[1], 'point'), (ACTIVE, 'we check this'), (style('good')[1], 'its partner'), (style('gold')[1], 'the line')]
    for e in trace(points):
        kind, total = e['kind'], e['total']
        values = [['' for _ in cols] for _ in range(low, high + 1)]
        looks = {(r, c): 'muted' for r in range(len(values)) for c in range(len(cols))}
        if total is not None:
            for r in range(len(values)):
                looks[r, total - 2 * left] = 'gold'
        for x, y in points:
            r, c = at(x, y)
            values[r][c] = '●'
            looks[r, c] = 'window'
        if kind == 'edges':
            looks.update({at(x, y): 'active' for x, y in points if x in (left, right)})
        links = []
        if kind in ('ask', 'ok', 'missing'):
            me, other = at(e['x'], e['y']), at(total - e['x'], e['y'])
            looks[me] = 'active'
            if kind == 'ok':
                looks[other] = 'good'
            if kind == 'missing':
                looks[other] = 'bad'
            if other != me:
                links = [dict(src=me, dst=other, color=ACTIVE if kind == 'ask' else style('good' if kind == 'ok' else 'bad')[1])]
        labels = [str(int(c)) if c == int(c) else ('' if total != 2 * c else str(c)) for c in cols]
        rows = []
        for k, (x, y) in enumerate(points):
            now = e['k'] is not None and k <= e['k']
            done = now and (k < e['k'] or kind in ('ok', 'done'))
            rows.append((f'{x}, {y}', f'{total - x}, {y}' + (' ✓' if done else ' ?') if now else '', 'good' if done else 'active' if now else 'plain'))
        cap, sub, hold = words(e, points, notes or {})
        sc.frame(DPTableView(values, row_labels=[f'y={y}' for y in range(high, low - 1, -1)], col_labels=labels, styles=looks, links=links, max_cell=54),
                 cap, sub, hold, legend=legend, counters={'each pair adds up to': total} if total is not None else None,
                 side=MapView(rows, 'The list', headers=('point', 'partner')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for points, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert by_folding(points) == rounded(points) == average(points) == want
    assert by_folding(HARD_HALF) and not rounded(HARD_HALF)
    assert by_folding(HARD_TWICE) and not average(HARD_TWICE)
    return [
        (build(HARD_HALF, 'Hard example: the edges are 1 and 4, so the line is at 2.5. Answer: true.', NOTES_HALF),
         "Calculate the middle of the edges with whole numbers, and measure from there. In both of LeetCode's examples, the middle is exactly 0, so you pass "
         "them. Here, it's 2.5, and a rounded 2 gives false. If you keep the sum of the edges, there's nothing to round."),
        (build(HARD_TWICE, 'Hard example: the point 1, 1 is in the list twice. Answer: true.', NOTES_TWICE),
         "Take the average of all x as the middle. That passes LeetCode's examples as well. But here, one point is there twice, and it pulls the average "
         "to the left, from 3 to 2.67. The answer would be false. The right answer is true, because a repeated point is still only one point."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Five points. One column for every half step, so that the line can be anywhere.')
    finish(sc, 356, "Watch the two edges. A mirror has to swap them, and that leaves only one possible line. From then on, we only look up partners.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
