#!/usr/bin/env python3
"""#743 Network Delay Time: always handle the signal that arrives next.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2)                 # LeetCode example 1
SAMPLES = [(MAIN, 2), (([[1, 2, 1]], 2, 1), 1), (([[1, 2, 1]], 2, 2), -1)]
SPOT_MAIN = {2: (0.05, 0.5), 1: (0.45, 0.05), 3: (0.45, 0.95), 4: (0.9, 0.95)}

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, computer, time), or by the kind alone, and hold the frame.
# 1) Taking the first visit for the fastest one.
HARD_DETOUR = ([[1, 2, 8], [1, 3, 1], [3, 2, 2], [2, 4, 1], [4, 5, 6]], 5, 1)
SPOT_DETOUR = {1: (0.04, 0.5), 3: (0.3, 0.98), 2: (0.52, 0.3), 4: (0.76, 0.3), 5: (0.98, 0.98)}
NOTES_DETOUR = {
    'start': "There are two ways from 1 to 2: a direct line that takes 8, and a detour through 3.",
    ('send', 2, 8): "This is the first signal that's sent to 2. But being sent first doesn't mean arriving first.",
    ('send', 2, 3): "Now two signals are on their way to 2. The one that was sent later will get there earlier.",
    ('late', 2, 8): "Here's the slow one from the beginning. If we'd believed it, everything after 2 would be 5 too late.",
    'done': "Mark a computer as done when it's first found, and 2 would keep its 8. Then you'd return 15.",
}
# 2) Ordering the heap by the next line only.
HARD_NEXT = ([[1, 4, 5], [1, 2, 2], [2, 3, 2], [3, 4, 2]], 4, 1)
SPOT_NEXT = {1: (0.04, 0.5), 2: (0.35, 0.02), 3: (0.68, 0.02), 4: (0.96, 0.5)}
NOTES_NEXT = {
    'start': "Computer 4 is one long line away, or three short ones.",
    ('send', 4, 5): "The line takes 5. That's the longest one in the network, but there's nothing in front of it.",
    ('send', 4, 6): "The last line takes only 2. But the signal has already been travelling for 4, so it arrives at 6.",
    ('arrive', 4, 5): "The heap compares 5 with 6. If it only compared the lines, 5 with 2, it would take the wrong one.",
    'done': "Put only the length of the next line into the heap, and you'd return 6.",
}


def by_relaxing(times, n, k):
    """The slow, certain answer: improve the times over all lines until nothing changes."""
    far = 10 ** 9
    best = {c: far for c in range(1, n + 1)}
    best[k] = 0
    for _ in range(n):
        for u, v, w in times:
            best[v] = min(best[v], best[u] + w)
    last = max(best.values())
    return last if last < far else -1


def first_visit(times, n, k):
    """First attempt 1: a plain breadth-first search. The first way to a computer counts."""
    at, queue = {k: 0}, deque([k])
    while queue:
        node = queue.popleft()
        for u, v, w in times:
            if u == node and v not in at:
                at[v] = at[node] + w
                queue.append(v)
    return max(at.values()) if len(at) == n else -1


def shortest_line(times, n, k):
    """First attempt 2: the heap is ordered by the length of the next line, not by the arrival time."""
    heap, at = [(0, 0, k)], {}
    while heap:
        _, time, node = heapq.heappop(heap)
        if node in at:
            continue
        at[node] = time
        for u, v, w in times:
            if u == node and v not in at:
                heapq.heappush(heap, (w, time + w, v))
    return max(at.values()) if len(at) == n else -1


def trace(times, n, k):
    events = []
    st = dict(heap=[], arrived={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, heap=sorted(st['heap']), arrived=dict(st['arrived']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def networkDelayTime(self, times: list[list[int]], n: int, k: int) -> int:
            roads = [[] for _ in range(n + 1)]
            for u, v, w in times:
                roads[u].append((w, v))

            arrived = {}
            heap = [(0, k)]
            st.update(heap=heap, arrived=arrived)                # display only
            rec('start', to=k)

            while heap:
                time, node = heapq.heappop(heap)
                if node in arrived:
                    rec('late', to=node, time=time)
                    continue
                arrived[node] = time
                rec('arrive', to=node, time=time)
                if len(arrived) == n:
                    try:                                         # so the last step is tied to the return line
                        return time
                    finally:
                        rec('done', to=node, time=time)
                for w, to in roads[node]:
                    if to not in arrived:
                        heapq.heappush(heap, (time + w, to))
                        rec('send', to=to, time=time + w, by=node, w=w)
            try:                                                 # so the last step is tied to the return line
                return -1
            finally:
                rec('done', to=None, time=-1)

    assert Solution().networkDelayTime(times, n, k) == by_relaxing(times, n, k)
    return events


def words(e, n, note, seen):
    kind, first, to, t = e['kind'], e['kind'] not in seen, e['to'], e.get('time')
    if kind == 'start':
        return (f"Computer {to} starts the signal at time 0.",
                note or "Signals that are on their way are kept in a heap. The one that arrives next always comes out first.", KEY)
    if kind == 'arrive':
        return (f"Time {t}. The next signal to arrive is the one to computer {to}.",
                note or ("Everything else that's still on its way arrives later, or at the same moment. So this time is final." if t and 'final' not in seen else ''),
                KEY if note or (t and 'final' not in seen) else STEP)
    if kind == 'send':
        start = e['time'] - e['w']
        return (f"{e['by']} sends it on to {to}. The line takes {e['w']}, so it arrives at {start} plus {e['w']}, that's {t}." if start else
                f"{e['by']} sends it on to {to}. The line takes {e['w']}, so it arrives at {t}.", note, KEY if note else STEP)
    if kind == 'late':
        return (f"Time {t}. Another signal gets to computer {to}. But {to} has had it since {e['arrived'][to]}, so ignore this one.",
                note, KEY)
    left = len(e['heap'])
    return (f"That was the last computer. The answer is {t}.",
            note or "The signals arrive in the order of time. So the last one is also the largest, and we don't have to look for it.", END)


def build(case, spots, subtitle, notes=None):
    times, n, k = case
    sc = Scene('#743 Network Delay Time: who gets it next?', subtitle, side_width=250)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'signal on its way'), (style('good')[1], 'has the signal')]
    for e in trace(*case):
        kind, to = e['kind'], e['to']
        note = notes.get(kind) or notes.get((kind, to, e.get('time')), '')
        nodes = {c: 'good' for c in e['arrived']}
        nodes.update({c: 'window' for _, c in e['heap'] if c not in e['arrived']})
        lines, rings = {}, []
        if kind == 'send':
            lines = {(e['by'], to): 'active'}
            rings = [(e['by'], ACTIVE)]
        if kind in ('arrive', 'late'):
            rings = [(to, ACTIVE if kind == 'arrive' else REJECT)]
            if kind == 'arrive':
                nodes[to] = 'active'
        rows = []
        for t, c in e['heap']:
            row = (f'to {c}', f'at {t}')
            rows.append(row + ('active',) if kind == 'send' and (t, c) == (e['time'], to) else row + ('window',))
        cap, sub, hold = words(e, n, note, seen)
        seen.add(kind)
        if kind == 'arrive' and e['time']:
            seen.add('final')
        sc.frame(GraphView(spots, [(u, v, str(w)) for u, v, w in times], directed=True, styles=nodes, edge_styles=lines, rings=rings,
                           labels={c: f'at {t}' for c, t in e['arrived'].items()}, height=300),
                 cap, sub, hold, legend=legend, counters={'arrived': f"{len(e['arrived'])} of {n}"},
                 side=MapView(rows, 'On their way', headers=('signal', 'arrives'), empty='(none)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_relaxing(*case) == first_visit(*case) == shortest_line(*case) == want
    assert by_relaxing(*HARD_DETOUR) == 10 and first_visit(*HARD_DETOUR) == 15
    assert by_relaxing(*HARD_NEXT) == 5 and shortest_line(*HARD_NEXT) == 6
    return [
        (build(HARD_DETOUR, SPOT_DETOUR, 'Hard example: times = [[1,2,8],[1,3,1],[3,2,2],[2,4,1],[4,5,6]], n = 5, k = 1. Answer: 10.', NOTES_DETOUR),
         "A plain breadth-first search keeps the first way it finds to each computer. That passes all of LeetCode's examples, because there's only one way "
         "there. Here, the direct line to 2 is slower than the detour, and you'd return 15. The right answer is 10."),
        (build(HARD_NEXT, SPOT_NEXT, 'Hard example: times = [[1,4,5],[1,2,2],[2,3,2],[3,4,2]], n = 4, k = 1. Answer: 5.', NOTES_NEXT),
         "Use a heap, but put only the length of the next line into it. That also passes all of LeetCode's examples. Here, you'd prefer three short "
         "lines to one longer one, and return 6. The heap has to compare arrival times. The right answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2')
    finish(sc, 743, "Watch the list of signals on their way. The one that arrives next always comes out first, and that makes its time final.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
