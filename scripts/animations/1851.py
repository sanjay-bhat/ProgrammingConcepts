#!/usr/bin/env python3
"""#1851 Minimum Interval to Include Each Query: answer the queries from small to large.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[1, 4], [2, 4], [3, 6], [4, 4]], [2, 3, 4, 5])          # LeetCode example 1
SAMPLES = [(MAIN, [3, 3, 1, 4]), (([[2, 3], [2, 5], [1, 8], [20, 25]], [2, 19, 5, 22]), [2, -1, 4, 6])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, query), or by the kind alone, and hold the frame.
# 1) A heap with the interval on top that ends first.
HARD_END = ([[1, 7], [5, 8], [2, 12], [10, 13], [11, 11]], [12, 6, 9, 11])
NOTES_END = {
    'start': "At 6, three of them overlap. The one that ends first is [1,7]. Is it also the smallest?",
    ('answer', 6): "[1,7] ends earlier, but it's larger, with size 7. The heap has to compare the sizes.",
    ('answer', 9): "Both of them had ended. It didn't matter that they were still in the heap, until they got to the top.",
    ('answer', 12): "Once more, [2,12] would end first. But [10,13] is much smaller.",
    'done': "Put the interval that ends first on top, and you'd return 11, 7, 11 and 1.",
}
# 2) Looking up the place of a query by its value.
HARD_TWICE = ([[2, 4], [1, 9], [6, 8], [4, 5]], [8, 4, 1, 8, 4, 10])
NOTES_TWICE = {
    'start': "8 and 4 are asked twice. Each of these queries has its own place in the answer.",
    ('answer', 4, 4): "It's the same number, and nothing has changed in the heap. But the answer goes to another place.",
    ('answer', 8, 3): "The second 8 stands at place 3. Search for an 8 in the list, and you'd always find place 0.",
    'done': "Search for the place by the value, and the second 8 and the second 4 would stay at minus 1.",
}


def by_trying(intervals, queries):
    """The slow, certain answer: try every interval for every query."""
    return [min((r - l + 1 for l, r in intervals if l <= q <= r), default=-1) for q in queries]


def first_attempt(intervals, queries, by_end=False):
    """Either the interval that ends first is on top, or the place is looked up by the value of the query."""
    by_start, answer, heap, started = sorted(intervals), [-1] * len(queries), [], 0
    for q, place in sorted((q, place) for place, q in enumerate(queries)):
        while started < len(by_start) and by_start[started][0] <= q:
            left, right = by_start[started]
            size = right - left + 1
            heapq.heappush(heap, (right, size, right) if by_end else (size, size, right))
            started += 1
        while heap and heap[0][2] < q:
            heapq.heappop(heap)
        if heap:
            answer[place if by_end else queries.index(q)] = heap[0][1]
    return answer


def trace(intervals, queries):
    events = []
    st = dict(heap=[], answer=[], gone=set(), q=None, place=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, heap=sorted(st['heap']), answer=list(st['answer']), gone=set(st['gone']), q=st['q'], place=st['place'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minInterval(self, intervals: List[List[int]], queries: List[int]) -> List[int]:
            by_start = sorted(intervals)
            answer = [-1] * len(queries)
            heap = []
            started = 0
            st.update(heap=heap, answer=answer)                  # display only
            rec('start')

            for q, place in sorted((q, place) for place, q in enumerate(queries)):
                st.update(q=q, place=place)                      # display only
                rec('query')
                while started < len(by_start) and by_start[started][0] <= q:
                    left, right = by_start[started]
                    heapq.heappush(heap, (right - left + 1, right))
                    rec('open', bar=(left, right))
                    started += 1
                while heap and heap[0][1] < q:
                    size, right = heap[0]                        # display only
                    heapq.heappop(heap)
                    st['gone'].add((right - size + 1, right))
                    rec('drop', bar=(right - size + 1, right))
                if heap:
                    answer[place] = heap[0][0]
                    rec('answer', bar=(heap[0][1] - heap[0][0] + 1, heap[0][1]))
                else:                                            # display only
                    rec('nothing')
            st.update(q=None, place=None)
            try:                                                 # so the last step is tied to the return line
                return answer
            finally:
                rec('done')

    assert Solution().minInterval(intervals, queries) == by_trying(intervals, queries)
    return events


def words(e, queries, note, seen):
    k, q, place = e['kind'], e['q'], e['place']
    name = '[{},{}]'.format(*e['bar']) if 'bar' in e else ''
    size = e['bar'][1] - e['bar'][0] + 1 if 'bar' in e else 0
    first = k not in seen
    if k == 'start':
        return "We know all the queries already, so we go through them from the smallest to the largest.", note or "The intervals that have started go into a heap, with the smallest one on top.", KEY
    if k == 'query':
        jump = queries != sorted(queries)
        return (f"The next query is {q}." + (f" It's at place {place} in the list." if jump else ''),
                note or ("The heap stays as it is. We only look at what has changed since the last query." if e['heap'] and 'again' not in seen else ''), STEP)
    if k == 'open':
        return f"{name} has started by now. It goes into the heap, with size {size}.", note, KEY if note else QUICK if not first else STEP
    if k == 'drop':
        return (f"{name} is on top, but it ended before {q}. Throw it away.",
                note or ("Intervals that have ended can stay in the heap. They're only in the way when they get to the top." if first else ''), KEY if note or first else STEP)
    if k == 'nothing':
        return f"The heap is empty, so no interval contains {q}. The answer stays minus 1.", note, KEY
    if k == 'answer':
        hidden = [(r - s + 1, r) for s, r in e['heap'] if r < q]
        extra = f"[{hidden[0][0]},{hidden[0][1]}] has ended too. But it's not on top, so it doesn't matter." if hidden and 'hidden' not in seen else ''
        return (f"The smallest interval that contains {q} is {name}. The answer is {size}.",
                note or extra or ("We leave it in the heap, because the next query may need it, too." if first else ''), KEY if note or extra or first else STEP)
    return (f"All the queries are answered: {', '.join(map(str, e['answer']))}.",
            note or "Each interval went into the heap once, and came out at most once. That's why it's fast.", END)


def build(case, subtitle, notes=None):
    intervals, queries = case
    sc = Scene('#1851 Minimum Interval: answer the small queries first', subtitle, side_width=250)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'in the heap'), (style('gold')[1], 'ended, still in the heap'), (style('good')[1], 'on top')]
    top_end = max(r for _, r in intervals)
    for e in trace(intervals, queries):
        k, q = e['kind'], e['q']
        note = notes.get(k) or notes.get((k, q)) or notes.get((k, q, e['place']), '')
        inside = {(r - s + 1, r) for s, r in e['heap']}
        bars = []
        for l, r in intervals:
            look = 'plain' if (l, r) not in inside else 'gold' if q is not None and r < q else 'window'
            if (l, r) in e['gone']:
                look = 'muted'
            if (l, r) == e.get('bar'):
                look = {'open': 'active', 'drop': 'bad', 'answer': 'good'}[k]
            bars.append((l - 0.5, r + 0.5, f'size {r - l + 1}' if r > l or top_end < 8 else '1', look))
        rows = [(f'size {s}', f'ends at {r}', 'active' if k == 'open' and (r - s + 1, r) == e['bar'] else 'good' if k == 'answer' and i == 0 else
                 'gold' if q is not None and r < q else 'plain') for i, (s, r) in enumerate(e['heap'])]
        chips = []
        for i, v in enumerate(queries):
            mine = i == e['place']
            told = e['answer'][i] != -1 or (mine and k == 'nothing') or k == 'done' or any(x == (i, v) for x in seen)
            chips.append((f'{v}: {e["answer"][i]}' if told else f'{v}: ?', 'active' if mine else 'good' if told else 'plain'))
        cap, sub, hold = words(e, queries, note, seen)
        if k == 'query' and e['heap']:
            seen.add('again')
        if k == 'answer' and any(r < q for _, r in e['heap']):
            seen.add('hidden')
        if k in ('answer', 'nothing'):
            seen.add((e['place'], q))
        seen.add(k)
        sc.frame([IntervalView(bars, lo=0, hi=top_end + 1, title='Intervals', marker=q),
                  ChipsView(chips, title='Queries and answers, in the order of the list')],
                 cap, sub, hold, legend=legend, counters={'answered': f"{sum(isinstance(x, tuple) for x in seen)} of {len(queries)}"},
                 side=MapView(rows, 'Heap: smallest on top', headers=('size', 'end'), empty='(empty)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_trying(*case) == first_attempt(*case) == first_attempt(*case, by_end=True) == want
    assert by_trying(*HARD_END) == [4, 4, 11, 1] and first_attempt(*HARD_END, by_end=True) == [11, 7, 11, 1]
    assert by_trying(*HARD_TWICE) == [3, 2, 9, 3, 2, -1] and first_attempt(*HARD_TWICE) == [3, 2, 9, -1, -1, -1]
    return [
        (build(HARD_END, 'Hard example: intervals = [[1,7],[5,8],[2,12],[10,13],[11,11]], queries = [12,6,9,11]', NOTES_END),
         "Put the interval that ends first on top of the heap. Then it's easy to throw away old ones, and it passes both of LeetCode's examples. But the "
         "one that ends first isn't always the smallest. You'd return 11, 7, 11 and 1. The right answers are 4, 4, 11 and 1."),
        (build(HARD_TWICE, 'Hard example: intervals = [[2,4],[1,9],[6,8],[4,5]], queries = [8,4,1,8,4,10]', NOTES_TWICE),
         "Sort the queries, and use queries.index to find out where an answer belongs. That passes both of LeetCode's examples, because no query comes "
         "twice there. Here, the second 8 and the second 4 would never get an answer, and stay at minus 1. The right answers are 3, 2, 9, 3, 2 and minus 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: intervals = [[1,4],[2,4],[3,6],[4,4]], queries = [2,3,4,5]')
    finish(sc, 1851, "Watch the last query, 5. Three intervals have ended by then, and each one is only thrown away when it gets to the top of the heap.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
