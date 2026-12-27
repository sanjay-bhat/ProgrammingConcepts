#!/usr/bin/env python3
"""#351 Android Unlock Patterns: draw a pattern dot by dot, count it, and take it back.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (1, 2)                                                    # LeetCode example 2, answer 65

# Hard example (interactive page only). "Never jump over a dot" passes both of LeetCode's
# examples, because with one or two dots there's no jump that could be allowed.
HARD = (3, 3)
NOTES_HARD = {
    'start': "With three dots, something new can happen: a dot in the way can already be used.",
    (1, 2): "8 is missing: the line from 2 to 8 runs over 5, and 5 isn't used.",
    (2, 1): "The line from 1 to 3 runs over 2, and 2 is already part of the pattern. So 3 is allowed here.",
    (2, 3): "The same again, mirrored: 3 to 1 runs over 2, and 2 is used.",
    (5, 1): "The long diagonal: 5 is used, so the line from 1 to 9 is allowed.",
    (5, 4): "4 to 6 runs over 5. That's allowed as well, because 5 came first.",
    'done': "If you never allow a jump, you lose 16 patterns and get 304.",
}
LINES = ((1, 2, 3), (4, 5, 6), (7, 8, 9), (1, 4, 7), (2, 5, 8), (3, 6, 9), (1, 5, 9), (3, 5, 7))
SPOT = {str(d): (0.18 + 0.32 * ((d - 1) % 3), (d - 1) // 3 / 2) for d in range(1, 10)}
KIND = {1: 'corner', 2: 'side', 5: 'centre'}


def by_checking(m, n, jumps=True):
    """The slow, certain answer: every order of m to n dots, checked line by line. jumps=False is the first attempt."""
    between = {frozenset((a, b)): c for a, c, b in LINES}
    found = 0
    for k in range(m, n + 1):
        for q in itertools.permutations(range(1, 10), k):
            over = [(i, between.get(frozenset(q[i:i + 2]))) for i in range(k - 1)]
            found += all(c is None or (jumps and c in q[:i]) for i, c in over)
    return found


def trace(m, n):
    events, calls, starts = [], [], {}
    single = n <= 2                                              # show every last dot on its own, or all of them in one step

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[tuple(c) for c in calls], starts=dict(starts), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numberOfPatterns(self, m: int, n: int) -> int:
            between = [[0] * 10 for _ in range(10)]
            for a, middle, b in ((1, 2, 3), (4, 5, 6), (7, 8, 9),
                                 (1, 4, 7), (2, 5, 8), (3, 6, 9),
                                 (1, 5, 9), (3, 5, 7)):
                between[a][b] = between[b][a] = middle
            rec('start')
            used = [False] * 10

            def count(dot: int, length: int) -> int:
                calls.append([dot, 0])                           # display only
                total = 1 if length >= m else 0
                calls[-1][1] = total                             # display only
                if length == n:
                    if single:                                   # display only
                        rec('full')
                    calls.pop()                                  # display only
                    return total

                used[dot] = True
                rec('enter', length=length)
                ends, over = [], []                              # display only
                for nxt in range(1, 10):
                    middle = between[dot][nxt]
                    if not used[nxt] and (middle == 0 or used[middle]):
                        total += count(nxt, length + 1)
                        calls[-1][1] = total                     # display only
                        ends.append(nxt)                         # display only
                        over += [(nxt, middle)] * bool(middle)   # display only
                    elif not used[nxt] and (single or length + 1 < n):       # display only
                        rec('blocked', to=nxt, middle=middle)
                if not single and length + 1 == n:               # display only
                    rec('ends', ends=ends, over=over)
                used[dot] = False
                if length == 1:                                  # display only
                    starts[dot] = total                          # display only
                    rec('back', dot=dot, total=total)
                calls.pop()                                      # display only
                return total

            try:                                                 # so the last step is tied to the return line
                return 4 * count(1, 1) + 4 * count(2, 1) + count(5, 1)
            finally:
                rec('done', total=4 * starts[1] + 4 * starts[2] + starts[5])

    assert Solution().numberOfPatterns(m, n) == events[-1]['total'] == by_checking(m, n)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, m, n, notes, seen):
    kind, path = e['kind'], [d for d, _ in e['calls']]
    if kind == 'start':
        size = f"with {m} to {n} dots" if m < n else f"with exactly {n} dots"
        return (f"Count all patterns {size}. The table knows the eight pairs with a dot in between.",
                notes.get('start') or "A line may run over a dot only if that dot is already used. For 1 and 3, that's 2. For 1 and 9, it's 5.", KEY)
    if kind == 'enter' and len(path) == 1:
        d = path[0]
        more = {1: "The other three corners are the same if you turn the square. So we count one, and multiply by 4 later.",
                2: "The four dots at the sides are the same, too. One of them is enough.",
                5: "There's only one centre, so this count isn't multiplied."}[d]
        return (f"Start at {d}, {'the' if d == 5 else 'a'} {KIND[d]}." + (" One dot is a pattern already, so the count is 1." if m == 1 else ""), more, KEY)
    if kind == 'enter':
        return (f"Go from {path[-2]} to {path[-1]}, and mark it as used. That's {len(path)} dots, not enough yet.", '', QUICK * 1.6)
    if kind == 'full':
        return (f"{path[-2]} to {path[-1]}: nothing in the way. That's a pattern, and {n} dots are the limit. Go back to {path[-2]}.", '', QUICK * 1.8)
    if kind == 'blocked':
        first = 'blocked' not in seen
        seen.add('blocked')
        return (f"{path[-1]} to {e['to']}: the line runs over {e['middle']}, and {e['middle']} isn't used. That's not allowed.",
                "The dot in between has to come first. That's the special rule of this problem." if first else '', KEY if first else STEP)
    if kind == 'ends':
        note = notes.get(tuple(path), '')
        return (f"After {path[0]} and {path[1]}, the third dot can be {listed(e['ends'])}. That's {len(e['ends'])} patterns.", note, KEY if note else STEP)
    if kind == 'back':
        d = e['dot']
        return (f"Every way from {d} is counted: {e['total']} patterns. Take the mark off {d}, so that others can use it.",
                "" if d == 5 else f"All four {KIND[d]}s together have 4 times {e['total']}, so {4 * e['total']}.", KEY if d == 1 else STEP + .6)
    s = e['starts']
    return (f"4 times {s[1]}, plus 4 times {s[2]}, plus {s[5]}. The answer is {e['total']}.", notes.get('done') or
            "Three starts were enough for all nine dots.", END)


def build(case, subtitle, notes=None):
    m, n = case
    sc = Scene('#351 Android Unlock Patterns: draw, count, take back', subtitle, side_width=250)
    legend = [(ACTIVE, 'where we are'), (style('good')[1], 'used'), (REJECT, 'not allowed')]
    seen = set()
    for e in trace(m, n):
        path = [str(d) for d, _ in e['calls']]
        edges = list(zip(path, path[1:]))
        look = {d: 'good' for d in path[:-1]}
        lines = {x: 'good' for x in edges}
        if path:
            look[path[-1]] = 'active'
        if e['kind'] == 'full':
            look[path[-1]] = 'good'
        if e['kind'] == 'blocked':
            edges.append((path[-1], str(e['to'])))
            lines[edges[-1]] = 'bad'
            look[str(e['middle'])] = 'bad'
        if e['kind'] == 'ends':
            for d in e['ends']:
                edges.append((path[-1], str(d)))
                lines[edges[-1]] = 'gold' if d in dict(e['over']) else 'window'
                look[str(d)] = 'gold' if d in dict(e['over']) else 'window'
        rows = [(f"{KIND[d]} {d}", (f"{t} × 4" if d != 5 else str(t)), 'good') for d, t in e['starts'].items()]
        open_calls = [(f"at {d}: {t} so far", 'active' if i == len(e['calls']) - 1 else 'good') for i, (d, t) in enumerate(e['calls'])]
        cap, sub, hold = words(e, m, n, notes or {}, seen)
        sc.frame(GraphView(SPOT, edges, styles=look, edge_styles=lines, height=330), cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Counted starts', headers=('start', 'patterns'), empty='(none yet)') if e['kind'] in ('back', 'done', 'start') else
                 StackView(open_calls, 'The drawing so far', note='last dot on top'),
                 counters={'answer': e['total']} if e['kind'] == 'done' else None)
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for case, want in (((1, 1), 9), ((1, 2), 65)):               # the first attempt passes LeetCode's examples
        assert by_checking(*case) == by_checking(*case, jumps=False) == want
    assert by_checking(*HARD) == 320 and by_checking(*HARD, jumps=False) == 304
    return (build(HARD, 'Hard example: m = 3, n = 3. Exactly three dots. Answer: 320. Gold = a jump that is allowed.', NOTES_HARD),
            "Read the rule as \"never jump over a dot\", and you still pass both of LeetCode's examples. With one or two dots, every jump is forbidden "
            "anyway. With three dots, 2, 1, 3 is a real pattern, because 2 is already used. Without the jumps, you'd get 304. The right answer is 320.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: m = 1, n = 2. Patterns with one or two dots.')
    finish(sc, 351, "Watch the line from 1 to 3. It runs over 2, and 2 isn't used yet, so it's not allowed. That one check is the whole rule.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
