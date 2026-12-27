#!/usr/bin/env python3
"""#1383 Maximum Performance of a Team: the most efficient first, and the slowest has to leave.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import heapq
import os
import sys
from itertools import combinations
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

M = 1_000_000_007
SIX = ([2, 10, 3, 1, 5, 8], [5, 4, 3, 9, 7, 2])
MAIN = (*SIX, 2)                                                 # LeetCode example 1
SAMPLES = [(MAIN, 60), ((*SIX, 3), 68), ((*SIX, 4), 72)]
# Notes are keyed by (kind of step, how many engineers we've seen), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    'start': "In this order, the newest one always has the lowest efficiency so far. We never have to search for it.",
    ('drop', 3): "They're gone for good. Two others are faster, and that won't change any more.",
    ('drop', 5): "It's the new one this time. So the team stays as it was, and the efficiency we multiply by is a bit too low. That does no harm.",
    ('score', 4): "The efficiency has gone down from 5 to 4, but the speeds have more than doubled.",
}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Only full teams are checked.
HARD_SMALL = ([9, 7, 6, 8], [7, 2, 3, 5], 3)
NOTES_SMALL = {
    ('score', 2): "There's still room for a third one. But we may stop here: it says at most 3, and not exactly 3.",
    ('score', 3): "The third one adds 6 to the speeds, but pulls the efficiency down from 5 to 3. That's worse.",
    'done': "If you only look at full teams, you never see the 85. You'd return 69.",
}
# 2) The remainder is taken before comparing.
HARD_MOD = ([40000, 40000, 50000], [20000, 40000, 30000], 2)
NOTES_MOD = {
    ('score', 2): "The remainder of this one is 699,999,986. We don't take it yet.",
    ('score', 3): "The remainder of this one is 799,999,993. That's a larger remainder, although the performance is smaller.",
    'done': "If you compare the remainders instead of the performances, you'd return 799,999,993.",
}


def by_every_team(speed, efficiency, k):
    """The slow, certain answer: every team with up to k people."""
    people = range(len(speed))
    return max(sum(speed[i] for i in team) * min(efficiency[i] for i in team) for size in range(1, k + 1) for team in combinations(people, size)) % M


def first_attempt(speed, efficiency, k, only_full=False, early=False):
    """The same way, but it only checks full teams (only_full), or compares remainders (early)."""
    team, total, best = [], 0, 0
    for e, s in sorted(zip(efficiency, speed), reverse=True):
        heapq.heappush(team, s)
        total += s
        if len(team) > k:
            total -= heapq.heappop(team)
        if len(team) == k or not only_full:
            best = max(best, total * e % M if early else total * e)
    return best % M


def trace(speed, efficiency, k):
    events = []
    names = [j for _, _, j in sorted(((e, s, j + 1) for j, (e, s) in enumerate(zip(efficiency, speed))), key=lambda t: (t[0], t[1]), reverse=True)]
    st = dict(i=None, on=(), total=0, best=0, who=())            # on, who: places in the sorted order

    def rec(kind, **kw):
        events.append({**st, 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxPerformance(self, n: int, speed: List[int], efficiency: List[int], k: int) -> int:
            team = []
            total = best = 0
            rec('start')

            for e, s in sorted(zip(efficiency, speed), reverse=True):
                i = 0 if st['i'] is None else st['i'] + 1        # display only
                heapq.heappush(team, s)
                total += s
                st.update(i=i, on=st['on'] + (i,), total=total)  # display only
                rec('join')
                if len(team) > k:
                    slowest = team[0]                            # display only
                    total -= heapq.heappop(team)
                    out = min(st['on'], key=lambda j: speed[names[j] - 1])   # display only
                    assert speed[names[out] - 1] == slowest      # display only
                    st.update(on=tuple(j for j in st['on'] if j != out), total=total)   # display only
                    rec('drop', out=out)
                better = total * e > best                        # display only
                best = max(best, total * e)
                if better:                                       # display only
                    st.update(best=best, who=st['on'])           # display only
                rec('score', better=better, score=total * e)
            try:                                                 # so the last step is tied to the return line
                return best % 1_000_000_007
            finally:
                rec('done')

    assert Solution().maxPerformance(len(speed), list(speed), list(efficiency), k) == by_every_team(speed, efficiency, k)
    return events, names


def words(e, speed, efficiency, k, names, note, seen):
    kind = e['kind']
    if kind == 'start':
        return "The engineers are sorted by efficiency, the highest first.", note or "So the newest one always has the lowest efficiency so far.", KEY
    if kind == 'done':
        best = e['best']
        tail = f"Its remainder is {best % M:,}." if best >= M else "That's our answer."
        return f"That was the last one. The best performance is {best:,}. {tail}", note or "Everybody had one turn, and we never had to try a team twice.", END
    j = names[e['i']]
    eff, s = efficiency[j - 1], speed[j - 1]
    if kind == 'join':
        return f"Engineer {j} joins, with speed {s:,}. The lowest efficiency is {eff:,} now.", note, KEY if note else STEP
    if kind == 'drop':
        out = names[e['out']]
        who = f"Engineer {out} is the slowest, with speed {speed[out - 1]:,}, and leaves" + (' right away' if out == j else '')
        return f"That's {k + 1} people, one too many. {who}.", note, KEY if note else STEP + .5
    tail = "That's the best so far." if e['better'] else f"The best is still {e['best']:,}."
    return f"The speeds add up to {e['total']:,}. Times {eff:,}, that's {e['score']:,}. {tail}", note, KEY if note else STEP + .5


def build(case, subtitle, notes=None):
    speed, efficiency, k = case
    sc = Scene('#1383 Maximum Performance of a Team', subtitle, height=560)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'new'), (style('window')[1], 'on the team'), (style('bad')[1], 'leaves'), (style('good')[1], 'best team')]
    events, names = trace(*case)
    rows = [[str(efficiency[j - 1]) for j in names], [str(speed[j - 1]) for j in names]]
    for e in events:
        kind, i = e['kind'], e['i']
        note = notes.get(kind) or notes.get((kind, None if i is None else i + 1), '')
        styles = {}
        for j in range(len(names)):
            s = 'window' if j in e['on'] else 'plain' if i is None or j > i else 'muted'
            if j == i and j in e['on']:
                s = 'active'
            if kind == 'drop' and j == e['out']:
                s = 'bad'
            if kind == 'done':
                s = 'good' if j in e['who'] else 'muted'
            styles[0, j] = styles[1, j] = s
        table = DPTableView(rows, row_labels=['efficiency', 'speed'], col_labels=[f'#{j}' for j in names], styles=styles, max_cell=76, font=20, gap=8)
        team = sorted(e['on'], key=lambda j: speed[names[j] - 1])
        items = [(str(speed[names[j] - 1]), 'active' if j == i else 'window') for j in team]
        cap, sub, hold = words(e, speed, efficiency, k, names, note, seen)
        seen.add(kind)
        views = [table] if kind == 'done' else [table, QueueView(items, title='Speeds on the team, slowest first')]
        sc.frame(views, cap, sub, hold, legend=legend, counters={'k': k, 'sum': f"{e['total']:,}", 'best': f"{e['best']:,}"})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_every_team(*case) == first_attempt(*case, only_full=True) == first_attempt(*case, early=True) == want
    assert by_every_team(*HARD_SMALL) == 85 and first_attempt(*HARD_SMALL, only_full=True) == 69
    assert by_every_team(*HARD_MOD) == 699_999_986 == 2_700_000_000 % M and first_attempt(*HARD_MOD, early=True) == 799_999_993 == 1_800_000_000 % M
    return [
        (build(HARD_SMALL, 'Hard example: speed = [9,7,6,8], efficiency = [7,2,3,5], k = 3. Two are better than three. Answer: 85.', NOTES_SMALL),
         "Only work out the performance when the team is full. That passes all three of LeetCode's examples. Here, a third person does more harm than good. You'd "
         "return 69. The right answer is 85, with two people."),
        (build(HARD_MOD, 'Hard example: large numbers, k = 2. Answer: 699999986.', NOTES_MOD),
         "Take the remainder after each step, and keep the largest one. That passes all three examples, too, because their numbers are small. Here, a smaller "
         "performance has the larger remainder. You'd return 799999993. The right answer is 699999986."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: speed = [2,10,3,1,5,8], efficiency = [5,4,3,9,7,2], k = 2', NOTES_MAIN)
    finish(sc, 1383, "Watch who leaves when the team gets too large: it's always the slowest, and nobody ever has to come back.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
