#!/usr/bin/env python3
"""#1220 Count Vowels Permutation: five counters, and the arrows that come in.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 5                                                         # LeetCode example 3
SAMPLES = [(1, 5), (2, 10), (5, 68)]
MOD = 10**9 + 7
BIG32 = 2**31 - 1

VOWELS = 'aeiou'
AFTER = {'a': 'e', 'e': 'ai', 'i': 'aeou', 'o': 'iu', 'u': 'a'}   # the rules as LeetCode gives them
BEFORE = {v: [x for x in VOWELS if v in AFTER[x]] for v in VOWELS}
PLACE = {'a': (0.5, 0.0), 'e': (0.95, 0.4), 'i': (0.78, 1.0), 'o': (0.22, 1.0), 'u': (0.05, 0.4)}
EDGES = [(x, v) for x in VOWELS for v in AFTER[x]]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# `show` lists the lengths that get a step of their own; `notes` are keyed by length or by kind, and hold the frame.
# 1) No remainder in the last line.
HARD_SUM = 31
SHOW_SUM = (2, 3, 10, 20, 30, 31)
NOTES_SUM = {
    'start': 'Watch how close the counters get to the limit, which is 1,000,000,007.',
    30: 'Every counter is far below the limit. So the remainder in the loop has never changed anything yet.',
    31: 'Still no counter has reached the limit. The largest one is at 451 million.',
    'done': "Leave out the last remainder, and you'd return 1457014537, for a string that's only 31 letters long.",
}
# 2) 32-bit integers. The remainder keeps each counter small, but not the sum of three of them.
HARD_INT = 34
SHOW_INT = (2, 3, 10, 30, 32, 33, 34)
NOTES_INT = {
    'start': 'An int with 32 bits ends at 2,147,483,647. The remainder stays below 1,000,000,007. That looks safe.',
    33: 'Now a has passed the limit for the first time, and the remainder has made it smaller. So far, so good.',
    'done': "With 32-bit integers, you'd return a negative number of strings: -367491955.",
}


def by_listing(n):
    """The slow, certain answer: follow the rules letter by letter, with no remainder on the way."""
    ends = dict.fromkeys(VOWELS, 1)
    for _ in range(n - 1):
        new = dict.fromkeys(VOWELS, 0)
        for x in VOWELS:
            for v in AFTER[x]:
                new[v] += ends[x]
        ends = new
    return sum(ends.values()) % MOD


def no_last_remainder(n):
    a = e = i = o = u = 1
    for _ in range(n - 1):
        a, e, i, o, u = (e + i + u) % MOD, (a + i) % MOD, (e + o) % MOD, i % MOD, (i + o) % MOD
    return a + e + i + o + u


def with_32_bits(n):
    """The same solution as C# would run it with int instead of long."""
    def add(*xs):
        s = 0
        for x in xs:
            s = (s + x + 2**31) % 2**32 - 2**31                  # wraps around, as an int does
        return s

    def rest(x):
        return x % MOD if x >= 0 else -(-x % MOD)                # C# keeps the sign

    a = e = i = o = u = 1
    for _ in range(n - 1):
        a, e, i, o, u = rest(add(e, i, u)), rest(add(a, i)), rest(add(e, o)), rest(i), rest(add(i, o))
    return rest(add(a, e, i, o, u))


def trace(n):
    events = []
    want = by_listing(n)
    length = 1

    def rec(kind, **kw):
        events.append(dict(kind=kind, length=length, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countVowelPermutation(self, n):
            MOD = 10**9 + 7
            a = e = i = o = u = 1
            rec('start', new=(a, e, i, o, u))
            for _ in range(n - 1):
                nonlocal length                                  # display only
                length += 1
                old = dict(zip(VOWELS, (a, e, i, o, u)))         # display only
                a, e, i, o, u = (
                    (e + i + u) % MOD,
                    (a + i) % MOD,
                    (e + o) % MOD,
                    i % MOD,
                    (i + o) % MOD,
                )
                for v in VOWELS:                                 # display only
                    rec('letter', old=old, new=(a, e, i, o, u), v=v)
                rec('round', old=old, new=(a, e, i, o, u))
            try:                                                 # so the step is tied to the return line
                return (a + e + i + o + u) % MOD
            finally:
                rec('done', new=(a, e, i, o, u))

    assert Solution().countVowelPermutation(n) == want
    return events


def words(e, note):
    k, total = e['kind'], sum(e['new'])
    if k == 'start':
        return ('Length 1: each vowel on its own is a string. So all five counters start at 1.',
                note or 'An arrow means that the second letter may follow the first one.', KEY if note else STEP)
    if k == 'done':
        if total >= MOD:
            return f"The five counters add up to {total:,}. The remainder is {total % MOD}.", note, END
        return f'The five counters add up to {total}. So there are {total} strings.', note, END
    if k == 'letter':
        v, old = e['v'], e['old']
        src = BEFORE[v]
        new = e['new'][VOWELS.index(v)]
        cap = (f"Which strings of length {e['length']} end in {v}? Before the {v}, there must be "
               f"{' or '.join(src) if len(src) < 3 else ', '.join(src[:-1]) + ' or ' + src[-1]}.")
        plus = ' plus '.join(str(old[x]) for x in src)
        sub = f'So the new {v} is {plus}' + (f', and that makes {new}.' if len(src) > 1 else '.')
        if e['length'] == 2 and v == 'a':
            return cap, sub + ' We follow the arrows that come in.', KEY
        if e['length'] == 2 and v == 'e':
            return cap, sub + ' That uses the old a, which is 1, and not the new one.', KEY
        return cap, sub, STEP
    cap = f"Length {e['length']}: now the new numbers replace the old ones. Together, that's {total:,} strings."
    if e['length'] > 5:
        cap = f"Length {e['length']}: the five counters add up to {total:,}."
    return cap, note or ('All five at the same moment. Otherwise, two lengths would get mixed up.' if e['length'] == 2 else ''), KEY if note else STEP


def build(n, subtitle, show=None, notes=None):
    sc = Scene('#1220 Count Vowels Permutation: five counters', subtitle, side_width=300)
    legend = [(style('active')[1], 'counter being computed'), (style('window')[1], 'what it adds up')]
    for e in trace(n):
        k = e['kind']
        if k == 'letter' and (show or e['length'] > 3):
            continue                                             # the same five sums again
        if k == 'round' and show and e['length'] not in show:
            continue
        cap, sub, hold = words(e, (notes or {}).get(e['length'] if k == 'round' else k, ''))
        nodes, edges = {}, {}
        side = []
        for t, v in enumerate(VOWELS):
            val, st = f"{e['new'][t]:,}", None
            if k == 'letter':
                at = VOWELS.index(e['v'])
                val = f"{e['old'][v]} → {e['new'][t]}" if t <= at else str(e['old'][v])
                st = 'active' if t == at else 'window' if v in BEFORE[e['v']] else None
                nodes[v] = st or 'plain'
            elif k == 'done':
                st = 'good'
                nodes[v] = 'good'
            side.append((f'ends in {v}', val, *([st] if st else [])))
        if k == 'letter':
            edges = {(x, e['v']): 'window' for x in BEFORE[e['v']]}
        sc.frame([GraphView(PLACE, EDGES, directed=True, split=True, styles=nodes, edge_styles=edges, height=330)],
                 cap, sub, hold, side=MapView(side, 'Counters', headers=('strings that', 'how many')), legend=legend,
                 counters={'length': e['length'] - (k == 'letter')})
        # while a round is running, the counter still shows the old length
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_listing(n) == no_last_remainder(n) == with_32_bits(n) == want
    assert by_listing(HARD_SUM) == 457014530 and no_last_remainder(HARD_SUM) == 1457014537
    assert by_listing(HARD_INT) == 222442581 and with_32_bits(HARD_INT) == -367491955
    three = {length: [sum(e['old'][x] for x in BEFORE['a'])
                      for e in trace(HARD_INT) if e['kind'] == 'round' and e['length'] == length][0] for length in (33, 34)}
    assert MOD <= three[33] <= BIG32 < three[34]
    notes_int = {**NOTES_INT, 34: f'For this a, the three old counters added up to {three[34]:,}. That\'s more than 32 bits can hold.'}
    return [
        (build(HARD_SUM, 'Hard example: n = 31, where the sum is too large for the first time. Answer: 457014530.', SHOW_SUM, NOTES_SUM),
         "Take the remainder in every round, and at the end just add up the five counters. They're all small, so why divide again? That passes all three of "
         "LeetCode's examples. But five small numbers can have a large sum. Length 31 is the first one where that happens."),
        (build(HARD_INT, 'Hard example: n = 34, where three counters no longer fit into 32 bits. Answer: 222442581.', SHOW_INT, notes_int),
         "Take every remainder, but use 32-bit integers, because each counter fits into one. That passes all three examples too. But the remainder comes after the addition, "
         "and three counters together can be up to 3 billion. Here the sum overflows inside the loop, and the answer comes out negative."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: n = 5. Arrow = may be followed by.')
    finish(sc, 1220, "Watch which arrows count when the new a is computed: the ones that come in, not the one that goes out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
