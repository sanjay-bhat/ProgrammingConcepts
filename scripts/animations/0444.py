#!/usr/bin/env python3
"""#444 Sequence Reconstruction: every gap between two neighbours has to be closed by a sequence.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Every sequence is drawn below nums, and each number keeps
the column that it has in nums.
"""
import os
import sys
from itertools import permutations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = ([3, 1, 4, 2], [[3, 1], [1, 4, 2], [3, 4]])               # like LeetCode's example 3, but nums isn't sorted
SAMPLES = [(([1, 2, 3], [[1, 2], [1, 3]]), False), (([1, 2, 3], [[1, 2]]), False), (([1, 2, 3], [[1, 2], [1, 3], [2, 3]]), True)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's three examples.
# Notes are keyed by (sequence, pair in it), or by a kind of step.
# 1) Counting the pairs of neighbours, and comparing with n - 1.
HARD_AGAIN = ([4, 1, 3, 2, 5], [[4, 1, 3], [1, 3, 2], [1, 3, 5]])
NOTES_AGAIN = {
    (1, 1): "Someone who counts is at 3 already, although there are only two different gaps.",
    (1, 2): "That's the third gap. A counter would say 4, and 4 is all it wants to see.",
    'open': "4, 1, 3, 5, 2 fits all the sequences as well. Counting pairs gives 5, more than enough, and says true.",
}
# 2) Reading all the sequences as one long list.
HARD_JOIN = ([2, 5, 1, 4, 3], [[2, 5], [1, 4], [4, 3], [5, 4]])
NOTES_JOIN = {
    (0, 1): "The sequence ends here. The next one starts with the 1, but that doesn't mean that the 1 comes after the 5.",
    (1, 1): "If you write all the sequences one after the other, there's a 5 followed by a 1. No sequence says that.",
    'open': "2, 1, 5, 4, 3 fits all the sequences as well. Read as one long list, you'd say true.",
}


def fits(seq, order):
    it = iter(order)
    return all(x in it for x in seq)


def all_orders(nums, sequences):
    """The slow, certain answer: every order of the numbers that contains all the sequences."""
    return [list(p) for p in permutations(sorted({x for s in sequences for x in s})) if all(fits(s, p) for s in sequences)]


def count_pairs(nums, sequences):
    """First attempt 1: count the neighbours that turn up in the sequences."""
    place = {x: i for i, x in enumerate(nums)}
    return sum(place[b] == place[a] + 1 for s in sequences for a, b in zip(s, s[1:])) >= len(nums) - 1


def one_long_list(nums, sequences):
    """First attempt 2: write all the sequences one after the other, and look for each pair of neighbours."""
    joined = [x for s in sequences for x in s]
    return set(zip(nums, nums[1:])) <= set(zip(joined, joined[1:]))


def trace(nums, sequences):
    events = []
    st = dict(done=[], fixed=[False] * len(nums))                # done: pairs that we've looked at

    def rec(kind, **kw):
        events.append(dict(kind=kind, done=list(st['done']), fixed=list(st['fixed']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def sequenceReconstruction(self, nums: list[int], sequences: list[list[int]]) -> bool:
            n = len(nums)
            rec('start')

            place = [0] * (n + 1)
            for i, x in enumerate(nums):
                place[x] = i
            rec('places')

            fixed = [False] * n
            st['fixed'] = fixed                                  # display only
            s = -1                                               # display only
            for seq in sequences:
                s += 1                                           # display only
                for j in range(1, len(seq)):
                    before = place[seq[j - 1]]
                    st['done'].append((s, j))                    # display only
                    again = place[seq[j]] == before + 1 and fixed[before]
                    if place[seq[j]] == before + 1:
                        fixed[before] = True
                        rec('again' if again else 'close', s=s, j=j)
                    else:
                        rec('far', s=s, j=j)

            for i in range(n - 1):
                if not fixed[i]:
                    rec('open', gap=i)
                    return False
            try:                                                 # so the last step is tied to the return line
                return True
            finally:
                rec('done')

    assert Solution().sequenceReconstruction(nums, sequences) == (all_orders(nums, sequences) == [nums])
    return events


def words(e, nums, sequences, note, first):
    k = e['kind']
    left = len(nums) - 1 - sum(e['fixed'])
    if k == 'start':
        return "The blue row is nums. Below it are the pieces that we know, each number in its own column.", "Could the pieces belong to some other list, too?", KEY
    if k == 'places':
        return "Write down the place of each number. Then we can see at once if two numbers are neighbours.", f"There are {len(nums) - 1} gaps between neighbours. Each one has to be fixed by a sequence.", KEY
    if k == 'open':
        a, b = nums[e['gap']], nums[e['gap'] + 1]
        return f"One gap is still open: no sequence has the {a} followed by the {b}. They could swap, so the answer is false.", note, END
    if k == 'done':
        return "Every gap is fixed, so nothing can move. The answer is true.", note or "The first number comes before the second, the second before the third, and so on.", END
    a, b = sequences[e['s']][e['j'] - 1], sequences[e['s']][e['j']]
    rest = "No gap is open any more." if not left else f"{left} {'gap is' if left == 1 else 'gaps are'} still open."
    if k == 'close':
        return f"{a} and then {b}: they're neighbours in nums as well. So this gap is fixed. {rest}", note or ("Without such a sequence, the two could swap, and nobody would notice." if first else ''), KEY if note or first else STEP
    if k == 'again':
        return f"{a} and then {b} again. This gap is fixed already, and it still counts only once.", note, KEY if note else STEP
    between = nums[nums.index(a) + 1:nums.index(b)]
    return (f"{a} and then {b}: in nums, the {' and the '.join(map(str, between))} {'stands' if len(between) == 1 else 'stand'} in between. That doesn't fix a gap.",
            note or ("It's true, but it says nothing about two neighbours." if first else ''), KEY if note or first else STEP)


def build(case, subtitle, notes=None):
    nums, sequences = case
    notes, met, n = notes or {}, set(), len(nums)
    column, rows = {x: i / (n - 1) for i, x in enumerate(nums)}, len(sequences)
    pos = {f'n{x}': (column[x], 0) for x in nums}
    pos |= {f's{s},{j}': (column[x], (s + 1.15) / (rows + 0.15)) for s, seq in enumerate(sequences) for j, x in enumerate(seq)}
    text = {f'n{x}': str(x) for x in nums} | {f's{s},{j}': str(x) for s, seq in enumerate(sequences) for j, x in enumerate(seq)}
    tall = 66 + 58 * rows
    sc = Scene('#444 Sequence Reconstruction: is every gap fixed?', subtitle, side_width=180, height=max(112 + tall + 176, 360 + 34 * n))
    legend = [(style('window')[1], 'nums'), (ACTIVE, 'this pair'), (style('good')[1], 'fixes a gap'), (style('bad')[1], 'open gap')]
    for e in trace(*case):
        k = e['kind']
        note = notes.get((e.get('s'), e.get('j')), '') or notes.get(k, '')
        cap, sub, hold = words(e, nums, sequences, note, k not in met)
        met.add(k)
        looks = {x: 'window' if x[0] == 'n' else 'plain' for x in pos}
        edges, lines = [], {}
        for i in range(n - 1):
            pair = (f'n{nums[i]}', f'n{nums[i + 1]}')
            if e['fixed'][i] or (k == 'open' and i == e['gap']):
                edges.append(pair)
                lines[pair] = 'good' if e['fixed'][i] else 'bad'
        for s, seq in enumerate(sequences):
            for j in range(1, len(seq)):
                pair = (f's{s},{j - 1}', f's{s},{j}')
                edges.append(pair)
                if (s, j) in e['done']:
                    lines[pair] = 'good' if nums.index(seq[j]) == nums.index(seq[j - 1]) + 1 else 'muted'
        if 's' in e:
            now = (f"s{e['s']},{e['j'] - 1}", f"s{e['s']},{e['j']}")
            looks.update({x: 'active' for x in now})
            if k == 'far':
                lines[now] = 'active'
        if k == 'open':
            looks.update({f"n{nums[e['gap']]}": 'bad', f"n{nums[e['gap'] + 1]}": 'bad'})
        if k == 'done':
            looks.update({f'n{x}': 'good' for x in nums})
        places = [] if k == 'start' else [(str(x), str(i)) for i, x in enumerate(nums)]
        sc.frame(GraphView(pos, edges, styles=looks, edge_styles=lines, text=text, height=tall), cap, sub, hold, legend=legend,
                 side=MapView(places, 'Places', headers=('number', 'place')), counters={'gaps fixed': f"{sum(e['fixed'])} of {n - 1}"})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert (all_orders(*case) == [case[0]]) == count_pairs(*case) == one_long_list(*case) == want
    assert [4, 1, 3, 5, 2] in all_orders(*HARD_AGAIN) and count_pairs(*HARD_AGAIN)
    assert [2, 1, 5, 4, 3] in all_orders(*HARD_JOIN) and one_long_list(*HARD_JOIN)
    return [
        (build(HARD_AGAIN, 'Hard example: the same pair is in three sequences. Answer: false.', NOTES_AGAIN),
         "Count how many pairs of neighbours turn up in the sequences, and say true if there are n minus 1. That's right for LeetCode's examples. Here, 1 and 3 "
         "turn up three times. You'd count 5 pairs, but one of the 4 gaps is still open. The answer is false."),
        (build(HARD_JOIN, 'Hard example: one sequence ends with 5, and the next one starts with 1. Answer: false.', NOTES_JOIN),
         "Write all the sequences into one long list, and look for each pair of neighbours in it. LeetCode's examples come out right. Here, a 5 stands directly "
         "before a 1, but they come from two different sequences. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'nums = [3,1,4,2], and three sequences. Is nums the only shortest list that fits them all?')
    finish(sc, 444, "Watch the gaps in the blue row. As soon as every one of them is fixed by a sequence, no two neighbours can swap any more.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
