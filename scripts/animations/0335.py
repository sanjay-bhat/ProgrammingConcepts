#!/usr/bin/env python3
"""#335 Self Crossing: check each new line against the ones three, four and five back.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The drawing is to scale. The circle with number i is the
point where line i starts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'                              # LeetCode's examples end after one or two checks
MAIN = [1, 2, 4, 4, 2, 3, 2]
SAMPLES = [([2, 1, 1, 2], True), ([1, 2, 3, 4], False), ([1, 1, 1, 2, 1], True)]
STEP_OF = ((0, 1), (-1, 0), (0, -1), (1, 0))           # north, west, south, east
WAY = ('north', 'west', 'south', 'east')
# Notes are keyed by (kind of step, line) or by the kind, and hold the frame.
NOTES_MAIN = {
    'start': "Line 2 runs parallel to line 0, and a line can't hit the one right before it.",
    ('three', 3): "The path is still growing outward, so there's nothing to hit.",
    ('four', 4): "This is the turn: line 4 is shorter than line 2. From here on, the path is trapped inside.",
    ('five', 5): "Close! If line 4 were one step longer, line 5 would touch the start.",
    'hit': "We only compared a few lengths. The points are just here for the drawing.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Look only at the line three back.
HARD_FOUR = [3, 3, 5, 3, 4]
NOTES_FOUR = {
    ('three', 4): "Checking only three back would end here, with the answer false.",
    'hit': "Line 4 runs along line 0. The first point it touches is the start.",
}
# 2) Look at the lines three and four back.
HARD_FIVE = [1, 2, 3, 4, 5, 7, 4, 5]
NOTES_FIVE = {
    ('three', 6): "Line 6 is shorter than line 4, so this is the turn inward.",
    ('four', 7): "With only the first two checks, the answer would be false.",
    'hit': "Line 2 sticks out into the room, in front of line 4. That can only happen right after the turn.",
}


def walk(d):
    """The corners, and the line that hits, the line that is hit, and the first point they share (or None)."""
    x = y = 0
    corners, seen = [(0, 0)], {(0, 0): 0}
    for i, length in enumerate(d):
        for _ in range(length):
            x, y = x + STEP_OF[i % 4][0], y + STEP_OF[i % 4][1]
            if (x, y) in seen:
                end = corners[-1][0] + STEP_OF[i % 4][0] * length, corners[-1][1] + STEP_OF[i % 4][1] * length
                return corners + [end], (i, seen[x, y], (x, y))
            seen[x, y] = i
        corners.append((x, y))
    return corners, None


def three_back(d, i):
    return d[i] >= d[i - 2] and d[i - 1] <= d[i - 3]


def four_back(d, i):
    return i >= 4 and d[i - 1] == d[i - 3] and d[i] + d[i - 4] >= d[i - 2]


def trace(d):
    events = []

    def rec(kind, i=None):
        events.append(dict(kind=kind, i=i))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isSelfCrossing(self, distance: list[int]) -> bool:
            d = distance
            rec('start')
            for i in range(3, len(d)):
                if d[i] >= d[i - 2] and d[i - 1] <= d[i - 3]:
                    try:                                                 # so this step is tied to the return line
                        return True
                    finally:
                        rec('hit', i)
                rec('three', i)
                if i >= 4 and d[i - 1] == d[i - 3] and d[i] + d[i - 4] >= d[i - 2]:
                    try:
                        return True
                    finally:
                        rec('hit', i)
                if i >= 4:                                               # display only
                    rec('four', i)
                if (i >= 5 and d[i - 2] > d[i - 4] and d[i] + d[i - 4] >= d[i - 2]
                        and d[i - 1] <= d[i - 3] and d[i - 1] + d[i - 5] >= d[i - 3]):
                    try:
                        return True
                    finally:
                        rec('hit', i)
                if i >= 5:                                               # display only
                    rec('five', i)
            return False

    got, (_, hit) = Solution().isSelfCrossing(d), walk(d)
    assert got == (hit is not None) and (not got or events[-1]['i'] == hit[0])
    return events


def why_not(kind, d, i):
    if kind == 'three':
        if d[i] < d[i - 2]:
            return f"It's only {d[i]} long, and line {i - 2} is {d[i - 2]} long. So it stops too early."
        return f"Line {i - 1} is longer than line {i - 3}, so line {i} passes by outside of it."
    if kind == 'four':
        if d[i - 1] != d[i - 3]:
            return f"Lines {i - 1} and {i - 3} aren't equally long, so lines {i} and {i - 4} aren't on the same track."
        return f"They're on the same track, but line {i} stops before it gets there."
    if d[i - 2] <= d[i - 4]:
        return f"Line {i - 2} didn't go past line {i - 4}, so line {i - 5} doesn't stick out."
    if d[i] + d[i - 4] < d[i - 2]:
        return f"Lines {i} and {i - 4} are {d[i] + d[i - 4]} long together, and line {i - 2} is {d[i - 2]}. So it stops too early."
    if d[i - 1] > d[i - 3]:
        return f"Line {i - 1} is longer than line {i - 3}, so line {i} passes by outside of it."
    return f"Line {i} passes by the other end of line {i - 5}."


def words(e, d, hit, note):
    kind, i = e['kind'], e['i']
    if kind == 'start':
        return "The first three lines can never touch each other. So we begin with line 3.", note, KEY
    if kind == 'hit':
        return f"Line {i} hits line {hit[1]}, {('three', 'four', 'five')[i - hit[1] - 3]} lines back. The answer is true.", note, END
    n = {'three': 3, 'four': 4, 'five': 5}[kind]
    lead = f"Line {i} goes {d[i]} {WAY[i % 4]}. " if n == 3 else ''
    return f"{lead}Does it hit line {i - n}? No. {why_not(kind, d, i)}", note, KEY if note else STEP + .8


def build(d, subtitle, notes=None):
    sc = Scene('#335 Self Crossing: three lines to check', subtitle, height=660, side_width=230)
    notes, (corners, hit) = notes or {}, walk(d)
    xs, ys = [x for x, _ in corners], [y for _, y in corners]
    wide, high = 600, 400                                                # the free area for the centers of the circles
    unit = min(wide / (max(xs) - min(xs)), (high - 66) / (max(ys) - min(ys)))
    left = (wide - unit * (max(xs) - min(xs))) / 2 / wide
    place = lambda x, y: (left + unit * (x - min(xs)) / wide, (max(ys) - y) / (max(ys) - min(ys)))
    legend = [(style('good')[1], 'start'), (ACTIVE, 'new line'), (style('window')[1], 'line it could hit'), (style('bad')[1], 'they touch')]
    for e in trace(d):
        kind, i = e['kind'], e['i']
        last = 2 if i is None else i
        other = None if kind == 'start' else hit[1] if kind == 'hit' else i - {'three': 3, 'four': 4, 'five': 5}[kind]
        nodes = {str(t): place(*corners[t]) for t in range(last + 2)}
        text = {str(t): str(t) for t in range(last + 1)} | {str(last + 1): ''}
        styles, looks = {'0': 'good', str(last + 1): 'muted'}, {}
        if i is not None:
            looks[str(i), str(i + 1)] = 'active'
            looks[str(other), str(other + 1)] = 'window'
            styles[str(i)] = 'active'
        if kind == 'hit':
            at = str(corners.index(hit[2])) if hit[2] in corners[:last + 2] else 'x'
            nodes[at] = place(*hit[2])
            text[at] = 'X' if at in ('x', str(last + 1)) else text[at]
            styles[at] = 'bad'
        # the two lines we look at come last, so nothing is drawn over them
        edges = sorted(((str(t), str(t + 1)) for t in range(last + 1)), key=lambda x: (x in looks, looks.get(x) == 'active'))
        view = GraphView(nodes, edges, directed=True, styles=styles, edge_styles=looks, text=text, height=high)
        rows = [(f'line {t}', f'{x} {WAY[t % 4]}', 'active' if t == i else 'window' if t == other else 'muted' if t > last else None) for t, x in enumerate(d)]
        cap, sub, hold = words(e, d, hit, notes.get(kind if kind in ('start', 'hit') else (kind, i), ''))
        sc.frame(view, cap, sub, hold, legend=legend, side=MapView(rows, 'The path', ('', 'length')), counters={'line': f'{last} of {len(d) - 1}'})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    only_three = lambda d: any(three_back(d, i) for i in range(3, len(d)))
    three_or_four = lambda d: any(three_back(d, i) or four_back(d, i) for i in range(3, len(d)))
    for d, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert only_three(d) == three_or_four(d) == want == (walk(d)[1] is not None)
    assert not only_three(HARD_FOUR) and walk(HARD_FOUR)[1] == (4, 0, (0, 0))
    assert not three_or_four(HARD_FIVE) and walk(HARD_FIVE)[1][:2] == (7, 2)
    return [
        (build(HARD_FOUR, 'Hard example: from behind. distance = [3,3,5,3,4]. Answer: true.', NOTES_FOUR),
         "A line can only be hit by the one three lines later, because the others are parallel or too close. That passes all three of LeetCode's examples. "
         "But a parallel line can run on the same track. You'd return false."),
        (build(HARD_FIVE, 'Hard example: a line that sticks out. distance = [1,2,3,4,5,7,4,5]. Answer: true.', NOTES_FIVE),
         "Check three and four lines back. That passes all three of LeetCode's examples, too. Here, the path hits a line five back, right after the turn inward. You'd return false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'distance = [1,2,4,4,2,3,2]', NOTES_MAIN)
    finish(sc, 335, "The circle with a number is where that line starts. Watch how the spiral grows first, and then gets trapped inside its own lines.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
