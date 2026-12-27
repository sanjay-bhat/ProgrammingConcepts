#!/usr/bin/env python3
"""#526 Beautiful Arrangement: count the ways per set of used numbers, one place after the other.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import defaultdict
from itertools import permutations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'                                        # LeetCode's examples, n = 2 and n = 1, are too small to show the idea
MAIN = 3
SAMPLES = [(2, 2), (1, 1)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, set, number), or by the kind alone, and hold the frame.
# 1) Start with 1, 2, 3, ... and count what one swap can do.
HARD_SWAP = 4
NOTES_SWAP = {
    'start': "One arrangement is easy: 1, 2, 3, 4. Swap two numbers that fit each other's place, and you get four more.",
    ('add', '24', 3): "One of these is 2, 4, 3. Keep an eye on it, only the 1 is missing.",
    ('add', '234', 1): "One of these is 2, 4, 3, 1. No single swap of 1, 2, 3, 4 gets you there.",
    'done': "Count 1, 2, 3, 4 and the single swaps, and you'd say 5. But 2, 4, 3, 1 moves three numbers at once.",
}
# 2) Remember the results under the sum of the used numbers.
HARD_SUM = 5
NOTES_SUM = {
    'start': "Watch the sets 1, 5 and 2, 4. They have the same sum, but not the same future.",
    'done': "After 1 and 5, nobody gets to the end. After 2 and 4, it works. Remember only the sum, and you'd return 11.",
}


def fits(number, place):
    return number % place == 0 or place % number == 0


def every_order(n):
    """The slow, certain answer: build every order and check it."""
    return sum(all(fits(x, p) for p, x in enumerate(q, 1)) for q in permutations(range(1, n + 1)))


def single_swaps(n):
    """First attempt 1: the numbers in order, plus every single swap that works."""
    return 1 + sum(fits(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1))


def by_sum(n):
    """First attempt 2: remember what comes after, but under the place and the sum of the used numbers."""
    known = {}

    def go(place, used):
        if place > n:
            return 1
        key = (place, sum(used))
        if key not in known:
            known[key] = sum(go(place + 1, used | {x}) for x in range(1, n + 1) if x not in used and fits(x, place))
        return known[key]
    return go(1, frozenset())


def digits(used):
    return ''.join(str(k + 1) for k in range(used.bit_length()) if used >> k & 1)


def trace(n):
    events = []
    st = dict(place=0, tables=[{0: 1}])

    def rec(kind, **kw):
        events.append(dict(kind=kind, place=st['place'], tables=[dict(t) for t in st['tables']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countArrangement(self, n: int) -> int:
            ways = {0: 1}
            rec('start')
            for place in range(1, n + 1):
                larger = defaultdict(int)
                st['place'] = place                              # display only
                st['tables'].append(larger)                      # display only
                rec('place')
                for used, count in ways.items():
                    moved = False                                # display only
                    for number in range(1, n + 1):
                        bit = 1 << (number - 1)
                        if used & bit:
                            continue
                        if number % place != 0 and place % number != 0:
                            rec('no', used=used, number=number)
                            continue
                        before = larger.get(used | bit, 0)       # display only
                        larger[used | bit] += count
                        moved = True                             # display only
                        rec('add', used=used, number=number, count=count, before=before, after=larger[used | bit])
                    if not moved:                                # display only
                        rec('stuck', used=used, count=count)
                ways = larger
            try:                                                 # so the last step is tied to the return line
                return ways[(1 << n) - 1]
            finally:
                rec('done')

    assert Solution().countArrangement(n) == every_order(n)
    return events


def listed(d):
    return d[0] if len(d) == 1 else ', '.join(d[:-1]) + ' and ' + d[-1]


def ways(c):
    return '1 way' if c == 1 else f'{c} ways'


def why(number, place):
    if number == place:
        return 'it\'s the same number'
    if number % place == 0:
        return f'{number} can be divided by {place}'
    return f'{place} can be divided by {number}'


class Counted(GraphView):
    """A GraphView whose labels sit on small white tags, so that no line runs through them."""

    def draw(self, p, box):
        tags, self.labels = self.labels, {}
        super().draw(p, box)
        self.labels = tags
        x0, y0, x1, y1 = box
        for v, t in tags.items():
            x, y = x0 + 28 + self.nodes[v][0] * (x1 - x0 - 56), y0 + 28 + self.nodes[v][1] * (y1 - y0 - 66)
            w = p.width(t, 'bold', 12) + 10
            p.box((x - w / 2, y + 25, x + w / 2, y + 43), CARD, None, 0, 5)
            p.text((x, y + 34), t, 'bold', 12, ACTIVE, 'mm')


def words(e, n, notes, seen):
    k, p = e['kind'], e['place']
    used = digits(e['used']) if 'used' in e else ''
    note = notes.get((k, used, e.get('number')), notes.get((k, used), notes.get(k, '')))
    if k == 'start':
        return "At the start, no number is used. There's one way to do nothing.", note or "Each circle will be a set of used numbers, with the number of ways that lead there.", KEY
    if k == 'place':
        return f"Now we fill place {p}. Which numbers fit there?", "Either the number can be divided by the place, or the place by the number." if p == 1 else '', STEP
    x = e.get('number')
    if k == 'no':
        return f"With {listed(used)} used: the {x} doesn't fit place {p}. Neither can be divided by the other.", note, KEY if note or 'no' not in seen else STEP
    if k == 'stuck':
        return f"With {listed(used)} used, no other number fits place {p}. These beginnings lead nowhere.", note or "They don't pass anything on, so they aren't counted.", KEY
    if k == 'add':
        new = listed(digits(e['used'] | 1 << (x - 1)))
        lead = f"With {listed(used)} used: " if used else ''
        cap = f"{lead}{'the' if lead else 'The'} {x} fits place {p}, because {why(x, p)}."
        if e['before']:
            c, b = e['count'], e['before']
            return (f"{cap} That's {c} more: {b} plus {c} makes {b + c}.", note or
                    (f"The numbers {new} came in another order before. From here on, it's the same." if 'merge' not in seen else ''), KEY if note or 'merge' not in seen else STEP)
        return f"{cap} So {ways(e['count'])} to use up {new}.", note, KEY if note else STEP
    total = e['tables'][-1][(1 << n) - 1]
    return f"All the numbers are used, and {total} ways lead here. The answer is {total}.", note, END


def build(n, subtitle, notes=None, every=True):
    events = trace(n)
    last = events[-1]['tables']
    wide = max(map(len, last))
    sc = Scene('#526 Beautiful Arrangement: only the set matters', subtitle, width=860 if n < 5 else 900, height=236 + 88 * (n + 1))
    at = {}
    for level, table in enumerate(last):
        sets = sorted(table, key=digits)
        for j, used in enumerate(sets):
            at[str(used)] = (0.5 + (j - (len(sets) - 1) / 2) / max(wide, 4), level / (n + 0.25))
    legend = [(style('window')[1], 'we come from here'), (ACTIVE, 'we get here'), (style('muted')[1], 'done or not reached yet')]
    seen = set()
    for e in events:
        k, p, tables = e['kind'], e['place'], e['tables']
        if k == 'no' and not every:
            continue
        cap, sub, hold = words(e, n, notes or {}, seen)
        seen.add('merge' if k == 'add' and e['before'] else k)
        looks = {v: 'muted' for v in at}
        labels = {}
        for level, table in enumerate(tables):
            for used, c in table.items():
                labels[str(used)] = ways(c)
                if level >= p - 1:
                    looks[str(used)] = 'plain'
        edges = [(str(u), str(u | 1 << b)) for t, m in zip(tables, tables[1:]) for u in t for b in range(n) if not u >> b & 1 and (u | 1 << b) in m and fits(b + 1, tables.index(t) + 1)]
        if k in ('add', 'no', 'stuck'):                          # only the edges that have been used so far
            edges = [g for g in edges if tables[p].get(int(g[1])) is None or int(g[0]) not in tables[p - 1] or
                     (int(g[0]), int(g[1])) in {(d['used'], d['used'] | 1 << (d['number'] - 1)) for d in events[:events.index(e) + 1] if d['kind'] == 'add'}]
        hot = {}
        if 'used' in e:
            looks[str(e['used'])] = 'window' if k == 'add' else 'bad'
        if k == 'add':
            goal = e['used'] | 1 << (e['number'] - 1)
            looks[str(goal)] = 'active'
            hot = {(str(e['used']), str(goal)): 'active'}
        if k == 'done':
            looks[str((1 << n) - 1)] = 'good'
        text = {v: digits(int(v)) or 'none' for v in at}
        sc.frame(Counted(at, edges, styles=looks, edge_styles=hot, labels=labels, text=text), cap, sub, hold, legend=legend,
                 counters={'place': p} if 0 < p and k != 'done' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert every_order(n) == single_swaps(n) == by_sum(n) == want
    assert (every_order(HARD_SWAP), single_swaps(HARD_SWAP)) == (8, 5)
    assert (every_order(HARD_SUM), by_sum(HARD_SUM)) == (10, 11)
    return [
        (build(HARD_SWAP, 'Hard example: n = 4. Answer: 8.', NOTES_SWAP, every=False),
         "Start with the numbers in order, and count every single swap that works. That passes both of LeetCode's examples, and even n = 3. "
         "For n = 4, you'd get 5, because some arrangements move three or four numbers at once."),
        (build(HARD_SUM, 'Hard example: n = 5. Answer: 10.', NOTES_SUM, every=False),
         "Save some memory, and remember the results under the sum of the used numbers. That's right up to n = 4, so it passes both of LeetCode's examples. "
         "For n = 5, sets with the same sum but different futures get mixed up, and you'd return 11."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Our example: n = 3. The numbers in a circle are used up.')
    finish(sc, 526, "Watch the set with 1 and 2. Two beginnings lead there, and from then on, they're handled as one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
