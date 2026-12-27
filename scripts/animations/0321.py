#!/usr/bin/env python3
"""#321 Create Maximum Number: try every split, pick the best digits of each list, merge the picks.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. When one pick is used up, the rest of the other one is one step.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([3, 4, 6, 5], [9, 1, 2, 5, 8, 3], 5)           # LeetCode example 1
SAMPLES = [(MAIN, [9, 8, 6, 5, 3]), (([6, 7], [6, 0, 4], 5), [6, 7, 6, 0, 4]), (([3, 9], [8, 9], 3), [9, 8, 9])]
# Notes are keyed by (kind of step, digits from nums1, how many of this kind came before in this split) or by the kind.
NOTES_MAIN = {
    ('split', 0, 0): "We don't know how many digits each list should give, so we try every possibility.",
    ('drop', 2, 0): "A larger digit further left always makes a larger number.",
    ('take', 2, 1): "The order in each list stays the same. We only switch between the two.",
    ('result', 2, 0): "The first difference decides: 9 8 is better than 9 6.",
    'done': "Each split was easy on its own. The hard question, how many from each list, was answered by trying.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) On a tie, take the digit from nums1.
HARD_TIE = ([6, 7], [6, 7, 9], 5)
NOTES_TIE = {
    ('split', 2, 0): "All five digits are needed. So there's nothing to pick here, only to mix.",
    ('take', 2, 0): "It has to be the 6 from nums2, because that's the way to the 9. Even the next digit doesn't show that.",
    ('take', 2, 2): "Now the 9 is in third place. That's as early as it can get.",
    'done': "If you took from nums1 on every tie, you'd get 6 7 6 7 9.",
}
# 2) Always take the largest digit that still leaves enough digits.
HARD_GREEDY = ([8, 6, 9], [7, 7, 9], 4)
NOTES_GREEDY = {
    ('split', 1, 0): "You could also start by grabbing the largest digit in reach. Here, that's a 9, and there's one in each list.",
    ('result', 1, 0): "That's what you get if you grab the 9 from nums1. The 8 and the 6 are gone.",
    ('result', 3, 0): "The same 9 in front, but this time it's from nums2, and we only lost two 7s.",
    'done': "Both 9s looked the same. What was different is what we lost in front of them.",
}


def by_every_choice(nums1, nums2, k):
    """The slow, certain answer: every next digit, from every pair of positions."""
    if k == 0:
        return []
    found = []
    for list_no, nums in enumerate((nums1, nums2)):
        for i, digit in enumerate(nums):
            rest = (nums[i + 1:], nums2) if list_no == 0 else (nums1, nums[i + 1:])
            if len(rest[0]) + len(rest[1]) >= k - 1:
                found.append([digit] + by_every_choice(*rest, k - 1))
    return max(found)


def ties_to_nums1(nums1, nums2, k):
    """First attempt 1: compare only the first digits in the merge, and prefer nums1 on a tie."""
    def pick(nums, size):
        spare, kept = len(nums) - size, []
        for digit in nums:
            while spare and kept and kept[-1] < digit:
                kept.pop()
                spare -= 1
            kept.append(digit)
        return kept[:size]
    best = []
    for i in range(max(0, k - len(nums2)), min(k, len(nums1)) + 1):
        a, b, number = pick(nums1, i), pick(nums2, k - i), []
        while a or b:
            number.append(a.pop(0) if a[:1] >= b[:1] else b.pop(0))
        best = max(best, number)
    return best


def largest_in_reach(nums1, nums2, k):
    """First attempt 2: always take the largest digit that leaves enough digits behind it."""
    lists, out = [nums1, nums2], []
    while len(out) < k:
        spare = len(lists[0]) + len(lists[1]) - (k - len(out))
        options = [(nums[i], nums[i:], -n, i) for n, nums in enumerate(lists) for i in range(min(len(nums), spare + 1))]
        digit, _, n, i = max(options)
        out.append(digit)
        lists[-n] = lists[-n][i + 1:]
    return out


def trace(nums1, nums2, k):
    events, st = [], dict(i=0, kept=[[], []], who=0, used=[0, 0], frm=[], number=[], results=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], kept=[list(x) for x in st['kept']], who=st['who'], used=list(st['used']), frm=list(st['frm']),
                           number=list(st['number']), results=list(st['results']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxNumber(self, nums1: list[int], nums2: list[int], k: int) -> list[int]:
            m, n = len(nums1), len(nums2)
            best = [0] * k
            for i in range(max(0, k - n), min(k, m) + 1):
                st.update(i=i, kept=[[], []], who=0, used=[0, 0], frm=[], number=[])   # display only
                rec('split')
                number = self.merge(self.pick(nums1, i), self.pick(nums2, k - i))
                st['results'].append((i, number))                                      # display only
                old = best                                                             # display only
                best = max(best, number)
                rec('result', best=best, better=best is not old, first=len(st['results']) == 1)
            try:                                                                       # so this step is tied to the return line
                return best
            finally:
                rec('done', best=best)

        def pick(self, nums: list[int], size: int) -> list[int]:
            here, st['who'] = st['kept'][st['who']], st['who'] + 1                     # display only
            spare = len(nums) - size
            kept = []
            for at, digit in enumerate(nums):
                while spare > 0 and kept and kept[-1] < digit:
                    kept.pop()
                    spare -= 1
                    gone = here.pop()                                                  # display only
                    if size:                                                           # display only
                        rec('drop', at=at, gone=gone, digit=digit, spare=spare)
                kept.append(digit)
                here.append(at)                                                        # display only
            del here[size:]                                                            # display only
            try:                                                                       # so this step is tied to the return line
                return kept[:size]
            finally:
                rec('picked', size=size, digits=kept[:size], total=len(nums))

        def merge(self, a: list[int], b: list[int]) -> list[int]:
            number = []
            while a or b:
                larger = a if a > b else b
                rows, w = [list(a), list(b)], 0 if larger is a else 1                  # display only
                number.append(larger.pop(0))
                st['number'] = list(number)                                            # display only
                st['frm'].append(w)                                                    # display only
                st['used'][w] += 1                                                     # display only
                if rows[0] and rows[1]:                                                # display only
                    rec('take', rows=rows, w=w)
                elif not (a or b):                                                     # display only: the rest is one step
                    rec('rest', w=w)
            return number

    got = Solution().maxNumber(list(nums1), list(nums2), k)
    assert got == by_every_choice(nums1, nums2, k)
    return events


def say(digits):
    return ' '.join(map(str, digits))


def words(e, k, note):
    kind, i = e['kind'], e['i']
    if kind == 'split':
        return f"Split {i} and {k - i}: take {i} from nums1 and {k - i} from nums2.", note, KEY if note else STEP
    if kind == 'done':
        return f"The largest result is {say(e['best'])}. That's the answer.", note, END
    if kind == 'result':
        now = say(e['number'])
        return (f"This split gives {now}. " + ("It's the first result, so keep it." if e['first'] else "That's larger than the best one so far, so keep it." if e['better'] else "The best one so far is larger.")), note, KEY if note else STEP
    name = f"nums{e['who']}"
    if kind == 'drop':
        return f"In {name}, {e['digit']} is larger than the {e['old']} before it. So leave the {e['old']} out.", note or (f"We can leave out {e['spare']} more." if e['spare'] else "We can't leave out any more. What comes now has to stay."), KEY if note else STEP
    if kind == 'picked':
        if not e['size']:
            return f"Take nothing from {name}.", note, QUICK + .6
        if e['size'] == e['total']:
            return f"Take all of {name}: {say(e['digits'])}.", note, STEP
        return f"The best {e['size']} from {name}: {say(e['digits'])}." if e['size'] > 1 else f"The best single digit from {name}: {e['digits'][0]}.", note, KEY if note else STEP
    w = e['w']
    digit, name, other = e['number'][-1], f'nums{w + 1}', f'nums{2 - w}'
    if kind == 'rest':
        return f"{other} is used up, so the rest comes from {name}." if any(x != w for x in e['frm']) else f"All digits come from {name}.", note, STEP
    x, y = e['rows'][w], e['rows'][1 - w]
    same = next((t for t in range(min(len(x), len(y))) if x[t] != y[t]), min(len(x), len(y)))
    if same == 0:
        return f"{x[0]} is larger than {y[0]}, so take the {digit} from {name}.", note, KEY if note else STEP - .2
    begin = f"Both start with {say(x[:same])}."
    why = f"Then {name} goes on with {x[same]}, and {other} ends" if same == len(y) else f"Then {x[same]} is larger than {y[same]}"
    return f"{begin} {why}. So take the {digit} from {name}.", note, KEY


def build(nums1, nums2, k, subtitle, notes=None):
    sc = Scene('#321 Create Maximum Number: split, pick, merge', subtitle, height=570, side_width=280)
    notes, seen = notes or {}, {}
    legend = [(style('window')[1], 'from nums1'), (style('gold')[1], 'from nums2'), (style('muted')[1], 'left out or used'), (ACTIVE, 'now')]
    tint = ('window', 'gold')
    for e in trace(nums1, nums2, k):
        kind, views = e['kind'], []
        if kind == 'drop':
            e['old'] = (nums1, nums2)[e['who'] - 1][e['gone']]
        merging = kind in ('take', 'rest', 'result', 'done')
        for w, nums in enumerate((nums1, nums2)):
            look = {}
            picked = merging or e['who'] > w + 1 or (kind == 'picked' and e['who'] == w + 1)
            for t in range(len(nums)):
                if t in e['kept'][w]:
                    look[t] = 'muted' if merging and e['kept'][w].index(t) < e['used'][w] else tint[w]
                elif picked or (e['who'] == w + 1 and kind == 'drop' and t < e['at']):
                    look[t] = 'muted'
            if kind == 'drop' and e['who'] == w + 1:
                look[e['at']] = 'active'
                look[e['gone']] = 'bad'
            if kind == 'take' and e['w'] == w:
                look[e['kept'][w][e['used'][w] - 1]] = 'active'
            if kind == 'done':
                look = {t: 'plain' for t in range(len(nums))}
            views.append(ArrayView(nums, look, title=f'nums{w + 1}', indices=False, cell=50))
        number = e['best'] if kind == 'done' else e['number']
        look = {t: ('good' if kind == 'done' else tint[e['frm'][t]]) if t < len(number) else 'muted' for t in range(k)}
        if kind == 'take':
            look[len(number) - 1] = 'active'
        views += [TextView([], 'The number'), ArrayView(number + [''] * (k - len(number)), look, title='     ', indices=False, cell=50)]
        top = max((r for _, r in e['results']), default=None)
        rows = [(f'{i} + {k - i}', say(r), 'good' if r == top else None) for i, r in e['results']]
        order = seen.get((kind, e['i']), 0)
        seen[(kind, e['i'])] = order + 1
        cap, sub, hold = words(e, k, notes.get('done' if kind == 'done' else (kind, e['i'], order), ''))
        sc.frame(views, cap, sub, hold, legend=legend, side=MapView(rows, 'Every split', ('split', 'number'), empty='(no result yet)'), counters={'k': k})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for sample, want in SAMPLES:                                 # both first attempts pass LeetCode's examples
        assert ties_to_nums1(*sample) == largest_in_reach(*sample) == by_every_choice(*sample) == want
    assert ties_to_nums1(*HARD_TIE) == [6, 7, 6, 7, 9] and by_every_choice(*HARD_TIE) == [6, 7, 9, 6, 7]
    assert largest_in_reach(*HARD_GREEDY) == [9, 7, 7, 9] and by_every_choice(*HARD_GREEDY) == [9, 8, 6, 9]
    return [
        (build(*HARD_TIE, 'Hard example: a tie that goes on. nums1 = [6,7], nums2 = [6,7,9], k = 5. Answer: [6,7,9,6,7].', NOTES_TIE),
         "Take the larger front digit, and the one from nums1 on a tie. That passes all three of LeetCode's examples. Here, the 9 would come last. You'd return [6,7,6,7,9]."),
        (build(*HARD_GREEDY, 'Hard example: two 9s. nums1 = [8,6,9], nums2 = [7,7,9], k = 4. Answer: [9,8,6,9].', NOTES_GREEDY),
         "Always take the largest digit that still leaves enough digits behind it. That passes all three of LeetCode's examples. Here, you'd take the 9 from nums1 and lose the 8 and the 6. You'd return [9,7,7,9]."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'nums1 = [3,4,6,5], nums2 = [9,1,2,5,8,3], k = 5', NOTES_MAIN)
    finish(sc, 321, "Watch the third split: once we know that it's 2 digits from one list and 3 from the other, picking them and mixing them are two easy jobs.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
