#!/usr/bin/env python3
"""#517 Super Washing Machines: the busiest gap or the fullest machine decides, and a real plan proves it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. After the answer, a plan found by a full search shows that
this many moves are enough. The two hard examples also run the wrong first attempts.
"""
import itertools
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 0, 5]                                                 # LeetCode example 1
SAMPLES = [(MAIN, 3), ([0, 3, 0], 2)]                            # example 3 is -1 before any limit is looked at

# Hard examples (interactive page only). Both first attempts pass LeetCode's examples.
# Notes are keyed by (kind of step, number of the machine), or by the kind alone, and hold the frame.
# 1) Looking only at the fullest machine.
HARD_GAP = [2, 2, 2, 0, 0, 0]
NOTES_GAP = {
    'share': "No machine is much too full here. So where's the bottleneck?",
    ('extra', 0): "That's true for the first three machines. None of them has more than one to give away.",
    ('flow', 2): "All three have to send their dress through this one gap. And it lets only one through per move.",
    'answer': "Look only at the fullest machine, and you'd say 1 move.",
}
# 2) Treating a shortage like a surplus: abs(extra).
HARD_SHORT = [6, 0, 6]
NOTES_SHORT = {
    'share': "The machine in the middle is missing 4. That's the largest difference in the row.",
    ('extra', 1): "But a machine can get two dresses in one move, one from each side. So a shortage isn't a limit by itself.",
    ('flow', 1): "Now you can see why: only 2 come from the left. The other 2 come from the right.",
    'answer': "Count the shortage of 4 as a limit as well, and you'd say 4 moves.",
}


def after(row):
    """Every row that one move can lead to, with the passes that were made: (from, to)."""
    n = len(row)
    for choice in itertools.product((0, 1, -1), repeat=n):
        passes = [(i, i + c) for i, c in enumerate(choice) if c]
        if all(row[a] and 0 <= b < n for a, b in passes):
            new = list(row)
            for a, b in passes:
                new[a] -= 1
                new[b] += 1
            yield tuple(new), passes


def plan(row):
    """The slow, certain answer: search through all rows. Returns the moves as (passes, row after)."""
    goal = (sum(row) // len(row),) * len(row)
    came, todo = {tuple(row): None}, deque([tuple(row)])
    while goal not in came:
        now = todo.popleft()
        for new, passes in sorted(after(now), key=lambda x: len(x[1])):      # few passes first, so nobody moves without need
            if new not in came:
                came[new] = (now, passes)
                todo.append(new)
    out, now = [], goal
    while came[now]:
        out.append((came[now][1], now))
        now = came[now][0]
    return out[::-1]


def fullest_only(row):
    """First attempt 1: only what a machine has too many."""
    return max(x - sum(row) // len(row) for x in row)


def with_abs(row):
    """First attempt 2: the gaps, and the difference of each machine in either direction."""
    extra = [x - sum(row) // len(row) for x in row]
    return max(max(map(abs, extra)), max(map(abs, itertools.accumulate(extra))))


def trace(machines):
    events = []
    st = dict(share=None, moves=0, extras=[], flows=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, share=st['share'], moves=st['moves'], extras=list(st['extras']), flows=list(st['flows']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findMinMoves(self, machines: list[int]) -> int:
            total = sum(machines)
            rec('start', total=total)
            if total % len(machines) != 0:
                return -1
            share = total // len(machines)
            st['share'] = share                                  # display only
            rec('share', total=total)

            moves = 0
            flow = 0
            for i, dresses in enumerate(machines):               # i: display only
                extra = dresses - share
                st['extras'].append(extra)                       # display only
                rec('extra', i=i, extra=extra, before=moves)
                flow += extra
                st['flows'].append(flow)                         # display only
                before = moves                                   # display only
                moves = max(moves, abs(flow), extra)
                st['moves'] = moves                              # display only
                rec('flow', i=i, extra=extra, flow=flow, before=before)
            try:                                                 # so the step is tied to the return line
                return moves
            finally:
                rec('answer')

    out = Solution().findMinMoves(list(machines))
    assert out == len(plan(machines))
    return events


def dresses(n):
    return '1 dress' if n == 1 else f'{n} dresses'


def nth(i, n):
    return 'last' if i == n - 1 else ['first', 'second', 'third', 'fourth', 'fifth', 'sixth'][i]


def words(e, row, notes, seen):
    k, n = e['kind'], len(row)
    note = notes.get((k, e.get('i')), notes.get(k, ''))
    if k == 'start':
        return f"There are {n} machines in a row, with {e['total']} dresses in all.", "In one move, each machine may pass one dress to a neighbor. All of them can do it at once.", STEP
    if k == 'share':
        return f"{e['total']} divided by {n} is {e['share']}. So every machine should end up with {dresses(e['share'])}.", note or "If that didn't come out even, the answer would be -1.", KEY if note else STEP
    if k == 'extra':
        x, who = e['extra'], nth(e['i'], n)
        if x > 0:
            return (f"The {who} machine has {x} too many. It can give away only one per move, so it needs at least {x} {'move' if x == 1 else 'moves'}.",
                    note or (f"That's {'one kind' if 'gap' not in seen else 'the other kind'} of limit: a machine that's too full." if 'full' not in seen else ''), KEY if note or 'full' not in seen else STEP)
        if x == 0:
            return f"The {who} machine has exactly its share.", note, STEP
        return f"The {who} machine is missing {-x}. It doesn't have to give anything away, so that's no limit.", note, KEY if note else STEP
    if k == 'flow':
        i, f = e['i'], e['flow']
        if i == n - 1:
            return "There's no gap after the last machine. All together, the numbers come out at 0.", note, STEP
        if f == 0:
            return "Up to here, the machines have exactly enough. Nothing has to cross this gap.", note, STEP
        who = 'The first machine has' if i == 0 else f'The first {i + 1} machines together have'
        if f > 0:
            cap = f"{who} {f} too many. So {dresses(f)} must go through this gap to the right."
        else:
            cap = f"{who} {-f} too few. So {dresses(-f)} must come through this gap from the right."
        return cap, note or (f"Only one can cross per move. That's {'one kind' if 'full' not in seen else 'the other kind'} of limit." if 'gap' not in seen else
                             f"The busiest place so far needs {e['moves']} moves." if e['moves'] > e['before'] else ''), KEY if note or 'gap' not in seen or e['moves'] > e['before'] else STEP
    if k == 'answer':
        m = e['moves']
        return f"The highest limit is {m}, so it takes at least {m} moves. And it never takes more.", note or "Everything happens at the same time, so the worst place decides.", KEY


def line(row, share, i=None, flows=(), extras=(), passes=()):
    n = len(row)
    nodes = {f'm{k}': (0.5 if n == 1 else 0.06 + 0.88 * k / (n - 1), 0.45) for k in range(n)}
    edges, hot = [], {}
    for g, f in enumerate(flows[:n - 1]):
        if f:
            edge = (f'm{g}', f'm{g + 1}') if f > 0 else (f'm{g + 1}', f'm{g}')
            edges.append((*edge, str(abs(f))))
            if g == i:
                hot[edge] = 'active'
    for a, b in passes:
        edges.append((f'm{a}', f'm{b}', '1'))
        hot[f'm{a}', f'm{b}'] = 'active'
    looks = {f'm{k}': 'good' if share is not None and v == share else 'gold' if share is not None and v > share else 'plain' for k, v in enumerate(row)}
    labels = {f'm{k}': 'enough' if x == 0 else f'{x} too many' if x > 0 else f'{-x} missing' for k, x in enumerate(extras)}
    rings = [(f'm{i}', ACTIVE)] if i is not None else []
    return GraphView(nodes, edges, directed=True, styles=looks, edge_styles=hot, labels=labels, text={f'm{k}': str(v) for k, v in enumerate(row)}, rings=rings, height=150)


def build(row, subtitle, notes=None):
    n = len(row)
    sc = Scene('#517 Super Washing Machines: find the bottleneck', subtitle, width=900, height=440)
    legend = [(style('gold')[1], 'too full'), (style('good')[1], 'has its share'), (style('plain')[1], 'not enough'), (ACTIVE, 'looking here')]
    seen = set()
    for e in trace(row):
        k = e['kind']
        cap, sub, hold = words(e, row, notes or {}, seen)
        if k == 'extra' and e['extra'] > 0:
            seen.add('full')
        if k == 'flow' and e['flow'] and e['i'] < n - 1:
            seen.add('gap')
        full, gap = max([x for x in e['extras']] + [0]), max([abs(f) for f in e['flows']] + [0])
        at = e.get('i')
        view = line(row, e['share'], at, e['flows'], e['extras'])
        sc.frame(view, cap, sub, hold, legend=legend, counters={'fullest machine': full, 'busiest gap': gap} if e['share'] is not None else None)
    moves = plan(row)
    now = tuple(row)
    share = sum(row) // n
    for k, (passes, new) in enumerate(moves, 1):
        cap = ("Let's check it with a real plan. " if k == 1 else '') + f"Move {k}: " + (f"{len(passes)} machines pass on one dress each." if len(passes) > 1 else "one machine passes on a dress.")
        sc.frame(line(now, share, passes=passes), cap, "Each arrow is one dress on its way to a neighbor." if k == 1 else '', STEP, legend=legend, counters={'move': k})
        now = new
    sc.frame(line(now, share), f"After {len(moves)} moves, every machine has {dresses(share)}. The answer is {len(moves)}.",
             "The plan needs exactly as many moves as the worst place.", END, legend=legend, counters={'moves': len(moves)})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for row, want in SAMPLES:                                    # both first attempts pass LeetCode's examples
        assert len(plan(row)) == fullest_only(row) == with_abs(row) == want
    assert (len(plan(HARD_GAP)), fullest_only(HARD_GAP)) == (3, 1)
    assert (len(plan(HARD_SHORT)), with_abs(HARD_SHORT)) == (2, 4)
    return [
        (build(HARD_GAP, 'Hard example: machines = [2,2,2,0,0,0]. Answer: 3.', NOTES_GAP),
         "Look only at the machine that has the most to give away. That passes all of LeetCode's examples. "
         "Here, no machine has more than one too many, so you'd say 1 move. But three dresses have to go through the gap in the middle."),
        (build(HARD_SHORT, 'Hard example: machines = [6,0,6]. Answer: 2.', NOTES_SHORT),
         "Take the largest difference from the share, no matter if it's too many or too few. That passes all of LeetCode's examples too. "
         "Here, the middle is missing 4, and you'd say 4 moves. But it gets two dresses per move, one from each side."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: machines = [1,0,5]')
    finish(sc, 517, "Watch the second gap. Three dresses have to come through it, one per move, and that decides how long everything takes.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
