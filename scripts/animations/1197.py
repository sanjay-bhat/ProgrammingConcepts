#!/usr/bin/env python3
"""#1197 Minimum Knight Moves: let the squares spread out in waves, one move per wave.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (5, 5)                                                    # LeetCode example 2
SAMPLES = [((2, 1), 1), (MAIN, 4)]
JUMPS = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by the square being looked at, by ('wave', number), or by the kind of step, and hold the frame.
# 1) Folding the board, and then never stepping over the fold.
HARD_FOLD = (1, 1)
NOTES_FOLD = {
    'start': "The target is the diagonal neighbor. It looks close, but no single jump gets there.",
    (-1, 2): "This square is above row 0, outside the folded corner. And from here, one jump lands on the target.",
    'found': "If you never let the knight go below 0, you'd return 4.",
}
# 2) Using only the four jumps that lead towards the target's corner.
HARD_BACK = (1, 0)
NOTES_BACK = {
    'start': "The target is right next to the knight. A jump forward always goes too far.",
    ('wave', 2): "The target gets its number only now. None of the squares with a 1 or a 2 was the target.",
    'found': "One of the three jumps has to go backward. With forward jumps only, you'd never arrive.",
}


def whole_board(x, y):
    """The slow, certain answer: the same waves, but on the whole board, without folding or margins."""
    wave, seen, moves = {(0, 0)}, {(0, 0)}, 0
    while (x, y) not in wave:
        wave = {(r + dr, c + dc) for r, c in wave for dr, dc in JUMPS} - seen
        seen |= wave
        moves += 1
    return moves


def first_attempt(x, y, lowest=-2, jumps=JUMPS, limit=20000):
    """The notebook's search with one slip switched on. None: still searching after `limit` squares."""
    queue, seen = deque([(0, 0, 0)]), {(0, 0)}
    for _ in range(limit):
        r, c, moves = queue.popleft()
        if (r, c) == (x, y):
            return moves
        for dr, dc in jumps:
            at = r + dr, c + dc
            if min(at) >= lowest and at not in seen:
                seen.add(at)
                queue.append((*at, moves + 1))
    return None


def trace(x, y):
    events = []
    want = whole_board(x, y)
    came, wave = {(0, 0): None}, {(0, 0): 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, wave=dict(wave), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minKnightMoves(self, x, y):
            x, y = abs(x), abs(y)
            queue = deque([(0, 0, 0)])
            visited = {(0, 0)}
            moves_8 = [(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]
            rec('start')
            while queue:
                r, c, moves = queue.popleft()
                if r == x and c == y:
                    path, at = [], (r, c)                       # display only
                    while at:
                        path.append(at)
                        at = came[at]
                    try:                                        # so the step is tied to the return line
                        return moves
                    finally:
                        rec('found', at=(r, c), moves=moves, path=path[::-1])
                new, known, off = [], 0, 0                      # display only
                for dr, dc in moves_8:
                    nr, nc = r + dr, c + dc
                    off += nr < -2 or nc < -2                   # display only
                    known += (nr, nc) in visited                # display only
                    if nr >= -2 and nc >= -2 and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        queue.append((nr, nc, moves + 1))
                        new.append((nr, nc))                    # display only
                        came[nr, nc], wave[nr, nc] = (r, c), moves + 1
                rec('look', at=(r, c), moves=moves, new=new, known=known, off=off)
            return -1

    assert Solution().minKnightMoves(x, y) == want
    return events


def shorten(events):
    """Waves 0 and 1 square by square. After that, one step for all the squares of a wave."""
    out, waiting = [], []
    for k, e in enumerate(events):
        if e['kind'] != 'look' or e['moves'] < 2:
            out.append(e)
            continue
        waiting.append(e)
        n = events[k + 1]
        if n['kind'] != 'look' or n['moves'] != e['moves']:
            e.update(kind='wave', new=[s for w in waiting for s in w['new']], ats=[w['at'] for w in waiting])
            out.append(e)
            waiting = []
    return out


def sq(s):
    return f'({s[0]},{s[1]})'


def words(e, x, y, note):
    k = e['kind']
    if k == 'start':
        return (f"The knight stands on (0,0) and wants to get to {sq((x, y))}. How few jumps does it need?",
                note or "Each square gets a number: how many jumps it takes to get there.", KEY)
    if k == 'found':
        n = e['moves']
        return (f"We look at {sq((x, y))}, and that's the target. It has the number {n}, so the answer is {n}.",
                note or f"One way to do it: {', then '.join(sq(s) for s in e['path'])}.", END)
    if k == 'wave':
        n, hit = e['moves'], (x, y) in e['new']
        if (x, y) in e['wave'] and not hit:
            return (f"The target has its {e['wave'][x, y]} already, but it's still waiting its turn. We look from {len(e['ats'])} squares before it.",
                    'What they find is further away than the target, so it changes nothing.', STEP)
        return (f"The same for the squares with a {n}: {len(e['ats'])} of them. That gives us {len(e['new'])} new squares with a {n + 1}.",
                note or (f"One of them is the target, {sq((x, y))}." if hit else f"The target isn't one of them. So {n + 1} jumps aren't enough."),
                KEY if note or hit else STEP)
    new, r = len(e['new']), e['at']
    if r == (0, 0):
        return ("From the start, the knight can jump to eight squares. They all get a 1.",
                "The rows and columns with -1 and -2 are the margin. The knight may step there, but not beyond.", KEY)
    skipped = []
    if e['known']:
        skipped.append(f"{e['known']} {'was' if e['known'] == 1 else 'were'} there already")
    if e['off']:
        skipped.append(f"{e['off']} {'is' if e['off'] == 1 else 'are'} beyond the margin")
    first = r == (1, 2)
    return (f"From {sq(r)}, there are no new squares." if not new else f"From {sq(r)}, there's 1 new square. It gets a 2." if new == 1 else
            f"From {sq(r)}, there are {new} new squares. They get a 2.",
            note or ("The start was there already, with a 0. Its number can't get any better, so we leave it alone." if first else
                     f"Of the others, {' and '.join(skipped)}."), KEY if note or first else 1.3)


def build(target, subtitle, notes=None, last=6):
    x, y = target
    lines = list(range(-2, last + 1))
    sc = Scene('#1197 Minimum Knight Moves: one wave per jump', subtitle, side_width=230)
    legend = [(ACTIVE, 'looking from here'), (style('gold')[1], 'just reached'), (CURSOR, 'target')]
    for e in shorten(trace(x, y)):
        k = e['kind']
        key = e['at'] if k == 'look' else ('wave', e['moves']) if k == 'wave' else k
        note = (notes or {}).get(key, '')
        wave, cells = e['wave'], {}
        for r in lines:
            for c in lines:
                s = r, c
                if s in e.get('new', ()):
                    cells[r + 2, c + 2] = 'gold'
                elif s == e.get('at') and k == 'look' or s in e.get('ats', ()):
                    cells[r + 2, c + 2] = 'active'
                elif s in e.get('path', ()):
                    cells[r + 2, c + 2] = 'good'
                elif s in wave:
                    cells[r + 2, c + 2] = 'window'
                elif min(s) < 0:
                    cells[r + 2, c + 2] = 'muted'
        arrows = []
        if k == 'found':
            arrows = [((a[0] + 2, a[1] + 2), (b[0] + 2, b[1] + 2)) for a, b in zip(e['path'], e['path'][1:])]
        board = TableView([[wave.get((r, c)) for c in lines] for r in lines], row_labels=lines, col_labels=lines,
                          styles=cells, rings=[((x + 2, y + 2), CURSOR)], arrows=arrows)
        top = max(wave.values())
        rows = [(f'{n} jump{"" if n == 1 else "s"}', str(sum(v == n for v in wave.values())),
                 *(['gold'] if n == top and k in ('look', 'wave') else [])) for n in range(top + 1)]
        cap, sub, hold = words(e, x, y, note)
        sc.frame([board], cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Waves', headers=('after', 'squares')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    forward = [(1, 2), (2, 1), (-1, 2), (2, -1)]
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert whole_board(*a) == first_attempt(*a) == want
        assert first_attempt(*a, lowest=0) == first_attempt(*a, jumps=forward) == want
    assert whole_board(*HARD_FOLD) == 2 and first_attempt(*HARD_FOLD, lowest=0) == 4
    assert whole_board(*HARD_BACK) == 3 and first_attempt(*HARD_BACK, jumps=forward) is None
    return [
        (build(HARD_FOLD, 'Hard example: x = 1, y = 1. The way there leaves the corner. Answer: 2.', NOTES_FOLD, last=4),
         "Fold the board into one corner, and then only allow squares with no negative number. That passes both of LeetCode's examples. "
         "But the only ways to (1,1) with two jumps go through (-1,2) or (2,-1). Without the margin, you'd return 4. The answer is 2."),
        (build(HARD_BACK, 'Hard example: x = 1, y = 0. The square next door. Answer: 3.', NOTES_BACK, last=5),
         "Use only the four jumps that bring the two numbers up in total. That passes both examples too, because there the knight never has to go back. "
         "For (1,0) it doesn't work: after one forward jump, you're too far already, and the search never ends. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: x = 5, y = 5. The board goes on, we only show a part of it.')
    finish(sc, 1197, "Watch the numbers spread out from the start: when the target gets its number, there can't be a shorter way, because all shorter ways have been tried.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
