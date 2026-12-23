#!/usr/bin/env python3
"""#253 Meeting Rooms II: at every start, has the earliest meeting still on the list ended?

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The code only counts. The drawing also
says who sits where: a meeting that reuses a room takes the one freed by the end
the code has just used up.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[0, 30], [5, 10], [15, 20]]                             # LeetCode example 1
SAMPLES = [(MAIN, 2), ([[7, 10], [2, 4]], 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, which start) and hold the frame.
# 1) <= in place of <: a meeting that starts exactly when another one ends gets its own room.
HARD_TOUCH = [[10, 12], [9, 10], [11, 12], [10, 11]]
NOTES_TOUCH = {
    ('look', 1): "They touch at 10. One group walks out as the next one walks in.",
    ('look', 2): "A second meeting at 10. Only one group walked out at 10, and that room is taken again.",
    ('look', 3): "Touching again, this time at 11.",
    'done': "Use less than or equal, and the meetings that only touch would count as clashing. You'd answer 3.",
}
# 2) Comparing each meeting only with the one that started just before it.
HARD_LONG = [[6, 9], [0, 20], [11, 14], [1, 4], [12, 15], [5, 10]]
NOTES_LONG = {
    ('reuse', 2): "The long meeting from 0 to 20 is still going on in room 1, two meetings back.",
    ('new', 3): "Three at once: 0 to 20, 5 to 10 and 6 to 9. If you only look at the one just before, you forget the long one.",
    ('reuse', 4): "Two meetings are over by now, but we only need one of the rooms.",
    ('reuse', 5): "And here's the other one. An end stays on the list until somebody needs that room.",
    'done': "Compare each meeting only with the one before it, and you'd answer 2.",
}


def busiest(intervals):
    """The slow, certain answer: at every start, count the meetings going on."""
    return max(sum(a <= s < b for a, b in intervals) for s, _ in intervals)


def touching_clashes(intervals):
    """First attempt 1: the notebook's code with <= where it has <."""
    ends = sorted(b for _, b in intervals)
    rooms = p = 0
    for s in sorted(a for a, _ in intervals):
        if s <= ends[p]:
            rooms += 1
        else:
            p += 1
    return rooms


def neighbours_only(intervals):
    """First attempt 2: how many meetings in a row overlap the one just before them?"""
    ivs = sorted(intervals)
    best = run = 1
    for (_, e), (s, _) in zip(ivs, ivs[1:]):
        run = run + 1 if s < e else 1
        best = max(best, run)
    return best


def trace(intervals):
    events = []
    st = {'k': None}

    def rec(kind, starts, ends, rooms, end_ptr, **kw):
        events.append(dict(kind=kind, k=st['k'], starts=starts, ends=ends, rooms=rooms, end_ptr=end_ptr, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def minMeetingRooms(self, intervals: list[list[int]]) -> int:
            starts = sorted(i[0] for i in intervals)
            ends = sorted(i[1] for i in intervals)
            rec('start', starts, ends, 0, 0)

            rooms = 0
            end_ptr = 0
            for start in starts:
                st['k'] = 0 if st['k'] is None else st['k'] + 1
                rec('look', starts, ends, rooms, end_ptr)
                if start < ends[end_ptr]:
                    rooms += 1
                    rec('new', starts, ends, rooms, end_ptr)
                else:
                    end_ptr += 1
                    rec('reuse', starts, ends, rooms, end_ptr)
            try:                                               # so the step is tied to the return line
                return rooms
            finally:
                rec('done', starts, ends, rooms, end_ptr)

    assert Solution().minMeetingRooms(intervals) == busiest(intervals)
    return events


class Column(View):
    """Views on top of each other, closer together than the scene would put them."""

    def __init__(self, *views):
        self.views = list(views)

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.views:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + 6
        self.used = y - y0 - 6


def span(m):
    return f'{m[0]}-{m[1]}'


def words(e, notes, seen):
    k, n = e['kind'], e['k']
    note = (notes or {}).get('done' if k == 'done' else (k, n))
    own = notes is None
    if k == 'start':
        return ("Put the start times in one sorted list, and the end times in another.",
                "It doesn't matter which end belongs to which start. We only count.", KEY if own else STEP)
    s = e['starts'][n]
    if k == 'look':
        end = e['ends'][e['end_ptr']]
        note = note or ("Is it over by then?" if own and n else '')
        return f"A meeting starts at {s}. The earliest end that isn't used up is {end}.", note, KEY if note and not own else STEP
    if k == 'new':
        end = e['ends'][e['end_ptr']]
        why = "Nobody has finished yet." if own and n else ""
        return f"{s} is before {end}, so no room is free. Open room {e['rooms']}.", note or why, KEY if note else STEP
    if k == 'reuse':
        end = e['ends'][e['end_ptr'] - 1]
        first = own and 'reuse' not in seen
        seen.add('reuse')
        when = f"The meeting that ends at {end} is over at {s}" if end == s else f"The meeting that ended at {end} is over"
        return (f"{when}, so take its room. No new one is needed.",
                note or ("Use up that end by moving to the next one, so nobody else takes the same room." if first else ''), KEY if note or first else STEP)
    r = e['rooms']
    return (f"Every meeting has a room, so {r} {'rooms are' if r > 1 else 'room is'} enough.",
            note or "The sorting takes the most time. The walk itself is one step per meeting.", END)


def build(intervals, subtitle, notes=None):
    sc = Scene('#253 Meeting Rooms II: starts against ends', subtitle, side_width=270)
    legend = [(ACTIVE, 'being compared'), (style('muted')[1], 'used up')]
    order, by_end = sorted(intervals), sorted(range(len(intervals)), key=lambda j: sorted(intervals)[j][1])
    room, seen = {}, set()
    for e in trace(intervals):
        k, n, p = e['kind'], e['k'], e['end_ptr']
        if k == 'new':
            room[n] = e['rooms'] - 1
        if k == 'reuse':
            room[n] = room[by_end[p - 1]]                      # the meeting whose end was just used up
            assert order[by_end[p - 1]][1] <= order[n][0]
        bars = []
        for j, (a, b) in enumerate(order):
            st = f'region{room[j]}' if j in room else 'active' if j == n else 'plain'
            bars.append((a, b, f'{a}-{b}', st))
        now = k in ('look', 'new', 'reuse')
        ss = {j: 'muted' for j in range(len(order)) if n is not None and (j < n or k == 'done')}
        se = {j: 'muted' for j in range(p)}
        if now:
            ss[n] = 'active'
            se[p - 1 if k == 'reuse' else p] = 'active'
        rows = {}
        for j in sorted(room):
            rows.setdefault(room[j], []).append(span(order[j]))
        side = [(f'room {r + 1}', ', '.join(v), f'region{r}') for r, v in rows.items()]
        cap, sub, hold = words(e, notes, seen)
        ends_ptr = {'end_ptr': p} if p < len(order) else {}
        sc.frame([IntervalView(bars, lo=min(a for a, _ in order), hi=max(b for _, b in order), marker=e['starts'][n] if now else None),
                  Column(ArrayView(e['starts'], ss, title='starts', indices=False, cell=36),
                         ArrayView(e['ends'], se, pointers=ends_ptr, title='ends  ', indices=False, cell=36))],
                 cap, sub, hold, side=MapView(side, 'Rooms', headers=('room', 'meetings'), empty='(none open yet)'),
                 counters={'rooms': e['rooms']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for ivs, want in SAMPLES:                                  # both first attempts pass both samples
        assert busiest(ivs) == touching_clashes(ivs) == neighbours_only(ivs) == want
    assert busiest(HARD_TOUCH) == 2 and touching_clashes(HARD_TOUCH) == 3
    assert busiest(HARD_LONG) == 3 and neighbours_only(HARD_LONG) == 2
    return [
        (build(HARD_TOUCH, 'Hard example: meetings that start exactly when another one ends. Answer 2.', NOTES_TOUCH),
         "Meetings that touch: one starts at the very moment another ends. Writing less than or equal passes both samples, where "
         "nothing touches, but here it answers 3. The answer is 2."),
        (build(HARD_LONG, 'Hard example: a long meeting keeps going behind the short ones. Answer 3.', NOTES_LONG),
         "One long meeting runs behind all the short ones. Comparing each meeting only with the one that started before it passes both "
         "samples, but here it answers 2. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'intervals = [[0,30],[5,10],[15,20]]. How many rooms do we need?')
    finish(sc, 253, "Watch what happens at 15: the meeting that ended at 10 has left its room, so the third meeting moves in and no new room is opened.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
