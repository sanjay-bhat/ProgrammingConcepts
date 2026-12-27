#!/usr/bin/env python3
"""#990 Satisfiability of Equality Equations: first everything that's equal, then everything that isn't.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = ["a==b", "c!=a", "d==c", "e==b", "e!=d"]                  # LeetCode's examples have only two equations each
SPOT = {'a': (0.12, 0.08), 'b': (0.5, 0.08), 'e': (0.88, 0.08), 'c': (0.3, 0.92), 'd': (0.7, 0.92)}
SAMPLES = [(["a==b", "b!=a"], False), (["b==a", "a==b"], True)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, equation), or by the kind alone, and hold the frame.
# 1) Everything in one pass.
HARD_EARLY = ["a!=e", "a==b", "c==d", "b==d", "e==c"]
SPOT_EARLY = {'a': (0.05, 0.95), 'b': (0.25, 0.1), 'd': (0.5, 0.1), 'c': (0.75, 0.1), 'e': (0.95, 0.95)}
NOTES_EARLY = {
    ('later', 'a!=e'): "At this moment, a and e have nothing to do with each other. Check it now, and you'd call it fine.",
    ('join', 'b==d'): "Two bags of two become one bag of four.",
    ('join', 'e==c'): "And now e is in the same bag as a, although no equation says so directly.",
    'clash': "With a single pass, this equation would have been ticked off long ago, and you'd return true.",
}
# 2) A number for each letter, copied for every ==.
HARD_COPY = ["a==b", "c==d", "d==a", "e!=a", "b!=c"]
SPOT_COPY = {'b': (0.05, 0.95), 'a': (0.25, 0.08), 'd': (0.65, 0.08), 'c': (0.85, 0.95), 'e': (0.45, 0.55)}
NOTES_COPY = {
    ('join', 'c==d'): "Say we gave out numbers instead: 1 for a and b, and 2 for c and d.",
    ('join', 'd==a'): "Copy the number of d to a, and a has a 2. But b still has a 1. Here, the leaders are joined, so b comes along.",
    ('fine', 'e!=a'): "Nobody ever said anything about e. It has a bag of its own.",
    'clash': "With copied numbers, b would still have a 1 and c a 2. You'd see no problem, and return true.",
}


def by_trying(equations):
    """The slow, certain answer: try all numbers for the letters that occur."""
    letters = sorted({c for eq in equations for c in (eq[0], eq[3])})
    tries = (dict(zip(letters, t)) for t in product(range(len(letters)), repeat=len(letters)))
    return any(all((v[eq[0]] == v[eq[3]]) == (eq[1] == '=') for eq in equations) for v in tries)


def one_pass(equations):
    """First attempt 1: join for ==, and check != on the spot."""
    bag = {c: {c} for eq in equations for c in (eq[0], eq[3])}
    for eq in equations:
        a, b = bag[eq[0]], bag[eq[3]]
        if eq[1] == '=':
            for c in a | b:
                bag[c] = a | b
        elif eq[3] in a:
            return False
    return True


def copied_numbers(equations):
    """First attempt 2: every letter has a number, and == copies it from the left to the right."""
    number = {c: i for i, c in enumerate('abcdefghijklmnopqrstuvwxyz')}
    for eq in equations:
        if eq[1] == '=':
            number[eq[3]] = number[eq[0]]
    return all(number[eq[0]] != number[eq[3]] for eq in equations if eq[1] == '!')


def trace(equations):
    events, drawn, mark = [], [], {}
    st = dict(parent=list(range(26)))

    def leader(x):                                               # display only: find() without its shortcut
        while st['parent'][x] != x:
            x = st['parent'][x]
        return x

    def rec(kind, i=None, **kw):
        events.append(dict(kind=kind, i=i, head={chr(97 + x): chr(97 + leader(x)) for x in range(26)}, drawn=list(drawn), mark=dict(mark), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def equationsPossible(self, equations: list[str]) -> bool:
            parent = list(range(26))
            st['parent'] = parent                                # display only

            def find(letter):
                x = ord(letter) - ord('a')
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            rec('start')
            i = -1                                               # display only
            for eq in equations:
                i += 1                                           # display only
                if eq[1] == '=':
                    known = find(eq[0]) == find(eq[3])           # display only
                    parent[find(eq[0])] = find(eq[3])
                    drawn.append((eq[0], eq[3]))                 # display only
                    mark[i] = 'good'                             # display only
                    rec('known' if known else 'join', i)
                else:                                            # display only
                    rec('later', i)

            rec('second')
            i = -1                                               # display only
            for eq in equations:
                i += 1                                           # display only
                if eq[1] == '!' and find(eq[0]) == find(eq[3]):
                    mark[i] = 'bad'                              # display only
                    try:                                         # so the last step is tied to the return line
                        return False
                    finally:
                        rec('clash', i)
                if eq[1] == '!':                                 # display only
                    mark[i] = 'good'
                    rec('fine', i)
            try:                                                 # so the last step is tied to the return line
                return True
            finally:
                rec('done')

    assert Solution().equationsPossible(equations) is by_trying(equations)
    return events


def listed(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, equations, letters, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        return f"Before we read anything, each letter has a bag of its own. That's {len(letters)} bags.", note or "First pass: only the equations with ==.", KEY
    if kind == 'second':
        return "The first pass is over. Everything that has to be equal is in one bag now.", note or "Second pass: only the equations with !=.", KEY
    if kind == 'done':
        bags = {}
        for c in letters:
            bags.setdefault(e['head'][c], []).append(c)
        numbers = ', '.join(f"{listed(b)} {'is' if len(b) == 1 else 'are'} {k}" for k, b in enumerate(bags.values(), 1))
        return f"No contradiction. Give each bag its own number: {numbers}. The answer is true.", note or "Letters in one bag are equal, letters in different bags aren't. So every equation holds.", END
    a, b = equations[e['i']][0], equations[e['i']][3]
    bag = [c for c in letters if e['head'][c] == e['head'][a]]
    if kind == 'later':
        return f"{a} and {b} should be different. That has to wait until the second pass.", note or ("They look different now. But we don't know yet what the rest of the list says." if first else ''), KEY if note or first else STEP
    if kind == 'join':
        return f"{a} equals {b}, so their bags are joined. The bag holds {listed(bag)}.", note, KEY if note else STEP
    if kind == 'known':
        return f"{a} equals {b}. They're in the same bag already.", note, STEP
    if kind == 'fine':
        return f"{a} and {b} should be different. They're in two different bags, so that's possible.", note, KEY if note else STEP
    return f"{a} and {b} should be different, but they're in the same bag. That can't be, so the answer is false.", note, END


def build(equations, spots, subtitle, notes=None):
    sc = Scene('#990 Equality Equations: equal first, unequal later', subtitle, height=520)
    notes, seen = notes or {}, set()
    letters = sorted(spots)
    order = {c: i for i, c in enumerate(letters)}
    legend = [(ACTIVE, 'this equation'), (style('region1')[1], 'same colour = same bag'), (REJECT, 'contradiction')]
    second = False
    for e in trace(equations):
        kind, i = e['kind'], e['i']
        second = second or kind == 'second'
        eq = equations[i] if i is not None else None
        note = notes.get(kind) or notes.get((kind, eq), '')
        chips = [(text, 'bad' if e['mark'].get(k) == 'bad' else 'active' if k == i else e['mark'].get(k, 'plain')) for k, text in enumerate(equations)]
        edges, hot = [(a, b, '=') for a, b in e['drawn']], {}
        for a, b in e['drawn']:
            hot[a, b] = f"region{order[e['head'][a]]}"
        rings = []
        if eq:
            a, b = eq[0], eq[3]
            shade = 'bad' if kind == 'clash' else 'active'
            rings = [(c, REJECT if kind == 'clash' else ACTIVE) for c in (a, b)]
            if kind in ('clash', 'fine', 'later'):
                edges.append((a, b, '≠'))
            hot[a, b] = shade
        cap, sub, hold = words(e, equations, letters, note, seen)
        seen.add(kind)
        sc.frame([ChipsView(chips, 'Second pass: only !=' if second else 'First pass: only =='),
                  GraphView(spots, edges, styles={c: f"region{order[e['head'][c]]}" for c in letters}, edge_styles=hot, rings=rings, height=170)],
                 cap, sub, hold, legend=legend, counters={'bags': len({e['head'][c] for c in letters})})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for equations, want in SAMPLES:                              # both first attempts pass LeetCode's examples
        assert by_trying(equations) is one_pass(equations) is copied_numbers(equations) is want
    assert by_trying(HARD_EARLY) is False and one_pass(HARD_EARLY) is True
    assert by_trying(HARD_COPY) is False and copied_numbers(HARD_COPY) is True
    return [
        (build(HARD_EARLY, SPOT_EARLY, 'Hard example: equations = ["a!=e","a==b","c==d","b==d","e==c"]. Answer: false.', NOTES_EARLY),
         "Read the list once: join for every ==, and check every != on the spot. That passes both of LeetCode's examples. Here, the != comes first, when nothing is "
         "connected yet. You'd call it fine and return true. The answer is false."),
        (build(HARD_COPY, SPOT_COPY, 'Hard example: equations = ["a==b","c==d","d==a","e!=a","b!=c"]. Answer: false.', NOTES_COPY),
         "Give every letter a number, and copy it whenever two letters are equal. That passes both of LeetCode's examples, too. Here, a gets a new number from d, but "
         "b keeps the old one. You'd miss the contradiction and return true. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT, 'equations = ["a==b","c!=a","d==c","e==b","e!=d"]')
    finish(sc, 990, "Watch the second equation, c!=a. The first pass only skips it, because at that moment nobody knows yet who's going to be equal.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
