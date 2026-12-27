#!/usr/bin/env python3
"""#319 Bulb Switcher: the rounds that flip a bulb come in pairs, except in a square number.

The bulbs are really flipped, round by round, and the count comes from running the notebook's
Python solution with a recorder added; the algorithm lines are unchanged. The loop jumps from
square to square. The steps in between show the bulbs that it passes, and why they're off.
The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'                                        # LeetCode's n = 3 is too short to see the pattern
MAIN = 10
SAMPLES = [(3, 1), (0, 0), (1, 1)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's three examples.
# Notes are keyed by (kind of step, bulb), or by the kind alone, and hold the frame.
# 1) Every bulb after the first one goes off in its own round, so only bulb 1 stays on.
HARD_FIRST = 16
NOTES_FIRST = {
    'start': "Bulb 1 is flipped once. After that, every bulb is flipped again in its own round. So is only bulb 1 on?",
    ('on', 4): "In round 4, bulb 4 is flipped in its own round. But it was off by then, so that turns it on.",
    ('on', 16): "It's the last bulb in the row, and it counts. A loop that stops below n would miss it.",
    'done': "Only bulb 1 would be right for n = 3, and wrong from n = 4 on.",
}
# 2) Prime numbers are flipped twice, so all the other bulbs stay on.
HARD_PRIMES = 12
NOTES_PRIMES = {
    'start': "The primes 2, 3, 5, 7 and 11 are flipped twice, so they're off. Are all the others on?",
    ('off', 6): "It isn't a prime, and it's off all the same. Four flips are as good as none.",
    ('off', 12): "Six flips, the most in this row, and still off.",
    'done': "Count all the numbers that aren't primes, and you'd get 7: 1, 4, 6, 8, 9, 10 and 12.",
}


def flip_all(n):
    """The slow, certain answer: the row of bulbs after each round."""
    row, rows = [False] * (n + 1), []
    for i in range(1, n + 1):
        for b in range(i, n + 1, i):
            row[b] = not row[b]
        rows.append(row[1:])
    return rows


def only_the_first(n):
    """First attempt 1: every other bulb is turned off in its own round."""
    return 1 if n else 0


def not_prime(n):
    """First attempt 2: every bulb that isn't a prime stays on."""
    return sum(1 for b in range(1, n + 1) if sum(b % d == 0 for d in range(1, b + 1)) != 2)


def trace(n, show_rounds, one_by_one):
    events = []
    st = dict(lit=[None] * n, flips=[None] * n, on=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, lit=st['lit'][:], flips=st['flips'][:], on=st['on'], **kw))

    def reveal(bulbs):                                           # display only: these bulbs are explained now
        for b in bulbs:
            st['flips'][b - 1] = sum(b % d == 0 for d in range(1, b + 1))
            st['lit'][b - 1] = st['flips'][b - 1] % 2 == 1

    if show_rounds:                                              # the story, before the solution runs
        st.update(lit=[False] * n, flips=[0] * n)
        rec('story')
        for i, row in enumerate(flip_all(n), 1):
            st['lit'] = row
            for b in range(i, n + 1, i):
                st['flips'][b - 1] += 1
            rec('round', bulbs=list(range(i, n + 1, i)), i=i)
    rec('start')

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def bulbSwitch(self, n):
            on = 0
            seen = 0                                             # display only: the bulbs that are explained
            while (on + 1) * (on + 1) <= n:
                square = (on + 1) * (on + 1)                     # display only
                rec('test', bulbs=[square], root=on + 1)
                gap = list(range(seen + 1, square))              # display only
                for bulbs in ([b] for b in gap) if one_by_one else [gap] if gap else []:
                    reveal(bulbs)
                    rec('off', bulbs=bulbs)
                on += 1
                seen = square                                    # display only
                st['on'] = on                                    # display only
                reveal([square])
                rec('on', bulbs=[square], root=on)
            rec('stop', bulbs=[], root=on + 1)
            rest = list(range(seen + 1, n + 1))                  # display only
            for bulbs in ([b] for b in rest) if one_by_one else [rest] if rest else []:
                reveal(bulbs)
                rec('off', bulbs=bulbs)
            try:                                                 # so the last step is tied to the return line
                return on
            finally:
                rec('done')

    rows = flip_all(n)
    assert Solution().bulbSwitch(n) == sum(rows[-1]) and st['lit'] == rows[-1]
    return events


def pairs(b):
    return [(d, b // d) for d in range(1, b + 1) if b % d == 0 and d * d <= b]


def say(items):
    items = [str(x) for x in items]
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]


def words(e, n, note, seen, rounds):
    k = e['kind']
    hold = KEY if note else STEP
    if k == 'story':
        return f"{n} bulbs, and all of them are off.", "First, let's do what the text says, round by round.", KEY
    if k == 'round':
        i, b = e['i'], e['bulbs']
        if i == 1:
            return "Round 1 flips every bulb. They're all on.", '', STEP
        return f"Round {i} flips {'bulb ' + str(b[0]) if len(b) == 1 else 'the bulbs ' + say(b)}.", '', STEP if i < 5 else 0.7
    if k == 'start':
        if rounds:
            return f"The bulbs {say([i + 1 for i, x in enumerate(e['lit']) if x])} are on. Why these?", "Let's forget the rounds, and look at one bulb at a time.", KEY
        return f"{n} bulbs. A bulb is flipped in every round that divides its number.", note, KEY
    if k == 'test':
        q, r = e['bulbs'][0], e['root']
        fits = f"It's equal to n, so bulb {q} is just within the row." if q == n else f"It isn't more than {n}, so bulb {q} exists."
        return (f"The next square number is {r} times {r}, that's {q}. {fits}",
                note or ("We go from square to square. In a moment, you'll see why." if k not in seen else ''), hold)
    if k == 'off':
        b = e['bulbs']
        if len(b) > 1:
            return f"The bulbs from {b[0]} to {b[-1]} are off. All their rounds come in pairs.", note or ("Two flips cancel out." if k not in seen else ''), hold
        p = pairs(b[0])
        text = say([f'{x} times {y}' for x, y in p])
        return (f"Bulb {b[0]}: {text}. {'One pair' if len(p) == 1 else ('Two', 'Three', 'Four')[len(p) - 2] + ' pairs'} of rounds, so it's off.",
                note or ("The two flips of a pair cancel out." if k not in seen else "More flips don't help. They still come in pairs." if len(p) == 2 and 'two' not in seen else ''),
                KEY if note or k not in seen or (len(p) == 2 and 'two' not in seen) else STEP if len(p) > 1 else 0.9)
    if k == 'on':
        q, r = e['bulbs'][0], e['root']
        if q == 1:
            return "Bulb 1 is flipped once, in round 1. So it's on.", note or "1 is its own partner, because 1 times 1 is 1.", KEY
        return (f"Bulb {q}: {r} times {r} is {q}, so round {r} has no partner. One flip is left, and it's on.",
                note or (f"There are {e['flips'][q - 1]} flips, an odd number." if 'odd' not in seen else ''), KEY)
    if k == 'stop':
        return f"The next square is {e['root']} times {e['root']}, that's {e['root'] ** 2}. There's no such bulb, so we stop.", note, STEP
    return f"{e['on']} bulbs are on, one for each square number up to {n}.", note or f"The code only looked at the squares, not at all the {n} bulbs.", END


def build(n, subtitle, notes=None, show_rounds=False, one_by_one=True):
    sc = Scene('#319 Bulb Switcher: which bulbs are flipped an odd number of times?', subtitle, width=900, height=560)
    notes, seen = notes or {}, set()
    legend = [(style('gold')[1], 'on'), (style('muted')[1], 'off'), (ACTIVE, 'happening now')]
    for e in trace(n, show_rounds, one_by_one):
        k, bulbs = e['kind'], e.get('bulbs', [])
        cap, sub, hold = words(e, n, notes.get((k, bulbs[-1] if bulbs else None), notes.get(k, '')), seen, show_rounds)
        seen.add(k)
        if k == 'on' and e['root'] > 1:
            seen.add('odd')
        if k == 'off' and len(pairs(bulbs[0])) == 2:
            seen.add('two')
        looks = {i: 'plain' if x is None else 'gold' if x else 'muted' for i, x in enumerate(e['lit'])}
        flips = {i: 'plain' if x is None else 'muted' for i, x in enumerate(e['flips'])} | {b - 1: 'active' for b in bulbs}
        if k == 'round':
            text = [f"round {e['i']} flips every {'bulb' if e['i'] == 1 else {2: '2nd', 3: '3rd'}.get(e['i'], str(e['i']) + 'th') + ' bulb'}"]
        elif k in ('off', 'on') and len(bulbs) == 1:
            text = [f"{'  '.join(f'{a} × {b}' for a, b in pairs(bulbs[0]) if a != b) or ''}".strip()]
            text += [(f'{a} × {b}  no partner', 'good') for a, b in pairs(bulbs[0]) if a == b]
            text = [t for t in text if t]
        elif k in ('test', 'stop'):
            text = [f"{e['root']} × {e['root']} = {e['root'] ** 2}   {'not more than' if k == 'test' else 'more than'} {n}"]
        elif k == 'off':
            text = [f'{b}:  ' + '  '.join(f'{x} × {y}' for x, y in pairs(b)) for b in bulbs]
            text = [text[i] if len(text) < 4 else '     '.join(text[i:i + 3]) for i in range(0, len(text), 1 if len(text) < 4 else 3)]
        else:
            text = ['...']
        title = 'Rounds that flip it, in pairs' if k in ('on', 'off') else 'The next square' if k in ('test', 'stop') else 'This round' if k == 'round' else 'Rounds'
        sc.frame([ArrayView(list(range(1, n + 1)), looks, title='bulb ', indices=False),
                  ArrayView([x for x in e['flips']], flips, title='flips', indices=False),
                  TextView(text, title=title, size=18)],
                 cap, sub, hold, legend=legend, counters={'count': e['on']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:
        assert (sum(flip_all(n)[-1]) if n else 0) == only_the_first(n) == not_prime(n) == want
    assert sum(flip_all(HARD_FIRST)[-1]) == 4 and only_the_first(HARD_FIRST) == 1
    assert sum(flip_all(HARD_PRIMES)[-1]) == 3 and not_prime(HARD_PRIMES) == 7
    return [
        (build(HARD_FIRST, 'Hard example: n = 16. The last bulb is a square number itself. Answer: 4.', NOTES_FIRST, one_by_one=False),
         "Bulb 1 stays on, and every other bulb goes off in its own round. So the answer is always 1, isn't it? "
         "That passes all three of LeetCode's examples. But here, the bulbs 4, 9 and 16 are on, too. The answer is 4."),
        (build(HARD_PRIMES, 'Hard example: n = 12. Bulbs with many flips. Answer: 3.', NOTES_PRIMES),
         "A bulb with a prime number is flipped twice, so it's off. Conclude that all the others are on, and all three of LeetCode's examples pass. "
         "But here, the bulbs 6, 8, 10 and 12 are flipped four or six times, and they're off as well. You'd get 7. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'n = 10: first round by round, then bulb by bulb', show_rounds=True)
    finish(sc, 319, "Watch bulb 4. Round 2 is its own partner there, so one flip is left over, and the bulb stays on.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
