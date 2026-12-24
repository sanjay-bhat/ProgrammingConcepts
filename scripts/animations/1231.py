#!/usr/bin/env python3
"""#1231 Divide Chocolate: guess the smallest piece, check it in one pass, halve the range.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2, 3, 4, 5, 6, 7, 8, 9], 5)                          # LeetCode's first example
SAMPLES = [(MAIN, 6), (([5, 6, 7, 8, 9, 1, 2, 3, 4], 8), 1), (([1, 2, 2, 1, 2, 2, 1, 2, 2], 2), 5)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the kind of step or by (round, kind), and hold the frame.
# 1) What is left at the end of the bar counted as a piece.
HARD_REST = ([9, 2, 9, 1], 2)
NOTES_REST = {
    'start': 'Keep an eye on the last chunk. It has a sweetness of only 1.',
    (1, 'few'): 'The 1 at the end is too little. If you count it anyway, you get 3 pieces, and the search goes up instead of down.',
    'done': 'The rest goes to the last piece: 9, 2 and 9 + 1. Whoever counts it as a piece returns 7.',
}
# 2) Cutting wherever the sum is closest to the average.
HARD_AVERAGE = ([3, 9, 1, 5, 5], 2)
NOTES_AVERAGE = {
    'start': "Three equal pieces would have about 7.7 each. So why not cut at the places that come closest to that? That's after the 9, and after the 1.",
    (1, 'enough'): 'And the 1 is not alone. It shares a piece with the 5 behind it.',
    'done': 'Cutting closest to the average makes the pieces 12, 1 and 10. Then you eat the 1.',
}


def by_cutting(sweetness, k):
    """The slow, certain answer: every way to cut the bar."""
    n = len(sweetness)
    return max(min(sum(sweetness[a:b]) for a, b in zip((0,) + cuts, cuts + (n,)))
               for cuts in itertools.combinations(range(1, n), k))


def rest_counts(sweetness, k):
    lo, hi = min(sweetness), sum(sweetness) // (k + 1)
    while lo < hi:
        mid = lo + (hi - lo + 1) // 2
        pieces = cur = 0
        for s in sweetness:
            cur += s
            if cur >= mid:
                pieces += 1
                cur = 0
        if cur:
            pieces += 1
        if pieces >= k + 1:
            lo = mid
        else:
            hi = mid - 1
    return lo


def near_average(sweetness, k):
    n, sums = len(sweetness), [0]
    for s in sweetness:
        sums.append(sums[-1] + s)
    cuts = [0]
    for c in range(1, k + 1):                                    # leave at least one chunk for everybody who comes later
        cuts.append(min(range(cuts[-1] + 1, n - (k - c)), key=lambda i: abs(sums[i] - sums[-1] * c / (k + 1))))
    cuts.append(n)
    return min(sums[b] - sums[a] for a, b in zip(cuts, cuts[1:]))


def trace(sweetness, k):
    events = []
    rounds, done, part, tried = 0, [], [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, round=rounds, done=[p[:] for p in done], part=part[:], tried=tried[:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maximizeSweetness(self, sweetness, k):
            nonlocal rounds, done, part, tried                   # display only
            lo, hi = min(sweetness), sum(sweetness) // (k + 1)
            rec('start', lo=lo, hi=hi, mid=None)
            while lo < hi:
                mid = lo + (hi - lo + 1) // 2
                rounds, done, part = rounds + 1, [], []          # display only
                rec('try', lo=lo, hi=hi, mid=mid)
                pieces = cur = 0
                for s in sweetness:
                    cur += s
                    part.append(s)                               # display only
                    if cur >= mid:
                        pieces += 1
                        done, part = done + [part], []           # display only
                        rec('piece', lo=lo, hi=hi, mid=mid, s=s, cur=cur, pieces=pieces)
                        cur = 0
                    else:
                        rec('add', lo=lo, hi=hi, mid=mid, s=s, cur=cur)
                tried = tried + [(mid, pieces)]                  # display only
                if pieces >= k + 1:
                    lo = mid
                    rec('enough', lo=lo, hi=hi, mid=mid, pieces=pieces, rest=cur)
                else:
                    top = hi                                     # display only
                    hi = mid - 1
                    rec('few', top=top, lo=lo, hi=hi, mid=mid, pieces=pieces, rest=cur)
            try:                                                 # so the step is tied to the return line
                return lo
            finally:
                rec('done', lo=lo, hi=hi, mid=None)

    assert Solution().maximizeSweetness(sweetness, k) == by_cutting(sweetness, k)
    return events


def cut_for(sweetness, k, m):
    """The cuts that belong to the answer: k early ones, and everything else is the last piece."""
    parts, part = [], []
    for s in sweetness:
        part.append(s)
        if sum(part) >= m and len(parts) < k:
            parts.append(part)
            part = []
    return parts + [part]


def words(e, k, total, note, seen):
    kind, m = e['kind'], e['mid']
    first = kind not in seen
    seen.add(kind)
    n = lambda p: f"{p} piece{'s' if p != 1 else ''}"
    if kind == 'start':
        return (f"We need {k + 1} pieces, and the smallest one should be as sweet as possible. It's between {e['lo']} and {e['hi']}.",
                note or f"{e['lo']} is the smallest chunk. {e['hi']} is the total, {total}, divided by {k + 1} and rounded down.", KEY)
    if kind == 'try':
        return (f"Guess {m}, the middle. Can all {k + 1} pieces have at least {m}?",
                f'Go from left to right, and cut as soon as you have {m}.' if first else '', 2.2 if first else STEP)
    if kind == 'add':
        return f"Chunk {e['s']}: the sum is {e['cur']}. That's not enough yet.", '', QUICK * 1.5
    if kind == 'piece':
        return (f"Chunk {e['s']}: the sum is {e['cur']}. Cut! That makes {n(e['pieces'])}.",
                "Waiting longer would only take chocolate away from the next piece." if first else '', 2.2 if first else QUICK * 1.7)
    rest = f"The {e['rest']} at the end is too little for a piece of its own, so it doesn't count." if e.get('rest') else ''
    if kind == 'enough':
        more = ("One cut too many doesn't matter. " if e['pieces'] == k + 2 and first and not rest else '')
        return (f"{n(e['pieces'])}, and we need {k + 1}. So {m} works, and everything below it does too.",
                note or rest or more + f'{m} stays in the range, because it may be the answer.', KEY if first or note else 2.0)
    if kind == 'few':
        return (f"Only {n(e['pieces'])}, and we need {k + 1}. So {m} is too much{', and everything above it is too' if e['top'] > m else ''}.",
                note or rest, KEY if first or note else 2.0)
    return f"Only one number is left, so the smallest piece can have {e['lo']}.", note or f"{len(e['tried'])} passes over the bar, without trying a single way to cut.", END


def build(data, subtitle, notes=None):
    sweetness, k = data
    notes = notes or {}
    sc = Scene('#1231 Divide Chocolate: guess, then check', subtitle, side_width=250)
    legend = [(style('good')[1], 'works'), (style('bad')[1], 'too much'), (style('window')[1], 'not known yet'), (ACTIVE, 'the guess')]
    low, high = min(sweetness), sum(sweetness) // (k + 1)
    seen = set()
    for e in trace(sweetness, k):
        kind = e['kind']
        note = notes.get((e['round'], kind), notes.get(kind, ''))
        cap, sub, hold = words(e, k, sum(sweetness), note, seen)
        looks = {(0, m - low): 'good' if m <= e['lo'] else 'bad' if m > e['hi'] else 'window' for m in range(low, high + 1)}
        if kind in ('try', 'add', 'piece'):
            looks[0, e['mid'] - low] = 'active'
        rings = [((0, e['mid'] - low), ACTIVE)] if kind in ('enough', 'few') else []
        # the pieces of this round, or the final cuts
        parts, part = (cut_for(sweetness, k, e['lo']), []) if kind == 'done' else (e['done'], e['part'])
        cells, cuts, i = {}, [], 0
        for j, p in enumerate(parts):
            for _ in p:
                cells[i] = f'region{j % 6 + 2}'
                i += 1
            if i < len(sweetness):
                cuts.append(i)
        for _ in part:
            cells[i] = 'muted' if kind in ('enough', 'few') else 'active'
            i += 1
        main = [TextView([], title='how sweet can the smallest piece be?'),
                DPTableView([list(range(low, high + 1))], styles=looks, rings=rings, max_cell=46, gap=8, font=18),
                ArrayView(sweetness, cells, title='the bar', cell=50, cuts=cuts)]
        if parts or part:
            chips = [(str(sum(p)), f'region{j % 6 + 2}') for j, p in enumerate(parts)]
            if part:
                chips.append((f'{sum(part)}', 'muted' if kind in ('enough', 'few') else 'active'))
            main += [TextView([], title='sweetness of the pieces'), ChipsView(chips)]
        rows = [(f'{m}', f'{p}, {"enough" if p > k else "too few"}', 'good' if p > k else 'bad') for m, p in e['tried']]
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Guesses', headers=('guess', 'pieces'), empty='(none yet)'),
                 counters={'lo': e['lo'], 'hi': e['hi'], 'need': k + 1}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for run, want in SAMPLES:                                    # both first attempts pass LeetCode's examples
        assert rest_counts(*run) == near_average(*run) == by_cutting(*run) == want
    assert by_cutting(*HARD_REST) == 2 and rest_counts(*HARD_REST) == 7
    assert by_cutting(*HARD_AVERAGE) == 5 and near_average(*HARD_AVERAGE) == 1
    return [
        (build(HARD_REST, 'Hard example: sweetness = [9, 2, 9, 1], k = 2. Answer: 2.', NOTES_REST),
         "At the end of the bar, something is often left over that's too little for the guess. It's tempting to count it as one more piece. "
         "All three of LeetCode's examples still come out right, because nothing changes there. Here you'd return 7, although the best you can do is 2."),
        (build(HARD_AVERAGE, 'Hard example: sweetness = [3, 9, 1, 5, 5], k = 2. Answer: 5.', NOTES_AVERAGE),
         "Work out the average, and make each cut at the place that comes closest to it. That's quick, and it passes all three examples. "
         "Here it cuts right before the 1 and right after it. So you'd eat a piece with 1, and the best cuts would give you 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'sweetness = [1, 2, 3, 4, 5, 6, 7, 8, 9], k = 5: six pieces')
    finish(sc, 1231, "Watch the row of numbers at the top. Each pass over the bar answers the question for the guess, and for everything on one side of it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
