#!/usr/bin/env python3
"""#90 Subsets II: record every path, and skip a repeat at the same step.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [1, 2, 2]          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by event number and
# replace that frame's second caption line (held as a KEY moment).
# 1) The input isn't sorted, and LeetCode's sample is, so forgetting to sort
#    passes the sample. Here no two equal numbers are neighbours, so the skip
#    never fires and all 16 subsets come out instead of 9.
HARD1 = [2, 1, 2, 1]
HARD1_NOTES = {
    0: "The input was 2 1 2 1, with no equal neighbours. Unsorted, the skip would never fire.",
    4: "Both 1s belong in one subset. i == start says this 1 follows the one already in the path.",
    14: "In 2 1 2 1 the two 2s sit two places apart, so this comparison would have missed them.",
    28: "Everything starting with this 1 was built from the first 1. Skipping it drops the whole branch.",
    39: "Without the sort, all 2⁴ = 16 come out, including [2,1] and [1,2] as if they were different.",
}
# 2) Three equal numbers. Skipping "the next one if it's a repeat" (if, not a
#    loop) passes the sample, then returns 10 subsets here instead of 8.
HARD2 = [1, 3, 3, 3]
HARD2_NOTES = {
    8: "Three 3s in a row, and each one is the first pick of its own step, so [1,3,3,3] is allowed.",
    17: "The first 3 already built every subset that starts [1,3]. Skip this one...",
    18: "...and this one too. Stepping over only ONE repeat would pick it and record [1,3] again.",
    35: "Same at the top: stepping over only one repeat would record [3] a second time.",
    37: "Stepping over one repeat at a time gives 10: [1,3] and [3] each come out twice.",
}


def without_sorting(nums):
    """First attempt 1: the same search, minus nums.sort()."""
    result = []

    def backtrack(start, path):
        result.append(list(path))
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue
            backtrack(i + 1, path + [nums[i]])

    backtrack(0, [])
    return result


def skip_only_one(nums):
    """First attempt 2: after a pick, step over ONE equal neighbour."""
    nums = sorted(nums)
    result = []

    def backtrack(start, path):
        result.append(list(path))
        i = start
        while i < len(nums):
            backtrack(i + 1, path + [nums[i]])
            if i + 1 < len(nums) and nums[i + 1] == nums[i]:
                i += 1
            i += 1

    backtrack(0, [])
    return result


def fmt(xs):
    return '[' + ','.join(map(str, xs)) + ']'


def trace(nums):
    events, calls = [], []
    st = {'i': None, 'start': None}

    def rec(kind, path, result, **kw):
        events.append(dict(kind=kind, nums=list(nums), path=list(path), result=[list(r) for r in result],
                           calls=list(calls), **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    nums.sort()
    result = []
    rec('sorted', [], result)

    def backtrack(start, path):
        calls.append((start, list(path)))
        st.update(start=start, i=None)
        result.append(list(path))
        rec('record', path, result)
        for i in range(start, len(nums)):
            st.update(start=start, i=i)
            if i > start and nums[i] == nums[i - 1]:
                rec('skip', path, result)
                continue
            path.append(nums[i])
            rec('choose', path, result)
            backtrack(i + 1, path)
            st.update(start=start, i=i)
            path.pop()
            rec('undo', path, result, popped=nums[i])
        calls.pop()
        st.update(i=None)
        rec('return', path, result, start_was=start)

    backtrack(0, [])
    st.update(i=None, start=None)
    rec('done', [], result)
    return events


def words(e, first):
    k, i, path, nums = e['kind'], e['i'], e['path'], e['nums']
    v = nums[i] if i is not None else None
    if k == 'sorted':
        rep = max(nums, key=nums.count)
        many = {2: 'two', 3: 'three'}[nums.count(rep)]
        return (f"Sort first, so the {many} {rep}s sit side by side.",
                "The duplicate check only compares a number with its left neighbour.", KEY)
    if k == 'record':
        if not path:
            return ("Every path is a subset, so record it on the way in. The empty one counts.",
                    "Then try each number from start onward as the next pick.", KEY)
        return (f"New call with path {fmt(path)}: record it as a subset.",
                f"From here it may only pick numbers to the right, starting at index {e['start']}.", STEP)
    if k == 'choose':
        if i == e['start'] and i > 0 and e['nums'][i] == e['nums'][i - 1]:
            return (f"nums[{i}] = {v} equals its left neighbour, but it's the FIRST pick at this step.",
                    f"i == start, so it's allowed: the other {v} is already in the path, making {fmt(path)}.", KEY)
        return (f"Pick nums[{i}] = {e['nums'][i]}: path is now {fmt(path)}. Go one level deeper.", "", STEP)
    if k == 'skip':
        dup = fmt(path + [e['nums'][i]])
        if first.get('skip') == id(e):
            return (f"nums[{i}] = {v} is the same as nums[{i - 1}], offered at the same step. Skip it.",
                    f"Picking it here would make {dup} a second time: the first {v} already built it.", KEY)
        return (f"nums[{i}] = {v} equals its left neighbour at the same step: skip again.",
                f"This time the skip stops a second {dup}, and everything that would grow from it.", KEY)
    if k == 'undo':
        if first.get('undo') == id(e):
            return (f"Back from the deeper call: pop {e['popped']}, so path is {fmt(path)} again.",
                    "Undoing the pick lets the loop try the next number from the same starting point.", KEY)
        return (f"Pop {e['popped']}: path back to {fmt(path)}.", "", QUICK * 1.6)
    if k == 'return':
        return ("No numbers left to try here, so this call returns.", "", QUICK * 1.4)
    return (f"Done: {len(e['result'])} subsets, each one exactly once.",
            f"Brute force would make 2{'⁰¹²³⁴'[len(nums)]} = {2 ** len(nums)} and throw "
            f"{ {2: 'two', 7: 'seven', 8: 'eight'}[2 ** len(nums) - len(e['result'])]} duplicates away.", END)


def build(nums, subtitle, notes=None):
    events = trace(list(nums))
    first = {}
    for e in events:
        for k in ('skip', 'undo'):
            if e['kind'] == k and k not in first:
                first[k] = id(e)
    sc = Scene('#90 Subsets II: backtracking with a duplicate skip', subtitle)
    legend = [(ACTIVE, 'number being tried'), (style('bad')[1], 'skipped repeat'),
              (style('good')[1], 'in the current path')]
    for idx, e in enumerate(events):
        k, i = e['kind'], e['i']
        styles = {}
        if i is not None:
            styles[i] = 'bad' if k == 'skip' else 'active'
        ptrs = {}
        if e['start'] is not None:
            ptrs['start'] = e['start']
        if i is not None:
            ptrs['i'] = i
        row = ArrayView(e['nums'], styles, pointers=ptrs, title='nums', cell=58)
        path = ArrayView(e['path'] or [None], {j: 'good' for j in range(len(e['path']))},
                         title='path', indices=False, cell=50)
        if not e['path']:
            path = TextView(['path  []  (empty)'], size=16)
        got = [(fmt(r), 'good' if (k == 'record' and j == len(e['result']) - 1) or k == 'done' else None)
               for j, r in enumerate(e['result'])]
        chips = ChipsView(got, 'Subsets recorded', empty='(none yet)')
        stack = [f'backtrack({s}, {fmt(pth)})' for s, pth in e['calls']]
        cap, sub, hold = words(e, first)
        if notes and idx in notes:
            sub, hold = notes[idx], (END if k == 'done' else KEY)
        elif notes and hold == KEY:
            hold = STEP                    # long trace: pause only where a note says why
        sc.frame([row, path, chips], cap, sub, hold,
                 side=StackView(stack, 'Call stack', base='subsetsWithDup',
                                empty='(empty)'),
                 counters={'subsets': len(e['result'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, wrong, right, bad in ((HARD1, without_sorting, 9, 16), (HARD2, skip_only_one, 8, 10)):
        assert len(trace(list(nums))[-1]['result']) == right and len(wrong(list(nums))) == bad
        assert len(wrong([1, 2, 2])) == 6            # both first attempts pass LeetCode's sample
    sc1 = build(HARD1, f'nums = {HARD1}, not sorted. The equal numbers start out apart.', HARD1_NOTES)
    sc2 = build(HARD2, f'nums = {HARD2}. The same number three times.', HARD2_NOTES)
    return [(sc1, "nums = [2,1,2,1] isn't sorted, and LeetCode's sample is. Forget to sort and the duplicate "
                  "check never fires: 16 subsets instead of 9."),
            (sc2, "Three equal numbers. Stepping over just one repeat after a pick passes the sample, then "
                  "returns 10 subsets here instead of 8. Watch both later 3s get skipped at the same step.")]


def main():
    args = cli()
    sc = build(NUMS, f'nums = {NUMS}. List every different subset once.')
    finish(sc, 90, "Watch the second 2 get skipped when it's offered at the same step as the first: "
                   "that one check is what stops [2] and [1,2] appearing twice.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
