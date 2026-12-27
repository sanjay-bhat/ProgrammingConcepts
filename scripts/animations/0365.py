#!/usr/bin/env python3
"""#365 Water and Jug Problem: find the divisor, then watch the jugs keep to its multiples.

The first part comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. After its answer, real jugs are poured until the target turns
up, or until they're empty again. That part isn't in the solution. It shows why the answer is right.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [((3, 5, 4), True), ((2, 6, 5), False), ((1, 2, 3), True)]
MAIN = SAMPLES[0][0]                                            # LeetCode example 1

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the kind of step, or by a total that comes up while pouring, and hold the frame.
HARD_LARGE = (4, 6, 12)                                         # 1) no check that the target fits
NOTES_LARGE = {
    'full': "Without this line, the program would go on, find the divisor 2, and say yes: 12 is a multiple of 2.",
    'over': "These are all the totals there are: 0, 2, 4, 6, 8, and 10 with both jugs full. There's no 12.",
}
HARD_ODD = (9, 15, 10)                                          # 2) "only two even jugs are a problem"
NOTES_ODD = {
    'answer': "Both jugs are odd, so checking for even and odd would say yes.",
    9: "Nine is close to ten. But the next move has to be a whole jug again.",
    12: "Twelve is close, too. From here, there's no move that takes away 2 liters.",
    'over': "Every total was a multiple of 3. After 9 comes 12, and there's no way to stop at 10.",
}


def by_search(x, y, target):
    """The slow, certain answer: every state that the six moves can reach."""
    seen, todo = {(0, 0)}, [(0, 0)]
    while todo:
        a, b = todo.pop()
        p, q = min(a, y - b), min(b, x - a)
        for s in ((x, b), (a, y), (0, b), (a, 0), (a - p, b + p), (a + q, b - q)):
            if s not in seen:
                seen.add(s)
                todo.append(s)
    return target in {a + b for a, b in seen}


def no_capacity(x, y, target):
    """First attempt 1: only the divisor counts."""
    while y:
        x, y = y, x % y
    return target % x == 0


def even_and_odd(x, y, target):
    """First attempt 2: it fits, and the only problem is an odd target from two even jugs."""
    return target <= x + y and (target % 2 == 0 or x % 2 == 1 or y % 2 == 1)


def trace(x, y, target):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    def pour_for_real(result):
        """Not in the solution: one fixed way of pouring, called just before the answer goes back."""
        one, two, seen = 0, 0, [0]
        rec('jugs', one=one, two=two, seen=seen[:])
        while True:
            if two == y:
                two, move = 0, 'empty'
            elif one == 0:
                one, move = x, 'fill'
            else:
                p = min(one, y - two)
                one, two, move = one - p, two + p, 'pour'
            total = one + two
            if total not in seen:
                seen.append(total)
            found = total == target
            rec(move, one=one, two=two, seen=seen[:], found=found)
            if found or total == 0:
                break
        assert (total == target) == result
        if not result:
            rec('over', one=0, two=0, seen=sorted(seen) + [x + y])

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def canMeasureWater(self, x: int, y: int, target: int) -> bool:
            rec('start')
            if target > x + y:
                rec('full')
                pour_for_real(False)
                return False
            rec('fits')
            a, b = x, y
            rec('pair', a=a, b=b)
            while b:
                was = (a, b)                                        # display only
                a, b = b, a % b
                rec('round', a=was[0], b=was[1], rest=b)
            rec('divisor', a=a)
            answer = target % a == 0
            rec('answer', a=a, yes=answer)
            pour_for_real(answer)
            return answer

    result = Solution().canMeasureWater(x, y, target)
    assert result == by_search(x, y, target)
    return events


def words(e, x, y, target, notes, first):
    k = e['kind']
    note = notes.get(k, '')
    if k == 'start':
        return f"One jug holds {x} liters, the other one {y}. Can both together ever hold {target}?", "First we calculate. After that, we try it out with water.", STEP
    if k == 'full':
        return f"Both jugs full are {x + y} liters. The target is {target}, and that's too much. The answer is no.", note, KEY
    if k == 'fits':
        return f"Both jugs full are {x + y} liters, so {target} would fit.", "Now we need the largest number that divides both sizes.", STEP
    if k == 'pair':
        return f"Start with the pair {e['a']} and {e['b']}.", "In each round, the smaller one stays, and the larger one is replaced by the rest.", STEP
    if k == 'round':
        a, b, r = e['a'], e['b'], e['rest']
        if a < b:
            return f"{b} doesn't fit into {a} at all, so the rest is {r}. The two numbers just swap places.", "", STEP
        sub = f"The new pair is {b} and {r}." if r else f"No rest. So {b} divides both of them."
        times = {1: 'once', 2: 'twice'}.get(a // b, f'{a // b} times')
        return f"{b} fits into {a} {times}, and the rest is {r}.", sub, STEP
    if k == 'divisor':
        d = e['a']
        return f"The largest number that divides both {x} and {y} is {d}.", "Every amount in the jugs is a multiple of it, whatever we do.", KEY
    if k == 'answer':
        if e['yes']:
            return f"{target} is a multiple of {e['a']}, so the answer is yes.", note or "Let's check that with real jugs.", KEY
        return f"{target} is not a multiple of {e['a']}, so the answer is no.", note, KEY
    if k == 'jugs':
        return "Now with water. Both jugs are empty.", f"We always do the same: fill the {x}, pour it into the {y}, and empty the {y} when it's full.", KEY
    total = e.get('one', 0) + e.get('two', 0)
    if k == 'over':
        return f"The jugs are empty again. From here on, everything would repeat. {target} never came up.", note, END
    if e['found']:
        how = f"Fill the {x}" if k == 'fill' else f"Empty the {y}"
        return f"{how}. The total is {e['one']} + {e['two']} = {total}. That's the target.", "It took no liter marks, only full and empty jugs.", END
    note = notes.get(total, '') if k != 'pour' else ''
    if k == 'fill':
        cap, sub = f"Fill the {x}. The total goes up by {x}, to {total}.", ""
    elif k == 'empty':
        cap, sub = f"The {y} is full, so empty it. The total goes down by {y}, to {total}.", ""
    else:
        cap = f"Pour. " + (f"The {y} is full now, and {e['one'] or 'nothing'} stay{'s' if e['one'] < 2 else ''} behind." if e['two'] == y else f"The {y} has {e['two']} now.")
        sub = "The water only moves, so the total is still the same." if first else ""
    return cap, note or sub, KEY if note else STEP if k != 'pour' or first else 1.0


def boxes(n, title, look, size):
    return ArrayView([''] * n, styles={i: look(i) for i in range(n)}, title=title, indices=False, cell=size)


def build(x, y, target, subtitle, notes=None):
    sc = Scene('#365 Water and Jug Problem: multiples of one number', subtitle, side_width=250, height=500)
    size = 44 if max(x, y) <= 10 else 30
    legend_a = [(style('window')[1], 'whole pieces of b'), (ACTIVE, 'the rest')]
    legend_b = [(style('window')[1], 'water, one box per liter'), (style('good')[1], 'totals so far')]
    names = [str(x).rjust(len(str(y))) + ' liters', f'{y} liters']
    poured = False
    for e in trace(x, y, target):
        k = e['kind']
        cap, sub, hold = words(e, x, y, target, notes or {}, k == 'pour' and not poured)
        poured |= k == 'pour'
        rows = [('target', target)]
        if 'one' in e:
            one, two = e['one'], e['two']
            main = [boxes(x, names[0], lambda i: 'window' if i < one else 'plain', size), boxes(y, names[1], lambda i: 'window' if i < two else 'plain', size),
                    ChipsView([(str(t), 'active' if t == one + two and k != 'over' else 'good') for t in e['seen']], title='Totals so far')]
            rows += [(f'in the {x}', one), (f'in the {y}', two), ('total', one + two, 'good' if e.get('found') else 'active')]
            title, legend = 'The jugs', legend_b
        elif k in ('pair', 'round', 'divisor'):
            a, b = e['a'], e.get('b')
            if k == 'round':
                whole = a // b * b
                main = [boxes(a, 'a', lambda i: ('window' if i // b % 2 == 0 else 'gold') if i < whole else 'active', size), boxes(b, 'b', lambda i: 'plain', size)]
                rows += [('a', a), ('b', b), ('rest', e['rest'], 'active')]
            elif k == 'pair':
                main = [boxes(a, 'a', lambda i: 'plain', size), boxes(b, 'b', lambda i: 'plain', size)]
                rows += [('a', a), ('b', b)]
            else:
                main = [boxes(n, t, lambda i: 'good' if i // a % 2 == 0 else 'gold', size) for n, t in zip((x, y), names)]
                rows += [('divisor', a, 'good')]
            title, legend = 'Now', legend_a if k != 'divisor' else [(style('good')[1], 'pieces as long as the divisor')]
        else:
            main = [boxes(x, names[0], lambda i: 'plain', size), boxes(y, names[1], lambda i: 'plain', size)]
            rows += [('both full', x + y, 'bad' if k == 'full' else None)] + ([('divisor', e['a'], 'good')] if k == 'answer' else [])
            rows = [r if r[-1] is not None else r[:2] for r in rows]
            if k in ('full', 'answer'):
                yes = e.get('yes', False)
                rows.append(('answer', 'true' if yes else 'false', 'good' if yes else 'bad'))
            title, legend = 'Now', legend_a
        sc.frame(main, cap, sub, hold, side=MapView(rows, title, headers=('', 'liters')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for args, want in SAMPLES:
        assert no_capacity(*args) == even_and_odd(*args) == by_search(*args) == want
    assert not by_search(*HARD_LARGE) and no_capacity(*HARD_LARGE)
    assert not by_search(*HARD_ODD) and even_and_odd(*HARD_ODD)
    return [
        (build(*HARD_LARGE, 'Hard example: x = 4, y = 6, target = 12. A multiple of 2, but does it fit?', NOTES_LARGE),
         "None of LeetCode's examples has a target that's too large. So a solution that only looks at the divisor passes all of them, "
         "and then says that jugs with 4 and 6 liters can hold 12."),
        (build(*HARD_ODD, 'Hard example: x = 9, y = 15, target = 10. Both jugs are odd.', NOTES_ODD),
         "It's tempting to think that this is about even and odd, and that rule passes LeetCode's examples. Here it says yes. But 9 and 15 "
         "are multiples of 3, so all the totals are, too, and 10 is out of reach."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'x = 3, y = 5, target = 4')
    finish(sc, 365, "Watch the totals while the water is poured: they jump around, but they're always multiples of the divisor, and every one of those comes up.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
