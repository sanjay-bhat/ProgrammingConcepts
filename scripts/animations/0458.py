#!/usr/bin/env python3
"""#458 Poor Pigs: one pig decides the row, the next one the column. Each pig multiplies the groups by rounds + 1.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The solution only counts. The grid shows a feeding plan that
reaches this number, and the experiment at the end is played out with that plan.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'                              # LeetCode's examples have 4 buckets; 9 fill a square
MAIN = (9, 15, 30)
SAMPLES = [((4, 15, 15), 2), ((4, 15, 30), 2)]

# Notes are keyed by the kind, or by (kind, pigs) or (kind, pigs, round), and hold the frame.
NOTES_MAIN = {
    'fates': "So a pig tells you more than yes or no. You also see when it dies.",
    ('never', 1): "Now we know the row. But there are still three buckets in each row.",
    ('drink', 2, 1): "It doesn't matter that pig 1 drinks at the same time. The two pigs watch different things.",
    ('never', 2): "Each bucket has its own row and column. So each one has its own pair of fates.",
    'enough': "9 groups for 9 buckets is exactly enough. No third pig is needed.",
    'done': "All we ever see is the fate of each pig. With one pig, there are 3 fates for 9 buckets, and that can't work.",
}
# Hard examples (interactive page only).
HARD_LOG = (125, 1, 4)                                  # 1) the formula with rounded logarithms
NOTES_LOG = {
    ('never', 2): "In the square, there are 5 buckets on each place. Below, you see the ones in the top left corner.",
    ('never', 3): "The third pig does this on every place at the same time. Now all 125 buckets have their own three fates.",
    'enough': "It's an exact power, and there's no group to spare. A logarithm that's a tiny bit too large gives 4 here.",
    'done': "log(125) / log(5) comes out as 3.0000000000000004. Rounded up, that's one pig too many.",
}
HARD_REST = (17, 30, 100)                               # 2) leftover minutes counted as a part of a round
NOTES_REST = {
    'start': "After three rounds, 10 minutes are left. That's too short to see a result.",
    ('never', 2): "16 places for 17 buckets. Buckets 1 and 17 have to share one.",
    ('check', 2): "If you divide without rounding down, you get 4.33 fates, and 4.33 times 4.33 is almost 19. You'd stop here with 2 pigs.",
    'done': "Two pigs would be right for 16 buckets. The 17th one needs another pig.",
}
WORD = ['no', 'one', 'two', 'three', 'four', 'five', 'six']


def by_log(b, die, test):
    """First attempt: the formula with logarithms."""
    return math.ceil(math.log(b) / math.log(test // die + 1))


def with_rest(b, die, test):
    """First attempt: the time isn't rounded down to full rounds."""
    pigs, groups = 0, 1
    while groups < b:
        pigs, groups = pigs + 1, groups * (test / die + 1)
    return pigs


def fewest(b, die, test):
    """Another way: p pigs and r rounds left. After a round, all we learn is who died."""
    def most(p, r):
        return 1 if not r or not p else sum(math.comb(p, k) * most(p - k, r - 1) for k in range(p + 1))
    return next(p for p in range(20) if most(p, test // die) >= b)


def fate(bucket, pig, fates):
    """In which round this pig drinks from the bucket. 0 is never."""
    return (bucket - 1) // fates ** (pig - 1) % fates


def trace(args, poison):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def poorPigs(self, buckets: int, minutesToDie: int, minutesToTest: int) -> int:
            rounds = minutesToTest // minutesToDie
            rec('start', rounds=rounds, pigs=0, groups=1)
            fates = rounds + 1
            rec('fates', rounds=rounds, pigs=0, groups=1)
            pigs = 0
            groups = 1
            while groups < buckets:
                rec('check', rounds=rounds, pigs=pigs, groups=groups)
                pigs += 1
                groups *= fates
                for r in range(1, fates):                                       # display only
                    rec('drink', rounds=rounds, pigs=pigs, groups=groups, round=r)
                rec('never', rounds=rounds, pigs=pigs, groups=groups, round=0)
            rec('enough', rounds=rounds, pigs=pigs, groups=groups)
            left = set(range(1, buckets + 1))                                   # the experiment: display only
            dead = {}
            for r in range(1, fates):
                if poison is None or len(left) == 1:
                    break
                drank = {p: [b for b in range(1, buckets + 1) if fate(b, p, fates) == r] for p in range(1, pigs + 1) if p not in dead}
                now = [p for p in drank if poison in drank[p]]
                for p in drank:
                    left &= set(drank[p]) if p in now else set(range(1, buckets + 1)) - set(drank[p])
                dead |= {p: r for p in now}
                rec('test', rounds=rounds, pigs=pigs, groups=groups, round=r, now=now, dead=dict(dead), left=sorted(left))
            assert poison is None or left == {poison}
            rec('done', rounds=rounds, pigs=pigs, groups=groups, left=sorted(left))
            return pigs

    assert Solution().poorPigs(*args) == fewest(*args)
    return events


def listed(a, most=6):
    a = [str(x) for x in a]
    if len(a) == 1:
        return f'bucket {a[0]}'
    if len(a) > most:
        return f'{len(a)} buckets'
    return f"buckets {', '.join(a[:-1])} and {a[-1]}"


def pig_names(a):
    return f'pig {a[0]}' if len(a) == 1 else 'pigs ' + ' and '.join(map(str, a))


def words(e, args, notes, poison):
    b, die, test = args
    k, f, p = e['kind'], e['rounds'] + 1, e['pigs']
    note = notes.get((k, p, e.get('round')), notes.get((k, p), notes.get(k, '')))
    hold = KEY if note else STEP
    if k == 'start':
        return f"There are {test} minutes, and it takes {die} until a pig dies. So we have {WORD[e['rounds']]} rounds.", note, KEY
    if k == 'fates':
        return f"One pig can die in any of the {WORD[e['rounds']]} rounds, or survive. That's {WORD[f]} possible fates.", note, KEY
    if k == 'check':
        if not p:
            return f"Without a pig, all {b} buckets are one group. We can only name the bucket if there's just one.", note, hold
        return f"{e['groups']} groups are not enough for {b} buckets. We need another pig.", note, hold
    if k == 'drink':
        mine = [x for x in range(1, b + 1) if fate(x, p, f) == e['round']]
        if not mine:
            return f"Pig {p}, round {e['round']}: there's no bucket left for this round, so it doesn't drink.", note, 1.0
        end = "all at once" if e['round'] == 1 else "if it's still alive"
        return f"Pig {p}, round {e['round']}: it drinks from {listed(mine)}, {end}.", note, hold
    if k == 'never':
        mine = [x for x in range(1, b + 1) if fate(x, p, f) == 0]
        return f"Pig {p} never drinks from {listed(mine)}. Together, that makes {e['groups'] // f} times {f}, so {e['groups']} groups.", note, KEY
    if k == 'enough':
        return f"{e['groups']} groups are enough for {b} buckets, so we stop.", note, KEY
    if k == 'test':
        lead = f"Let's try it with poison in bucket {poison}. " if e['round'] == 1 else ''
        who = f"{pig_names(e['now'])} die{'s' if len(e['now']) == 1 else ''}" if e['now'] else 'nobody dies'
        rest = f"it must be {listed(e['left'])}" if len(e['left']) == 1 else f"{listed(e['left'], 9)} are left"
        return f"{lead}Round {e['round']}: {who}, so {rest}.", note, KEY
    return f"The answer is {p} pigs.", note, END


def build(args, subtitle, notes, poison=None):
    b, die, test = args
    f = test // die + 1
    sc = Scene('#458 Poor Pigs: rows, columns and rounds', subtitle, height=690 if f < 5 else 740, side_width=230)
    legend = [(ACTIVE, 'this pig, this round'), (style('window')[1], 'pig 1 has a row'), (style('gold')[1], 'pig 2 has a column'), (style('good')[1], 'still possible')]
    cols = f
    share = lambda r, c: [x for x in range(1, b + 1) if fate(x, 1, f) == r and fate(x, 2, f) == c]
    names = ['never'] + [f'round {i}' for i in range(1, f)]
    for e in trace(args, poison):
        k, p, r = e['kind'], e['pigs'], e.get('round')
        cap, sub, hold = words(e, args, notes, poison)
        show = lambda a: ', '.join(map(str, a)) if len(a) < 3 else f'×{len(a)}'
        cells = [[show(share(i, j)) for j in range(cols)] for i in range(f)]
        looks = {}
        for i in range(f):
            for j in range(cols):
                if p and (k in ('drink', 'never') and p == 1 or k == 'check' and p == 1):
                    looks[i, j] = 'active' if k != 'check' and i == r else 'window' if k != 'drink' or 0 < i < r else 'plain'
                if k in ('drink', 'never') and p == 2:
                    looks[i, j] = 'active' if j == r else 'gold' if k == 'never' or j < r and j else 'plain'
                if k in ('test', 'done') and poison:
                    looks[i, j] = 'good' if set(share(i, j)) & set(e['left']) else 'muted'
        views = [DPTableView(cells, row_labels=[f'pig 1: {x}' if p else ' ' for x in names], col_labels=names if p > 1 else [' '] * cols, styles=looks,
                             title='Pig 2 (column)' if p > 1 else 'The buckets', max_cell={3: 74, 4: 62}.get(f, 56))]
        if any(len(share(0, j)) > 1 for j in range(cols)):
            corner = share(0, 0)
            now = {i: 'active' if fate(x, 3, f) == r else 'plain' for i, x in enumerate(corner)} if p == 3 and k in ('drink', 'never') else \
                  {i: 'good' if x in e['left'] else 'muted' for i, x in enumerate(corner)} if k in ('test', 'done') and poison else {}
            views.append(ArrayView(corner, styles=now, indices=False, cell=58, title='top left',
                                   subs={i: ('never' if not fate(x, 3, f) else f'round {fate(x, 3, f)}') for i, x in enumerate(corner)} if p == 3 else {}))
        rows = [('buckets', b), ('rounds', e['rounds']), ('fates', f if k != 'start' else '?'), ('pigs', p, 'active'), ('groups', e['groups'], 'good')]
        for q, d in e.get('dead', {}).items():
            rows.append((f'pig {q}', f'dead, round {d}', 'bad'))
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Count', ('', '')), legend=legend, counters={'pigs': p})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_log(*a) == with_rest(*a) == want == fewest(*a)
    assert by_log(*HARD_LOG) == 4 and fewest(*HARD_LOG) == 3
    assert with_rest(*HARD_REST) == 2 and fewest(*HARD_REST) == 3
    return [
        (build(HARD_LOG, 'Hard example: an exact power. 125 buckets, 1 minute to die, 4 minutes in total. Answer: 3.', NOTES_LOG),
         "The short formula divides two logarithms and rounds up. Both of LeetCode's examples pass. For 125 buckets and 5 fates, "
         "the computer gets a result a tiny bit above 3, and the formula says 4 pigs. The right answer is 3."),
        (build(HARD_REST, 'Hard example: leftover minutes. 17 buckets, 30 minutes to die, 100 in total. Answer: 3.', NOTES_REST, 17),
         "100 minutes are 3 rounds of 30, and 10 minutes are left over. If you calculate with 3.33 rounds, both of LeetCode's examples pass, "
         "but here, you'd say 2 pigs. Those 10 minutes don't help, and the right answer is 3."),
    ]


def main():
    args = cli()
    sc = build(MAIN, '9 buckets, 15 minutes to die, 30 minutes in total.', NOTES_MAIN, 8)
    finish(sc, 458, "Watch what a single pig can tell: it dies in round 1, dies in round 2, or survives. So it splits the buckets into three groups, and the next pig splits each of those again.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
