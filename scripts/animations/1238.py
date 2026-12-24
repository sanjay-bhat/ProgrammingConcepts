#!/usr/bin/env python3
"""#1238 Circular Permutation in Binary Representation: a round trip along the edges of a cube.

The trace comes from running the notebook's Python solution: the numbers it works with are ints that
report each XOR, so the algorithm line itself is unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, 2)                                                    # LeetCode example 2
SAMPLES = [(2, 3), (3, 2)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by i, or by 'start' / 'done', and hold the frame.
# 1) Walking on to the smallest free number, and never looking at the way home.
HARD_HOME = (3, 0)
NOTES_HOME = {
    'start': 'Suppose you always walk to the smallest free number. From 0, that gives you 0, 1, 3, 2, 6, 4, 5, 7.',
    5: 'Here the two ways part. From 6, the smallest free number is 4. But then the 7 comes last, and 7 is three bits away from 0.',
    'done': 'The other walk is a perfectly good path, but not a circle: from 7 to 0, all three bits change.',
}
# 2) Walking on to the largest free number.
HARD_STUCK = (4, 1)
NOTES_STUCK = {
    'start': 'Suppose you always walk to the largest free number. That works for both of LeetCode\'s examples. Here it gets stuck.',
    1: 'The other walk goes to 9 first, not to 0. After 14 numbers it stands on 5, and all the neighbors of 5 are used.',
    'done': 'The other walk never gets to 0 and 2. The formula never has to choose, so it can\'t get stuck.',
}


def valid(p, n, start):
    """Everything that the problem asks for."""
    return p[0] == start and sorted(p) == list(range(1 << n)) and all(bin(p[i] ^ p[i - 1]).count('1') == 1 for i in range(len(p)))


def walk(n, start, pick):
    """The first attempts: keep walking to a free neighbor, the smallest one (min) or the largest one (max)."""
    p = [start]
    while True:
        free = [x for b in range(n) if (x := p[-1] ^ (1 << b)) not in p]
        if not free:
            return p
        p.append(pick(free))


def trace(n, start):
    events, done = [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, p=list(done), **kw))

    class Start(int):                                           # start ^ i, and it remembers i
        def __xor__(self, i):
            half = Half(int(self) ^ i)
            half.i = i
            return half

    class Half(int):                                            # ... ^ (i >> 1), which completes the number
        def __xor__(self, shifted):
            done.append(int(self) ^ shifted)
            rec('step', i=self.i, gray=self.i ^ shifted, shifted=shifted)
            return done[-1]

    # ---- the notebook's solution, line for line ----
    class Solution:
        def circularPermutation(self, n: int, start: int) -> list[int]:
            return [start ^ i ^ (i >> 1) for i in range(1 << n)]

    rec('start')
    p = Solution().circularPermutation(n, Start(start))
    assert p == done and valid(p, n, start)
    rec('done')
    return events


def spots(n):
    """Every number is a corner. Neighbors differ in one bit, so each bit has its own direction."""
    if n == 4:                                                  # a small cube inside a large one, placed so that no line runs through a number
        return {0: (.28, .60), 1: (.68, .55), 2: (.33, .36), 3: (.73, .31), 4: (.48, .67), 5: (.88, .62), 6: (.53, .43), 7: (.93, .38),
                8: (0, 1), 9: (.60, .98), 10: (0, .13), 11: (.61, .12), 12: (.39, .88), 13: (1, .87), 14: (.40, .02), 15: (1, 0)}
    pos = {}
    for v in range(1 << n):
        b = [v >> k & 1 for k in range(3)]
        pos[v] = (0.66 * b[0] + 0.34 * b[2], 1 - 0.66 * b[1] - 0.34 * b[2])
    return pos


def words(e, n, start, notes):
    k = e['kind']
    bits = lambda v: format(v, f'0{n}b')
    if k == 'start':
        return (f'All the numbers from 0 to {(1 << n) - 1}. A line joins two numbers that differ in one bit.',
                notes.get(k) or f'We need a round trip along the lines that starts at {start} and visits each number once.', KEY)
    if k == 'done':
        a, b = e['p'][-1], e['p'][0]
        return (f'From {a} back to {b}, only one bit changes as well. The circle is closed!',
                notes.get(k) or f'The answer is {", ".join(map(str, e["p"]))}.', END)
    i, p = e['i'], e['p']
    if i == 0:
        return (f'i is 0. Its code is {bits(0)}, so no bit of start is flipped. We begin at {p[0]}.',
                'Anything XOR 0 stays the same. So the first number is always start.', KEY)
    head = f"i is {i}, in binary {bits(i)}. Its code is {bits(e['gray'])}. Flip these bits of {bits(start)}, and you get {p[-1]}."
    changed = p[-1] ^ p[-2]
    sub = notes.get(i)
    if not sub:
        sub = (f'From {p[-2]} to {p[-1]}, only the bit that is worth {changed} changes.' if i != 1 else
               'The code is i XOR i shifted right by one. For 1, that is 1 XOR 0.')
    turn = i == 1 << (n - 1)                                    # the step into the second half
    return head, sub, KEY if turn or i in notes else 1.9


def build(n, start, subtitle, notes=None):
    sc = Scene('#1238 Circular Permutation in Binary Representation', subtitle, side_width=290)
    pos = spots(n)
    edges = [(v, v ^ 1 << b) for v in pos for b in range(n) if not v >> b & 1]
    legend = [(ACTIVE, 'just added'), (style('good')[1], 'on the way so far')]
    for e in trace(n, start):
        p = e['p']
        looks = {v: 'good' for v in p}
        lines = {(a, b): 'good' for a, b in zip(p, p[1:])}
        if e['kind'] == 'step':
            looks[p[-1]] = 'active'
            if len(p) > 1:
                lines[(p[-2], p[-1])] = 'active'
        elif e['kind'] == 'start':
            looks[start] = 'active'
        else:
            lines[(p[-1], p[0])] = 'active'
        rows = [(f'{i} = {i:0{n}b}', f'{i ^ i >> 1:0{n}b} → {v}', *(['active'] if e['kind'] == 'step' and i == len(p) - 1 else [])) for i, v in enumerate(p)]
        cap, sub, hold = words(e, n, start, notes or {})
        sc.frame([GraphView(pos, edges, styles=looks, edge_styles=lines, labels={v: f'{v:0{n}b}' for v in pos}, height=390)],
                 cap, sub, hold, side=MapView(rows, f'start = {start} = {start:0{n}b}', headers=('i', 'code → p')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, s in SAMPLES:                                        # both walks pass LeetCode's examples
        assert valid(walk(n, s, min), n, s) and valid(walk(n, s, max), n, s)
    assert walk(*HARD_HOME, min) == [0, 1, 3, 2, 6, 4, 5, 7] and not valid(walk(*HARD_HOME, min), *HARD_HOME)
    stuck = walk(*HARD_STUCK, max)
    assert len(stuck) == 14 and stuck[1] == 9 and stuck[-1] == 5 and set(range(16)) - set(stuck) == {0, 2}
    return [
        (build(*HARD_HOME, 'Hard example: n = 3, start = 0. One valid answer: [0,1,3,2,6,7,5,4].', NOTES_HOME),
         "Always walk to the smallest number that's one bit away and still free. That passes both of LeetCode's examples. Here it visits all eight numbers too, but it ends "
         "at 7, and from 7 back to 0 three bits change. The last number and the first one have to be neighbors as well."),
        (build(*HARD_STUCK, 'Hard example: n = 4, start = 1. Sixteen numbers, and each one has four neighbors.', NOTES_STUCK),
         "Always walk to the largest free neighbor instead. That passes both examples too. With 16 numbers, it runs into a dead end after 14 of them. "
         "A search would have to go back and try again. The formula simply counts to 15."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 2: n = 3, start = 2. Any valid order is accepted; this one differs from the one LeetCode shows.')
    finish(sc, 1238, "Watch the bits of the code: from one i to the next, exactly one of them changes. That's why we never leave the lines of the cube.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
