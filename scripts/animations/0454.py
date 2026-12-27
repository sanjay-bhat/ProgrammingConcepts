#!/usr/bin/env python3
"""#454 4Sum II: count the sums of two arrays, then look up the opposite of the other two.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2], [-2, -1], [-1, 2], [0, 2])                       # LeetCode example 1
SAMPLES = [(MAIN, 2), (([0], [0], [0], [0]), 1)]

# Notes are keyed by (kind of step, how many of that kind came before), or by 'start' / 'half' / 'done'.
MAIN_NOTES = {
    ('look', 1): "The other way around works as well.",
    ('look', 2): "A sum without a partner adds nothing.",
}
# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Only noting that a sum exists.
HARD_EQUAL = ([1, 1, 2], [-1, 0, 0], [-1, 0, 1], [0, -1, -2])
NOTES_EQUAL = {
    'start': "There are equal numbers in here. They sit at different positions, so they all count.",
    'half': "Nine pairs, but only three different sums. The tallies are what makes the difference now.",
    ('look', 0): "Only write down that the sum 1 exists, and you'd add 1 here instead of 5.",
    ('look', 2): "No pair of the first half makes 3, so this one is useless.",
    'done': "Without the tallies, you'd count each partner once, and return 7.",
}
# 2) Looking up the same sum instead of the opposite.
HARD_SIGN = ([3, 1], [2, -1], [-4, 0], [-1, 2])
NOTES_SIGN = {
    'start': "In LeetCode's example, both 1 and minus 1 are in the map. So it doesn't notice if you forget a minus sign. This one does.",
    ('look', 0): "Look for minus 5 itself, without turning the sign, and you'd find nothing.",
    ('look', 3): "Here it's the other way around: 2 is in the map, but 2 and 2 make 4, not 0.",
    'done': "Forget the minus sign, and you'd miss both of these, count a wrong one, and return 1.",
}


def by_four_loops(*arrays):
    """The slow, certain answer: every pick of four."""
    return sum(sum(pick) == 0 for pick in itertools.product(*arrays))


def with_a_set(one, two, three, four):
    """First attempt 1: only note that a sum exists."""
    sums = {a + b for a in one for b in two}
    return sum(-(c + d) in sums for c in three for d in four)


def without_minus(one, two, three, four):
    """First attempt 2: look up the same sum, not the opposite."""
    sums = [a + b for a in one for b in two]
    return sum(sums.count(c + d) for c in three for d in four)


def trace(case):
    events = []
    st = dict(count={}, first=0, second=0, tuples=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=dict(st['count']), first=st['first'], second=st['second'], tuples=st['tuples'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def fourSumCount(self, nums1: List[int], nums2: List[int], nums3: List[int], nums4: List[int]) -> int:
            pair_count = {}
            st['count'] = pair_count                            # display only
            rec('start')
            for a in nums1:
                for b in nums2:
                    pair_count[a + b] = pair_count.get(a + b, 0) + 1
                    st['first'] += 1                            # display only
                    rec('add', a=a, b=b, key=a + b)

            tuples = 0
            rec('half')
            for c in nums3:
                for d in nums4:
                    tuples += pair_count.get(-(c + d), 0)
                    st['second'] += 1                           # display only
                    st['tuples'] = tuples                       # display only
                    rec('look', a=c, b=d, key=-(c + d))
            try:                                                # so the step is tied to the return line
                return tuples
            finally:
                rec('done')

    assert Solution().fourSumCount(*case) == by_four_loops(*case)
    return events


class Pair(View):
    """Two views side by side, each with a small title above it."""

    def __init__(self, views, titles):
        self.views, self.titles = views, titles

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        gap = 34
        w, used = (x1 - x0 - gap) / 2, 0
        for v, t in zip(self.views, self.titles):
            p.text((x0, y0 + 8), t, 'bold', 16)
            v.draw(p, (x0, y0 + 32, x0 + w, y1))
            used = max(used, v.used + 32)
            x0 += w + gap
        self.used = used


def say(x):
    return f'minus {-x}' if x < 0 else str(x)


def times(k):
    return 'once' if k == 1 else 'twice' if k == 2 else f'{k} times'


def words(e, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("Take one number from each of the four arrays. In how many ways do they add up to 0?",
                note or "Split the work in half. First, all pairs from the first two arrays.", KEY)
    if kind == 'half':
        return ("Now the pairs from the other two arrays. Each one needs a partner that cancels it out.",
                note or "We don't have to go through the first half again. The map knows all of its sums.", KEY)
    if kind == 'done':
        return f"All the pairs are done. There are {e['tuples']} ways to get 0.", note or "Two double loops, one after the other, instead of four loops inside each other.", END
    total = say(e['a'] + e['b'])
    if kind == 'add':
        k = e['count'][e['key']]
        return (f"{say(e['a'])} plus {say(e['b'])} is {total}. That sum has come up {times(k)} now.".replace('minus', 'Minus', 1) if e['a'] < 0 else f"{e['a']} plus {say(e['b'])} is {total}. That sum has come up {times(k)} now.",
                note or ("Which two numbers they were doesn't matter any more, only the sum." if first_time else ''), KEY if note else 2.2 if first_time else 1.2)
    k = e['count'].get(e['key'], 0)
    start = f"{say(e['a'])} plus {say(e['b'])} is {total}, so it needs {say(e['key'])}."
    start = start[0].upper() + start[1:]
    return (f"{start} That came up {times(k)}, so add {k}." if k else f"{start} That never came up.",
            note or ('Every partner in the first half makes one way.' if first_time else ''), KEY if note or first_time else 1.6)


def build(case, subtitle, notes=None):
    one, two, three, four = case
    n = len(one)
    sc = Scene('#454 4Sum II: two and two', subtitle, height=440 + 40 * n, side_width=230)
    legend = [(ACTIVE, 'now'), (style('gold')[1], 'the sum that cancels it out'), (style('window')[1], 'done')]
    seen, counts = set(), {}
    for e in trace(case):
        kind = e['kind']
        k = counts.get(kind, 0)
        counts[kind] = k + 1
        note = (notes or {}).get((kind, k)) or (notes or {}).get(kind, '')
        tables = []
        for (rows, cols), done, on in (((one, two), e['first'], kind == 'add'), ((three, four), e['second'], kind == 'look')):
            vals = [[a + b if r * n + c < done else None for c, b in enumerate(cols)] for r, a in enumerate(rows)]
            looks = {}
            for r in range(n):
                for c in range(n):
                    at = r * n + c
                    looks[(r, c)] = 'muted' if at >= done else 'active' if on and at == done - 1 else 'window'
                    if done == e['first'] and rows is one and kind == 'look' and vals[r][c] == e['key']:
                        looks[(r, c)] = 'gold'
            tables.append(DPTableView(vals, row_labels=[str(x) for x in rows], col_labels=[str(x) for x in cols], styles=looks, max_cell=62))
        side = []
        for key, c in e['count'].items():
            on = kind in ('add', 'look') and key == e['key']
            side.append((str(key), str(c), ('active' if kind == 'add' else 'gold') if on else None))
        cap, sub, hold = words(e, note, seen)
        sc.frame(Pair(tables, ['nums1 + nums2', 'nums3 + nums4']), cap, sub, hold,
                 side=MapView(side, 'The first half', headers=('sum', 'how often')), counters={'ways': e['tuples']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_four_loops(*case) == with_a_set(*case) == without_minus(*case) == want
    assert by_four_loops(*HARD_EQUAL) == 23 and with_a_set(*HARD_EQUAL) == 7
    assert by_four_loops(*HARD_SIGN) == 2 and without_minus(*HARD_SIGN) == 1
    return [
        (build(HARD_EQUAL, 'Hard example: [1,1,2], [-1,0,0], [-1,0,1], [0,-1,-2]. Many equal sums. Answer: 23.', NOTES_EQUAL),
         "Put the sums of the first half into a set, and count the lookups that hit. That passes both of LeetCode's examples. Here, the sum 1 "
         "comes up five times, and a set forgets that. You'd return 7. The right answer is 23."),
        (build(HARD_SIGN, 'Hard example: [3,1], [2,-1], [-4,0], [-1,2]. The sign matters. Answer: 2.', NOTES_SIGN),
         "Look up the sum itself, and forget to turn its sign. That passes both of LeetCode's examples, because 1 and minus 1 are both in the map "
         "there. Here, you'd return 1. The right answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums1 = [1,2], nums2 = [-2,-1], nums3 = [-1,2], nums4 = [0,2]', MAIN_NOTES)
    finish(sc, 454, "Watch the second half begin. Each new sum asks the map for its exact opposite, and nobody looks at the first two arrays again.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
