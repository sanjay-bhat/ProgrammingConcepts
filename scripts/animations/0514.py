#!/usr/bin/env python3
"""#514 Freedom Trail: walk around the ring, and keep every stop open with its price.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import math
import os
import sys
from collections import defaultdict, deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('godding', 'gd')                                         # LeetCode example 1
SAMPLES = [(MAIN, 4), (('godding', 'godding'), 13)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, number of the letter in the key, place), or by the kind alone, and hold the frame.
# 1) Always walk to the nearest place.
HARD_NEAREST = ('trombone', 'one')
NOTES_NEAREST = {
    'start': "There are two places with an o. One is 2 steps to the right, the other is 3 steps to the left.",
    ('arrive', 0, 2): "This is the nearest o, and at the moment the cheapest stop.",
    ('arrive', 0, 5): "This o costs one step more. We keep it anyway, because it may pay off later.",
    ('arrive', 1, 6): "Now the expensive o is the better one. The n is right next to it, but 4 steps away from the cheap o.",
    'done': "Always walk to the nearest place, and you'd pay 3 for the o, 8 for the n, and 10 at the end.",
}
# 2) The distance without the way across the top.
HARD_LINE = ('freedom', 'mode')
NOTES_LINE = {
    'start': "The m is the last letter of the ring. That makes it a neighbor of the f at place 0.",
    ('arrive', 0, 6): "It's one step to the left. In a row of letters, it'd be 6 steps to the right.",
    'done': "Treat the ring as a row of letters, and you'd walk 6 steps to the first m, and return 13.",
}


def by_turning(ring, key):
    """The slow, certain answer: really turn the text and press, one step at a time."""
    seen, todo = {(ring, 0)}, deque([(ring, 0, 0)])
    while todo:
        r, k, steps = todo.popleft()
        if k == len(key):
            return steps
        for state in [(r[1:] + r[0], k), (r[-1] + r[:-1], k)] + [(r, k + 1)] * (r[0] == key[k]):
            if state not in seen:
                seen.add(state)
                todo.append((*state, steps + 1))


def nearest(ring, key):
    """First attempt 1: walk to the nearest place each time."""
    n, at, steps = len(ring), 0, 0
    far = lambda j: min(abs(at - j), n - abs(at - j))
    for c in key:
        j = min((j for j in range(n) if ring[j] == c), key=far)
        steps += far(j) + 1
        at = j
    return steps


def as_a_line(ring, key):
    """First attempt 2: the right list of stops, but with the distance in a row instead of a ring."""
    stops = {0: 0}
    for c in key:
        stops = {j: min(p + abs(i - j) for i, p in stops.items()) + 1 for j in range(len(ring)) if ring[j] == c}
    return min(stops.values())


def trace(ring, key):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findRotateSteps(self, ring: str, key: str) -> int:
            n = len(ring)
            places = defaultdict(list)
            for i, letter in enumerate(ring):
                places[letter].append(i)

            def walk(i, j):
                straight = abs(i - j)
                return min(straight, n - straight)

            stops = [(0, 0)]
            rec('start', stops=list(stops), new=[], t=-1)
            for t, letter in enumerate(key):                     # t: display only
                arrived = []
                rec('letter', stops=list(stops), new=[], t=t, goals=list(places[letter]))
                for j in places[letter]:
                    best = min(price + walk(i, j) for i, price in stops)
                    ways = [(i, price, walk(i, j)) for i, price in stops]      # display only
                    arrived.append((j, best + 1))
                    rec('arrive', stops=list(stops), new=list(arrived), t=t, j=j, ways=ways, best=best, goals=list(places[letter]))
                stops = arrived

            try:                                                 # so the last step is tied to the return line
                return min(price for _, price in stops)
            finally:
                rec('done', stops=list(stops), new=[], t=len(key))

    out = Solution().findRotateSteps(ring, key)
    assert out == by_turning(ring, key)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def steps(n):
    return 'no step' if n == 0 else '1 step' if n == 1 else f'{n} steps'


def words(e, ring, key, notes, first):
    k, t = e['kind'], e['t']
    note = notes.get((k, t, e.get('j')), notes.get((k, t), notes.get(k, '')))
    if k == 'start':
        return "The ring stands still, and we walk around it. We start at place 0, and it's cost nothing so far.", note or "It's the same as turning the ring under the arrow, only easier to follow. The small number after a letter is its place.", KEY
    if k == 'letter':
        goals = e['goals']
        if len(goals) == 1:
            return f"The next letter is {key[t]}. It stands only at place {goals[0]}.", note, STEP
        return (f"The next letter is {key[t]}. It stands at places {listed(goals)}.", note or
                ("We don't pick one yet. We work out what each of them costs." if first else ''), KEY if first else STEP)
    if k == 'arrive':
        j, best = e['j'], e['best']
        i, price, far = min(e['ways'], key=lambda w: w[1] + w[2])
        if far == 0 and price == 0:
            total = f"we're there already, so we only pay for the press. That's {best + 1}."
        else:
            total = f"{f'{price} plus ' if price else ''}{steps(far)} plus the press makes {best + 1}."
        if len(e['ways']) == 1:
            return f"The {ring[j]} at place {j}: {total}", note, KEY if note else STEP
        return (f"The {ring[j]} at place {j}: it's cheapest to come from place {i}, and {total}", note or
                ("We've compared all the old stops, not only the nearest one." if first else ''), KEY if note or first else STEP)
    low = min(p for _, p in e['stops'])
    if len(e['stops']) == 1:
        return f"The whole key is typed. There's only one last stop, and it costs {low}. That's the answer.", note, END
    return f"The whole key is typed. The cheapest of the last stops costs {low}. That's the answer.", note, END


def way(i, j, n):
    """The places on the shorter way from i to j, both ends included."""
    step = 1 if (j - i) % n <= (i - j) % n else -1
    out = [i]
    while out[-1] != j:
        out.append((out[-1] + step) % n)
    return out


def build(case, subtitle, notes=None):
    ring, key = case
    n = len(ring)
    sc = Scene('#514 Freedom Trail: keep every stop open', subtitle, height=740, side_width=290)
    spot = lambda i, r: (0.5 + r * 0.8 * math.sin(2 * math.pi * i / n), 0.5 - r * math.cos(2 * math.pi * i / n))
    at = {f'p{i}': spot(i, 0.33) for i in range(n)}
    around = [(f'p{i}', f'p{(i + 1) % n}') for i in range(n)]
    legend = [(style('window')[1], 'stop, with its price outside'), (ACTIVE, 'going there'), (style('gold')[1], 'letter we need'), (style('good')[1], 'cheapest')]
    seen = set()
    for e in trace(ring, key):
        k, t = e['kind'], e['t']
        many = 'many' if k == 'letter' and len(e['goals']) > 1 or k == 'arrive' and len(e['ways']) > 1 else 'one'
        cap, sub, hold = words(e, ring, key, notes or {}, (k, many) not in seen)
        seen.add((k, many))
        looks, edges = {}, {}
        prices = dict(e['stops'])
        for j in e.get('goals', []):
            looks[f'p{j}'] = 'gold'
        for i in prices:
            looks[f'p{i}'] = 'window'
        title, heads, rows = 'Stops so far', ('place', 'price'), [(str(i), str(p), 'window') for i, p in e['stops']]
        if k == 'arrive':
            i, price, far = min(e['ways'], key=lambda w: w[1] + w[2])
            path = way(i, e['j'], n)
            for a, b in zip(path, path[1:]):
                edges[(f'p{a}', f'p{b}') if (f'p{a}', f'p{b}') in around else (f'p{b}', f'p{a}')] = 'active'
            looks[f"p{e['j']}"] = 'active'
            title, heads = f"To place {e['j']}", ('come from', 'price + walk')
            rows = [(f'place {a}', f'{p} + {w} = {p + w}', 'good' if a == i else None) for a, p, w in e['ways']]
            rows.append(('press', f"{e['best']} + 1 = {e['best'] + 1}", 'active'))
        if k == 'done':
            low = min(prices.values())
            looks = {f'p{i}': 'good' if p == low else 'window' for i, p in prices.items()}
            rows = [(str(i), str(p), 'good' if p == low else 'window') for i, p in e['stops']]
        # The price tags stand outside the ring. In an 'arrive' step, a place that's an old and a new stop shows the new one.
        fresh = dict(e['new'])
        tags = {i: p for i, p in e['stops'] if k != 'arrive' or i not in e['goals']}
        tags.update(fresh)
        low = min(tags.values()) if k == 'done' else None
        for i, p in tags.items():
            looks[f't{i}'] = 'good' if p == low else 'active' if i == e.get('j') else 'gold' if i in fresh else 'window'
        inside = {f'p{i}': c + ''.join('₀₁₂₃₄₅₆₇₈₉'[int(d)] for d in str(i)) for i, c in enumerate(ring)}
        inside.update({f't{i}': f'={p}' for i, p in tags.items()})
        typed = {i: 'good' if i < t else 'active' if i == t else 'plain' for i in range(len(key))}
        sc.frame([GraphView({**at, **{f't{i}': spot(i, 0.52) for i in tags}}, around, styles=looks, edge_styles=edges, text=inside, height=370),
                  ArrayView(list(key), typed, title='key', indices=False, cell=40)],
                 cap, sub, hold, side=MapView(rows, title, headers=heads), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_turning(*case) == nearest(*case) == as_a_line(*case) == want
    assert (by_turning(*HARD_NEAREST), nearest(*HARD_NEAREST)) == (8, 10)
    assert (by_turning(*HARD_LINE), as_a_line(*HARD_LINE)) == (8, 13)
    return [
        (build(HARD_NEAREST, 'Hard example: ring = "trombone", key = "one". Answer: 8.', NOTES_NEAREST),
         "Always walk to the nearest place with the right letter. That passes both of LeetCode's examples. "
         "Here, the nearest o is on the wrong side, away from the n and the e, and you'd need 10 steps."),
        (build(HARD_LINE, 'Hard example: ring = "freedom", key = "mode". Answer: 8.', NOTES_LINE),
         "Use the plain distance between two places, and forget that the last one is next to the first. That passes both of LeetCode's examples too. "
         "Here, the first m is one step away, and you'd walk six."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: ring = "godding", key = "gd"')
    finish(sc, 514, "Watch the letter d. For each of its places, we ask all the old stops what it costs to come from there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
