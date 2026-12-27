#!/usr/bin/env python3
"""#296 Best Meeting Point: the friend in the middle, once for the rows and once for the columns.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def rows_of(*lines):
    return [[int(c) for c in line] for line in lines]


MAIN = rows_of('10001', '00000', '00100')                        # LeetCode example 1
SAMPLES = [(MAIN, 6), ([[1, 1]], 1)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, 'rows' or 'cols'), or by the kind alone, and hold the frame.
# 1) Taking the average.
HARD_AVERAGE = rows_of('10000000', '10000001', '10000001', '10000001')
NOTES_AVERAGE = {
    'start': "Four friends live on the left side, and three live far away on the right.",
    ('middle', 'cols'): "The average column would be 3. There, all seven would have to walk.",
    ('walked', 'cols'): "Three friends walk 7 steps each, and four stay at home. The average would cost 24 instead of 21.",
    'done': "The average is wrong for the rows as well. In total, you'd get 31.",
}
# 2) Writing down each row and column only once.
HARD_ONCE = rows_of('1000011', '0000011', '0010000', '0000010')
NOTES_ONCE = {
    'start': "Several friends live in the same column here. Each of them has to walk.",
    ('middle', 'cols'): "Five of the seven live in the columns 5 and 6. Write down each column once, and it's 0, 2, 5, 6. You'd choose 2.",
    'done': "With each row and column only once, you'd get 25.",
}


def homes(grid):
    return [(r, c) for r, line in enumerate(grid) for c, v in enumerate(line) if v]


def by_trying(grid):
    """The certain answer for the check: try every square of the grid."""
    return min(sum(abs(r - a) + abs(c - b) for a, b in homes(grid)) for r in range(len(grid)) for c in range(len(grid[0])))


def with_rule(grid, rule):
    return sum(sum(abs(x - rule(line)) for x in line) for line in zip(*homes(grid)))


def average(line):
    """First attempt 1: the average, rounded down."""
    return sum(line) // len(line)


def each_once(line):
    """First attempt 2: the middle of the different values. If there are two, it's the left one."""
    different = sorted(set(line))
    return different[(len(different) - 1) // 2]


def trace(grid):
    events = []
    st = dict(rows=[], cols=[], at=None, middle={}, cost={})

    def rec(kind, way=None):
        events.append(dict(kind=kind, way=way, at=st['at'], rows=list(st['rows']), cols=list(st['cols']),
                           middle=dict(st['middle']), cost=dict(st['cost'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minTotalDistance(self, grid: list[list[int]]) -> int:
            m, n = len(grid), len(grid[0])
            rows, cols = [], []
            st.update(rows=rows, cols=cols)                      # display only
            rec('start')

            for r in range(m):
                for c in range(n):
                    if grid[r][c] == 1:
                        rows.append(r)
                st['at'] = r                                     # display only
                rec('scan', 'rows')

            for c in range(n):
                for r in range(m):
                    if grid[r][c] == 1:
                        cols.append(c)
                st['at'] = c                                     # display only
                rec('scan', 'cols')

            st['at'] = None                                      # display only

            def walk(lines):
                middle = lines[len(lines) // 2]
                way = 'rows' if lines is rows else 'cols'        # display only
                st['middle'][way] = middle                       # display only
                rec('middle', way)
                st['cost'][way] = sum(abs(x - middle) for x in lines)        # display only
                try:                                             # so the step is tied to the return line
                    return sum(abs(x - middle) for x in lines)
                finally:
                    rec('walked', way)

            total = walk(rows) + walk(cols)                      # display only: the return line, in two parts
            rec('done')
            return total

    assert Solution().minTotalDistance(grid) == by_trying(grid)
    return events


def many(k, word='friend'):
    return f"{['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven'][k]} {word}{'' if k == 1 else 's'}"


def words(e, grid, note, seen):
    kind, way, at = e['kind'], e['way'], e['at']
    line = e[way] if way else []
    name = {'rows': 'row', 'cols': 'column'}.get(way)
    hold = KEY if note else STEP
    if kind == 'start':
        return f"{many(len(homes(grid))).capitalize()} want to meet. We look for the best row and the best column, one after the other.", note or "Walking up and down has nothing to do with walking left and right.", KEY
    if kind == 'scan':
        k = line.count(at)
        if not k:
            return f"Nobody lives in {name} {at}.", note, KEY if note else QUICK * 2
        text = f"{many(k).capitalize()} in {name} {at}. We write down {', '.join([str(at)] * k)}."
        if way == 'cols' and 'cols' not in seen:
            return text, note or "Now we go column by column, so this list comes out in order, too.", KEY
        return text, note or ("Each friend gets an entry of their own, because each one has to walk." if k > 1 and 'many' not in seen else ''), KEY if note or k > 1 and 'many' not in seen else STEP
    if kind == 'middle':
        k = len(line) // 2
        return f"The list is in order. The friend in the middle has {name} {e['middle'][way]}, so that's the best {name}.", note or f"One step to either side would help {many(max(k, len(line) - 1 - k))} at most, and cost the others a step.", KEY
    if kind == 'walked':
        steps = [abs(x - e['middle'][way]) for x in line]
        return f"To get to {name} {e['middle'][way]}, they walk {', '.join(map(str, steps[:-1]))} and {steps[-1]} steps. That's {e['cost'][way]}.", note, hold
    a, b = e['middle']['rows'], e['middle']['cols']
    empty = not grid[a][b]
    return f"They meet at row {a}, column {b}. Together, they walk {e['cost']['rows']} and {e['cost']['cols']}, and that's {sum(e['cost'].values())}.", note or ("Nobody lives there, and it's still the best place." if empty else ''), END


def build(grid, subtitle, notes=None):
    sc = Scene('#296 Best Meeting Point: the friend in the middle', subtitle, height=640)
    notes, seen = notes or {}, set()
    legend = [(style('window')[1], 'home'), (ACTIVE, 'just written down'), (style('good')[1], 'middle, best place')]
    for e in trace(grid):
        kind, way, at, mid = e['kind'], e['way'], e['at'], e['middle']
        cap, sub, hold = words(e, grid, notes.get((kind, way)) or notes.get(kind, ''), seen)
        seen.add(way)
        if kind == 'scan' and e[way].count(at) > 1:
            seen.add('many')
        cells = []
        for r, line in enumerate(grid):
            cells.append([])
            for c, v in enumerate(line):
                here = kind == 'scan' and (r if way == 'rows' else c) == at
                best = [(r == mid['rows']) if 'rows' in mid else None, (c == mid['cols']) if 'cols' in mid else None]
                spot = all(b for b in best if b is not None) and any(b is not None for b in best)
                look = 'active' if here and v else 'gold' if here else 'good' if spot else 'window' if v else 'plain'
                cells[-1].append({'style': look, 'label': '1' if v else ''})
        views = [GridView(cells, bridges=False, cell=44 if len(grid) > 3 else 52)]
        for key, title in (('rows', 'rows   '), ('cols', 'columns')):
            line = e[key]
            if not line:
                continue
            look = {i: 'active' if kind == 'scan' and way == key and x == at else 'window' for i, x in enumerate(line)}
            if key in mid:
                look = {i: 'good' if i == len(line) // 2 else 'plain' for i in range(len(line))}
            views.append(ArrayView(line, look, title=title, indices=False, cell=40))
        sc.frame(views, cap, sub, hold, legend=legend, counters={{'rows': 'rows', 'cols': 'columns'}[k]: v for k, v in e['cost'].items()})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for grid, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_trying(grid) == with_rule(grid, average) == with_rule(grid, each_once) == want
    assert by_trying(HARD_AVERAGE) == 27 and with_rule(HARD_AVERAGE, average) == 31
    assert by_trying(HARD_ONCE) == 16 and with_rule(HARD_ONCE, each_once) == 25
    return [
        (build(HARD_AVERAGE, 'Hard example: two villages, with four friends and three friends. Answer: 27.', NOTES_AVERAGE),
         "Take the average of the rows and of the columns, rounded down. That passes both of LeetCode's examples. Here, it leads to a place between the two villages, "
         "where everybody has to walk. You'd return 31. The answer is 27."),
        (build(HARD_ONCE, 'Hard example: seven friends, and several of them share a column. Answer: 16.', NOTES_ONCE),
         "Write down which rows and columns have a home, each one once, and take the middle of those. That passes both of LeetCode's examples. "
         "Here, most friends live on the right, and the list doesn't show it any more. You'd return 25. The answer is 16."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: grid = [[1,0,0,0,1],[0,0,0,0,0],[0,0,1,0,0]]')
    finish(sc, 296, "Watch the two lists. In each one, the friend in the middle decides, and it doesn't matter how far away the others are.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
