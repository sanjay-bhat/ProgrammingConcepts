#!/usr/bin/env python3
"""#1345 Jump Game IV: go out in waves, and use each group of equal values once.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [100, -23, -23, 404, 100, 23, 23, 23, 3, 404]             # LeetCode example 1
NOTES_MAIN = {('turn', 3): "Is there another 404 somewhere? Then you know what happens next."}
SAMPLES = [(MAIN, 3), ([7], 0), ([7, 6, 9, 6, 9, 6, 9, 7], 1)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (index that has its turn, index it finds), by ('turn', index), by ('group', index) or by 'start' / 'done'.
# 1) From a group, only jumping to the farthest copy.
HARD_FARTHEST = [5, 4, 5, 2, 6, 5, 6, 1, 2]
NOTES_FARTHEST = {
    'start': "There are three 5s. Which one would you jump to?",
    (0, 2): "This is the 5 in the middle. It isn't far, but look at what's next to it.",
    (2, 3): "There's a 2 at the end as well. So from here, one more jump is enough.",
    'done': "Jump only to the farthest copy, and you'd miss the 5 in the middle. You'd return 4.",
}
# 2) Going over the list three times: left to right, right to left, left to right.
HARD_SWEEPS = [9, 5, 7, 2, 9, 7, 1, 8, 4, 2, 1, 8, 4]
NOTES_SWEEPS = {
    'start': "Here the best way changes direction again and again. Can you find it?",
    (4, 3): "That's a step to the left, to get to the 2.",
    (9, 8): "And another step to the left, to get to the 4.",
    'done': "Update the list from left to right, then back, then once more, and you'd return 6. Those three rounds can't follow all the turns.",
}


def every_index(arr):
    """The slow, certain answer: a search that compares every pair. Returns the way."""
    n, found, queue = len(arr), {0: None}, deque([0])
    while queue:
        i = queue.popleft()
        for j in range(n):
            if j not in found and (abs(i - j) == 1 or arr[i] == arr[j]):
                found[j] = i
                queue.append(j)
    way = [n - 1]
    while found[way[-1]] is not None:
        way.append(found[way[-1]])
    return way[::-1]


def farthest(arr):
    """First attempt 1: the same search, but a group only offers its last index."""
    last, dist, queue = {v: i for i, v in enumerate(arr)}, {0: 0}, deque([0])
    while queue:
        i = queue.popleft()
        for j in (i - 1, i + 1, last[arr[i]]):
            if 0 <= j < len(arr) and j not in dist:
                dist[j] = dist[i] + 1
                queue.append(j)
    return dist[len(arr) - 1]


def three_rounds(arr):
    """First attempt 2: best number from the neighbors and the copies seen so far, in three rounds."""
    n, inf = len(arr), float('inf')
    dist, best = [0] + [inf] * (n - 1), {}
    for order in (range(n), range(n - 1, -1, -1), range(n)):
        for i in order:
            dist[i] = min([dist[i], best.get(arr[i], inf) + 1] + [dist[j] + 1 for j in (i - 1, i + 1) if 0 <= j < n])
            best[arr[i]] = min(best.get(arr[i], inf), dist[i])
    return dist[-1]


def trace(arr):
    events = []
    st = dict(steps=0, dist={0: 0}, queue=[], groups={}, idx=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, steps=st['steps'], dist=dict(st['dist']), idx=st['idx'], queue=list(st['queue']), groups=set(st['groups']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minJumps(self, arr: list[int]) -> int:
            n = len(arr)
            if n == 1: return 0
            groups = defaultdict(list)
            for i, v in enumerate(arr): groups[v].append(i)
            st['groups'] = groups                               # display only
            visited = [False] * n
            visited[0] = True
            queue = deque([0])
            st['queue'] = queue                                 # display only
            rec('start')
            steps = 0
            try:                                                # so the last step is tied to the return line
                while queue:
                    steps += 1
                    st['steps'] = steps                         # display only
                    for _ in range(len(queue)):
                        idx = queue.popleft()
                        st['idx'], before = idx, len(st['dist'])    # display only
                        rec('turn', wave=steps)
                        for nxt in (idx - 1, idx + 1):
                            if 0 <= nxt < n and not visited[nxt]:
                                st['dist'][nxt] = steps         # display only
                                if nxt == n - 1: return steps
                                visited[nxt] = True; queue.append(nxt)
                                rec('found', nxt=nxt, how='step')
                        used = arr[idx] not in groups           # display only
                        for nxt in groups.pop(arr[idx], []):
                            if not visited[nxt]:
                                st['dist'][nxt] = steps         # display only
                                if nxt == n - 1: return steps
                                visited[nxt] = True; queue.append(nxt)
                                rec('found', nxt=nxt, how='jump')
                        if len(st['dist']) == before:           # display only
                            rec('group', used=used)
                return -1
            finally:
                rec('done')

    assert Solution().minJumps(arr) == len(every_index(arr)) - 1
    return events


def words(e, arr, note):
    k, i, n = e['kind'], e['idx'], len(arr)
    if k == 'start':
        return ("Go from the first index to the last. One step takes you to a neighbor, or to any equal value.",
                note or "Go out in waves. The number under an index says how many steps it takes to get there.", KEY)
    if k == 'done':
        way = every_index(arr)
        last = way[-2]
        how = f"the {arr[last]} at index {last} has the same value as the last index" if arr[last] == arr[-1] else f"index {last} is right before the last one"
        return (f"The end is found: {how}. That's {e['steps']} steps.",
                note or "The way goes over the indices " + ', '.join(map(str, way)) + ". One of these steps goes backward.", END)
    if k == 'turn':
        first = [j for j, s in e['dist'].items() if s == e['steps'] - 1][0] == i
        return ((f"Wave {e['steps']} starts. " if first else '') + f"Index {i} has its turn, with the value {arr[i]}.", note, KEY if note else 1.2 if first else 0.9)
    if k == 'group':
        return (f"Index {i} finds nothing new.",
                note or ('Its group was deleted after the first use, so there is nothing to look through.' if e['used'] and arr.count(arr[i]) > 1 else
                         'All the others with this value have been visited. The group is deleted.' if arr.count(arr[i]) > 1 else ''), KEY if note else 1.5)
    j = e['nxt']
    if e['how'] == 'step':
        return f"From index {i}, one step {'back' if j < i else 'forward'} gets you to index {j}. That's step {e['steps']}.", note, KEY if note else 1.3
    return (f"Index {j} has the same value as index {i}. So you can jump there, with step {e['steps']}.",
            note or ("Then the group can be deleted. All of its members have been found." if i == 0 else ''), KEY if note else 2.0)


def build(arr, subtitle, notes=None):
    n = len(arr)
    sc = Scene('#1345 Jump Game IV', subtitle, side_width=250)
    legend = [(ACTIVE, 'has its turn'), (style('good')[1], 'just found'), (style('window')[1], 'waiting'), (style('muted')[1], 'done')]
    order = list(dict.fromkeys(arr))
    cell = min(50, (560 - 5 * (n - 1)) // n)
    events = trace(arr)
    for e in events:
        k, i, dist = e['kind'], e['idx'], e['dist']
        looks = {j: 'window' if j in e['queue'] else 'muted' for j in dist}
        if i is not None:
            looks[i] = 'active'
        if k == 'found':
            looks[e['nxt']] = 'good'
        if k == 'done':
            looks = {j: 'good' for j in every_index(arr)}
        rows = [(str(v), ', '.join(str(j) for j in range(n) if arr[j] == v) if v in e['groups'] else 'deleted',
                 *(['active'] if i is not None and arr[i] == v and k != 'done' else [] if v in e['groups'] else ['muted'])) for v in order]
        cap, sub, hold = words(e, arr, (notes or {}).get({'found': (i, e.get('nxt')), 'group': ('group', i), 'turn': ('turn', i)}.get(k, k), ''))
        sc.frame([ArrayView(arr, looks, title=None, cell=cell),
                  TextView([], title='Steps to get there'),
                  ArrayView([dist.get(j) for j in range(n)], looks, indices=False, cell=cell),
                  QueueView([(f'index {j}', 'good' if j == e.get('nxt') else 'window') for j in e['queue']], title='Waiting for their turn')],
                 cap, sub, hold, side=MapView(rows, 'Groups', headers=('value', 'indices')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for arr, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert len(every_index(arr)) - 1 == farthest(arr) == three_rounds(arr) == want
    assert len(every_index(HARD_FARTHEST)) - 1 == 3 and farthest(HARD_FARTHEST) == 4
    assert len(every_index(HARD_SWEEPS)) - 1 == 5 and three_rounds(HARD_SWEEPS) == 6
    return [
        (build(HARD_FARTHEST, 'Hard example: arr = [5,4,5,2,6,5,6,1,2]. Answer: 3.', NOTES_FARTHEST),
         "The end is on the right, so from a group, only jump to the farthest copy. That's fast, and it passes all three of LeetCode's examples. Here it "
         "skips the 5 in the middle, and that's the one with the useful neighbor. You'd return 4, and the answer is 3."),
        (build(HARD_SWEEPS, 'Hard example: arr = [9,5,7,2,9,7,1,8,4,2,1,8,4]. Answer: 5.', NOTES_SWEEPS),
         "Give each index the best number from its neighbors and its copies: once from left to right, once back, and once more. That passes all three examples. "
         "Here the best way turns around too often for that. You'd return 6, and the answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [100,-23,-23,404,100,23,23,23,3,404]', NOTES_MAIN)
    finish(sc, 1345, "Each wave is one step further from the start. Watch the groups: each one is used once, and then it's gone.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
