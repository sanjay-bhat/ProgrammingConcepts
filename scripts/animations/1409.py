#!/usr/bin/env python3
"""#1409 Queries on a Permutation With Key: find it, note the position, move it to the front.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Each query is two steps: found, then moved.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([3, 1, 2, 1], 5)                                         # LeetCode example 1
NOTES_MAIN = {
    (1, 'found'): "It was at 0 when we started. The 3 has pushed it back.",
    (3, 'found'): "We've just put it at the front, and then the 2 came. So it's at 1 again.",
}
SAMPLES = [(MAIN, [2, 1, 2, 1]), (([4, 1, 2, 2], 4), [3, 1, 2, 0]), (([7, 5, 5, 8, 3], 8), [6, 5, 0, 7, 5])]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (number of the query, 'found' or 'moved') or by 'start' / 'done', and hold the frame.
# 1) No row at all, just count the queries since the last time.
HARD_COUNT = ([1, 2, 2, 1], 4)
NOTES_COUNT = {
    'start': "Do we even need the row? Couldn't we just count the queries since the last time?",
    (2, 'found'): "It's at the front already. So this query doesn't push anything back.",
    (3, 'found'): "Two queries came since the last 1. But both were for the 2, so only one number is in front of it.",
    'done': "Count the queries since the last time, and you'd return 2 at the end. Count the different numbers.",
}
# 2) A map with the positions that only pushes back the smaller numbers.
HARD_MAP = ([3, 1, 3], 3)
NOTES_MAP = {
    'start': "What if we keep a map with the position of each number, instead of a list?",
    (1, 'moved'): "The 1 has pushed back the 3, a larger number. It's about who was in front, not about who is smaller.",
    'done': "Push back only the smaller numbers in your map, and the 3 would still be at 0. You'd return 0 at the end.",
}


def by_counting(queries, m):
    """A second right answer without the row: how many different numbers are in front?"""
    out = []
    for i, x in enumerate(queries):
        before = [j for j in range(i) if queries[j] == x]
        out.append(len(set(queries[before[-1] + 1:i])) if before else x - 1 + len({y for y in queries[:i] if y > x}))
    return out


def all_since(queries, m):
    """First attempt 1: the same, but counting every query since the last time."""
    out = []
    for i, x in enumerate(queries):
        before = [j for j in range(i) if queries[j] == x]
        out.append(i - 1 - before[-1] if before else x - 1 + len({y for y in queries[:i] if y > x}))
    return out


def only_smaller(queries, m):
    """First attempt 2: a map from number to position. After a move, push back all smaller numbers."""
    pos, out = {v: v - 1 for v in range(1, m + 1)}, []
    for x in queries:
        out.append(pos[x])
        if pos[x] > 0:
            for v in range(1, x):
                pos[v] += 1
            pos[x] = 0
    return out


def trace(queries, m):
    events, st = [], dict(perm=[], result=[], qi=-1)

    def rec(kind, **kw):
        events.append(dict(kind=kind, perm=list(st['perm']), result=list(st['result']), qi=st['qi'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def processQueries(self, queries: list[int], m: int) -> list[int]:
            perm = list(range(1, m + 1))
            st['perm'] = perm
            rec('start')
            result = []
            st['result'] = result
            for q in queries:
                st['qi'] += 1
                pos = perm.index(q)
                result.append(pos)
                rec('found', q=q, pos=pos)
                perm.pop(pos)
                perm.insert(0, q)
                rec('moved', q=q, pos=pos)
            st['qi'] += 1
            try:                                                 # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().processQueries(queries, m) == by_counting(queries, m)
    return events


def words(e, queries, m, note):
    k, i = e['kind'], e['qi']
    if k == 'start':
        return f"The row starts as 1 to {m}. Each query asks where a number is, and then moves it to the front.", note, KEY if note else 2.4
    if k == 'found':
        again = e['q'] in queries[:i]
        text = f"Where's the {e['q']}{' now' if again else ''}? At position {e['pos']}. Write that down."
        return text, note or ("Write it down before the move. After it, the position is always 0." if i == 0 else ''), KEY if note or i == 0 else 1.8
    if k == 'moved':
        if e['pos'] == 0:
            return f"The {e['q']} is at the front already. Nothing moves.", note, KEY if note else 1.4
        one = e['pos'] == 1
        text = f"Move the {e['q']} to the front. The {'number' if one else f'{e['pos']} numbers'} in front of it {'moves' if one else 'move'} one place to the right."
        return text, note or ("The numbers behind it stay where they are." if i == 0 and e['pos'] < m - 1 else ''), KEY if note else 2.2 if i == 0 else 1.6
    return f"All queries are done. The answer is {', '.join(map(str, e['result']))}.", note or "A list does all the shifting for us. At most 1,000 numbers and 1,000 queries, so that's fast enough.", END


def build(case, subtitle, notes=None):
    queries, m = case
    sc = Scene('#1409 Queries on a Permutation: find it, then move it to the front', subtitle)
    legend = [(ACTIVE, 'the number we want'), (style('gold')[1], 'moved to the right'), (style('good')[1], 'query done')]
    for e in trace(queries, m):
        k, i = e['kind'], e['qi']
        cap, sub, hold = words(e, queries, m, (notes or {}).get((i, k) if k in ('found', 'moved') else k, ''))
        marks = {}
        if k == 'found':
            marks[e['pos']] = 'active'
        elif k == 'moved':
            marks = {0: 'active', **{j: 'gold' for j in range(1, e['pos'] + 1)}}
        asked = {(0, j): 'good' if j < i else 'active' if j == i else 'plain' for j in range(len(queries))}
        asked.update({(1, j): 'good' for j in range(len(e['result']))})
        got = e['result'] + [None] * (len(queries) - len(e['result']))
        views = [ArrayView(e['perm'], styles=marks, title='row'),
                 DPTableView([queries, got], row_labels=['query', 'position'], styles=asked, max_cell=54, font=20, gap=6)]
        sc.frame(views, cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert all_since(*case) == only_smaller(*case) == by_counting(*case) == want
    assert by_counting(*HARD_COUNT) == [0, 1, 0, 1] and all_since(*HARD_COUNT) == [0, 1, 0, 2]
    assert by_counting(*HARD_MAP) == [2, 1, 1] and only_smaller(*HARD_MAP) == [2, 1, 0]
    return [
        (build(HARD_COUNT, 'Hard example: queries = [1,2,2,1], m = 4. Answer: [0,1,0,1].', NOTES_COUNT),
         "Forget about the row. If a number comes up again, just count the queries since the last time. That passes all three of LeetCode's examples. "
         "Here, it says 2 for the last query, but the right answer is 1. Two queries for the same number only put one number in front."),
        (build(HARD_MAP, 'Hard example: queries = [3,1,3], m = 3. Answer: [2,1,1].', NOTES_MAP),
         "Keep a map with the positions, and after each move, push back all the smaller numbers. That's right at the start, when the row is in order, and it passes LeetCode's examples. "
         "Here, it returns 0 for the last query instead of 1. Once numbers have moved, smaller doesn't mean in front anymore."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: queries = [3,1,2,1], m = 5', NOTES_MAIN)
    finish(sc, 1409, "Watch the 1. The first query pushes it from position 0 to 1. So the position in the row now is what counts, and not the one at the start.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
