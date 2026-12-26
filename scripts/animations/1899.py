#!/usr/bin/env python3
"""#1899 Merge Triplets to Form Target Triplet: a number that's too large can never be undone.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([[2, 5, 3], [1, 8, 4], [1, 7, 5]], [2, 7, 5])            # LeetCode example 1
SAMPLES = [(MAIN, True), (([[3, 4, 5], [4, 5, 6]], [3, 2, 5]), False), (([[2, 5, 3], [2, 3, 4], [1, 2, 5], [5, 2, 3]], [5, 5, 5]), True)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, number of the triplet), or by the kind alone, and hold the frame.
# 1) Checking the three places separately.
HARD_POISON = ([[4, 2, 7], [1, 6, 5], [3, 3, 3], [4, 7, 1], [2, 6, 2]], [4, 6, 5])
NOTES_POISON = {
    'start': "There's a 4 in the first place, a 6 in the second, and a 5 in the third. So all the numbers we need are there.",
    ('skip', 0): "It has the 4 we need. But we can't take the 4 without the 7.",
    ('merge', 1): "Two places are finished. Now only the 4 is missing.",
    ('skip', 3): "This was the last 4. It comes together with a number that's too large, just like the first one.",
    'done': "Check the three places separately, and you'd say true.",
}
# 2) Looking for the numbers in any place.
HARD_PLACE = ([[2, 5, 3], [1, 3, 4], [2, 4, 1]], [3, 5, 4])
NOTES_PLACE = {
    'start': "We need a 3 in the first place. There are two 3s in the list. Look at where they are.",
    ('merge', 0): "The 5 is in the right place. The 3 isn't: it's in the third place, and it can't move.",
    ('merge', 1): "Here's another 3, but it's in the second place. Nothing changes there, because 5 is larger.",
    'done': "Look for the numbers in any place, and you'd say true, because 3, 5 and 4 all appear somewhere.",
}


def by_merging(triplets, target):
    """The slow, certain answer: really merge, until no new triplet appears."""
    known = {tuple(t) for t in triplets}
    while True:
        new = {tuple(map(max, a, b)) for a in known for b in known} - known
        if not new:
            return tuple(target) in known
        known |= new


def separately(triplets, target):
    """First attempt 1: is there a triplet with the right number, for each of the places?"""
    return all(any(t[i] == target[i] for t in triplets) for i in range(3))


def anywhere(triplets, target):
    """First attempt 2: skip the large ones, and then look for the three numbers in any place."""
    found = {n for t in triplets if all(a <= b for a, b in zip(t, target)) for n in t}
    return all(n in found for n in target)


def trace(triplets, target):
    events = []
    st = dict(reached=[0, 0, 0], fate={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, reached=list(st['reached']), fate=dict(st['fate']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def mergeTriplets(self, triplets: List[List[int]], target: List[int]) -> bool:
            reached = [0, 0, 0]
            rec('start', at=None)
            at = -1                                              # display only
            for triplet in triplets:
                at += 1                                          # display only
                rec('look', at=at)
                if any(number > goal for number, goal in zip(triplet, target)):
                    st['fate'][at] = 'skip'                      # display only
                    rec('skip', at=at)
                    continue
                before = reached                                 # display only
                reached = [max(old, number) for old, number in zip(reached, triplet)]
                st['reached'] = reached                          # display only
                st['fate'][at] = 'merge'
                rec('merge', at=at, before=before)
            try:                                                 # so the last step is tied to the return line
                return reached == target
            finally:
                rec('done', at=None, answer=reached == target)

    assert Solution().mergeTriplets(triplets, target) == by_merging(triplets, target)
    return events


PLACES = ('first', 'second', 'third')


def words(e, triplets, target, note, seen):
    k, at = e['kind'], e['at']
    first = k not in seen
    show = lambda t: ', '.join(map(str, t))
    if k == 'start':
        return f"The goal is {show(target)}. So far, we've reached nothing in any place.", note or "Merging keeps the larger number in each place. So a number can grow, but never shrink.", KEY
    if k == 'look':
        return f"Triplet {at} is {show(triplets[at])}. Is one of its numbers larger than the goal?", '', STEP
    if k == 'skip':
        i = next(i for i in range(3) if triplets[at][i] > target[i])
        return (f"In the {PLACES[i]} place, {triplets[at][i]} is larger than {target[i]}. Skip the whole triplet.",
                note or ("If we used it once, that place would be too large for ever. The other two numbers can't make up for that." if first else ''),
                KEY if note or first else STEP)
    if k == 'merge':
        new = [PLACES[i] for i in range(3) if e['reached'][i] > e['before'][i]]
        return (f"Nothing is too large, so merge it. We've reached {show(e['reached'])}.",
                note or ("It can't do any harm, so there's no reason to leave it out." if first else '' if new else "It doesn't change anything, and it doesn't hurt."),
                KEY if note or first else STEP)
    if e['answer']:
        return f"We've reached {show(e['reached'])}, and that's the goal. The answer is true.", note or "Every triplet that's allowed has been used. We never had to choose.", END
    i = next(i for i in range(3) if e['reached'][i] != target[i])
    return f"The {PLACES[i]} place got to {e['reached'][i]}, and it should be {target[i]}. The answer is false.", note, END


def build(case, subtitle, notes=None):
    triplets, target = case
    sc = Scene('#1899 Merge Triplets: leave out what is too large', subtitle, side_width=270)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('good')[1], 'just right'), (style('bad')[1], 'too large'), (WATER_BORDER, 'skipped')]
    for e in trace(triplets, target):
        k, at = e['kind'], e['at']
        note = notes.get(k) or notes.get((k, at), '')
        looks = {(0, c): 'gold' for c in range(3)}
        for r, t in enumerate(triplets):
            for c in range(3):
                fate = e['fate'].get(r)
                if fate == 'skip':
                    looks[(r + 1, c)] = 'bad' if t[c] > target[c] else 'muted'
                elif fate == 'merge':
                    looks[(r + 1, c)] = 'good' if t[c] == target[c] else 'window'
                if r == at and k == 'look':
                    looks[(r + 1, c)] = 'active'
        last = len(triplets) + 1
        for c in range(3):
            v = e['reached'][c]
            looks[(last, c)] = 'good' if v == target[c] else 'bad' if k == 'done' else 'plain'
            if k == 'merge' and v > e['before'][c]:
                looks[(last, c)] = 'active'
        rows = []
        if at is not None:
            for c in range(3):
                n, goal = triplets[at][c], target[c]
                word = 'too large' if n > goal else 'just right' if n == goal else 'allowed'
                rows.append((f'{n}, goal {goal}', '?' if k == 'look' else word, 'plain' if k == 'look' else 'bad' if n > goal else 'good' if n == goal else 'window'))
        cap, sub, hold = words(e, triplets, target, note, seen)
        seen.add(k)
        sc.frame(TableView([target] + triplets + [e['reached']], row_labels=['goal'] + [f'triplet {i}' for i in range(len(triplets))] + ['reached'],
                           col_labels=['1st', '2nd', '3rd'], styles=looks),
                 cap, sub, hold, legend=legend, counters={'skipped': sum(v == 'skip' for v in e['fate'].values())},
                 side=MapView(rows, 'This triplet', headers=('number', 'result'), empty='(none)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_merging(*case) == separately(*case) == anywhere(*case) == want
    assert by_merging(*HARD_POISON) is False and separately(*HARD_POISON) is True
    assert by_merging(*HARD_PLACE) is False and anywhere(*HARD_PLACE) is True
    return [
        (build(HARD_POISON, 'Hard example: triplets = [[4,2,7],[1,6,5],[3,3,3],[4,7,1],[2,6,2]], target = [4,6,5]. Answer: false.', NOTES_POISON),
         "Check for each place whether some triplet has the right number there. That passes all three of LeetCode's examples. But here, both triplets with "
         "a 4 have another number that's too large. You can't take only a part of a triplet. You'd return true, and the right answer is false."),
        (build(HARD_PLACE, 'Hard example: triplets = [[2,5,3],[1,3,4],[2,4,1]], target = [3,5,4]. Answer: false.', NOTES_PLACE),
         "Skip the triplets that are too large, and then look whether the three numbers appear somewhere in the rest. That passes all three of LeetCode's "
         "examples too. But a number can't move to another place. You'd return true, and the right answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: triplets = [[2,5,3],[1,8,4],[1,7,5]], target = [2,7,5]')
    finish(sc, 1899, "Watch the 8 in the second triplet. It's too large, and merging can never make it smaller, so the whole triplet has to stay out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
