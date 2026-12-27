#!/usr/bin/env python3
"""#470 Implement Rand10() Using Rand7(): two rolls pick one of 49 squares, and nine of them are thrown away.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The rolls are seeded, so every run gives the same animation.
"""
import os
import random
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# (calls of rand10, seed). With this seed, the results are 3, 8 and 10, as in LeetCode's third example.
MAIN = (3, 79532)
MAIN_ANSWER = [3, 8, 10]

# Hard examples (interactive page only). Notes are keyed by (call, round, kind of step).
HARD_ADD = (2, 5)
NOTES_ADD = {
    (1, 1, 'square'): "You might add the two rolls instead. But then all pairs with the same sum end up in one place, and some sums have more pairs than others.",
}
HARD_KEEP = (2, 5574)
NOTES_KEEP = {
    (1, 1, 'again'): "You might keep it, and count on: 41 would be a 1 again, 42 a 2, and so on. The last step shows what that does.",
    (1, 2, 'again'): "Bad luck can come twice in a row. The loop simply goes on, and no number gets an advantage from it.",
}


def added(a, b):
    """First attempt 1: add two rolls, and start at 1 again after 10."""
    total = a + b
    return total if total <= 10 else total - 10


def kept(a, b):
    """First attempt 2: use all 49 squares."""
    return ((a - 1) * 7 + b - 1) % 10 + 1


def used(a, b):
    """The solution, for one pair of rolls. None: roll again."""
    square = (a - 1) * 7 + b
    return (square - 1) % 10 + 1 if square <= 40 else None


def shares(rule):
    """How many of the 49 pairs of rolls lead to each result."""
    got = Counter(rule(a, b) for a in range(1, 8) for b in range(1, 8))
    return [got[k] for k in range(1, 11)]


def trace(n, seed):
    events, rolls, out = [], [], []
    dice = random.Random(seed)
    st = {'call': 0, 'round': 0}

    def rand7():
        rolls.append(dice.randint(1, 7))
        return rolls[-1]

    def rec(kind, **kw):
        events.append(dict(kind=kind, rolls=len(rolls), out=out[:], **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def rand10(self):
            while True:
                st['round'] += 1                                    # display only
                row = rand7() - 1
                rec('row', row=row)
                col = rand7()
                rec('col', row=row, col=col)
                square = row * 7 + col
                rec('square', row=row, col=col, square=square)
                if square <= 40:
                    out.append((square - 1) % 10 + 1)               # display only
                    rec('return', row=row, col=col, square=square)
                    return (square - 1) % 10 + 1
                else:                                               # display only
                    rec('again', row=row, col=col, square=square)

    obj, answers = Solution(), []
    for call in range(1, n + 1):
        st.update(call=call, round=0)
        answers.append(obj.rand10())
    pairs = [used(a, b) for a, b in zip(rolls[::2], rolls[1::2])]
    assert answers == out == [p for p in pairs if p]
    return events, out


def words(e, notes, seen):
    kind, row = e['kind'], e['row']
    note = notes.get((e['call'], e['round'], kind), '')
    first = kind not in seen
    seen.add(kind)
    if kind == 'row':
        start = f"Call {e['call']} of rand10. " if e['round'] == 1 else "We start again. "
        return start + f"rand7 gives {row + 1}, so we take row {row}.", \
            note or ("The rows are counted from 0. All seven rows have the same chance." if first else ''), KEY if first else STEP
    if kind == 'col':
        return f"rand7 gives {e['col']}, so we take column {e['col']}.", \
            note or ("The second roll knows nothing about the first one, so all 49 squares have the same chance." if first else ''), KEY if first else STEP
    if kind == 'square':
        return f"Row {row} times 7, plus {e['col']}: that's square {e['square']}.", note, KEY if note else STEP
    if kind == 'return':
        r = e['out'][-1]
        ok = "40 is the last square that counts." if e['square'] == 40 else f"{e['square']} is at most 40, so it counts."
        return f"{ok} It stands for the {r}, and we return {r}.", \
            note or (f"Four squares stand for the {r}: {r}, {r + 10}, {r + 20} and {r + 30}." if first else ''), KEY if first or note else STEP
    return f"{e['square']} is above 40, so we throw it away and roll both again.", \
        note or "There are nine such squares, and ten numbers can't share nine squares.", KEY


def board(looks, value=lambda r, c: r * 7 + c + 1):
    return TableView([[value(r, c) for c in range(7)] for r in range(7)], [f'row {r}' for r in range(7)],
                     [f'col {c}' for c in range(1, 8)], looks)


def build(case, subtitle, notes=None, rival=None):
    n, seed = case
    sc = Scene('#470 Rand10() from Rand7(): 49 squares, 40 of them count', subtitle, side_width=270, height=690)
    events, out = trace(n, seed)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('good')[1], 'counts'), (style('bad')[1], 'thrown away'), (style('muted')[1], '41 to 49')]
    spare = {(5, 5): 'muted', (5, 6): 'muted'} | {(6, c): 'muted' for c in range(7)}

    for i, e in enumerate(events):
        cap, sub, hold = words(e, notes, seen)
        looks, kind = dict(spare), e['kind']
        rows = [('first roll', e['row'] + 1, 'active' if kind == 'row' else None)]
        if kind == 'row':
            looks |= {(e['row'], c): 'window' for c in range(7)}
        else:
            looks[e['row'], e['col'] - 1] = {'return': 'good', 'again': 'bad'}.get(kind, 'active')
            rows.append(('second roll', e['col'], 'active' if kind == 'col' else None))
        if 'square' in e:
            rows.append(('square', e['square'], {'square': 'active', 'return': 'good', 'again': 'bad'}[kind]))
        rows.append(('rolls so far', e['rolls']))
        log = [(str(e['out'][j]) if j < len(e['out']) else '?', 'good' if j < len(e['out']) else 'active' if j == e['call'] - 1 else 'muted') for j in range(n)]
        last = i == len(events) - 1 and not rival
        if last:
            sub = 'On average, a call needs 2.45 rolls. The memory is always the same, a few small numbers.'
        sc.frame([ChipsView(log, title='Results of rand10()'), board(looks)], cap, sub, END if last else hold,
                 side=MapView(rows, 'This round', headers=('', '')), legend=legend)
    if rival:
        rule, name, cap1, sub1, look, cap2, sub2 = rival
        ours, theirs = shares(used), shares(rule)
        side = lambda st: MapView([(k, f'{v} of 49', st if v != 4 else None) for k, v in enumerate(theirs, 1)], name, headers=('result', 'pairs'))
        sc.frame([board({(r, c): 'bad' for r in range(7) for c in range(7) if look(r + 1, c + 1)}, lambda r, c: rule(r + 1, c + 1))],
                 cap1, sub1, KEY, side=side('bad'))
        table = TableView([ours, theirs], ['40 squares', name], [str(k) for k in range(1, 11)],
                          {(r, c): 'good' if not r else 'bad' if theirs[c] != 4 else 'plain' for r in range(2) for c in range(10)},
                          title='Pairs of rolls for each result, out of 49')
        sc.frame([table], cap2, sub2, END)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert shares(used) == [4] * 10
    assert shares(added) == [4, 4, 4, 4, 4, 5, 6, 7, 6, 5]
    assert shares(kept) == [5] * 9 + [4]
    assert all(1 <= rule(a, b) <= 10 for rule in (added, kept) for a in range(1, 8) for b in range(1, 8))    # allowed numbers only
    return [
        (build(HARD_ADD, 'Hard example: the same rolls, and why adding them up is not fair.', NOTES_ADD,
               (added, 'adding', "Here's the board if you add the two rolls and start at 1 again after 10. The 8 is on seven squares.",
                "All pairs with the sum 8 lie on one long diagonal, and other sums have shorter ones.", lambda a, b: added(a, b) == 8,
                "With 40 squares, each number has exactly four. With adding, the 8 has seven, and the 1 only four.",
                "The first five numbers do look fair. So check all ten, and count pairs of rolls instead of trying it a few times.")),
         "Adding two rolls gives only allowed numbers, and the first five even have equal chances. But the 8 comes up in 7 of 49 cases, "
         "and the 1 only in 4. The last two steps count the pairs."),
        (build(HARD_KEEP, 'Hard example: two bad rounds in a row, and why they have to go.', NOTES_KEEP,
               (kept, 'keep all', "Here's the board if you keep all 49 squares. The last nine give 1 to 9 a fifth square, and the 10 gets none.",
                "Every number but the 10 gains something.", lambda a, b: (a - 1) * 7 + b > 40,
                "With all 49 squares, 1 to 9 have five each, and the 10 has only four.",
                "So the 10 would come up in about 8 of 100 calls, and the others in about 10. That's hard to notice by trying it out.")),
         "It seems a waste to throw rolls away. But if you keep all 49 squares, the 10 comes up less often than the others. "
         "The difference is so small that a quick test won't show it."),
    ]


def main():
    args = cli()
    assert trace(*MAIN)[1] == MAIN_ANSWER
    sc = build(MAIN, 'Three calls of rand10(). Each square of the board has the same chance.')
    finish(sc, 470, "Watch what happens when the rolls land in the grey corner: that round doesn't count, and both rolls are repeated.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
