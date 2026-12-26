#!/usr/bin/env python3
"""#347 Top K Frequent Elements: the count of a number is the bucket it goes into.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 1, 1, 2, 2, 3], 2)                                   # LeetCode example 1
SAMPLES = [(MAIN, [1, 2]), (([1], 1), [1]), (([1, 2, 1, 2, 1, 2, 3, 1, 3, 2], 2), [1, 2])]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, number or bucket), or by the kind alone, and hold the frame.
# 1) Keeping only k counters.
HARD_FEW = ([5, 5, 5, 8, 8, 1, 2, 3], 2)
NOTES_FEW = {
    'start': "Only two winners are wanted. So are two counters enough? Watch what happens to the 8.",
    ('count', 1): "With only two counters, there'd be no room for the 1. To make room, the 5 and the 8 would each lose a point.",
    ('count', 2): "A third number that nobody needs. With two counters, the 8 would be down to zero now, and gone.",
    ('take', 8): "Every number kept its own counter, so the 8 still has both of its points.",
    'done': "With only two counters, you'd return 5 and 3, because the 3 came last and found a free counter.",
}
# 2) Counting in an array, with the number as the index.
HARD_NEG = ([-1, -1, -1, 3, 0, 0], 2)
NOTES_NEG = {
    'start': "There's a negative number in the list. Could you count in an array, with the number as the index?",
    ('count', -1): "In a Python array, index -1 means the last place. That's the place of the 3.",
    ('count', 3): "The map keeps the 3 and the -1 apart. In the array, the 3 would have four points now.",
    ('take', -1): "The buckets are different: their index is a count, and a count is never negative.",
    'done': "With the array, you'd return 3 and 0, and the -1 wouldn't show up at all.",
}


def by_sorting(nums, k):
    """The slow, certain answer: sort by count."""
    return [x for x, _ in Counter(nums).most_common(k)]


def few_counters(nums, k):
    """First attempt 1: only k counters. When a new number finds no room, all of them lose a point."""
    left = {}
    for x in nums:
        if x in left:
            left[x] += 1
        elif len(left) < k:
            left[x] = 1
        else:
            left = {y: c - 1 for y, c in left.items() if c > 1}
    return sorted(left, key=lambda x: -left[x])


def array_count(nums, k):
    """First attempt 2: count in an array, with the number as the index."""
    count = [0] * (max(nums) + 1)
    for x in nums:
        count[x] += 1
    return sorted(range(len(count)), key=lambda x: -count[x])[:k]


def trace(nums, k):
    events = []
    st = dict(count={}, buckets=None, result=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=dict(st['count']), result=list(st['result']),
                           buckets=None if st['buckets'] is None else [list(b) for b in st['buckets']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def topKFrequent(self, nums: list[int], k: int) -> list[int]:
            count = {}
            st.update(count=count)                               # display only
            rec('start')
            for i, num in enumerate(nums):                       # i: display only
                count[num] = count.get(num, 0) + 1
                rec('count', num=num, i=i)

            buckets = [[] for _ in range(len(nums) + 1)]
            st.update(buckets=buckets)                           # display only
            rec('buckets')
            for num, c in count.items():
                buckets[c].append(num)
                rec('drop', num=num, c=c)

            result = []
            st.update(result=result)                             # display only
            for c in range(len(nums), 0, -1):
                rec('look', c=c)
                for num in buckets[c]:
                    result.append(num)
                    rec('take', num=num, c=c)
                    if len(result) == k:
                        try:                                     # so the last step is tied to the return line
                            return result
                        finally:
                            rec('done', c=c)
            return result

    assert sorted(Solution().topKFrequent(nums, k)) == sorted(by_sorting(nums, k))
    return events


def times(c):
    return {1: 'once', 2: 'twice'}.get(c, f'{c} times')


def words(e, nums, k, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        return (f"Which {k} numbers come up most often? First, count them.",
                note or "Go through the list once and keep a count for each number.", KEY if note else STEP)
    if kind == 'count':
        c = e['count'][e['num']]
        return (f"{e['num']} is new. Its count is 1." if c == 1 else f"{e['num']} again. Its count is now {c}.", note, KEY if note else 0.9)
    if kind == 'buckets':
        n = len(nums)
        return (f"Now make {n + 1} buckets, numbered 0 to {n}.",
                f"There are {n} numbers in the list, so nothing can come up more than {n} times. The count will tell us the bucket.", KEY)
    if kind == 'drop':
        shared = len(e['buckets'][e['c']]) > 1
        return (f"{e['num']} came up {times(e['c'])}, so it goes into bucket {e['c']}.",
                note or ("There's already a number in there. That's fine, because a bucket is a list." if shared and 'shared' not in seen else
                         "We didn't have to compare it with anything." if first else ''), KEY if note or first or (shared and 'shared' not in seen) else STEP)
    if kind == 'look':
        if e['buckets'][e['c']]:
            return f"Bucket {e['c']} has something in it.", note, KEY if note else 1.1
        return (f"{'Start at the back. ' if first else ''}Bucket {e['c']} is empty.",
                note or ("The largest counts are at the back, so that's where the winners are." if first else ''), KEY if note or first else QUICK * 1.5)
    if kind == 'take':
        left = k - len(e['result'])
        return (f"Take the {e['num']} out of bucket {e['c']}.",
                note or (f"No number has a higher count. We need {left} more." if first and left else ''), KEY if note or first else STEP)
    rest = [x for b in e['buckets'][:e['c']] for x in b]
    return (f"That's {k} number{'s' if k > 1 else ''}, so we stop. The answer is {' and '.join(map(str, e['result']))}.",
            note or (f"Nobody ever looked at the {rest[-1]}. And nothing had to be sorted." if rest else "Nothing had to be sorted."), END)


def build(setup, subtitle, notes=None):
    nums, k = setup
    n = len(nums)
    sc = Scene('#347 Top K Frequent Elements: the count is the bucket', subtitle, side_width=250)
    notes, seen = notes or {}, set()
    deep = max(Counter(Counter(nums).values()).values())
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'waiting in a bucket'), (style('good')[1], 'in the answer')]
    used = set()
    for e in trace(nums, k):
        kind = e['kind']
        key = (kind, e.get('num', e.get('c')))
        note = notes.get(kind, '' if key in used else notes.get(key, ''))
        used.add(key)
        cells = {}
        if kind == 'count':
            cells = {j: 'window' for j in range(e['i']) if nums[j] == e['num']}
            cells.update({j: 'muted' for j in range(e['i']) if nums[j] != e['num']})
            cells[e['i']] = 'active'
        rows = [(str(x), str(c), *(['active'] if e.get('num') == x and kind in ('count', 'drop') else ['good'] if x in e['result'] else []))
                for x, c in e['count'].items()]
        views = [ArrayView(nums, cells, title='nums', indices=False, cell=46)]
        if e['buckets'] is not None:
            shown = [[b[r] if r < len(b) else None for b in e['buckets']] for r in range(deep)]
            looks = {}
            for c, b in enumerate(e['buckets']):
                for r, x in enumerate(b):
                    looks[r, c] = 'good' if x in e['result'] else 'window'
                if kind in ('look', 'take', 'done') and not b and c >= e['c']:
                    looks.update({(r, c): 'muted' for r in range(deep)})
            if kind == 'drop':
                looks[len(e['buckets'][e['c']]) - 1, e['c']] = 'active'
            rings = [((r, e['c']), ACTIVE) for r in range(deep)] if kind in ('look', 'take') else []
            views += [DPTableView(shown, col_labels=list(range(n + 1)), styles=looks, rings=rings, title='Buckets, one for each count', max_cell=52),
                      ChipsView([(str(x), 'good') for x in e['result']], title='Answer')]
        cap, sub, hold = words(e, nums, k, note, seen)
        seen.add(kind)
        if kind == 'drop' and len(e['buckets'][e['c']]) > 1:
            seen.add('shared')
        sc.frame(views, cap, sub, hold, legend=legend, counters={'k': k},
                 side=MapView(rows, 'Counts', headers=('number', 'count'), empty='(nothing yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for setup, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert sorted(by_sorting(*setup)) == sorted(few_counters(*setup)) == sorted(array_count(*setup)) == want
    assert by_sorting(*HARD_FEW) == [5, 8] and few_counters(*HARD_FEW) == [5, 3]
    assert by_sorting(*HARD_NEG) == [-1, 0] and array_count(*HARD_NEG) == [3, 0]
    return [
        (build(HARD_FEW, 'Hard example: nums = [5,5,5,8,8,1,2,3], k = 2. Can you save counters? Answer: [5,8].', NOTES_FEW),
         "You only want two numbers, so why not keep only two counters? If a new number finds no room, the others lose a point. That passes all of "
         "LeetCode's examples. Here, three numbers that don't matter push the 8 out, and you'd return 5 and 3. The right answer is 5 and 8."),
        (build(HARD_NEG, 'Hard example: nums = [-1,-1,-1,3,0,0], k = 2. A negative number. Answer: [-1,0].', NOTES_NEG),
         "Count in an array, with the number as the index. That passes all of LeetCode's examples, because they have no negative numbers. Here, the -1 is "
         "counted together with the 3, and you'd return 3 and 0. The right answer is -1 and 0."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,1,1,2,2,3], k = 2')
    finish(sc, 347, "Watch the numbers drop into the buckets. Nobody compares them, and still they come out in the right order.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
