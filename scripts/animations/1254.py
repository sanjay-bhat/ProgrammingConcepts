#!/usr/bin/env python3
"""#1254 Number of Closed Islands: flood the land that touches the edge, then count the pieces that are left.

The trace comes from running the notebook's Python solution with a recorder added; the algorithm lines are
unchanged. Calls that return at once (water, or outside the grid) are not shown.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ["11111110", "10000110", "10101110", "10000101", "11111110"]      # LeetCode example 1
SAMPLES = [(MAIN, 2), (["00100", "01010", "01110"], 1),
           (["1111111", "1000001", "1011101", "1010101", "1011101", "1000001", "1111111"], 2)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by a square, or by 'start' / 'round' / 'done', and hold the frame.
# 1) Asking all four sides with `and`: the search stops at the first way out, and the rest of the island stays land.
HARD_STOP = ["111111", "100001", "101101", "101011", "101111"]
NOTES_STOP = {
    'start': 'The large island touches the edge at the bottom. From its top left corner, you get there quickly.',
    (1, 4): 'It would be easy to stop as soon as the edge is found. But then this arm would stay land.',
    'done': "Stop the flood at the first way out, and the arm is counted as an island of its own. You'd return 2.",
}
# 2) Turning only the edge squares into water, without following the land inwards.
HARD_EDGE = ["111111", "000101", "110101", "110111", "111111"]
NOTES_EDGE = {
    'start': 'One island touches the edge on the left, with a single square. The rest of it is further in.',
    (1, 1): "This square isn't on the edge itself. But it's linked to one that is, so it's part of the same island.",
    'done': "Turn only the edge squares into water, and the rest of the open island is counted, too. You'd return 2.",
}


def nums(rows):
    return [list(map(int, r)) for r in rows]


def by_looking(grid):
    """The slow, certain answer: collect each island completely, and look if one of its squares is on the edge."""
    m, n, seen, total = len(grid), len(grid[0]), set(), 0
    for a in range(m):
        for b in range(n):
            if grid[a][b] or (a, b) in seen:
                continue
            todo, island = [(a, b)], {(a, b)}
            while todo:
                r, c = todo.pop()
                for x, y in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= x < m and 0 <= y < n and not grid[x][y] and (x, y) not in island:
                        island.add((x, y))
                        todo.append((x, y))
            seen |= island
            total += not any(r in (0, m - 1) or c in (0, n - 1) for r, c in island)
    return total


def stops_early(grid):
    """First attempt 1: is the island closed on all sides? `and` stops at the first side that says no."""
    m, n = len(grid), len(grid[0])

    def closed(r, c):
        if not (0 <= r < m and 0 <= c < n):
            return False
        if grid[r][c]:
            return True
        grid[r][c] = 1
        return closed(r + 1, c) and closed(r - 1, c) and closed(r, c + 1) and closed(r, c - 1)
    return sum(closed(r, c) for r in range(m) for c in range(n) if not grid[r][c])


def edge_only(grid):
    """First attempt 2: turn the edge squares into water, but not the land behind them."""
    m, n = len(grid), len(grid[0])
    dry = [[1 if r in (0, m - 1) or c in (0, n - 1) else grid[r][c] for c in range(n)] for r in range(m)]
    return by_looking(dry)


def trace(rows):
    events, calls, st = [], [], dict(wet={}, count=0, now='edge')

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=list(calls), wet=dict(st['wet']), count=st['count'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def closedIsland(self, grid: list[list[int]]) -> int:
            rows, cols = len(grid), len(grid[0])
            rec('start')

            def flood(r: int, c: int) -> None:
                if r < 0 or r >= rows or c < 0 or c >= cols or grid[r][c] != 0:
                    return
                calls.append((r, c))                             # display only
                st['wet'][r, c] = st['now']                      # display only
                grid[r][c] = 1
                rec('flood', cell=(r, c))
                flood(r+1,c); flood(r-1,c); flood(r,c+1); flood(r,c-1)
                calls.pop()                                      # display only

            for r in range(rows): flood(r, 0); flood(r, cols-1)
            for c in range(cols): flood(0, c); flood(rows-1, c)
            rec('round', left=sum(row.count(0) for row in grid))

            count = 0
            for r in range(1, rows-1):
                for c in range(1, cols-1):
                    if grid[r][c] == 0:
                        st['now'] = count + 1                    # display only
                        flood(r, c)
                        count += 1
                        st['count'] = count                      # display only
                        rec('closed', size=sum(v == count for v in st['wet'].values()))
            try:
                return count
            finally:
                rec('done')

    assert Solution().closedIsland(nums(rows)) == by_looking(nums(rows)) == events[-1]['count']
    return events


def words(e, notes, seen):
    k = e['kind']
    note = notes.get(e['cell'] if k == 'flood' else k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return 'Which islands have water all around? The ones that never touch the edge of the grid.', note or 'So get rid of all the others first. Go round the edge, and flood the land you meet there.', KEY
    if k == 'flood':
        r, c = e['cell']
        where = e['wet'][r, c]
        if len(e['calls']) == 1:
            if where == 'edge':
                return (f'Row {r}, column {c} is land on the edge. Turn it into water, and follow the land from here.' if first else f'Row {r}, column {c} is land on the edge, too. Flood it.',
                        note or ('An island with a square on the edge is not closed, whatever the rest of it looks like.' if first else ''), KEY if note or first else STEP)
            new = 'inner' not in seen
            seen.add('inner')
            return f'Row {r}, column {c} is still land, so this island is closed. Flood it, so that we count it only once.', note, KEY if new or note else 1.9
        return f'Row {r}, column {c} is linked to it. Flood it, too.', note, KEY if note else .7
    if k == 'round':
        t = e['left']
        return (f"That's the whole edge done. {t} squares of land are left." if t != 1 else "That's the whole edge done. One square of land is left.",
                note or ('None of them is' if t != 1 else "It isn't") + ' linked to the edge. So every island that we meet from now on is a closed one.', KEY)
    if k == 'closed':
        size = 'one square' if e['size'] == 1 else f"{e['size']} squares"
        return f"The island is flooded completely: {size}. Closed islands so far: {e['count']}.", '', 1.9
    n = e['count']
    return f"No land is left. The answer is {n}.", note or 'Each square was flooded at most once.', END


def build(rows, subtitle, notes=None):
    sc = Scene('#1254 Number of Closed Islands', subtitle, side_width=230)
    legend = [(ACTIVE, 'flooded now'), (style('window')[1], 'touched the edge'), (style('good')[1], 'closed island'), (style('land')[1], 'land')]
    seen = set()
    for e in trace(rows):
        cells = []
        for r, row in enumerate(rows):
            cells.append([])
            for c, v in enumerate(row):
                w = e['wet'].get((r, c))
                cells[-1].append({'water': True} if v == '1' else {'style': 'land', 'label': '0'} if w is None else
                                 {'style': 'window', 'label': '1'} if w == 'edge' else {'style': 'good', 'label': '1', 'sub': f'no. {w}'})
        rings = [(e['cell'], ACTIVE, 5)] if e['kind'] == 'flood' else []
        cap, sub, hold = words(e, notes or {}, seen)
        base = {'start': 'not started', 'round': 'edge done', 'done': 'finished'}.get(e['kind'], 'looking inside' if 'inner' in seen else 'going round the edge')
        sc.frame(GridView(cells, outlines=rings, bridges=False, cell=60), cap, sub, hold,
                 side=StackView([f'flood({r},{c})' for r, c in e['calls']], 'Open calls', base=base, empty='(none)'),
                 counters={'closed islands': e['count']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for rows, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert stops_early(nums(rows)) == edge_only(nums(rows)) == by_looking(nums(rows)) == want
    assert by_looking(nums(HARD_STOP)) == 1 and stops_early(nums(HARD_STOP)) == 2
    assert by_looking(nums(HARD_EDGE)) == 1 and edge_only(nums(HARD_EDGE)) == 2
    return [
        (build(HARD_STOP, 'Hard example: the open island has a second arm. Answer: 1.', NOTES_STOP),
         "Ask the four sides \"are you closed?\", and join the answers with and. All of LeetCode's examples come out right. But and stops at the first no. Here, the way down "
         "reaches the edge, so the search never goes right. The arm at the top stays land, and is counted as a closed island. You'd return 2."),
        (build(HARD_EDGE, 'Hard example: only one square is on the edge. Answer: 1.', NOTES_EDGE),
         "Turn all the edge squares into water, and count the islands that are left. That passes all of LeetCode's examples, too. Here, it cuts off one square of the open island, "
         "and the rest looks closed. You'd return 2. The flood has to follow the land inwards."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1. 0 = land, slashed = water. Land is linked up, down, left and right.')
    finish(sc, 1254, "Watch the order: first, everything that touches the edge goes under water. After that, there's nothing to check any more, only to count.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
