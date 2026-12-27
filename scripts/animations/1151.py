#!/usr/bin/env python3
"""#1151 Minimum Swaps to Group All 1's Together: find the block that needs the fewest swaps.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 0, 1, 0, 1, 0, 0, 1, 1, 0, 1]                         # LeetCode example 3
SAMPLES = [([1, 0, 1, 0, 1], 1), ([0, 0, 0, 1, 0], 0), (MAIN, 3)]
# Notes are keyed by (kind of step, position), or by 'start' / 'full' / 'done', and hold the frame.
NOTES_MAIN = {
    ('slide', 6): "A 1 has left, and a 0 has come in. So this place needs one more swap.",
}
# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# 1) Only trying windows that begin at a 1.
HARD_START = [0, 1, 0, 0, 0, 1, 1, 1]
NOTES_START = {
    ('slide', 4): "This is the only window that begins with a 1. It would need 3 swaps.",
    ('slide', 7): "This one begins with a 0. We can't move it further to the right, since the list ends here.",
    'done': "Only try windows that begin with a 1, and you'd return 3.",
}
# 2) Moving the loneliest outer 1 first.
HARD_LONELY = [1, 1, 0, 1, 0, 0, 0, 1, 1]
NOTES_LONELY = {
    'full': "The three 1s on the left can stay. The two on the right come over.",
    'done': "Always move the outer 1 that's further from its neighbor, the left one on a tie, and you'd break up the larger group. You'd return 3.",
}


def by_swapping(data):
    """The slow, certain answer: really swap, until all 1s are together."""
    layer, seen, swaps = [tuple(data)], {tuple(data)}, 0
    while not any('0' not in ''.join(map(str, d)).strip('0') for d in layer):
        nxt = []
        for d in layer:
            for i in range(len(d)):
                for j in range(i + 1, len(d)):
                    if d[i] != d[j]:
                        e = list(d)
                        e[i], e[j] = e[j], e[i]
                        if tuple(e) not in seen:
                            seen.add(tuple(e))
                            nxt.append(tuple(e))
        layer, swaps = nxt, swaps + 1
    return swaps


def begin_at_a_one(data):
    """First attempt 1: only windows that begin at a 1."""
    k = sum(data)
    return min((k - sum(data[i:i + k]) for i in range(len(data) - k + 1) if data[i]), default=0)


def loneliest_first(data):
    """First attempt 2: move the outer 1 with the larger gap (the left one on a tie), until the loose 1s fill all the gaps."""
    spots, loose = [i for i, x in enumerate(data) if x], 0
    while spots and spots[-1] - spots[0] + 1 > len(spots) + loose:
        spots.pop(0 if spots[1] - spots[0] >= spots[-1] - spots[-2] else -1)
        loose += 1
    return loose


def trace(data):
    events = []
    st = dict(ones=None, inside=0, most=0, lo=None, hi=None, best=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minSwaps(self, data: list[int]) -> int:
            rec('start')
            ones = sum(data)
            st['ones'] = ones                                    # display only
            rec('count')

            inside = 0
            most = 0
            for right in range(len(data)):
                inside += data[right]
                if right >= ones:
                    inside -= data[right - ones]
                full = right >= ones - 1                         # display only
                old = most                                       # display only
                most = max(most, inside)
                st.update(inside=inside, most=most, lo=max(0, right - ones + 1), hi=right)  # display only
                if full and (st['best'] is None or most > old):  # display only
                    st['best'] = right - ones + 1
                if right < ones - 1:                             # display only
                    rec('fill', i=right)
                elif right == ones - 1:                          # display only
                    rec('full', i=right)
                else:                                            # display only
                    rec('slide', i=right, came=data[right], gone=data[right - ones], better=most > old)
            try:                                                 # so the step is tied to the return line
                return ones - most
            finally:
                rec('done')

    assert Solution().minSwaps(data) == by_swapping(data)
    return events


def count(n, what):
    return f'{n} {what}{"s" if n != 1 else ""}'


def words(e, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return "All the 1s should end up side by side. We may swap any two positions, however far apart.", note or "Don't think about single swaps. Think about where the 1s will be at the end.", KEY
    if kind == 'count':
        many = 'is one 1' if e['ones'] == 1 else f"are {e['ones']} ones"
        return (f"There {many}. So at the end, they fill a block of {count(e['ones'], 'position')}.",
                note or "We try every place for this block. Each 0 inside it costs one swap.", KEY)
    zeros = (e['ones'] or 0) - e['inside']
    if kind == 'fill':
        return f"Position {e['i']} comes in. The window isn't full yet.", note, 0.7
    if kind == 'full':
        return (f"The first window is full. It has {count(e['inside'], 'one')} and {count(zeros, 'zero')}, so this place needs {count(zeros, 'swap')}.",
                note or "Each swap throws out a 0 and brings in a 1 from outside.", KEY)
    if kind == 'slide':
        what = ('a 1 comes in and a 0 leaves' if e['came'] > e['gone'] else 'a 0 comes in and a 1 leaves' if e['came'] < e['gone'] else f"a {e['came']} comes in and a {e['gone']} leaves")
        return (f"Move on by one: {what}. This place needs {count(zeros, 'swap')}{', the fewest so far' if e['better'] else ''}.",
                note or ("The rest of the window is the same as before, so we don't count it again." if first_time else ''), KEY if note else 2.0 if first_time else 1.5)
    return f"The best place has {count(e['most'], 'one')} already. {e['ones']} minus {e['most']} is {count(e['ones'] - e['most'], 'swap')}.", note or "Several places can be equally good. We only need the number.", END


def build(data, subtitle, notes=None):
    n = len(data)
    sc = Scene("#1151 Group All 1's Together: choose the best place", subtitle, height=500)
    legend = [(style('good')[1], 'a 1 that can stay'), (style('bad')[1], 'a 0 that has to go'), (style('window')[1], 'a 1 outside')]
    seen, places = set(), []
    for e in trace(data):
        kind, k = e['kind'], e['ones']
        note = (notes or {}).get((kind, e['i']) if kind in ('fill', 'slide') else kind, '')
        lo, hi = e['lo'], e['hi']
        if kind == 'done' and k:
            lo, hi = e['best'], e['best'] + k - 1
        looks = {}
        for j, x in enumerate(data):
            inside = lo is not None and lo <= j <= hi
            looks[j] = ('good' if x else 'bad') if inside else 'window' if x and kind != 'start' else 'plain'
        window = (lo, hi) if lo is not None else None
        counters = {}
        if k is not None:
            counters['ones'] = k
        if kind in ('full', 'slide'):
            counters['swaps here'] = k - e['inside']
        if kind in ('full', 'slide', 'done'):
            counters['fewest'] = k - e['most']
            if kind != 'done':
                places.append(k - e['inside'])
        fewest = min(places, default=None)
        chips = [(f'from {i}: {p}', 'good' if kind == 'done' and p == fewest else 'active' if i == len(places) - 1 and kind != 'done' else None) for i, p in enumerate(places)]
        cap, sub, hold = words(e, note, seen)
        sc.frame([ArrayView(list(data), looks, window=window, title='data', cell=60), ChipsView(chips, title='Swaps for each place', empty='(none yet)')], cap, sub, hold, counters=counters, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for data, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_swapping(data) == begin_at_a_one(data) == loneliest_first(data) == want
    assert by_swapping(HARD_START) == 1 and begin_at_a_one(HARD_START) == 3
    assert by_swapping(HARD_LONELY) == 2 and loneliest_first(HARD_LONELY) == 3
    return [
        (build(HARD_START, 'Hard example: data = [0,1,0,0,0,1,1,1]. The best place begins with a 0. Answer: 1.', NOTES_START),
         "Only try windows that begin with a 1. That passes all of LeetCode's examples, and it nearly always works. But at the end of the list, the best window can "
         "begin with a 0. You'd return 3. The right answer is 1."),
        (build(HARD_LONELY, 'Hard example: data = [1,1,0,1,0,0,0,1,1]. A larger group on the left, a smaller one on the right. Answer: 2.', NOTES_LONELY),
         "Look at the two outer 1s, and move the one that's further from its neighbor. That passes all of LeetCode's examples. Here, both are equally far, "
         "and going for the left one breaks up the larger group. You'd return 3. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: data = [1,0,1,0,1,0,0,1,1,0,1]', NOTES_MAIN)
    finish(sc, 1151, "Watch the red 0s inside the window. Each one costs a swap, so we're looking for the place with the fewest of them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
