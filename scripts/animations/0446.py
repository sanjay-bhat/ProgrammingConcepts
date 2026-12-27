#!/usr/bin/env python3
"""#446 Arithmetic Slices II: for each number and each step, count what ends there, pairs included.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The picks in the side panel are built beside the counters,
and at every step their number is checked against the counters.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 4, 6, 8, 10]                                          # LeetCode example 1
SAMPLES = [(MAIN, 7), ([7] * 5, 16)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (j, i), or by a kind of step.
# 1) Using the size of the step as the key, without its sign.
HARD_SIGN = [5, 3, 5, 3, 1]
NOTES_SIGN = {
    'start': "Now it goes down, up, and down again. And the 5 and the 3 are there twice.",
    (1, 2): "The pair 5, 3 has the step −2, and this is +2. Without the sign, they'd look equal, and 5, 3, 5 would count.",
    (2, 3): "It's the same step as from the first 5. The two pairs belong together, so the entry says 2.",
    (3, 4): "Both fives can stand in front. That makes three picks of 5, 3, 1, from different places.",
    'done': "Without the sign, the answer would be 8.",
}
# 2) Calculating the step with 32-bit numbers.
SMALL = -2 ** 31
HARD_BITS = [SMALL, 0, SMALL, 0]
NOTES_BITS = {
    'start': "MIN is the smallest number with 32 bits. The steps between it and 0 are huge.",
    (0, 1): "The largest number with 32 bits is 2147483647. This step is one more. In 32 bits, it turns into −2147483648.",
    (1, 2): "This step is negative. In 32 bits, it'd look exactly like the one before, and MIN, 0, MIN would count.",
    'done': "With 32-bit steps, the answer would be 3.",
}


def by_hand(nums):
    """The slow, certain answer: try every pick of three or more."""
    return sum(all(p[k + 1] - p[k] == p[1] - p[0] for k in range(len(p) - 1))
               for m in range(3, len(nums) + 1) for p in combinations(nums, m))


def with_key(nums, key):
    """The same method with a faulty key for the step: abs is first attempt 1, bits_32 is first attempt 2."""
    ends, total = [], 0
    for i in range(len(nums)):
        here = {}
        for j in range(i):
            step = key(nums[i] - nums[j])
            grown = ends[j].get(step, 0)
            total += grown
            here[step] = here.get(step, 0) + grown + 1
        ends.append(here)
    return total


def bits_32(x):
    return (x + 2 ** 31) % 2 ** 32 - 2 ** 31


def trace(nums):
    events, picks = [], []                                       # picks[i][step]: the places of every pick that ends at i

    def rec(kind, ends, here, total, **kw):
        table = [dict(e) for e in ends] + ([dict(here)] if here is not None else [])
        events.append(dict(kind=kind, table=table, picks=[{s: list(v) for s, v in p.items()} for p in picks], total=total, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numberOfArithmeticSlices(self, nums: list[int]) -> int:
            total = 0
            ends = []
            rec('start', ends, None, total)

            for i in range(len(nums)):
                here = {}
                picks.append({})                                 # display only
                for j in range(i):
                    step = nums[i] - nums[j]

                    grown = ends[j].get(step, 0)
                    total += grown

                    here[step] = here.get(step, 0) + grown + 1
                    longer = [p + (i,) for p in picks[j].get(step, [])]
                    picks[i].setdefault(step, []).extend(longer + [(j, i)])
                    assert {s: len(v) for s, v in picks[i].items()} == here
                    rec('grow' if grown else 'pair', ends, here, total, i=i, j=j, step=step, grown=longer)
                ends.append(here)
            rec('done', ends, None, total)
            return total

    assert Solution().numberOfArithmeticSlices(nums) == by_hand(nums)
    return events


def signed(d):
    return f'+{d}' if d > 0 else str(d).replace('-', '−')


def build(nums, subtitle, notes=None):
    notes, met, n = notes or {}, set(), len(nums)
    show = ['MIN' if v == SMALL else str(v).replace('-', '−') for v in nums]
    name = lambda i: f'the {show[i]}' if show.count(show[i]) == 1 else f'the {["first", "second", "third"][show[:i].count(show[i])]} {show[i]}'
    events = trace(nums)
    steps = sorted(events[-1]['table'][-1].keys() | {s for t in events[-1]['table'] for s in t}, key=lambda s: (abs(s), s))
    row = {s: r + 1 for r, s in enumerate(steps)}
    text = lambda p: ', '.join(show[k] for k in p)
    sc = Scene('#446 Arithmetic Slices II: what ends here, with which step?', subtitle, side_width=300, height=max(330 + 62 * len(steps), 520))
    legend = [(ACTIVE, 'from here to here, and what has just grown'), (style('gold')[1], 'only pairs'), (style('good')[1], 'with three or more')]
    for e in events:
        k = e['kind']
        note = notes.get((e.get('j'), e.get('i')), notes.get(k, ''))
        first = k not in met
        met.add(k)
        looks, values, links, rings, chips = {}, [show] + [['' for _ in nums] for _ in steps], [], [], []
        for i, table in enumerate(e['table']):
            for s, count in table.items():
                values[row[s]][i] = count
                looks[row[s], i] = 'good' if any(len(p) > 2 for p in e['picks'][i][s]) else 'gold'
        for r in range(1, len(values)):
            for c in range(n):
                looks.setdefault((r, c), 'muted')
        if k == 'start':
            cap, sub, hold = ("We go through the numbers, and look back from each one at all the earlier ones.",
                              note or "The table has a row for each step. It'll say how many picks with this step end at each number.", KEY)
        elif k == 'done':
            cap, sub, hold = (f"All the pairs are done. The answer is {e['total']}.",
                              note or f"The table counted pairs, too. The total didn't, because it only got what had grown.", END)
        else:
            i, j, s = e['i'], e['j'], e['step']
            looks[0, i] = looks[0, j] = 'active'
            links.append(dict(src=(0, j), dst=(0, i), color=ACTIVE, lift=26))
            rings.append(((row[s], i), ACTIVE))
            chips = [(text(p), 'active' if p in e['grown'] else 'good' if len(p) > 2 else 'gold') for v in e['picks'][i].values() for p in v]
            head = f"From {name(j)} to {name(i)}, the step is {signed(s)}."
            if k == 'pair':
                cap = f"{head} Nothing with that step ends at {name(j)}, so it's only a pair."
                sub = note or ("A pair is too short for the answer. But we write it down." if first else '')
            else:
                g = len(e['grown'])
                links.append(dict(src=(row[s], j), dst=(row[s], i), color=style('good')[1]))
                grown = f"One pick ends at {name(j)} with that step, and it grows" if g == 1 else f"{g} picks end at {name(j)} with that step, and all of them grow"
                cap = f"{head} {grown}: plus {g}."
                sub = note or ("Together with the new pair, that makes " + str(e['table'][i][s]) + f" with this step at {name(i)}." if first else '')
            hold = KEY if note or first else (2.0 if k == 'grow' else 1.4)
        table = DPTableView(values, row_labels=['nums'] + [f'step {signed(s) if abs(s) < 10 ** 6 else ("+" if s > 0 else "−") + "2^31"}' for s in steps],
                            col_labels=[' '] * n, styles=looks, rings=rings, links=links, max_cell=52, gap=14)
        title = f"Ending at {name(e['i'])}" if chips else 'Picks that end here'
        if k == 'done':
            title = 'Everything that counts'
            chips = [(text(p), 'good') for t in e['picks'] for v in t.values() for p in v if len(p) > 2]
        side = ChipsView(chips, title, empty='(none)', size=15)
        sc.frame(table, cap, sub, hold, side=side, legend=legend, counters={'answer so far': e['total']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_hand(nums) == with_key(nums, abs) == with_key(nums, bits_32) == want
    assert by_hand(HARD_SIGN) == 3 and with_key(HARD_SIGN, abs) == 8
    assert by_hand(HARD_BITS) == 0 and with_key(HARD_BITS, bits_32) == 3
    return [
        (build(HARD_SIGN, 'Hard example: nums = [5, 3, 5, 3, 1]. Down, up, and down again. Answer: 3.', NOTES_SIGN),
         "Use only the size of the step and forget the sign. LeetCode's examples never go down, so you pass them. Here, 5, 3, 5 would count, although it goes "
         "down and then up. You'd get 8. The answer is 3."),
        (build(HARD_BITS, 'Hard example: nums = [MIN, 0, MIN, 0], with MIN = −2147483648. Answer: 0.', NOTES_BITS),
         "Subtract two 32-bit numbers and store the result in 32 bits. That's fine for small numbers. Here, plus 2147483648 doesn't fit, and turns into the same "
         "value as the step back down. You'd get 3. The answer is 0."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'nums = [2, 4, 6, 8, 10]. Three or more numbers with equal steps, and skipping is allowed.')
    finish(sc, 446, "Watch the 4 and the 6. The pair 2, 4 didn't count, but we wrote it down, and now it grows into 2, 4, 6, the first real pick.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
