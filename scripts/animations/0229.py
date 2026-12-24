#!/usr/bin/env python3
"""#229 Majority Element II: two seats, and three different numbers cancel each other out.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. LeetCode's samples have at most three
numbers and nothing is ever cancelled, so the standard walkthrough uses the
notebook's second scenario.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'          # the input isn't one of LeetCode's examples, or adds to one

NUMS = [1, 1, 1, 3, 3, 2, 2, 2]                        # answer [1, 2]
SAMPLES = [([3, 2, 3], [3]), ([1], [1]), ([1, 2], [1, 2])]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, position); they replace the second caption line and hold the frame.
# 1) Taking an empty seat before checking whether the number already has one.
HARD_SEAT = [1, 2, 2, 3, 2, 1, 1, 4]
NOTES_SEAT = {
    ('cancel', 3): "The first seat is empty now. The 2 still sits in the second one.",
    ('match2', 4): "There's an empty seat in front of it, but 2 already has one. Take the empty one, and 2 would sit in both.",
    ('match1', 5): "An empty seat keeps its old number until somebody takes it. So the 1 finds its own seat waiting.",
    'done': "Look for an empty seat first, and 2 takes both. Then a single 1 empties both of them. The 2 is lost, and you'd answer [1].",
}
# 2) Lowering only one of the two counters.
HARD_ONE = [7, 7, 7, 9, 5, 5, 9, 5]
NOTES_ONE = {
    ('cancel', 4): "A 5, a 7 and a 9 leave together. Lower only the 7 here, and the 9 keeps a seat it hasn't earned.",
    ('seat2', 5): "Because the 9 was lowered too, there's room for the 5.",
    ('cancel', 6): "The 9 is back, and now it's the one without a seat.",
    'done': "Lower only the first counter, and the 9 never leaves its seat. The 5 is never even considered, and you'd answer [7].",
}


def expected(nums):
    return sorted(x for x in set(nums) if nums.count(x) > len(nums) // 3)


def empty_first(nums):
    """First attempt 1: fill an empty seat before looking for a match."""
    c1 = c2 = None
    n1 = n2 = 0
    for num in nums:
        if n1 == 0:
            c1, n1 = num, 1
        elif num == c1:
            n1 += 1
        elif n2 == 0:
            c2, n2 = num, 1
        elif num == c2:
            n2 += 1
        else:
            n1, n2 = n1 - 1, n2 - 1
    return sorted(c for c in {c1, c2} - {None} if nums.count(c) > len(nums) // 3)


def lower_one(nums):
    """First attempt 2: a number without a seat lowers only the first counter."""
    c1 = c2 = None
    n1 = n2 = 0
    for num in nums:
        if num == c1:
            n1 += 1
        elif num == c2:
            n2 += 1
        elif n1 == 0:
            c1, n1 = num, 1
        elif n2 == 0:
            c2, n2 = num, 1
        else:
            n1 -= 1
    return sorted(c for c in {c1, c2} - {None} if nums.count(c) > len(nums) // 3)


def trace(nums):
    events, at, trios = [], [None], []

    def rec(kind, cand1, cand2, count1, count2, **kw):
        events.append(dict(kind=kind, i=at[0], seats=[(cand1, count1), (cand2, count2)], trios=list(trios), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def majorityElement(self, nums):
            cand1 = cand2 = 0
            count1 = count2 = 0
            rec('start', cand1, cand2, count1, count2)
            for i, num in enumerate(nums):                 # the notebook has no i; it's only for drawing
                at[0] = i
                if num == cand1:
                    count1 += 1
                    rec('match1', cand1, cand2, count1, count2, num=num)
                elif num == cand2:
                    count2 += 1
                    rec('match2', cand1, cand2, count1, count2, num=num)
                elif count1 == 0:
                    cand1, count1 = num, 1
                    rec('seat1', cand1, cand2, count1, count2, num=num)
                elif count2 == 0:
                    cand2, count2 = num, 1
                    rec('seat2', cand1, cand2, count1, count2, num=num)
                else:
                    count1 -= 1
                    count2 -= 1
                    trios.append((num, cand1, cand2))
                    rec('cancel', cand1, cand2, count1, count2, num=num)
            at[0] = None
            count1 = count2 = 0
            rec('recount', cand1, cand2, count1, count2)
            for i, num in enumerate(nums):
                at[0] = i
                if num == cand1:
                    count1 += 1
                    rec('tally1', cand1, cand2, count1, count2, num=num)
                elif num == cand2:
                    count2 += 1
                    rec('tally2', cand1, cand2, count1, count2, num=num)
                else:
                    rec('pass', cand1, cand2, count1, count2, num=num)
            at[0] = None
            threshold = len(nums) // 3
            result = []
            if count1 > threshold:
                result.append(cand1)
            if count2 > threshold:
                result.append(cand2)
            try:
                return result
            finally:
                rec('done', cand1, cand2, count1, count2, answer=result, threshold=threshold)

    got = Solution().majorityElement(nums)
    assert sorted(got) == expected(nums)
    return events


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 12, y1))
        self.right.draw(p, (mid + 12, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


class Column(View):
    """Views on top of each other."""

    def __init__(self, *views):
        self.views = list(views)

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.views:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + 14
        self.used = y - y0 - 14


def words(e, nums, notes):
    k, i = e['kind'], e['i']
    note, own = (notes or {}).get((k, i)), notes is None
    (c1, n1), (c2, n2) = e['seats']
    hold = KEY if note else STEP
    if k == 'start':
        return (f"{len(nums)} numbers. Which ones appear more than {len(nums) // 3} times? At most two can.",
                "So keep two seats, each with a number and a counter. Both start at 0, which means empty.", STEP)
    x = e.get('num')
    if k in ('match1', 'match2'):
        seat, n = ('first', n1) if k == 'match1' else ('second', n2)
        return f"{x} already has the {seat} seat. Its counter goes up to {n}.", note or '', KEY if note else STEP * 0.8
    if k in ('seat1', 'seat2'):
        seat = 'first' if k == 'seat1' else 'second'
        cap = f"{x} has no seat, and the {seat} one is empty. It sits down with a counter of 1."
        if own and i == len(nums) - 1:
            return cap, "The 3 had used up its counter. The 2 is only here at the very end, but it's here.", KEY
        return cap, note or '', hold
    if k == 'cancel':
        cap = f"{x} has no seat, and both are taken. Lower both counters by 1."
        sub = note or (f"That throws out three different numbers: this {x}, one {c1} and one {c2}.")
        if own and i == 5:
            return cap, sub, KEY
        return cap, sub, hold
    if k == 'recount':
        return (f"{c1} and {c2} have the seats. But the counters aren't totals, so go back and count properly.",
                "A seat only means that a number could be an answer. It isn't proof.", KEY if own else STEP)
    if k in ('tally1', 'tally2'):
        return f"{x} is in a seat. That's {n1 if k == 'tally1' else n2} so far.", '', QUICK
    if k == 'pass':
        return f"{x} isn't in a seat. Move on.", '', QUICK * 0.8
    ok = lambda c, n: f"{c} appears {n} time{'s' if n != 1 else ''}"
    return (f"{ok(c1, n1)} and {ok(c2, n2)}. More than {e['threshold']} is needed, so the answer is {e['answer']}.",
            (notes or {}).get('done') or "Two passes and four variables: O(n) time, O(1) memory.", END)


def build(nums, subtitle, notes=None):
    sc = Scene('#229 Majority Element II: two seats', subtitle)
    legend = [(ACTIVE, 'this number'), (style('region1')[1], 'first seat'), (style('region2')[1], 'second seat')]
    for e in trace(nums):
        k, i = e['kind'], e['i']
        second = k in ('recount', 'tally1', 'tally2', 'pass', 'done')
        (c1, n1), (c2, n2) = e['seats']
        styles = {}
        for j, v in enumerate(nums):
            if second:
                if (i is not None and j <= i) or k == 'done':
                    styles[j] = 'region1' if v == c1 else 'region2' if v == c2 else 'muted'
            elif i is not None and j < i:
                styles[j] = 'muted'
        if i is not None:
            styles[i] = 'active' if not second or k == 'pass' else styles[i]
        started = k != 'start'
        rows = []
        for c, n in e['seats']:
            free = n == 0 and not second
            rows.append([c if started and not (free and c == 0) else '', n])
        ts = {}
        for r, (c, n) in enumerate(e['seats']):
            free = n == 0 and not second
            ts[(r, 0)] = ts[(r, 1)] = 'muted' if free else f'region{r + 1}'
        for r in {'match1': [0], 'seat1': [0], 'tally1': [0], 'match2': [1], 'seat2': [1], 'tally2': [1], 'cancel': [0, 1]}.get(k, []):
            ts[(r, 1)] = 'active'
        if k == 'done':
            for r, (c, n) in enumerate(e['seats']):
                ts[(r, 0)] = ts[(r, 1)] = 'good' if n > e['threshold'] else 'bad'
        trio = [' '.join(map(str, t)) for t in e['trios']]
        trio = [(t, 'active') if k == 'cancel' and j == len(trio) - 1 else (t, 'muted') for j, t in enumerate(trio)]
        cap, sub, hold = words(e, nums, notes)
        sc.frame([ArrayView(nums, styles=styles, pointers={'num': i} if i is not None else {}),
                  Row(DPTableView(rows, row_labels=['seat 1', 'seat 2'], col_labels=['number', 'total' if second else 'counter'],
                                  styles=ts, max_cell=66, gap=12, font=22),
                      Column(TextView(['this number, seat 1, seat 2'], title='thrown out together', size=15), ChipsView(trio, size=17)), split=0.42)],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                 # both first attempts pass all three samples
        assert empty_first(nums) == lower_one(nums) == expected(nums) == want
    assert expected(HARD_SEAT) == [1, 2] and empty_first(HARD_SEAT) == [1]
    assert expected(HARD_ONE) == [5, 7] and lower_one(HARD_ONE) == [7]
    return [
        (build(HARD_SEAT, f'Hard example: nums = {HARD_SEAT}, where a seat empties while the other is taken. Answer [1, 2].', NOTES_SEAT),
         "The first seat empties while 2 sits in the second. Fill an empty seat before looking for a match and all three samples "
         "pass, but here 2 takes both seats and you'd answer [1]. The answer is [1, 2]."),
        (build(HARD_ONE, f'Hard example: nums = {HARD_ONE}, where a number has to lose its seat. Answer [7, 5].', NOTES_ONE),
         "The 9 has to lose its seat to the 5. Lower only one counter when a number finds no seat and all three samples pass, but "
         "here you'd answer [7]. The answer is [7, 5]."),
    ]


def main():
    args = cli()
    sc = build(NUMS, f'nums = {NUMS}. An answer has to appear more than 8 / 3 times, so at least 3.')
    finish(sc, 229, "Watch the 2s: the first two each throw out a 1 and a 3 along with themselves, which empties a seat just in time for the last 2. "
                    "(LeetCode's own examples are too short to show this.)",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
