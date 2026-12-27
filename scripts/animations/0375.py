#!/usr/bin/env python3
"""#375 Guess Number Higher or Lower II: work out the short ranges first, then try every guess in the long ones.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. LeetCode's example with n = 10 has 45 ranges, so the main
example is a smaller one.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = 5
SAMPLES = [(10, 16), (1, 0), (2, 1)]

# Notes are keyed by (lo, hi, guess), (lo, hi, 'set') or 'done', and hold the frame.
NOTES_MAIN = {
    (1, 3, 2): "After a wrong 2, there's only one number left on either side, and that costs nothing.",
    (1, 5, 3): "The middle is not the best start. If the number is higher, 4 or 5 are left, and those are expensive.",
    (1, 5, 4): "Just as good as starting with 2. The expensive side has only the 5 in it, and on the cheap side, we can afford another wrong guess.",
}
# Hard examples (interactive page only).
HARD_ABOVE = 6                                                  # 1) "one above the middle", which fits LeetCode's three examples
NOTES_ABOVE = {
    (1, 6, 3): "3, and then at most 5 more. That's the best start here, and it lies to the left of the 5.",
    (1, 6, 5): "One above the middle is 5. Even with the best play after that, 5 plus 4 is 9.",
    'done': "The rule that starts one above the middle needs 9. For ten numbers it happens to be right.",
}
HARD_MIDDLE = 8                                                 # 2) binary search
NOTES_MIDDLE = {
    (1, 8, 4): "This is where binary search starts. The numbers from 5 to 8 are left, and they can cost another 12.",
    (1, 8, 5): "One step further to the right, and the expensive side is much shorter.",
    'done': "Binary search guesses 4, 6 and 7 in its worst game, and pays 17.",
}


def by_rule(pick, lo, hi):
    """What a fixed rule pays in its worst game."""
    if lo >= hi:
        return 0
    g = pick(lo, hi)
    return g + max(by_rule(pick, lo, g - 1), by_rule(pick, g + 1, hi))


def middle(lo, hi):
    """First attempt: binary search."""
    return (lo + hi) // 2


def above_middle(lo, hi):
    """First attempt: one above the middle, but never the last number."""
    return min(hi - 1, (lo + hi + 1) // 2 + 1)


def certain(n, known={}):
    """The recursion, straight from the rules."""
    def f(lo, hi):
        if lo >= hi:
            return 0
        if (lo, hi) not in known:
            known[lo, hi] = min(g + max(f(lo, g - 1), f(g + 1, hi)) for g in range(lo, hi + 1))
        return known[lo, hi]
    return f(1, n)


def trace(n, detail):
    """detail(lo, hi): show every guess in this range, or only the result."""
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def getMoneyAmount(self, n: int) -> int:
            cost = [[0] * (n + 2) for _ in range(n + 2)]
            rec('start', cost=[r[:] for r in cost], lo=1, hi=n)
            for size in range(2, n + 1):
                for lo in range(1, n - size + 2):
                    hi = lo + size - 1
                    best = float('inf')
                    first = None                                # display only
                    for guess in range(lo, hi + 1):
                        worst = guess + max(cost[lo][guess - 1], cost[guess + 1][hi])
                        was, best = best, min(best, worst)
                        if worst < was:                         # display only
                            first = guess
                        if detail(lo, hi):
                            rec('try', cost=[r[:] for r in cost], lo=lo, hi=hi, guess=guess, worst=worst, best=best, was=was,
                                left=cost[lo][guess - 1], right=cost[guess + 1][hi])
                    cost[lo][hi] = best
                    rec('set', cost=[r[:] for r in cost], lo=lo, hi=hi, guess=first, best=best, left=cost[lo][first - 1], right=cost[first + 1][hi],
                        after=detail(lo, hi))
            answer = cost[1][n]
            rec('done', cost=[r[:] for r in cost], lo=1, hi=n)
            return answer

    assert Solution().getMoneyAmount(n) == certain(n)
    return events


def span(lo, hi):
    return f'only the {lo}' if lo == hi else f'{lo} to {hi}'


def words(e, n, notes, seen):
    k, lo, hi = e['kind'], e['lo'], e['hi']
    if k == 'start':
        return "A range with one number costs nothing: you guess it, and it's right.", "We fill in the short ranges first. A wrong guess always leaves a shorter one.", KEY
    if k == 'done':
        return f"The numbers from 1 to {n} need {e['cost'][1][n]} dollars.", notes.get('done', "That's always enough, and with less, you could lose."), END
    g = e['guess']
    if k == 'set':
        note = notes.get((lo, hi, 'set'), '')
        new = 'set' not in seen
        seen.add('set')
        if e['after']:
            return f"The cheapest guess is {g}. So {lo} to {hi} costs {e['best']}, and we write that down.", note, KEY if note else STEP
        if hi - lo == 1:
            return f"From {lo} to {hi}, guess the smaller one. If it's wrong, you pay {lo}, and you know the number.", note or ("We chose the guess, so the cheaper one counts, and that's the smaller number." if new else ""), KEY if new else 1.0
        return f"From {lo} to {hi}, the best guess is {g}: {g} + {max(e['left'], e['right'])} = {e['best']}.", note, KEY if note else 1.0
    a, b = e['left'], e['right']
    note = notes.get((lo, hi, g), '')
    if g == lo:
        cap = f"From {lo} to {hi}, guess {g}. If it's wrong, {span(g + 1, hi)} {'are' if hi > g + 1 else 'is'} left: {g} + {b} = {e['worst']}."
    elif g == hi:
        cap = f"Guess {g}. If it's wrong, {span(lo, g - 1)} {'are' if g - 1 > lo else 'is'} left: {g} + {a} = {e['worst']}."
    else:
        cap = f"Guess {g}. The left side costs {a}, the right side {b}. We must be ready for the larger one: {g} + {max(a, b)} = {e['worst']}."
    if not note and e['was'] != float('inf'):
        note_ = "That's the best so far." if e['worst'] < e['was'] else "Just as good as the best so far." if e['worst'] == e['was'] else f"Not better than {e['best']}."
    else:
        note_ = ''
    if 'both' not in seen and lo < g < hi:
        seen.add('both')
        return cap, note or note_, KEY
    return cap, note or note_, KEY if note else STEP


def build(n, subtitle, notes, detail):
    sc = Scene('#375 Guess Number II: the cheapest worst case', subtitle, side_width=250, height=690)
    legend = [(ACTIVE, 'the guess, and this range'), (style('window')[1], 'left side'), (style('gold')[1], 'right side'), (style('good')[1], 'finished')]
    known, seen = {(i, i) for i in range(1, n + 1)}, set()
    for e in trace(n, detail):
        k, lo, hi, g = e['kind'], e['lo'], e['hi'], e.get('guess')
        cap, sub, hold = words(e, n, notes, seen)
        if k == 'set':
            known.add((lo, hi))
        cells = [[(e['cost'][i][j] if (i, j) in known else '') for j in range(1, n + 1)] for i in range(1, n + 1)]
        looks = {(i - 1, j - 1): 'good' if (i, j) in known and i < j else 'plain' if i <= j else 'muted' for i in range(1, n + 1) for j in range(1, n + 1)}
        row = {i: 'plain' if lo <= i + 1 <= hi else 'muted' for i in range(n)}
        rings, rows = [], []
        if g:
            for i in range(lo, g):
                row[i - 1] = 'window'
            for i in range(g + 1, hi + 1):
                row[i - 1] = 'gold'
            row[g - 1] = 'active'
            if lo < g:
                looks[lo - 1, g - 2] = 'window'
            if g < hi:
                looks[g, hi - 1] = 'gold'
            looks[lo - 1, hi - 1] = 'active' if k == 'try' else 'good'
            rings = [((lo - 1, hi - 1), ACTIVE)]
            rows = [('guess', g, 'active'), ('left side', e['left'] if lo < g else 'empty', 'window'), ('right side', e['right'] if g < hi else 'empty', 'gold')]
            rows += [('together', e['worst']), ('best so far', e['best'], 'good')] if k == 'try' else [('cost', e['best'], 'good')]
        elif k == 'done':
            rings = [((0, n - 1), ACTIVE)]
            rows = [('answer', e['cost'][1][n], 'good')]
        sc.frame([ArrayView(list(range(1, n + 1)), styles=row, indices=False, cell=44, title='numbers'),
                  DPTableView(cells, row_labels=[f'from {i}' for i in range(1, n + 1)], col_labels=[f'to {i}' if n < 7 else str(i) for i in range(1, n + 1)], styles=looks, rings=rings,
                              title='Dollars you need' + (' (column: to)' if n > 6 else ''), max_cell=50)],
                 cap, sub, hold, side=MapView(rows, f'{lo} to {hi}', headers=('', 'dollars'), empty='(no guess yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:
        assert by_rule(above_middle, 1, n) == certain(n) == want    # this rule passes all three
    assert [by_rule(middle, 1, n) for n, _ in SAMPLES] == [22, 0, 1]
    assert certain(HARD_ABOVE) == 8 and by_rule(above_middle, 1, HARD_ABOVE) == 9
    assert certain(HARD_MIDDLE) == 12 and by_rule(middle, 1, HARD_MIDDLE) == 17
    return [
        (build(HARD_ABOVE, 'Hard example: n = 6. The rule "one above the middle" breaks here.', NOTES_ABOVE, lambda lo, hi: hi - lo == HARD_ABOVE - 1),
         "For n = 10, LeetCode's plan starts with 7, one above the middle. A program that always does that gives the right answer for all "
         "three examples. For n = 6, it needs 9 dollars, and 8 are enough."),
        (build(HARD_MIDDLE, 'Hard example: n = 8. Why binary search pays too much.', NOTES_MIDDLE, lambda lo, hi: hi - lo == HARD_MIDDLE - 1),
         "Binary search needs the fewest guesses, but here, a guess costs its own value. Always starting in the middle can cost 17 dollars. "
         "The best plan starts further right and never needs more than 12."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'n = 5. A wrong guess costs as many dollars as the number you guessed.', NOTES_MAIN, lambda lo, hi: hi - lo > 1)
    finish(sc, 375, "Watch the last row of guesses, for 1 to 5: starting in the middle, with 3, costs up to 7. Starting with 2 or 4 never costs more than 6.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
