#!/usr/bin/env python3
"""#698 Partition to K Equal Sum Subsets: which sets of numbers can be used up?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Two kinds of sets have no step of their own: those that don't
lead to any new set (unless there's a note for them), and those with the same numbers as an earlier one (3 and 2, with the
other 3). The counter includes them.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([4, 3, 2, 3, 5, 2, 1], 4)                      # LeetCode example 1
SAMPLES = [(MAIN, True), (([1, 2, 3, 4], 3), False)]
# Notes are keyed by the numbers used so far (in the order of the list), or by the kind of step.
NOTES_MAIN = {
    (): "Every number is at most 5, so each one can be the first in a group.",
    (4,): "The open group is at 4, so there's only room for a 1.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) Keep the first group that has the right sum.
HARD_FIRST = ([1, 2, 3, 2, 4, 3], 3)
NOTES_FIRST = {
    (1, 2): "The first group could become 1, 2 and 2. That has the right sum.",
    (1, 4): "1 and 4 are a full group, too. This start leaves 2, 3, 2 and 3, and that's two pairs of 5.",
    'yes': "If you kept 1, 2 and 2 as the first group, you'd be stuck with 3, 4 and 3, and return false.",
}
# 2) Only check that the sum can be divided, and that no number is too large.
HARD_SUM = ([2, 2, 2, 3, 4, 5, 2], 4)
NOTES_SUM = {
    (): "The sum is 20, and nothing is larger than 5. So far, everything looks fine.",
    (4,): "The 4 needs a 1, and there isn't one. So a group with the 4 never gets full.",
    'no': "If you only check the sum and the largest number, you'd return true.",
}


def by_every_group(nums, k):
    """The slow, certain answer: try every group for every number."""
    target, sums = sum(nums) / k, [0] * k

    def put(i):
        if i == len(nums):
            return all(s == target for s in sums)
        for g in range(k):
            sums[g] += nums[i]
            if sums[g] <= target and put(i + 1):
                return True
            sums[g] -= nums[i]
        return False
    return put(0)


def keep_first_group(nums, k):
    """First attempt 1: look for a group with the right sum, and never take it back."""
    if sum(nums) % k:
        return False
    target, left = sum(nums) // k, list(nums)

    def pick(i, need):
        if need == 0:
            return []
        for j in range(i, len(left)):
            if left[j] <= need:
                more = pick(j + 1, need - left[j])
                if more is not None:
                    return [j] + more
        return None
    for _ in range(k):
        group = pick(0, target)
        if group is None:
            return False
        left = [x for j, x in enumerate(left) if j not in group]
    return True


def check_the_sum(nums, k):
    """First attempt 2: the sum can be divided, and no number is too large."""
    return sum(nums) % k == 0 and max(nums) <= sum(nums) // k


def trace(nums, k, always=()):
    events, st, way, seen = [], dict(reached=1), {0: [[]]}, set()

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def canPartitionKSubsets(self, nums: list[int], k: int) -> bool:
            total = sum(nums)
            if total % k != 0:
                return False
            target = total // k
            rec('start', total=total, target=target)
            level = [-1] * (1 << len(nums))
            level[0] = 0
            for used in range(len(level)):
                if level[used] == -1:
                    continue
                new = []                                                     # display only
                for i, num in enumerate(nums):
                    if used >> i & 1 == 0 and level[used] + num <= target:
                        if level[used | 1 << i] == -1:                       # display only
                            new.append(i)                                    # display only
                            groups = [list(g) for g in way[used]]            # display only
                            groups[-1].append(i)                             # display only
                            way[used | 1 << i] = groups + [[]] * (level[used] + num == target)   # display only
                        level[used | 1 << i] = (level[used] + num) % target
                st['reached'] += len(new)                                    # display only
                values = tuple(sorted(x for i, x in enumerate(nums) if used >> i & 1))   # display only
                if (new or values in always) and values not in seen:         # display only
                    seen.add(values)                                         # display only
                    rec('set', used=used, level=level[used], way=way[used], new=new, target=target,
                        levels=[(s, v) for s, v in enumerate(level) if v != -1])   # display only
            last = max(way, key=lambda s: (bin(s).count('1'), s))            # display only
            try:                                                             # so the last step is tied to the return line
                return level[-1] == 0
            finally:
                rec('yes' if level[-1] == 0 else 'no', used=last, way=way[last], level=level[last], new=[], target=target,
                    levels=[(s, v) for s, v in enumerate(level) if v != -1])

    got = Solution().canPartitionKSubsets(list(nums), k)
    assert got is by_every_group(nums, k) is (events[-1]['kind'] == 'yes')
    return events


def say(items, word='and'):
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + f' {word} ' + items[-1]


def words(e, nums, k, note):
    kind = e['kind']
    if kind == 'start':
        return f"The sum is {e['total']}. For {k} groups, that's {e['target']} each.", note or "We fill one group at a time, and note which numbers are used.", KEY
    if kind == 'yes':
        return f"All the numbers are used, and each group got exactly {e['target']}. So the answer is true.", note, END
    if kind == 'no':
        return "We can't get to the set with all the numbers. So the answer is false.", note, END
    used = [x for i, x in enumerate(nums) if e['used'] >> i & 1]
    level, new = e['level'], [nums[i] for i in e['new']]
    if not used:
        text = "Nothing is used yet, and the first group is empty."
    elif level == 0:
        text = f"{say(used)} {'is' if len(used) == 1 else 'are'} used. " + ("That's a full group, so a new one starts." if sum(used) == e['target'] else "All those groups are full, so a new one starts.")
    else:
        text = f"{say(used)} {'is' if len(used) == 1 else 'are'} used. The open group is at {level}."
    text += f" New from here: add {say(new, 'or') if len(new) < 5 else 'any number'}." if new else " No other number fits."
    return text, note, KEY if note else QUICK + .5


def build(problem, subtitle, notes=None):
    nums, k = problem
    sc = Scene('#698 Equal Sum Subsets: which numbers are used?', subtitle, height=640)
    notes = notes or {}
    legend = [(style('good')[1], 'full group'), (ACTIVE, 'open group'), (style('gold')[1], 'can be added')]
    told = set()
    for e in trace(nums, k, always=[tuple(sorted(key)) for key in notes if isinstance(key, tuple)]):
        kind = e['kind']
        key = tuple(x for i, x in enumerate(nums) if e['used'] >> i & 1) if kind == 'set' else kind
        note = notes.get(key, '') if key not in told else ''
        told.add(key)
        looks, views = {}, []
        if kind != 'start':
            groups = [g for g in e['way'] if g]
            for g in groups:
                full = sum(nums[i] for i in g) == e['target']
                looks.update({i: 'good' if full else 'active' for i in g})
            looks.update({i: 'gold' for i in e['new']})
        views = [TextView([], 'The numbers'), ArrayView(nums, looks, indices=False, cell=62)]
        if kind != 'start':
            row = [i for g in groups for i in g]
            cuts, at = [], 0
            for g in groups:
                at += len(g)
                cuts.append(at)
            views += [TextView([], 'One way to get here' if kind != 'no' else 'The most we can use up'), ArrayView([nums[i] for i in row], {j: looks[i] for j, i in enumerate(row)}, indices=False, cell=62, cuts=cuts[:-1])
                      if row else TextView(['nothing used yet'])]
            row_of = lambda s, v, look: (' '.join(str(x) for i, x in enumerate(nums) if s >> i & 1) or 'none', 'new group' if v == 0 else f'at {v}', look)
            if kind == 'set':                                    # this set, and the new ones
                fresh = [e['used'] | 1 << i for i in e['new']]
                rows = [row_of(e['used'], e['level'], 'active')] + [row_of(s, v, 'gold') for s, v in e['levels'] if s in fresh]
            else:                                                # the last sets in the table
                rows = [row_of(s, v, 'good' if kind == 'yes' and s == e['used'] else None) for s, v in e['levels']][-7:]
                if kind == 'yes':
                    rows[-1] = (rows[-1][0], 'all full', 'good')
        else:
            rows = [('none', 'new group')]
        cap, sub, hold = words(e, nums, k, note)
        sc.frame(views, cap, sub, hold, legend=legend, side=MapView(rows, 'This set, and the new ones' if kind == 'set' else 'Sets we can get to', ('used', 'open group')),
                 counters={'sets reached': e['reached']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for problem, want in SAMPLES:                                # both first attempts pass LeetCode's examples
        assert keep_first_group(*problem) is check_the_sum(*problem) is want
    assert not keep_first_group(*HARD_FIRST) and by_every_group(*HARD_FIRST)
    assert check_the_sum(*HARD_SUM) and not by_every_group(*HARD_SUM)
    return [
        (build(HARD_FIRST, 'Hard example: the first group you find is the wrong one. nums = [1,2,3,2,4,3], k = 3. Answer: true.', NOTES_FIRST),
         "Look for a group with the right sum, keep it, and go on with the rest. That passes both of LeetCode's examples. Here, the first group is 1, 2 and 2, "
         "and 3, 4 and 3 are left. You'd return false."),
        (build(HARD_SUM, 'Hard example: the sum is fine, but it still fails. nums = [2,2,2,3,4,5,2], k = 4. Answer: false.', NOTES_SUM),
         "Check that the sum can be divided by k, and that no number is larger than one group. That passes both of LeetCode's examples. Here, both are fine, "
         "but the 4 finds no partner. You'd return true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [4,3,2,3,5,2,1], k = 4', NOTES_MAIN)
    finish(sc, 698, "Each step takes one set of used numbers, and shows which larger sets you can get to from there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
