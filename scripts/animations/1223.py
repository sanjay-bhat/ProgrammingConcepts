#!/usr/bin/env python3
"""#1223 Dice Roll Simulation: count the sequences by their last face and the length of its run.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, [1, 1, 1, 2, 2, 3])                                   # LeetCode example 3
SAMPLES = [((2, [1, 1, 2, 2, 2, 3]), 34), ((2, [1] * 6), 30), (MAIN, 181)]
MOD = 10**9 + 7

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the kind of step, or by (roll, face, run) of a cell in the new table, and hold the frame.
# 1) The shortcut without run lengths, which subtracts too much.
HARD_SHORTCUT = (4, [1, 1, 1, 2, 2, 3])
NOTES_SHORTCUT = {
    'start': 'One roll more than in the example. That is where a popular shortcut goes wrong for the first time.',
    (4, 4, 2): "The 5 sequences in the red cell get lost, because a third 4 isn't allowed. The shortcut would take away 6 here.",
    (4, 5, 2): "Again, only 5 get lost. The sixth one began with 5, 5, 5. That was thrown out a roll ago, so it can't be taken away again.",
    'done': "The shortcut takes away one sequence too many for face 4 and one for face 5. You'd return 989.",
}
# 2) No "+ MOD" before the remainder, in a language where the remainder of a negative number is negative.
HARD_NEGATIVE = (13, [1, 1, 2, 2, 2, 3])
SHOW_ROLLS = (2, 3, 7, 12, 13)                                   # these get a step of their own
SHOW_FACES = (1, 3, 6)                                           # in the last roll
NOTES_NEGATIVE = {
    'start': 'The limits of the first example, but 13 rolls. Watch the total. It grows about 5.6 times with each roll.',
    (13, 1, 1): "The total is smaller than the part that we subtract. That's possible, because both are only remainders.",
    'done': "In C# or Go, without adding MOD first, you'd return a negative number of sequences: -58608458.",
}


def by_listing(n, limits):
    """The slow, certain answer: every sequence, one by one."""
    return sum(all(len(list(g)) <= limits[f] for f, g in itertools.groupby(s))
               for s in itertools.product(range(6), repeat=n))


def shortcut(n, limits):
    """First attempt: no run lengths. Subtract whatever ended in f as many rolls ago as the limit says."""
    ends, totals = [[0] * 6, [1] * 6], [1, 6]
    for i in range(2, n + 1):
        ends.append([(totals[-1] - (ends[i - m][f] if i > m else 0)) % MOD for f, m in enumerate(limits)])
        totals.append(sum(ends[-1]) % MOD)
    return totals[n]


def without_mod(n, limits):
    """First attempt: the notebook's solution as C# runs it when the + MOD is missing."""
    def rest(x):
        return x % MOD if x >= 0 else -(-x % MOD)                # C#, Go and Rust keep the sign

    def add(row):
        s = 0
        for x in row:
            s = rest(s + x)
        return s

    dp = [[1] + [0] * (m - 1) for m in limits]
    for _ in range(2, n + 1):
        total = add(x for row in dp for x in row)
        dp = [[rest(total - add(row))] + row[:-1] for row in dp]
    return add(x for row in dp for x in row)


def trace(n, rollMax):
    events = []
    roll, old, new = 1, [], None

    def rec(kind, **kw):
        events.append(dict(kind=kind, roll=roll, old=[r[:] for r in old], new=[r[:] for r in new] if new else None, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def dieSimulator(self, n, rollMax):
            nonlocal roll, old, new                              # display only
            MOD = 10**9 + 7
            max_r = max(rollMax)
            dp = [[0] * (max_r + 1) for _ in range(6)]
            for f in range(6): dp[f][1] = 1
            old = dp                                             # display only
            rec('start')
            for _ in range(2, n + 1):
                nxt = [[0] * (max_r + 1) for _ in range(6)]
                roll, new = roll + 1, nxt                        # display only
                total = sum(dp[f][c] for f in range(6) for c in range(1, rollMax[f]+1)) % MOD
                rec('total', total=total)
                for f in range(6):
                    f_total = sum(dp[f][c] for c in range(1, rollMax[f]+1)) % MOD
                    nxt[f][1] = (total - f_total + MOD) % MOD
                    rec('fresh', f=f, c=1, total=total, f_total=f_total)
                    for c in range(2, rollMax[f] + 1):
                        nxt[f][c] = dp[f][c - 1]
                        rec('longer', f=f, c=c, limit=rollMax[f])
                dp = nxt
                old, new = dp, None                              # display only
            try:                                                 # so the step is tied to the return line
                return sum(dp[f][c] for f in range(6) for c in range(1, rollMax[f]+1)) % MOD
            finally:
                rec('done')

    result = Solution().dieSimulator(n, rollMax)
    events[-1]['answer'] = result
    if n <= 6:
        assert result == by_listing(n, rollMax)
    return events


def times(k):
    return {1: 'once', 2: 'twice', 3: 'three times'}[k]


def words(e, note):
    k = e['kind']
    if k == 'start':
        return ('After one roll, there are six sequences: one for each face, and each face has come up once.',
                note or 'A dot marks a run that the limit of this face forbids. There is no place for it in the table.', KEY if note else STEP)
    if k == 'done':
        return f"Add up the whole table: {e['answer']:,}. That's the answer.", note, END
    if k == 'total':
        return (f"Now roll number {e['roll']}. Together, there are {e['total']:,} sequences so far.",
                note or 'The new table on the right starts out empty.' if e['roll'] < 4 else note, STEP)
    face = e['f'] + 1
    if k == 'fresh':
        cap = f"A new run of face {face}: {e['total']:,} minus the {e['f_total']:,} that end{'s' if e['f_total'] == 1 else ''} in a {face}."
        value = e['new'][e['f']][1]
        if e['total'] < e['f_total']:
            return cap, note or f"That's negative as well. Add 1,000,000,007, and it becomes {value:,}.", KEY if note else STEP
        sub = f"That leaves {value:,}. Before a new run of 1s, there has to be another face."
        if face > 1 or e['roll'] > 2:
            sub = f'That leaves {value:,}.'
        return cap, note or sub, KEY if note or face == 1 and e['roll'] == 2 else 0.9
    v = e['new'][e['f']][e['c']]
    cap = f"Face {face}, {times(e['c'])} in a row: the run was one shorter before. Copy the {v:,}."
    sub = 'The same face again only makes the run longer. It adds no new choice.' if e['roll'] == 2 and face == 4 else ''
    lost = e['old'][e['f']][e['c']] if e['c'] == e['limit'] else 0
    if lost and e['roll'] == 3 and face == 4:
        sub = f"The {lost} in the red cell gets lost. This run has reached its limit, so there's no place to move to."
    return cap, note or sub, KEY if note or sub else 1.1


def build(run, subtitle, notes=None, rolls=None):
    n, limits = run
    top = max(limits)
    sc = Scene('#1223 Dice Roll Simulation: last face and length of its run', subtitle, side_width=360)
    legend = [(ACTIVE, 'being filled'), (style('window')[1], 'added up or copied'), (style('bad')[1], 'subtracted or lost')]
    cols = [f'{c}x' for c in range(1, top + 1)]
    faces = [f'face {f + 1}' for f in range(6)]
    for e in trace(n, limits):
        k = e['kind']
        if k == 'longer' and e['new'][e['f']][e['c']] == 0:
            continue                                             # nothing there to copy yet
        if rolls and k not in ('start', 'done') and (e['roll'] not in rolls or k != 'total'):
            continue                                             # only the totals of these rolls, then the last one in detail
        key = k if k in ('start', 'done') else (e['roll'], e['f'] + 1, e['c']) if k != 'total' else (e['roll'],)
        cap, sub, hold = words(e, (notes or {}).get(key, ''))

        def show(table):
            return [[('·' if c > limits[f] else table[f][c] if table else None) for c in range(1, top + 1)] for f in range(6)]

        blank = {(f, c - 1): 'muted' for f in range(6) for c in range(limits[f] + 1, top + 1)}
        left, right = dict(blank), dict(blank)
        if k == 'fresh':
            for f in range(6):
                for c in range(limits[f]):
                    left[f, c] = 'bad' if f == e['f'] else 'window'
        if k == 'longer':
            left[e['f'], e['c'] - 2] = 'window'
            if e['c'] == e['limit'] and e['old'][e['f']][e['c']]:
                left[e['f'], e['c'] - 1] = 'bad'
        if k == 'done':
            left.update({(f, c): 'good' for f in range(6) for c in range(limits[f])})
        new = show(e['new'])
        if e['new']:                                             # cells that aren't filled yet stay empty
            upto = (e.get('f', -1), e.get('c', 0))
            new = [[v if v == '·' or (f, c + 1) <= upto else None for c, v in enumerate(row)] for f, row in enumerate(new)]
            if k != 'total':
                right[e['f'], e['c'] - 1] = 'active'
        side = TableView(new, faces, cols, styles=right, title=f"After roll {e['roll']}") if e['new'] else None
        sc.frame([TableView(show(e['old']), faces, cols, styles=left, title=f"After roll {e['roll'] - bool(e['new'])}")],
                 cap, sub, hold, side=side, legend=legend)
    return sc


def build_large(run, subtitle, notes):
    """The same trace for large numbers: one line per face, and no single cells."""
    n, limits = run
    sc = Scene('#1223 Dice Roll Simulation: remainders and subtraction', subtitle)
    legend = [(ACTIVE, 'this face')]
    for e in trace(n, limits):
        k = e['kind']
        if k == 'longer' or k == 'total' and e['roll'] not in SHOW_ROLLS \
                or k == 'fresh' and (e['roll'] < n or e['f'] + 1 not in SHOW_FACES):
            continue
        key = k if k in ('start', 'done') else (e['roll'], e['f'] + 1, e['c']) if k == 'fresh' else (e['roll'],)
        cap, sub, hold = words(e, notes.get(key, ''))
        if k == 'start':
            cap = 'After one roll, one sequence ends in each face. Here we only look at the sum for each face.'
        if k == 'total':
            true = {12: "The real number is 1,058,258,965. That's more than the modulus, so only the remainder is left."}
            sub, hold = true.get(e['roll'] - 1, ''), KEY if e['roll'] - 1 in true else STEP
        rows = []
        for f in range(6):
            ends = sum(e['old'][f]) % MOD
            rows.append((f'end in face {f + 1}', f'{ends:,}', *(['good'] if k == 'done' else ['active'] if k == 'fresh' and e['f'] == f else [])))
        total = sum(map(sum, e['old'])) % MOD
        made = [(f'new run of {f + 1}', f"{e['new'][f][1]:,}", *(['active'] if e['f'] == f else [])) for f in range(e['f'] + 1)] if k == 'fresh' else []
        sc.frame([MapView(rows, f"Sequences after roll {e['roll'] - bool(e['new'])}", headers=('that', 'how many (remainder)'))], cap, sub, hold,
                 side=MapView([('total', f'{total:,}'), *made], 'Computed', headers=('what', 'value')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for run, want in SAMPLES:                                    # both first attempts pass LeetCode's examples
        assert by_listing(*run) == shortcut(*run) == without_mod(*run) == want
    assert by_listing(*HARD_SHORTCUT) == 991 and shortcut(*HARD_SHORTCUT) == 989
    assert trace(*HARD_NEGATIVE)[-1]['answer'] == 941391549 and without_mod(*HARD_NEGATIVE) == -58608458
    assert trace(12, HARD_NEGATIVE[1])[-1]['answer'] == 1058258965 - MOD
    return [
        (build(HARD_SHORTCUT, 'Hard example: n = 4, rollMax = [1,1,1,2,2,3]. Answer: 991.', NOTES_SHORTCUT),
         "Leave out the run lengths. For each face, take the total, and subtract the sequences that ended in it two rolls ago if its limit is 2, or three rolls ago if it's 3. "
         "That passes all three of LeetCode's examples. But some of those sequences broke the limit earlier, and you subtract them a second time. With four rolls, you'd return 989, and not 991."),
        (build_large(HARD_NEGATIVE, 'Hard example: n = 13, rollMax = [1,1,2,2,2,3]. Answer: 941391549.', NOTES_NEGATIVE),
         "Write (total - fTotal) % MOD, as you'd do on paper. With small numbers, the total is always the larger one, and all three of LeetCode's examples come out right. "
         "Once the total has gone past 1,000,000,007, only its remainder is left, and that can be the smaller one. In C# and Go, you'd return a negative number here."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: n = 3, rollMax = [1,1,1,2,2,3]. 2x means: twice in a row.')
    finish(sc, 1223, "Watch the two ways into the new table: a new run needs a subtraction, a longer one is just copied from the column to the left.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
