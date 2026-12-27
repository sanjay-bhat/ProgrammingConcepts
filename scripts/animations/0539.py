#!/usr/bin/env python3
"""#539 Minimum Time Difference: tick off the minutes of the day, then measure the gaps around the circle.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = ['05:10', '23:50', '12:30', '00:05']                      # LeetCode's examples have only two different times
SAMPLES = [(['23:59', '00:00'], 1), (['00:00', '23:59', '00:00'], 0)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, time), or by the kind alone, and hold the frame.
# 1) Sort, and compare the neighbours both ways around the clock, but forget that the last and the first are neighbours too.
HARD_LAST = ['00:20', '11:45', '23:55', '06:30', '17:00']
NOTES_LAST = {
    ('gap', '23:55'): "The way around the clock is longer for each of these pairs. If we stopped here, the answer would be 315.",
    'midnight': "In the sorted list, the last and the first time are at opposite ends. On the clock, they're neighbours.",
    'done': "Five times on a circle have five gaps. Compare only the four pairs in the list, and you'd get 315.",
}
# 2) Read 00:00 as 24:00, and leave everything else as it is.
HARD_ZERO = ['16:40', '00:01', '08:20', '00:00', '21:15']
NOTES_ZERO = {
    ('tick', '00:00'): "Midnight is minute 0. It's a time like any other.",
    ('gap', '00:01'): "Read 00:00 as 24:00, and it would be far away from 00:01, at the other end of the day.",
    'done': "Move 00:00 to the end of the day, and the closest two are torn apart. You'd get 165.",
}


def minutes(t):
    return int(t[:2]) * 60 + int(t[3:])


def by_all_pairs(times):
    """The slow, certain answer: every two times, and both ways around the clock."""
    ms = [minutes(t) for t in times]
    return min(min((a - b) % 1440, (b - a) % 1440) for i, a in enumerate(ms) for b in ms[:i])


def neighbours_only(times):
    """First attempt 1: sorted neighbours, both ways around, but not the last with the first."""
    ms = sorted(minutes(t) for t in times)
    return min(min(b - a, 1440 - (b - a)) for a, b in zip(ms, ms[1:]))


def midnight_as_24(times):
    """First attempt 2: 00:00 counts as 24:00, then sorted neighbours."""
    ms = sorted(minutes(t) or 1440 for t in times)
    return min(b - a for a, b in zip(ms, ms[1:]))


def trace(times):
    events = []
    st = dict(ticked=[], gaps=[], best=None)
    name = {minutes(t): t for t in times}

    def rec(kind, **kw):
        events.append(dict(kind=kind, ticked=list(st['ticked']), gaps=list(st['gaps']), best=st['best'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMinDifference(self, timePoints: list[str]) -> int:
            DAY = 24 * 60
            seen = [False] * DAY
            rec('start')
            for time in timePoints:
                minute = int(time[:2]) * 60 + int(time[3:])
                if seen[minute]:
                    return 0
                seen[minute] = True
                st['ticked'].append(time)                            # display only
                rec('tick', time=time, minute=minute)
            best, first, previous = DAY, -1, -1
            for minute in range(DAY):
                if not seen[minute]:
                    continue
                if first == -1:
                    first = minute
                    rec('first', time=name[minute], minute=minute)
                else:
                    was = best                                       # display only
                    best = min(best, minute - previous)
                    st['gaps'].append((name[previous], name[minute], minute - previous))   # display only
                    st['best'] = best                                # display only
                    rec('gap', time=name[minute], minute=minute, before=previous, was=was)
                previous = minute
            try:                                                     # so the last steps are tied to the return line
                return min(best, first + DAY - previous)
            finally:
                last = first + DAY - previous
                st['gaps'].append((name[previous], name[first], last))
                st['best'], was = min(best, last), best
                rec('midnight', time=name[first], minute=first, before=previous, was=was)
                rec('done')

    assert Solution().findMinDifference(list(times)) == by_all_pairs(times)
    return events


def words(e, notes, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    note = notes.get((k, e.get('time'))) or notes.get(k)
    hold = KEY if note else STEP
    if k == 'start':
        return "A day has 1,440 minutes, and each of them gets one place on this circle.", note or "Every time in the list ticks off its own place.", hold
    if k == 'tick':
        h, m = e['time'].split(':')
        return f"{e['time']} is {int(h)} times 60 plus {int(m)}. Tick off minute {e['minute']}.", note or ("We never sort. The places are in order already." if first else ''), hold
    if k == 'first':
        return f"Now walk through the day from minute 0. The first tick is at {e['time']}.", note or "Nobody is before it, so there's nothing to measure yet. But we remember it.", hold
    if k == 'done':
        return f"The smallest gap is {e['best']} minute{'s' if e['best'] > 1 else ''}.", note or "All the gaps together make exactly one full day.", END
    gap = e['gaps'][-1]
    better = "That's the first gap." if len(e['gaps']) == 1 else "That's the best so far." if gap[2] < e['was'] else f"The best is still {e['best']}."
    if k == 'gap':
        return f"The next tick is at {gap[1]}, {gap[2]} minute{'s' if gap[2] > 1 else ''} after {gap[0]}. {better}", note or '', hold
    return (f"One gap is left: from {gap[0]} across midnight to {gap[1]}. That's {e['minute']} + 1440 - {e['before']} = {gap[2]}.", note or
            "The day is a circle, so the last time and the first one are neighbours too.", KEY)


def build(times, subtitle, notes=None):
    order = sorted(times)
    n = len(order)
    spot = {t: (0.5 + 0.44 * math.sin(2 * math.pi * (i + 0.5) / n), 0.5 - 0.46 * math.cos(2 * math.pi * (i + 0.5) / n)) for i, t in enumerate(order)}
    sc = Scene('#539 Minimum Time Difference: the day is a circle', subtitle, width=900, height=640, side_width=270)
    legend = [(ACTIVE, 'this time'), (style('window')[1], 'ticked'), (style('good')[1], 'smallest gap so far')]
    seen = set()
    for e in trace(times):
        k, now = e['kind'], e.get('time')
        looks = {t: 'window' if t in e['ticked'] else 'muted' for t in order}
        if now:
            looks[now] = 'active'
        edges, estyles, rows = [], {}, []
        for a, b, g in e['gaps']:
            edges.append((a, b, f'{g} min'))
            best = g == e['best']
            estyles[a, b] = 'good' if best else 'muted'
            rows.append((f'{a} to {b}', f'{g} min', 'good' if best else None))
        chips = [(t, 'active' if k == 'tick' and t == now else 'window' if t in e['ticked'] else 'plain') for t in times]
        cap, sub, hold = words(e, notes or {}, seen)
        sc.frame([ChipsView(chips, title='The list'), GraphView(spot, edges, styles=looks, edge_styles=estyles, height=270)], cap, sub, hold, legend=legend,
                 counters={'smallest gap': '-' if e['best'] is None else e['best']}, side=MapView(rows, 'The gaps', headers=('from, to', 'minutes'), empty='(not measured yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for times, want in SAMPLES:
        assert by_all_pairs(times) == neighbours_only(times) == midnight_as_24(times) == want
    assert by_all_pairs(HARD_LAST) == 25 and neighbours_only(HARD_LAST) == 315
    assert by_all_pairs(HARD_ZERO) == 1 and midnight_as_24(HARD_ZERO) == 165
    return [
        (build(HARD_LAST, 'Hard example: the closest two are at the ends of the sorted list. Answer: 25.', NOTES_LAST),
         "Sort the times, and compare each two neighbours both ways around the clock. That passes both of LeetCode's examples. But in a sorted list with five times, "
         "that's only four pairs, and the last and the first are missing. You'd get 315. The right answer is 25."),
        (build(HARD_ZERO, "Hard example: 00:00 with a neighbour on the other side. Answer: 1.", NOTES_ZERO),
         "Read 00:00 as 24:00. That passes both of LeetCode's examples, because there, midnight is only close to 23:59. Here, 00:01 is right after it, "
         "and moving 00:00 to the end of the day tears them apart. You'd get 165. The right answer is 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Midnight is at the top, between the last time and the first one. The distances aren\'t to scale.')
    finish(sc, 539, "Watch the last gap. It leads from 23:50 across midnight to 00:05, and in a sorted list, those two are at opposite ends.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
