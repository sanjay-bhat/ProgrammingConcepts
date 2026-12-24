#!/usr/bin/env python3
"""#1036 Escape a Large Maze: search a little from both ends, and stop when nobody can be locked in.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The grid has a million by a million squares, so the picture
shows a small window around the square where the search starts.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

FAR = [999999, 999999]
WALL = [[0, 4], [1, 3], [2, 2], [3, 1], [4, 0]]                 # locks in 10 squares
# blocked, source, target, and the window (first row, first column, rows, columns) for each search
MAIN = (WALL, [500, 500], [0, 0], [(497, 497, 7, 7), (0, 0, 7, 7)])
SAMPLES = [([[0, 1], [1, 0]], [0, 0], [0, 2], False), ([], [0, 0], FAR, True)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (search, square) or (kind, search) or 'start' / 'done', and hold the frame.
# 1) Saying no as soon as one of the two is locked in.
HARD_ROOM = (WALL, [0, 0], [2, 1], [(0, 0, 7, 7), (0, 0, 7, 7)])
NOTES_ROOM = {
    'start': "Both squares are behind the same wall. Nobody gets out of there, but does that matter?",
    ('met', 1): "The room is closed, and the source never gets out. It doesn't have to. The target is in here too.",
    'done': "If you only ask whether somebody is locked in, you'd say false. They're locked in together.",
}
# 2) A limit that's too small: as many squares as there are blocked ones.
HARD_LIMIT = ([[0, 7], [1, 8], [2, 9], [3, 10], [2, 11], [1, 12], [0, 13]], [0, 10], FAR, [(0, 5, 5, 11), None])
NOTES_LIMIT = {
    'start': "The wall hangs from the upper edge of the grid like a tent. The source is inside.",
    (1, (0, 9)): "With 7 blocked squares, it's tempting to stop after 7. Here the search has seen 8, and it's still inside.",
    ('locked', 1): "The room has 9 squares. That's more than the 7 blocks around it, but less than the limit of 24.",
    'done': "Stop after 7 squares, and you'd say the source is free. A few blocks can lock in more squares than that.",
}


def really(blocked, source, target):
    """The certain answer on a small grid of 40 by 40. Far corners are pulled in, which changes nothing here."""
    n = 40
    clip = lambda sq: tuple(min(v, n - 1) for v in sq)
    wall, seen, todo = {tuple(b) for b in blocked}, {clip(source)}, [clip(source)]
    while todo:
        r, c = todo.pop()
        for sq in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if min(sq) >= 0 and max(sq) < n and sq not in wall and sq not in seen:
                seen.add(sq)
                todo.append(sq)
    return clip(target) in seen


def free(blocked, start, limit):
    """True if a search from start sees more than `limit` squares."""
    wall, seen, q = {tuple(b) for b in blocked}, {tuple(start)}, deque([tuple(start)])
    while q:
        r, c = q.popleft()
        for sq in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if min(sq) >= 0 and max(sq) < 10 ** 6 and sq not in wall and sq not in seen:
                seen.add(sq)
                q.append(sq)
        if len(seen) > limit:
            return True
    return False


def never_look_for_the_other(blocked, source, target):
    """First attempt 1: yes only if neither of the two is locked in."""
    limit = len(blocked) ** 2 // 2
    return not blocked or free(blocked, source, limit) and free(blocked, target, limit)


def small_limit(blocked, source, target):
    """First attempt 2: whoever sees more squares than there are blocked ones is free."""
    return not blocked or free(blocked, source, len(blocked)) and free(blocked, target, len(blocked))


def trace(blocked, source, target):
    events = []
    st = {'no': 0, 'seen': set(), 'queue': [], 'max': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, no=st['no'], seen=set(st['seen']), queue=list(st['queue']), max=st['max'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isEscapePossible(self, blocked, source, target):
            if not blocked:
                return True

            N = 1_000_000
            block_set = {(b[0], b[1]) for b in blocked}
            max_cells = len(blocked) ** 2 // 2
            st['max'] = max_cells
            rec('start')

            def bfs(start, end):
                sr, sc = start
                er, ec = end
                visited = {(sr, sc)}
                q = deque([(sr, sc)])
                st['no'] += 1
                st['seen'], st['queue'] = visited, q
                rec('begin', start=(sr, sc))
                while q:
                    r, c = q.popleft()
                    if (r, c) == (er, ec):
                        rec('met', cur=(r, c))
                        return True
                    new = []
                    for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < N and 0 <= nc < N and (nr, nc) not in block_set and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            q.append((nr, nc))
                            new.append((nr, nc))
                    rec('look', cur=(r, c), new=new)
                    if len(visited) > max_cells:
                        rec('open')
                        return True
                try:                                           # so the step is tied to the return line
                    return False
                finally:
                    rec('locked')

            try:
                return bfs(source, target) and bfs(target, source)
            finally:
                rec('done')

    got = Solution().isEscapePossible(blocked, source, target)
    assert got == really(blocked, source, target)
    events[-1]['got'] = got
    return events


def words(e, b, note, seen):
    k, n = e['kind'], len(e['seen'])
    who = 'source' if e['no'] == 1 else 'target'
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"{b} blocked squares can lock in at most {b * (b - 1) // 2} others. We stop at a limit of {e['max']}.",
                note or "Whoever can reach more squares than that isn't locked in.", KEY)
    if k == 'begin':
        r, c = e['start']
        return (f"Search number {e['no']} starts at the {who}, row {r}, column {c}.",
                note or ("We only draw the squares around it. The grid has a million rows." if e['no'] == 1
                         else f"The {'source' if e['no'] == 2 else 'target'} is fine. But is the {who} locked in?"), KEY if e['no'] == 2 else 2.0)
    if k == 'look':
        r, c = e['cur']
        m = len(e['new'])
        got = 'nothing new' if m == 0 else 'one new square' if m == 1 else f'{m} new squares'
        return (f"Row {r}, column {c}: {got}. That's {n} so far.",
                note or ("Each square is counted when it goes into the queue, so it's counted only once." if first else ''), KEY if note else 1.9 if first else 1.1)
    if k == 'open':
        return (f"{n} squares are more than {e['max']}. So the {who} isn't locked in.",
                note or "No wall of this length has that much room behind it. The search can stop here.", KEY)
    if k == 'locked':
        return (f"The queue is empty after {n} squares. The {who} is locked in.",
                note or "It never got past the limit, and it didn't meet the other one.", KEY)
    if k == 'met':
        return f"This is the {'target' if e['no'] == 1 else 'source'}. They've met, so there's a way.", note or '', KEY
    if e['got']:
        return "Both searches say yes. The answer is true.", note or "There's a way from the source to the target.", END
    if e['no'] == 1:
        return "The source can't get out, so the answer is false.", note or "The second search isn't needed.", END
    return ("The source is free, but the target isn't. The answer is false.",
            note or "A search from the source alone would have said true.", END)


def build(data, subtitle, notes=None):
    blocked, source, target, windows = data
    sc = Scene('#1036 Escape a Large Maze: is anybody locked in?', subtitle, side_width=260)
    legend = [(ACTIVE, 'looked at now'), (style('gold')[1], 'waiting'), (style('window')[1], 'done'), (style('bad')[1], 'blocked')]
    wall = {tuple(b) for b in blocked}
    results, seen = {}, set()
    for e in trace(blocked, source, target):
        k = e['kind']
        r0, c0, rows, cols = windows[e['no'] - 1] or windows[0]        # before the first search: where the wall is
        note = (notes or {}).get(k) or (notes or {}).get((k, e['no'])) or (notes or {}).get((e['no'], e.get('cur')) if k == 'look' else None, '')
        grid, styles = [], {}
        for r in range(rows):
            line = []
            for c in range(cols):
                sq = (r + r0, c + c0)
                label = 'S' if sq == tuple(source) else 'T' if sq == tuple(target) else 'X' if sq in wall else ''
                look = ('bad' if sq in wall else 'active' if sq == e.get('cur') else 'gold' if sq in e['queue']
                        else 'window' if sq in e['seen'] else 'plain')
                styles[(r, c)] = look
                line.append(label)
            grid.append(line)
        who = 'source' if e['no'] <= 1 else 'target'
        table = DPTableView(grid, row_labels=range(r0, r0 + rows), col_labels=range(c0, c0 + cols), styles=styles,
                            title='The blocked squares' if k == 'start' else f'Around the {who}', max_cell=44, font=17)
        if k == 'open':
            results[e['no']] = 'free'
        elif k in ('locked', 'met'):
            results[e['no']] = 'locked in' if k == 'locked' else 'met'
        looks = {'free': 'good', 'met': 'good', 'locked in': 'bad'}
        side = [('limit', str(e['max'])), ('seen', str(len(e['seen'])), 'active'), ('waiting', str(len(e['queue'])), 'gold')]
        for i, name in ((1, 'source'), (2, 'target')):
            side.append((name, results.get(i, 'not yet'), looks.get(results.get(i))))
        cap, sub, hold = words(e, len(blocked), note, seen)
        sc.frame(table, cap, sub, hold, side=MapView(side, 'The search', headers=('what', 'value')),
                 counters={'seen': f"{len(e['seen'])} / {e['max']}"}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for *data, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert really(*data) == never_look_for_the_other(*data) == small_limit(*data) == want
    assert really(*HARD_ROOM[:3]) is True and never_look_for_the_other(*HARD_ROOM[:3]) is False
    assert really(*HARD_LIMIT[:3]) is False and small_limit(*HARD_LIMIT[:3]) is True
    return [
        (build(HARD_ROOM, 'Hard example: source [0,0] and target [2,1] are behind the same wall. Answer: true.', NOTES_ROOM),
         "The answer is yes if neither of the two is locked in. That sounds right, and it passes both of LeetCode's examples. Here both are locked "
         "in, but in the same room, so you'd say false although they're only three steps apart. That's why each search also looks for the other square."),
        (build(HARD_LIMIT, 'Hard example: 7 blocked squares hang from the edge like a tent. Source [0,10], target [999999,999999]. Answer: false.', NOTES_LIMIT),
         "Stop as soon as you've seen more squares than there are blocked ones: both of LeetCode's examples come out right. Here 7 blocked squares "
         "lock in 9, so you'd stop too early and say true. The limit has to grow with the square of their number."),
    ]


def main():
    args = cli()
    assert never_look_for_the_other(*MAIN[:3]) is False and free(MAIN[0], MAIN[1], 12)      # the source alone would say true
    sc = build(MAIN, 'blocked = [[0,4],[1,3],[2,2],[3,1],[4,0]], source = [500,500], target = [0,0]')
    finish(sc, 1036, "Watch the second search: the source is free, but the target sits behind the wall, and a search from the source alone would never find that out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
