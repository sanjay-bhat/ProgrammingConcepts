#!/usr/bin/env python3
"""#1269 Number of Ways to Stay in the Same Place: count the ways to be at each place, step by step.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. For the small main example, the walkthrough also lists the
sequences behind every count (S = stay, R = right, L = left), and checks that they match.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MOD = 10**9 + 7
MAIN = (3, 2)                                                    # LeetCode example 1
SAMPLES = [((3, 2), 4), ((2, 4), 2), ((4, 2), 8)]

# Hard examples (interactive page only), each breaking a first attempt that gets some of LeetCode's examples right.
# Notes are keyed by 'start' / 'done', or by (step, place), and hold the frame.
# 1) The right edge is far away, so ignore it.
HARD_EDGE = (6, 3)
NOTES_EDGE = {
    'start': "Is the array long enough? With 6 steps, you can go 3 places to the right and come back. But there are only places 0 to 2.",
    (3, 2): "One way is at the last place after two steps: right, right. A third step to the right would leave the array.",
    'done': "Ignore the right edge, and you'd return 51. Three times right, then three times left: that way doesn't exist here.",
}
# 2) A list with only steps // 2 places.
HARD_SHORT = (4, 1000000)
NOTES_SHORT = {
    'start': "The array has a million places. We only look at places 0, 1 and 2, because from place 3, nobody gets back in 4 steps.",
    (2, 1): "One way gets to place 2 now, and it can still make it back: two steps left, and two steps to go.",
    (3, 2): "Going right from here would lead to place 3, with only one step left. That's too far, so we don't store it.",
    'done': "With only 4 / 2 = 2 places, you'd lose the way right, right, left, left. Then you'd return 8.",
}


def by_trying(steps, length):
    """The slow, certain answer: every sequence of moves."""
    total = 0
    for moves in product((-1, 0, 1), repeat=steps):
        at, inside = 0, True
        for d in moves:
            at += d
            inside = inside and 0 <= at < length
        total += inside and at == 0
    return total


def counting(steps, places):
    """Count for the first `places` places. The first attempts choose this number badly."""
    dp = [1] + [0] * (places - 1)
    for _ in range(steps):
        dp = [sum(dp[max(0, i - 1):i + 2]) for i in range(places)]
    return dp[0]


def empty(k):
    return [[] for _ in range(k)]


def trace(steps, arrLen):
    events = []
    st = dict(rows=[], paths=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, rows=[list(r) for r in st['rows']], paths=[list(p) for p in st['paths']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numWays(self, steps: int, arrLen: int) -> int:
            max_pos = min(steps // 2 + 1, arrLen)
            dp = [0] * max_pos
            dp[0] = 1
            st.update(rows=[dp], paths=[['']] + empty(len(dp) - 1))   # display only
            rec('start')
            for s in range(steps):
                nxt = [0] * max_pos
                old, st['paths'] = st['paths'], empty(len(dp))  # display only
                st['rows'].append(nxt)                          # display only
                for i in range(max_pos):
                    if not dp[i]: continue
                    nxt[i] = (nxt[i] + dp[i]) % MOD
                    st['paths'][i] += [p + 'S' for p in old[i]]
                    rec('stay', s=s + 1, i=i, to=i, new=len(old[i]))
                    if i + 1 < max_pos: nxt[i + 1] = (nxt[i + 1] + dp[i]) % MOD
                    if i + 1 < max_pos:                         # display only
                        st['paths'][i + 1] += [p + 'R' for p in old[i]]
                        rec('right', s=s + 1, i=i, to=i + 1, new=len(old[i]))
                    if i > 0: nxt[i - 1] = (nxt[i - 1] + dp[i]) % MOD
                    if i > 0:                                   # display only
                        st['paths'][i - 1] += [p + 'L' for p in old[i]]
                        rec('left', s=s + 1, i=i, to=i - 1, new=len(old[i]))
                dp = nxt
                assert [len(p) for p in st['paths']] == nxt
            try:                                                # so the step is tied to the return line
                return dp[0]
            finally:
                rec('done')

    assert Solution().numWays(steps, arrLen) == by_trying(steps, arrLen)
    return events


class Column(View):
    """Views stacked top to bottom."""

    def __init__(self, items, gap=18):
        self.items, self.gap = items, gap

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.items:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + self.gap
        self.used = y - y0 - self.gap


def ways(x):
    return f"{x} way{'' if x == 1 else 's'}"


def one_move(e, seen):
    """Caption for a single move (main example)."""
    k, i, to, x = e['kind'], e['i'], e['to'], e['rows'][e['s'] - 1][e['i']]
    who = f"There {'is' if x == 1 else 'are'} {ways(x)} to be at place {i}."
    what = {'stay': 'Stay there', 'right': 'Go right', 'left': 'Go left'}[k]
    first = k not in seen
    seen.add(k)
    why = {'stay': 'Each of them continues with an S.', 'right': 'Each of them continues with an R.', 'left': 'Each of them continues with an L.'}[k] if first else ''
    if k == 'right' and e['s'] == 1:
        why = "Going left isn't possible from place 0, because that would leave the array."
    new = e['rows'][e['s']][to]
    return f"Step {e['s']}. {who} {what}: place {to} gets {x} more, and now has {new}.", why


def all_moves(moves, places, length):
    """Caption for everything that one place passes on (hard examples)."""
    e = moves[-1]
    i, x = e['i'], e['rows'][e['s'] - 1][e['i']]
    names = [{'stay': 'stay', 'right': 'go right', 'left': 'go left'}[m['kind']] for m in moves]
    can = ', '.join(names[:-1]) + ' or ' + names[-1] if len(names) > 1 else names[0]
    return f"Step {e['s']}. The {'one way' if x == 1 else ways(x)} at place {i} can {can}. Each green place gets {x} more."


def build(case, subtitle, notes=None, paths=False):
    steps, length = case
    places, notes, seen = min(steps // 2 + 1, length), notes or {}, set()
    sc = Scene('#1269 Ways to Stay in the Same Place: count, step by step', subtitle, side_width=260)
    legend = [(style('window')[1], 'passes its number on'), (style('good')[1], 'gets it')]
    events, moves = trace(steps, length), []
    for n, e in enumerate(events):
        k = e['kind']
        looks, note = {}, notes.get(k, '')
        if k in ('stay', 'right', 'left'):
            moves.append(e)
            nxt = events[n + 1]
            if not paths and (nxt.get('s'), nxt.get('i')) == (e['s'], e['i']):
                continue                                        # one frame per place is enough here
            for m in moves if not paths else [e]:
                looks[e['s'], m['to']] = 'good'
            looks[e['s'] - 1, e['i']] = 'window'
            if paths:
                (cap, sub), hold = one_move(e, seen), 1.7
                if e['s'] == steps and e['i'] == 1 and k == 'left':
                    sub, hold = "All of these come back to place 0 with their very last step.", KEY
            else:
                note = notes.get((e['s'], e['i']), '')
                cap, sub, hold = all_moves(moves, places, length), note, KEY if note else 1.5
            moves = []
        elif k == 'start':
            looks[0, 0] = 'good'
            cap = f"Start at place 0, and be back there after exactly {steps} steps. How many ways are there?"
            sub, hold = note or "Before the first step, there's one way to be at place 0. We've done nothing yet.", KEY if note else 3.0
        else:
            looks[steps, 0] = 'good'
            cap, sub, hold = f"After {steps} steps, there are {ways(e['rows'][-1][0])} to be at place 0.", note or "We counted the ways for each place, and never had to follow a single one of them.", END
        rows = [list(r) for r in e['rows']] + [[None] * places for _ in range(steps + 1 - len(e['rows']))]
        table = DPTableView(rows, row_labels=['start'] + [f'step {s}' for s in range(1, steps + 1)], col_labels=[str(i) for i in range(places)], styles=looks, max_cell=56 if paths else 64, font=20, gap=10, title='How many ways to be at place 0, 1, ...')
        if paths:
            side = Column([ChipsView([(p or 'start', 'good' if k in ('stay', 'right', 'left') and e['to'] == i and j >= len(e['paths'][i]) - e['new'] else 'plain') for j, p in enumerate(e['paths'][i])],
                                     title=f'Ways to place {i}', empty='(none)') for i in range(places)])
        else:
            side = MapView([('steps', str(steps)), ('array', f'{length:,}'), ('we need', str(places), 'window')], 'How many places?', headers=('what', 'how many'))
        sc.frame([table], cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:
        assert by_trying(*case) == want
    no_edge = lambda s, n: counting(s, s + 1)
    too_short = lambda s, n: counting(s, max(1, min(s // 2, n)))
    assert [no_edge(*c) for c, _ in SAMPLES] == [4, 2, 9] and [too_short(*c) for c, _ in SAMPLES] == [1, 1, 8]
    assert by_trying(*HARD_EDGE) == 50 and no_edge(*HARD_EDGE) == 51
    assert by_trying(HARD_SHORT[0], 10) == 9 and too_short(*HARD_SHORT) == 8
    return [
        (build(HARD_EDGE, 'Hard example: steps = 6, arrLen = 3. The right edge takes away exactly one way. Answer: 50.', NOTES_EDGE),
         "The limits allow a million places and only 500 steps, so why care about the right edge? LeetCode's first two examples pass without it. "
         "Here, exactly one way needs a fourth place: right, right, right, left, left, left. Ignore the edge, and you return 51 and not 50."),
        (build(HARD_SHORT, 'Hard example: steps = 4, arrLen = 1000000. Three places are enough, two are not. Answer: 9.', NOTES_SHORT),
         "A list with a million entries is a waste, so you cut it down to half the number of steps. But places start at 0: up to place 2, that's three places. "
         "With two, you lose the one way that goes as far as it can, and you return 8 and not 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: steps = 3, arrLen = 2. S = stay, R = right, L = left', paths=True)
    finish(sc, 1269, "Watch the numbers, not the paths. Every place passes its count on, and at the end, place 0 has collected all the ways back.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
