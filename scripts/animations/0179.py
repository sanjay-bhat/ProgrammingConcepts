#!/usr/bin/env python3
"""#179 Largest Number: a sort that asks "which of these two should go first?".

The trace comes from running the notebook's Python solution. Its comparison is
unchanged; a stand-in for cmp_to_key calls it and records every pair that
Python's own sort asks about, so the pairs and their order are the real ones.
"""
import functools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUMS = [3, 30, 34, 5, 9]                              # LeetCode example 2: "9534330"
SAMPLES = [([10, 2], '210'), (NUMS, '9534330')]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by the pair compared (either way round) or a kind; they replace the second caption line and hold the frame.
# 1) Filling up the shorter number with its first digit turns 12 into 121 and 21 into 212: false ties.
HARD_FILL = [121, 12, 21, 212, 0]
NOTES_FILL = {
    ('12', '121'): "Fill 12 up with its first digit, and it becomes 121: a tie. But it isn't a tie. The shorter one goes first.",
    ('21', '212'): "This time the longer one goes first. So \"shorter first\" isn't a rule either.",
    ('0', '121'): "A zero is always worth least at the end.",
    'done': "Fill up the shorter numbers with their first digit, and you'd get 21212121120, which is smaller.",
}
# 2) No sample has a zero in it.
HARD_ZERO = [0, 0, 0, 0]
NOTES_ZERO = {
    'sorted': "Glue these together as they are, and you'd get 0000. That isn't a number anybody would write.",
    'done': "Every zero looks the same, so one look at the first is enough. Without the check, you'd return 0000.",
}


def plain_solution(nums):
    """The notebook's solution, to cross-check the traced run."""
    strs = [str(n) for n in nums]
    strs.sort(key=functools.cmp_to_key(lambda a, b: -1 if a + b > b + a else 1))
    result = ''.join(strs)
    return '0' if result[0] == '0' else result


def fill_up(nums):
    """First attempt 1: fill shorter numbers up with their own first digit, then sort as text."""
    size = max(len(str(n)) for n in nums)
    result = ''.join(sorted(map(str, nums), key=lambda s: s.ljust(size, s[0]), reverse=True))
    return '0' if result[0] == '0' else result


def no_zero_check(nums):
    """First attempt 2: the right order, but nothing done about zeros."""
    strs = [str(n) for n in nums]
    strs.sort(key=functools.cmp_to_key(lambda a, b: -1 if a + b > b + a else 1))
    return ''.join(strs)


def trace(nums):
    events, facts = [], []

    def rec(kind, strs, **kw):
        events.append(dict(kind=kind, strs=list(strs), facts=list(facts), **kw))

    def cmp_to_key(rule):                                      # recorder: the real one, listening in
        def listen(a, b):
            v = rule(a, b)
            first, second = (a, b) if v < 0 else (b, a)
            tie = a + b == b + a
            again = (first, second, tie) in facts and not tie      # Python's sort sometimes asks about a pair twice
            if (first, second, tie) not in facts:
                facts.append((first, second, tie))
            rec('compare', st['strs'], a=a, b=b, first=first, second=second, tie=tie, again=again)
            return v
        return functools.cmp_to_key(listen)

    st = {}

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def largestNumber(self, nums: list[int]) -> str:
            strs = [str(n) for n in nums]
            st['strs'] = list(strs)                            # display only: the list looks empty while it's being sorted
            rec('start', strs)
            strs.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else 1))
            rec('sorted', strs)
            result = ''.join(strs)
            if result[0] != '0':                               # display only
                rec('join', strs, result=result)
            try:                                               # so the last step is tied to the return line
                return '0' if result[0] == '0' else result
            finally:
                rec('done', strs)

    got = Solution().largestNumber(nums)
    assert got == plain_solution(nums)
    events[-1]['answer'] = got
    return events


def words(e, nums, notes):
    k = e['kind']
    own = notes is None
    if k == 'start':
        return ("Put these numbers in a row so that they read as one number, as large as possible.",
                "Sort them. For each pair the sort asks about, we decide who goes first.", STEP)
    if k == 'compare':
        a, b, first, second = e['a'], e['b'], e['first'], e['second']
        note = (notes or {}).get(tuple(sorted((a, b)))) or (notes or {}).get((a, b)) or (notes or {}).get((b, a)) or ''
        if e['tie']:
            return f"{a} and {b} read the same both ways round. Either can go first.", note, KEY if note else STEP * 0.8
        if e['again']:
            return f"The sort asks about {first} and {second} again. Same answer: {first} goes first.", '', QUICK * 2.5
        cap = f"{first} then {second} reads {first + second}. The other way round is {second + first}. So {first} goes first."
        if own and {a, b} == {'3', '30'}:
            return cap, "This is the pair that ordinary sorting gets wrong. Don't argue about the missing digit: try both.", KEY
        return cap, note, KEY if note else STEP
    note = (notes or {}).get(k, '')
    if k == 'sorted':
        return ("The sort has heard enough. This is the order.",
                note or "Everybody beats the one after it.", KEY if note else STEP)
    if k == 'join':
        return ("Glue them together.", note, STEP)
    if e['answer'] == '0':
        return ("The first one is 0, and it's the largest. So they're all 0, and the answer is a single 0.", note, END)
    return (f'The answer is {e["answer"]}.', note or "The result can be hundreds of digits long, so it's returned as text.", END)


COLORS = ['window', 'gold', 'region4', 'region0', 'region6']


def build(nums, subtitle, notes=None):
    sc = Scene('#179 Largest Number: try both ways round', subtitle, side_width=260)
    look = {}
    for s in map(str, nums):
        look.setdefault(s, COLORS[len(look) % len(COLORS)])
    glue = lambda *parts: ([d for s in parts for d in s], {i: st for i, st in enumerate(look[s] for s in parts for _ in s)})
    for e in trace(nums):
        k = e['kind']
        after = k in ('sorted', 'join', 'done')
        views = [ChipsView([(s, look[s]) for s in e['strs']], 'the order' if after else 'the numbers', size=22)]
        if k == 'compare':
            for s, t in ((e['a'], e['b']), (e['b'], e['a'])):
                cells, st = glue(s, t)
                wins = not e['tie'] and s == e['first']
                views += [TextView([], title=f'{s} then {t}' + ('  ← larger' if wins else '  (the same)' if e['tie'] else '')),
                          ArrayView(cells, st, indices=False, cell=52)]
        elif k == 'join' or (k == 'done' and e['answer'] != '0'):
            cells, st = glue(*e['strs'])
            views += [TextView([], title='glued together'), ArrayView(cells, st, indices=False, cell=min(56, 540 // len(cells) - 6))]
        elif k == 'done':
            views += [TextView([], title='the answer'), ArrayView(['0'], {0: 'good'}, indices=False, cell=56)]
        rows = [(a, 'either way' if tie else f'before {b}', 'good' if k == 'compare' and (a, b) == (e['first'], e['second']) else None)
                for i, (a, b, tie) in enumerate(e['facts'])]
        cap, sub, hold = words(e, nums, notes)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'What we know', headers=('this one', 'goes'), empty='(nothing yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                 # both first attempts pass both samples
        assert plain_solution(nums) == fill_up(nums) == no_zero_check(nums) == want
    assert plain_solution(HARD_FILL) == '21221121210' and fill_up(HARD_FILL) == '21212121120'
    assert plain_solution(HARD_ZERO) == '0' and no_zero_check(HARD_ZERO) == '0000'
    return [
        (build(HARD_FILL, 'Hard example: nums = [121, 12, 21, 212, 0]. Two pairs that share their digits. Answer "21221121210".', NOTES_FILL),
         "12 goes before 121, but 21 goes after 212. Fill up the shorter numbers with their first digit and both samples pass, "
         "but here both pairs look like ties, and you'd return 21212121120."),
        (build(HARD_ZERO, 'Hard example: nums = [0, 0, 0, 0]. Answer "0".', NOTES_ZERO),
         "Nothing but zeros. Neither sample has a zero in it, so a solution without a check passes both, and returns 0000 here. "
         "The answer is 0."),
    ]


def main():
    args = cli()
    sc = build(NUMS, 'nums = [3, 30, 34, 5, 9]')
    finish(sc, 179, "Watch 3 against 30: nobody has to decide what a missing digit is worth. Put them both ways round, and read the result.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
