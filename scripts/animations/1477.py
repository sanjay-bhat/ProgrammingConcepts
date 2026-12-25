#!/usr/bin/env python3
"""#1477 Two Non-overlapping Sub-arrays: every match is the right one of a pair and looks back once.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [(([3, 2, 2, 4, 3], 3), 2), (([7, 3, 4, 7], 7), 2), (([4, 3, 2, 6, 2, 3, 4], 6), -1)]
MAIN = SAMPLES[1][0]                                             # LeetCode example 2

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, index), or by 'start' / 'done', and hold the frame.
# 1) The shortest match first, then the shortest one that doesn't overlap with it.
HARD_SHORTEST = ([1, 2, 2, 3, 1, 1], 5)
NOTES_SHORTEST = {
    'start': "The shortest match is 2 and 3, in the middle. Would you take it?",
    ('alone', 3): "This is the shortest match of all. But it needs the 2 that the first one uses as well.",
    ('pair', 5): "The shortest match so far isn't on offer here: it ends inside this one.",
    'done': "Take the shortest match first, and nothing else fits next to it. You'd return -1.",
}
# 2) Take each match as soon as it's complete, and start over behind it.
HARD_RESTART = ([3, 5, 1, 1, 3, 2, 2, 1], 5)
NOTES_RESTART = {
    'start': "What if you take each match as soon as it's complete, and start over behind it?",
    ('pair', 5): "This one shares the 3 with the match before. If you'd started over behind the 3, you wouldn't see it.",
    'done': "Start over after each match, and you'd miss 3 and 2. You'd return 4.",
}


def matches(arr, target):
    return [(i, j) for i in range(len(arr)) for j in range(i, len(arr)) if sum(arr[i:j + 1]) == target]


def by_pairs(arr, target):
    """The slow, certain answer: every pair of matches."""
    found = matches(arr, target)
    return min((b - a + 1 + d - c + 1 for a, b in found for c, d in found if b < c), default=-1)


def shortest_first(arr, target):
    """First attempt 1: the shortest match, and then the shortest one that doesn't overlap."""
    found = sorted(matches(arr, target), key=lambda m: m[1] - m[0])
    if not found:
        return -1
    a, b = found[0]
    rest = [d - c + 1 for c, d in found if d < a or c > b]
    return b - a + 1 + min(rest) if rest else -1


def start_over(arr, target):
    """First attempt 2: a window that starts over behind each match. Then the two shortest."""
    got, lo, total = [], 0, 0
    for i, v in enumerate(arr):
        total += v
        while total > target:
            total -= arr[lo]
            lo += 1
        if total == target:
            got.append(i - lo + 1)
            lo, total = i + 1, 0
    return sum(sorted(got)[:2]) if len(got) > 1 else -1


def trace(arr, target):
    events = []
    st = dict(sums=[0], best=[], ans=None, i=-1)

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], sums=st['sums'][:], best=st['best'][:], ans=st['ans'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minSumOfLengths(self, arr: list[int], target: int) -> int:
            n = len(arr)
            INF = float('inf')
            best = [INF] * n
            clean = lambda x: None if x == INF else x           # display only

            prefix_idx = {0: -1}
            prefix = 0
            min_len = INF
            ans = INF
            rec('start')

            for i, v in enumerate(arr):
                prefix += v
                st['i'] = i                                     # display only
                st['sums'].append(prefix)                       # display only
                rec('add', v=v, total=prefix)
                if (prefix - target) in prefix_idx:
                    j = prefix_idx[prefix - target]
                    length = i - j
                    rec('match', total=prefix, j=j, length=length)
                    if j >= 0 and best[j] < INF:
                        old = ans                               # display only
                        ans = min(ans, length + best[j])
                        st['ans'] = ans                         # display only
                        rec('pair', j=j, length=length, left=best[j], old=clean(old))
                    else:                                       # display only
                        rec('alone', j=j, length=length)
                    min_len = min(min_len, length)
                best[i] = min_len
                st['best'].append(clean(min_len))               # display only
                rec('store', new=i == 0 or best[i] != best[i - 1])
                prefix_idx[prefix] = i

            try:
                return -1 if ans == INF else ans
            finally:
                rec('done')

    assert Solution().minSumOfLengths(arr, target) == by_pairs(arr, target)
    return events


def spot(j):
    return 'before the first number' if j < 0 else f'after index {j}'


def words(e, target, note, first):
    k, i = e['kind'], e['i']
    if k == 'start':
        return (f"Find two pieces that each add up to {target}. They mustn't overlap, and they should be short.",
                note or "They may touch. We keep the sum so far, and the length of the shortest match so far.", KEY)
    if k == 'add':
        need = e['total'] - target
        if need < 0:
            tail = f"That's less than {target}, so no match can end here."
        elif need in e['sums'][:-1]:
            tail = f"Was it ever {need}? Yes."
        else:
            tail = f"Was it ever {need}? No, so no match ends here."
        return f"Add {e['v']}: the sum is {e['total']}. {tail}", note, KEY if note else 1.6
    if k == 'match':
        return (f"The sum was {e['total'] - target} {spot(e['j'])}. So the part behind that adds up to {target}, length {e['length']}.",
                note or (f"{e['total']} minus {e['total'] - target} is {target}. Two sums tell us about everything in between." if first else ''), KEY if note or first else 1.8)
    if k == 'alone':
        why = "It starts at the first number, so there's no room on the left." if e['j'] < 0 else f"Up to index {e['j']}, there's no match yet, so it has no partner."
        return why, note, KEY if note else 1.6
    if k == 'pair':
        total = e['length'] + e['left']
        if e['old'] is None:
            tail = "That's our first pair."
        elif total < e['old']:
            tail = f"That's better than {e['old']}."
        else:
            tail = f"That's no better than {e['old']}."
        return (f"The shortest match up to index {e['j']} has length {e['left']}. {e['left']} plus {e['length']} is {total}. {tail}",
                note or (f"It ends at index {e['j']} or earlier, and ours starts at {e['j'] + 1}. So they can't overlap." if first else ''), KEY if note or first else 2)
    if k == 'store':
        now = e['best'][-1]
        if now is None:
            return f"Up to index {i}, there's no match yet.", note, KEY if note else 1
        return (f"The shortest match up to index {i} has length {now}." if e['new'] else f"The shortest match up to index {i} still has length {now}."), note, KEY if note else 1.1
    return (f"The two shortest pieces that don't overlap have a total length of {e['ans']}." if e['ans'] is not None else "There's no pair, so the answer is -1."), note or "Every match was the right one of a pair once. Nothing got lost.", END


def build(case, subtitle, notes=None):
    arr, target = case
    n = len(arr)
    sc = Scene('#1477 Two pieces with the target sum: look back once', subtitle, side_width=250)
    legend = [(ACTIVE, 'this match'), (style('good')[1], 'its partner'), (style('window')[1], 'the sum we look up')]
    size = [m for m in matches(arr, target)]
    seen, pair = set(), None
    for e in trace(*case):
        k, i = e['kind'], e['i']
        note = (notes or {}).get((k, i) if i >= 0 and k != 'done' else k, '')
        first = k in ('match', 'pair') and k not in seen
        seen.add(k)
        look = {}
        if k == 'add':
            look = {(0, i + 1): 'active', (1, i + 1): 'active'}
            if e['total'] - target in e['sums'][:-1]:
                look[1, e['sums'].index(e['total'] - target)] = 'window'
        if k in ('match', 'pair', 'alone'):
            j = e['j']
            look = {(0, c + 1): 'active' for c in range(j + 1, i + 1)}
            look[1, j + 1] = 'window'
            look[1, i + 1] = 'active'
            if k == 'pair':
                look[2, j + 1] = 'good'
                a, b = min((m for m in size if m[1] <= j), key=lambda m: m[1] - m[0])
                look.update({(0, c + 1): 'good' for c in range(a, b + 1)})
                if e['old'] is None or e['length'] + e['left'] < e['old']:
                    pair = (a, b, j + 1, i)
        if k == 'store':
            look = {(2, i + 1): 'active' if e['new'] else 'window'}
        if k == 'done' and pair:
            a, b, c0, d = pair
            look = {(0, c + 1): 'good' for c in range(a, b + 1)}
            look.update({(0, c + 1): 'active' for c in range(c0, d + 1)})
        pad = lambda row: row + [None] * (n + 1 - len(row))
        cells = [pad([None] + arr), pad(e['sums']), pad([None] + ['-' if b is None else b for b in e['best']])]
        grid = DPTableView(cells, row_labels=['number', 'sum so far', 'shortest'], col_labels=['start'] + list(range(n)), styles=look, max_cell=70, gap=8)
        known = e['sums'][:-1] if k in ('add', 'match', 'pair', 'alone') else e['sums']
        need = e['sums'][-1] - target if k in ('add', 'match', 'pair', 'alone') else None
        rows = [(s, c - 1, *(['window'] if s == need else [])) for c, s in enumerate(known)]
        cap, sub, hold = words(e, target, note, first)
        sc.frame(grid, cap, sub, hold, legend=legend, counters={'best total': '-' if e['ans'] is None else e['ans']},
                 side=MapView(rows, 'Hash map', headers=('sum', 'index')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_pairs(*case) == shortest_first(*case) == start_over(*case) == want
    assert by_pairs(*HARD_SHORTEST) == 6 and shortest_first(*HARD_SHORTEST) == -1
    assert by_pairs(*HARD_RESTART) == 3 and start_over(*HARD_RESTART) == 4
    return [
        (build(HARD_SHORTEST, 'Hard example: the shortest match is in the way. Answer: 6.', NOTES_SHORTEST),
         "Take the shortest match, and then the shortest one that doesn't overlap with it. That passes all three of LeetCode's examples. "
         "Here, the shortest one is in the middle and blocks both of the others. You'd return -1, and the answer is 6."),
        (build(HARD_RESTART, 'Hard example: the best partner overlaps with a match before it. Answer: 3.', NOTES_RESTART),
         "Take each match as soon as it's complete, start over behind it, and add up the two shortest. That passes all three examples too. "
         "Here, you'd never see the match 3 and 2, because it shares the 3 with the one before. You'd return 4, and the answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: arr = [7, 3, 4, 7], target = 7')
    finish(sc, 1477, "Watch each match look back once: the shortest one that ended before it started is its partner.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
