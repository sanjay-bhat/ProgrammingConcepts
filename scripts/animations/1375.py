#!/usr/bin/env python3
"""#1375 Number of Times Binary String Is Prefix-Aligned: as many ones as the place of the last one, so no gap.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 2, 4, 1, 5]                                           # LeetCode example 1
SAMPLES = [(MAIN, 2), ([4, 1, 2, 3], 1)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind, step) or by 'start' / 'done', and hold the frame.
# 1) Only looking at the first place and at place i.
HARD_ENDS = [1, 4, 3, 2, 6, 5]
NOTES_ENDS = {
    'start': "Is it enough to look at the first place and at place i? Watch step 3.",
    ('no', 3): "Place 1 has a one, and place 3 has a one. But place 2 is empty, and there's a one too many at place 4.",
    'done': "If you only look at the two ends, you'd count step 3 as well, and return 4.",
}
# 2) Comparing the XOR of all flips with the XOR of 1 to i.
HARD_XOR = [5, 6, 1, 2, 3, 4, 7]
NOTES_XOR = {
    'start': "There's a well-known trick for finding a missing number: combine everything with XOR. Could that work here?",
    ('no', 2): "5 XOR 6 is 3, and 1 XOR 2 is 3 as well. The XOR is the same, but the ones are in the wrong places.",
    'done': "Compare the XORs, and you'd count step 2 as well, and return 3.",
}


def by_looking(flips):
    """The slow, certain answer: build the string after each step and look at all of it."""
    n = len(flips)
    return sum(all((p in flips[:i]) == (p <= i) for p in range(1, n + 1)) for i in range(1, n + 1))


def two_ends(flips):
    """First attempt 1: are the first place and place i ones?"""
    return sum(1 in flips[:i] and i in flips[:i] for i in range(1, len(flips) + 1))


def same_xor(flips):
    """First attempt 2: is the XOR of the flips the XOR of 1 to i?"""
    a = b = hits = 0
    for i, p in enumerate(flips, 1):
        a, b = a ^ p, b ^ i
        hits += a == b
    return hits


def trace(flips):
    events = []

    def rec(kind, count, max_pos, result, pos=None):
        events.append(dict(kind=kind, count=count, max=max_pos, result=result, pos=pos))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numTimesAllBlue(self, flips: list[int]) -> int:
            max_pos = count = result = 0
            rec('start', count, max_pos, result)
            for pos in flips:
                count += 1
                max_pos = max(max_pos, pos)
                rec('flip', count, max_pos, result, pos)
                if max_pos == count:
                    result += 1
                    rec('yes', count, max_pos, result, pos)
                else:                                           # display only
                    rec('no', count, max_pos, result, pos)
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done', count, max_pos, result)

    assert Solution().numTimesAllBlue(flips) == by_looking(flips)
    return events


ones = lambda k: f"{k} one{'' if k == 1 else 's'}"
listing = lambda x: str(x[0]) if len(x) == 1 else ', '.join(map(str, x[:-1])) + f' and {x[-1]}'


def words(e, flips, notes, seen):
    k, i, top = e['kind'], e['count'], e['max']
    note = (notes or {}).get((k, i) if e['pos'] else k, '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return (f"{len(flips)} places, and all of them are 0. Each step turns one of them into a 1.",
                note or "When are the ones exactly at the front, without a gap? We'll only need two numbers for that.", KEY if note else 3.0)
    if k == 'done':
        return (f"The string was aligned {e['result']} time{'' if e['result'] == 1 else 's'}.", note or "We never had to look at the string itself, only at the two numbers.", END)
    if k == 'flip':
        moved = top == e['pos']
        return (f"Step {i}: place {e['pos']} becomes a 1.",
                f"That's {ones(i)} so far. The last one is {'now' if moved and i > 1 else 'still' if not moved else ''} at place {top}.".replace('  ', ' '), 1.6 if first else 1.2)
    if k == 'yes':
        return (f"{ones(i).capitalize()}, and the last one is at place {top}. The numbers are equal.",
                note or (f"So the ones fill places 1 to {top}, and nothing is missing. This moment counts." if top > 1 else "So the first place is filled, and nothing else. This moment counts."), KEY if first or note else STEP)
    gaps = [p for p in range(1, top) if p not in flips[:i]]
    return (f"{ones(i).capitalize()} can't fill all the places up to {top}. So there's a gap, and we don't count.",
            note or f"Place{'' if len(gaps) == 1 else 's'} {listing(gaps)} {'is' if len(gaps) == 1 else 'are'} still 0.", KEY if first or note else STEP)


def build(flips, subtitle, notes=None):
    n = len(flips)
    sc = Scene('#1375 Prefix-Aligned: two numbers are enough', subtitle, side_width=250)
    seen = set()
    for e in trace(flips):
        k, i, top = e['kind'], e['count'], e['max']
        lit = set(flips[:i])
        st = {(0, p - 1): 'window' for p in lit}
        if k == 'no':
            st.update({(0, p - 1): 'bad' for p in range(1, top) if p not in lit})
        if k in ('yes', 'done'):
            st = {(0, p - 1): 'good' for p in lit}
        if k == 'flip':
            st[(0, e['pos'] - 1)] = 'active'
        cap, sub, hold = words(e, flips, notes, seen)
        same = 'good' if k in ('yes', 'done') else 'bad' if k == 'no' else 'window'
        side = MapView([('ones', str(i), same), ('last at', str(top) if top else '-', same)], 'Two numbers', ('', ''))
        sc.frame([DPTableView([[1 if p in lit else 0 for p in range(1, n + 1)]], col_labels=[str(p) for p in range(1, n + 1)], styles=st,
                              rings=[((0, top - 1), ACTIVE)] if top and k != 'done' else [], title='the string', max_cell=66, gap=8),
                  ArrayView(flips, {**{c: 'muted' for c in range(i)}, **({i - 1: 'active'} if e['pos'] else {})}, title='flips', indices=False, cell=46)],
                 cap, sub, hold, side=side, counters={'aligned': e['result']}, legend=[(ACTIVE, 'the last one'), (style('bad')[1], 'a gap')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for f, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_looking(f) == two_ends(f) == same_xor(f) == want
    assert by_looking(HARD_ENDS) == 3 and two_ends(HARD_ENDS) == 4
    assert by_looking(HARD_XOR) == 2 and same_xor(HARD_XOR) == 3
    return [
        (build(HARD_ENDS, 'Hard example: flips = [1,4,3,2,6,5]. Answer: 3.', NOTES_ENDS),
         "After step i, look only at the first place and at place i. If both are ones, count. Both of LeetCode's examples pass. Here, step 3 leaves 1, 0, 1, 1: "
         "both ends are ones, but there's a gap between them. You'd return 4, and the answer is 3."),
        (build(HARD_XOR, 'Hard example: flips = [5,6,1,2,3,4,7]. Answer: 2.', NOTES_XOR),
         "Combine all flips so far with XOR, and compare that with the XOR of 1 to i. Both of LeetCode's examples pass. But 5 and 6 give 3, and so do 1 and 2. "
         "You'd count step 2 and return 3, and the answer is 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: flips = [3,2,4,1,5]')
    finish(sc, 1375, "Watch the two numbers on the right. They become equal at the very moment when the last gap closes.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
