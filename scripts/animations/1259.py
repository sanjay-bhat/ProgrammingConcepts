#!/usr/bin/env python3
"""#1259 Handshakes That Don't Cross: person 1's handshake cuts the circle into two smaller ones.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. For the full circle, the walkthrough also draws every
arrangement that a product stands for, and checks that there are exactly that many.
"""
import math
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MOD = 10**9 + 7
MAIN = 6                                                         # LeetCode example 2
SAMPLES = [(4, 2), (6, 5)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the kind of step, or by (kind, pairs in the circle, pairs on the first side), and hold the frame.
# 1) Person 1 takes a neighbor, or the person right across.
HARD_BETWEEN = 8
NOTES_BETWEEN = {
    'start': "With 4 and 6 people, person 1 takes a neighbor or the person right across. Is that still all with 8?",
    ('partner', 4, 1): "Person 4 is neither a neighbor nor right across. But both sides have an even number of people, so it works.",
    ('partner', 4, 2): "Person 6 is the same thing, mirrored. The one right across is person 5, and that would leave 3 people on each side.",
    'done': "Only neighbors, and the person right across? Then you'd return 10.",
}
# 2) Returning the number itself, without the remainder.
HARD_LARGE = 38
NOTES_LARGE = {
    'start': "In both of LeetCode's examples, the answer is so small that you'd never notice if you forgot the remainder.",
    'done': "Without the remainder, it would be 1,767,263,190. And 38 people are nothing: up to 1,000 are allowed.",
}


def by_drawing(people):
    """The slow, certain answer: all pairings, minus those in which two lines cross."""
    def pairings(p):
        if not p:
            yield []
        for k in range(1, len(p)):
            for rest in pairings(p[1:k] + p[k + 1:]):
                yield [(p[0], p[k])] + rest
    return sum(not any(a < c < b < d or c < a < d < b for (a, b), (c, d) in combinations(m, 2))
               for m in pairings(list(range(people))))


def by_formula(people):
    n = people // 2
    return math.comb(2 * n, n) // (n + 1)


def neighbor_or_across(people):
    """First attempt 1: person 1 takes a neighbor, or the person right across if that leaves nobody alone."""
    if people == 0:
        return 1
    picks = {2, people} | ({people // 2 + 1} if people // 2 % 2 else set())
    return sum(neighbor_or_across(p - 2) * neighbor_or_across(people - p) for p in picks)


def arrangements(p):
    """Every way for the people in list p, as lists of pairs."""
    if not p:
        return [[]]
    return [[(p[0], p[k])] + a + b for k in range(1, len(p), 2)
            for a in arrangements(p[1:k]) for b in arrangements(p[k + 1:])]


def trace(people):
    events = []
    st = dict(catalan=[], known=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, catalan=list(st['catalan']), known=st['known'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numberOfWays(self, numPeople: int) -> int:
            n = numPeople // 2
            catalan = [0] * (n + 1)
            st['catalan'] = catalan                             # display only
            catalan[0] = 1
            rec('start')
            for i in range(1, n + 1):
                rec('circle', i=i)
                rows = []                                       # display only
                for k in range(i):
                    before = catalan[i] + catalan[k] * catalan[i - 1 - k]   # display only
                    catalan[i] = (catalan[i] + catalan[k] * catalan[i - 1 - k]) % MOD
                    rows.append((2 * k + 2, catalan[k], catalan[i - 1 - k]))
                    rec('partner', i=i, k=k, rows=list(rows), before=before)
                st['known'] = i                                 # display only
            try:                                                # so the step is tied to the return line
                return catalan[n]
            finally:
                rec('done')

    assert Solution().numberOfWays(people) == by_formula(people) % MOD
    return events


def ring(count):
    """Places on a circle, clockwise, person 1 at the top."""
    return {v: (0.5 + 0.29 * math.sin(2 * math.pi * (v - 1) / count), 0.5 - 0.5 * math.cos(2 * math.pi * (v - 1) / count))
            for v in range(1, count + 1)}


def words_for(count):
    return {0: 'nobody', 1: '1 pair'}.get(count, f'{count} pairs')


def ways(x):
    return f"{x} way{'' if x == 1 else 's'}"


def build(people, subtitle, notes=None):
    n, notes = people // 2, notes or {}
    sc = Scene("#1259 Handshakes That Don't Cross: cut the circle", subtitle, side_width=270)
    legend = [(style('good')[1], "person 1's handshake"), (style('region1')[1], 'one side'), (style('region2')[1], 'the other side')]
    drawn = 0
    for e in trace(people):
        k, i = e['kind'], e.get('i', n)
        note = notes.get(k if k in ('start', 'done') else (k, i, e.get('k')), '')
        size = 2 * i
        nst, edges, est, looks, rows = {}, [], {}, {(0, i): 'active'}, []
        if k == 'start':
            looks = {(0, 0): 'good'}
            cap, sub, hold = (f"{people} people stand in a circle. Everybody shakes hands once, and no two lines may cross.",
                              note or "An empty side has exactly one way: do nothing. So the table starts with a 1.", KEY if note else 3.0)
        elif k == 'circle':
            cap, sub, hold = (f"{'The full circle' if i == n else 'A smaller circle first'}, with {size} people. Who can person 1 take?",
                              "An even number of people has to be left on each side." if i == 2 else '', STEP)
        elif k == 'partner':
            p, a, b = e['rows'][-1]
            edges, est = [(1, p)], {(1, p): 'good'}
            nst = {v: 'region1' if 1 < v < p else 'region2' for v in range(2, size + 1)}
            nst[1] = nst[p] = 'good'
            left, right = e['k'], i - 1 - e['k']
            looks.update({(0, left): 'region1', (0, right): 'region2'} if left != right else {(0, left): 'region1'})
            cap = f"Person 1 takes person {p}. That leaves {words_for(left)} on one side, and {words_for(right)} on the other."
            if left == right == 0:
                cap = f"Person 1 takes person {p}, and nobody is left. Two empty sides."
            sub = note or f"{ways(a)} times {ways(b)} is {a * b}." + (f" All partners together: {e['catalan'][i]}." if e['k'] == i - 1 and i > 1 else '')
            hold = KEY if note or (i == n and left and right) else 1.9
        else:
            looks = {(0, n): 'good'}
            last = arrangements(list(range(1, people + 1)))[-1]
            edges, est = last, {pair: f'region{x}' for x, pair in enumerate(last)}
            nst = {v: f'region{x}' for x, pair in enumerate(last) for v in pair}
            cap, sub, hold = f"There are {e['catalan'][n]} ways for {people} people.", note or "We never had to try a handshake that crosses another one.", END
        full = {}
        if k == 'done':
            full = {'rows': [x for x in last_rows]}
        elif k == 'partner':
            full = {'rows': e['rows']}
            last_rows = e['rows']
        rows = [(f'person {p}', f'{a} x {b} = {a * b}', 'good' if k == 'done' else 'active' if (p, a, b) == full['rows'][-1] else None) for p, a, b in full.get('rows', [])]
        cells = [[e['catalan'][c] if c <= e['known'] or (c == i and k in ('partner', 'done')) else '?' if c == i and k == 'circle' else None for c in range(n + 1)]]
        table = DPTableView(cells, row_labels=['ways'], col_labels=[str(c) for c in range(n + 1)], styles=looks, max_cell=48, font=17, gap=14, title='Ways, by the number of pairs')
        side = MapView(rows, 'Partners of person 1', headers=('partner', 'ways'), empty='(none yet)')

        def show(edges, est, nst, cap, sub, hold, counters=None):
            sc.frame([GraphView(ring(size), edges, styles=nst, edge_styles=est, height=282), table], cap, sub, hold, side=side, legend=legend, counters=counters)

        show(edges, est, nst, cap, sub, hold, {'pictures': drawn} if k == 'done' else None)
        if k == 'partner' and i == n:                           # draw what the product stands for
            p, a, b = e['rows'][-1]
            pics = [m for m in arrangements(list(range(1, people + 1))) if m[0][1] == p]
            assert len(pics) == a * b
            for x, m in enumerate(pics, 1):
                drawn += 1
                est = {pair: 'good' if pair[0] == 1 else 'region1' if pair[1] < p else 'region2' for pair in m}
                show(m, est, nst, f'Picture {x} of {a * b} with person 1 and person {p}.' if a * b > 1 else f'The only picture with person 1 and person {p}.',
                     '', 1.0, {'pictures': drawn})
            assert drawn == e['catalan'][n]
    return sc


def build_large(people, subtitle, notes):
    """Too many people to draw: only the table."""
    n, cols = people // 2, 5
    sc = Scene("#1259 Handshakes That Don't Cross: cut the circle", subtitle, side_width=270)
    legend = [(ACTIVE, 'working on'), (style('good')[1], 'finished')]
    for e in trace(people):
        k, i = e['kind'], e.get('i', n)
        cut = k == 'partner' and e['before'] >= MOD
        if k == 'circle' or k == 'partner' and not cut and e['k'] < i - 1:
            continue                                            # one step for each finished entry is enough
        cells = [[e['catalan'][r * cols + c] if r * cols + c <= max(e['known'], i if k == 'partner' else 0) else None for c in range(cols)] for r in range(n // cols + 1)]
        at = 0 if k == 'start' else i
        looks = {divmod(at, cols): 'active' if cut else 'good'}
        rows = [('limit', f'{MOD}')]
        if k == 'start':
            cap, sub, hold = '38 people, so 19 pairs. The table goes from 0 pairs to 19 pairs.', notes['start'], KEY
        elif k == 'partner' and not cut:
            cap = f"{words_for(i).capitalize()}: {e['catalan'][i]:,} ways."
            sub = {3: "That's LeetCode's second example.", 10: 'Every new pair makes it almost four times as many.', 18: "Still below the limit. The next one won't be."}.get(i, '')
            hold = STEP if sub else 0.8
            if i == n:
                cap, sub = f"19 pairs, with all partners added up: {e['catalan'][i]:,}.", 'That number is what is left after taking away the limit once.'
        elif cut:
            p, a, b = e['rows'][-1]
            rows += [('sum so far', str(e['before']), 'bad'), ('remainder', str(e['catalan'][i]), 'good')]
            cap = f"19 pairs, and person 1 takes person {p}. Now the sum is {e['before']:,}. That's over the limit."
            sub, hold = f"So only the remainder stays: {e['before']:,} minus {MOD:,} is {e['catalan'][i]:,}.", KEY
        else:
            rows += [('true number', str(by_formula(people)), 'bad'), ('remainder', str(e['catalan'][n]), 'good')]
            cap, sub, hold = f"The answer is {e['catalan'][n]:,}.", notes['done'], END
        table = DPTableView(cells, row_labels=[f'{r * cols}-{r * cols + cols - 1}' for r in range(n // cols + 1)], col_labels=[f'+{c}' for c in range(cols)], styles=looks, max_cell=88, font=16, gap=6,
                            title='Ways, by the number of pairs')
        sc.frame([table], cap, sub, hold, side=MapView(rows, 'The remainder', headers=('what', 'number')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for p, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_drawing(p) == by_formula(p) == neighbor_or_across(p) == want
    assert by_drawing(HARD_BETWEEN) == 14 and neighbor_or_across(HARD_BETWEEN) == 10
    assert by_formula(HARD_LARGE) == 1767263190 and by_formula(HARD_LARGE) % MOD == 767263183
    return [
        (build(HARD_BETWEEN, 'Hard example: numPeople = 8. Person 1 has two more partners now. Answer: 14.', NOTES_BETWEEN),
         "Person 1 takes a neighbor, or the person right across. That's what the pictures for 4 and 6 people look like, and it gives the right answer for both "
         "of LeetCode's examples. With 8 people, persons 4 and 6 are possible partners too. If you miss them, you return 10 and not 14."),
        (build_large(HARD_LARGE, 'Hard example: numPeople = 38. The first answer that needs the remainder. Answer: 767263183.', NOTES_LARGE),
         "The question wants the remainder after dividing by 1,000,000,007. LeetCode's examples are 2 and 5, so they pass if you forget about it. "
         "38 is the first number of people where it matters: without the remainder, you'd return 1767263190 and not 767263183."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: numPeople = 6')
    finish(sc, 1259, "Watch person 1's handshake cut the circle in two. Nobody can reach across, so each side is a smaller circle that we've counted before.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
