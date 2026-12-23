#!/usr/bin/env python3
"""#774 Minimize Max Distance to Gas Station: guess a distance, count the stations, halve the range.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. All 100 rounds run; the first few are drawn, then the end.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([23, 24, 36, 39, 46, 56, 57, 65, 84, 98], 1)            # LeetCode example 2
SAMPLES = [(*MAIN, 14), (list(range(1, 11)), 9, 0.5)]
SHOWN = 8                                                       # rounds that are drawn

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (round, kind) or 'start' / 'done', and hold the frame.
# 1) Halving the longest piece, k times.
HARD_HALVES = ([0, 1, 2, 3, 4, 5, 6, 7, 8, 20], 2)
NOTES_HALVES = {
    'start': "One long gap, and two stations for it. Do you put the first one in the middle?",
    (2, 'count'): "Both stations go into the 12. If they're spread evenly, that makes three pieces of 4.",
    'done': "Put the first one in the middle, and the second one can only cut one of the halves. A stretch of 6 would be left.",
}
# 2) The same number of stations for every gap.
HARD_EVEN = ([0, 2, 4, 10, 12, 14, 16, 28, 30, 32], 9)
NOTES_EVEN = {
    'start': "Nine gaps and nine stations. One for each sounds fair. But most of these gaps are short already.",
    (3, 'enough'): "Only 4 stations so far, and all of them are in the two long gaps. The short ones don't need any.",
    (4, 'many'): "A gap of 2 doesn't need a station for this. But 2 divided by 2 is 1. The search will end just above 2, and that's close enough.",
    'done': "Give each gap one station, and the 12 is cut into two pieces of 6. The answer would be 6 and not 2.",
}


def one_at_a_time(stations, k):
    """The slow, certain answer: the next station goes to the gap whose evenly spread pieces are longest."""
    q = [(-(b - a), b - a, 1) for a, b in zip(stations, stations[1:])]
    heapq.heapify(q)
    for _ in range(k):
        _, gap, parts = heapq.heappop(q)
        heapq.heappush(q, (-gap / (parts + 1), gap, parts + 1))
    return -q[0][0]


def halve_longest(stations, k):
    """First attempt 1: put each station in the middle of the longest piece."""
    q = [-(b - a) for a, b in zip(stations, stations[1:])]
    heapq.heapify(q)
    for _ in range(k):
        half = heapq.heappop(q) / 2
        heapq.heappush(q, half)
        heapq.heappush(q, half)
    return -q[0]


def share_evenly(stations, k):
    """First attempt 2: the same number for each gap, and what's left goes to the longest ones."""
    gaps = sorted((b - a for a, b in zip(stations, stations[1:])), reverse=True)
    each, rest = divmod(k, len(gaps))
    return max(g / (each + (i < rest) + 1) for i, g in enumerate(gaps))


def trace(stations, k):
    events = []
    gaps = [b - a for a, b in zip(stations, stations[1:])]
    st = {'round': 0, 'tried': [], 'best': [0] * len(gaps)}

    def rec(kind, lo, hi, mid=None, needed=None):
        events.append(dict(kind=kind, lo=lo, hi=hi, mid=mid, needed=needed, round=st['round'], tried=list(st['tried']),
                           counts=[int(g / mid) for g in gaps] if mid else list(st['best'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minmaxGasDist(self, stations: list[int], k: int) -> float:
            lo, hi = 0.0, float(stations[-1] - stations[0])
            rec('start', lo, hi)
            for _ in range(100):
                mid = (lo + hi) / 2
                st['round'] += 1
                needed = sum(int((stations[i] - stations[i-1]) / mid)
                             for i in range(1, len(stations)))
                rec('count', lo, hi, mid, needed)
                st['tried'].append((mid, needed, needed <= k))
                if needed <= k:
                    hi = mid
                    st['best'] = [int(g / mid) for g in gaps]
                    rec('enough', lo, hi, mid, needed)
                else:
                    lo = mid
                    rec('many', lo, hi, mid, needed)
            try:                                               # so the step is tied to the return line
                return lo
            finally:
                rec('done', lo, hi)

    assert abs(Solution().minmaxGasDist(stations, k) - one_at_a_time(stations, k)) < 1e-6
    return events


def num(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.')


def stations_(n):
    return f"{n} station{'' if n == 1 else 's'}"


def words(e, k, note, seen):
    kind, m = e['kind'], e['mid']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return (f"The answer is somewhere between 0 and {num(e['hi'])}, the length of the whole road.",
                note or "Don't look for the places. Look for the distance: how long may the longest stretch be?", KEY if note else 2.8)
    if kind == 'count':
        what = 'No new stations needed' if not e['needed'] else f"We'd need {stations_(e['needed'])}"
        why = "Each gap on its own: its length divided by the distance, rounded down." if first else ''
        return f"Try {num(m)}, the middle of the range. {what}.", note or why, KEY if note else 2.6 if why else 1.7
    if kind == 'enough':
        why = f"Everything above {num(m)} works too, so we only look below." if first else ''
        return f"We have {k}, so {num(m)} is possible. Is there something shorter?", note or why, KEY if note else 2.4 if why else 1.5
    if kind == 'many':
        why = "Everything shorter would need at least as many. So we only look above." if first else ''
        if (e['round'], kind) == (4, 'many') and m == 2 and note:
            return f"We only have {k}, so {num(m)} counts as too short. That isn't quite true.", note, KEY
        return f"We only have {k}. {num(m)} is too short.", note or why, KEY if note or first else 1.5
    if kind == 'skip':
        return ("The other 92 rounds do the same thing. The range gets half as wide each time.",
                f"It's already between {e['lo']:.3f} and {e['hi']:.3f}.", 2.2)
    return f"After 100 rounds, the range is one point. The answer is {num(e['hi'])}.", note, END


def build(data, subtitle, notes=None):
    stations, k = data
    gaps = [b - a for a, b in zip(stations, stations[1:])]
    sc = Scene('#774 Minimize Max Distance to Gas Station: guess the distance', subtitle, side_width=270)
    legend = [(style('window')[1], 'the answer is in here'), (ACTIVE, 'distance we try')]
    seen, road, events = set(), stations[-1] - stations[0], trace(stations, k)
    assert events[-1]['round'] == 100 and SHOWN == 8
    shown = [e for e in events if e['round'] <= SHOWN]
    shown += [dict(shown[-1], kind='skip', mid=None), events[-1]]
    for e in shown:
        kind, m = e['kind'], e['mid']
        note = (notes or {}).get(kind) or (notes or {}).get((e['round'], kind), '')
        main = [TextView([], title='The gaps between the stations')]
        n = e['counts'] if m or kind == 'done' else [None] * len(gaps)
        table, labels, st = [gaps, n], ['gap', 'new'], {}
        for i, c in enumerate(n):
            if c:
                st[1, i] = 'active' if kind == 'count' else 'good' if kind != 'many' else 'bad'
        if kind == 'done':
            piece = [g / (c + 1) for g, c in zip(gaps, n)]
            table, labels = table + [[num(x) for x in piece]], ['gap', 'new', 'piece']
            assert abs(max(piece) - e['hi']) < 1e-6
            st.update({(2, i): 'good' for i, x in enumerate(piece) if x > e['hi'] - 1e-6})
        if kind in ('start', 'skip'):
            table, labels = table[:1], labels[:1]
        main.append(DPTableView(table, row_labels=labels, styles=st, max_cell=50, gap=6, font=16))
        if kind != 'done':
            main.append(IntervalView([(e['lo'], e['hi'], '', 'window')], lo=0, hi=road, marker=m, title='Distances that could be the answer'))
        rows = [(num(a), f'{b}, {"enough" if ok else "too many"}', 'good' if ok else 'bad') for a, b, ok in e['tried'][:SHOWN]]
        cap, sub, hold = words(e, k, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Distances tried', headers=('distance', 'stations'), empty='(none yet)'),
                 counters={'round': e['round'], 'k': k}, legend=legend if kind != 'done' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, k, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert one_at_a_time(s, k) == halve_longest(s, k) == share_evenly(s, k) == want
    assert one_at_a_time(*HARD_HALVES) == 4 and halve_longest(*HARD_HALVES) == 6
    assert one_at_a_time(*HARD_EVEN) == 2 and share_evenly(*HARD_EVEN) == 6
    return [
        (build(HARD_HALVES, 'Hard example: stations = [0,1,2,3,4,5,6,7,8,20], k = 2. Answer: 4.', NOTES_HALVES),
         "Putting each new station in the middle of the longest stretch passes both of LeetCode's examples. Here it cuts the 12 into 6, 3 and 3, "
         "and answers 6. With both stations planned together, the pieces are 4, 4 and 4. The answer is 4."),
        (build(HARD_EVEN, 'Hard example: stations = [0,2,4,10,12,14,16,28,30,32], k = 9. Answer: 2.', NOTES_EVEN),
         "Sharing the stations out evenly passes both of LeetCode's examples too. Here each of the 9 gaps would get one, and the longest "
         "stretch would be 6. But the short gaps don't need any. Leave them out, and the answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'LeetCode example 2: stations = {MAIN[0]}, k = {MAIN[1]}')
    finish(sc, 774, "Watch the third round: half of the longest gap would be 9.5, but for a distance like that, three other gaps need stations too.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
