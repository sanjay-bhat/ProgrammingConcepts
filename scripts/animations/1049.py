#!/usr/bin/env python3
"""#1049 Last Stone Weight II: which weights up to half of the total can be put together?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [2, 7, 4, 1, 8, 1]                                        # LeetCode example 1
SAMPLES = [(MAIN, 1), ([31, 26, 33, 21, 40], 5)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (number of the stone, weight) or ('stone', number) or 'start' / 'done', and hold the frame.
# 1) Filling the lighter group with the largest stones that still fit.
HARD_FILL = [5, 4, 3, 3]
NOTES_FILL = {
    'start': "The limit is 7. The largest stone is 5. Should it go into the group first?",
    (0, 5): "That's the group with the 5. Only 2 more would fit, and there's no stone that light.",
    (2, 7): "4 and 3 make exactly 7. The 5 isn't in this group at all.",
    'done': "Take the largest stone that fits, and you'd get 5 against 10. So 5 would be left.",
}
# 2) The same, but trying every stone as the first one.
HARD_RETRY = [7, 6, 4, 4, 4]
NOTES_RETRY = {
    'start': "The limit is 12. Say you try every stone as the first one, and then add the largest that fits.",
    (2, 11): "7 and 4. That's where you'd end up, starting with the 7 or with a 4. No stone fits after that.",
    (4, 12): "Three times 4. Whoever starts with a 4 and then takes the 7 never sees this.",
    'done': "Starting with a 4 isn't enough. You'd also have to leave out the 7, although it fits. You'd answer 3.",
}


def by_smashing(stones):
    """The slow, certain answer: smash in every possible order."""
    @lru_cache(None)
    def least(s):
        if len(s) < 2:
            return sum(s)
        ways = []
        for i in range(len(s)):
            for j in range(i):
                rest = [s[x] for x in range(len(s)) if x not in (i, j)]
                ways.append(least(tuple(sorted(rest + [abs(s[i] - s[j])] * (s[i] != s[j])))))
        return min(ways)
    return least(tuple(sorted(stones)))


def fill(stones, first=None):
    """First attempt 1: take the largest stone that still fits, again and again."""
    left = sorted(stones, reverse=True)
    limit, group = sum(stones) // 2, 0
    if first is not None and first <= limit:
        left.remove(first)
        group = first
    for s in left:
        if group + s <= limit:
            group += s
    return sum(stones) - 2 * group


def fill_from_each(stones):
    """First attempt 2: the same, once for each stone as the first one."""
    return min(fill(stones, s) for s in stones)


def trace(stones):
    events = []
    made = {0: []}                                               # recorder only: the stones behind each weight
    st = {'dp': [], 'no': -1}

    def rec(kind, **kw):
        events.append(dict(kind=kind, dp=list(st['dp']), made=dict(made), no=st['no'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def lastStoneWeightII(self, stones):
            total = sum(stones)
            target = total // 2
            dp = [False] * (target + 1)
            dp[0] = True
            st['dp'] = dp
            rec('start', total=total)

            for stone in stones:
                st['no'] += 1
                rec('stone', stone=stone)
                for w in range(target, stone - 1, -1):
                    before = dp[w]
                    dp[w] = dp[w] or dp[w - stone]
                    if dp[w] and not before:
                        made[w] = made[w - stone] + [stone]
                        rec('new', stone=stone, w=w)

            for w in range(target, -1, -1):
                if dp[w]:
                    rec('done', w=w, total=total)
                    return total - 2 * w
            return 0

    assert Solution().lastStoneWeightII(list(stones)) == by_smashing(stones)
    return events


def words(e, stones, note, seen):
    k = e['kind']
    limit = len(e['dp']) - 1
    if k == 'start':
        return (f"The stones weigh {e['total']} together. The lighter of the two groups can weigh {limit} at most.",
                note or "Which weights can we put together? With no stones at all, only 0.", KEY)
    if k == 'done':
        w, t = e['w'], e['total']
        return (f"The best lighter group weighs {w}. The others weigh {t - w}. So {t - 2 * w} is left.",
                note or "That's the total minus twice the weight of the lighter group.", END)
    s = e['stone']
    if k == 'stone':
        first = k not in seen
        seen.add(k)
        if s > limit:
            return f"The next stone weighs {s}. It's too heavy for the lighter group.", note, KEY if note else 1.6
        again = e['dp'][limit]
        return (f"The next stone weighs {s}. Go from {limit} down to {s}, and put it on top of what we have.",
                note or ("We go down, so that no stone is used twice." if first
                         else f"We've reached {limit} already, so it can't get any better. The code goes on anyway." if again and 'full' not in seen and not seen.add('full') else ''),
                KEY if note or first else 1.5)
    w = e['w']
    if w == s:
        cap = f"The {s} on its own makes the weight {w}."
    else:
        cap = f"We could make {w - s} before. With the {s}, that's {w}."
    top = w == limit
    why = "That's the limit. No lighter group can be heavier than this." if top else ''
    if not why and w != s and 'new' not in seen:
        seen.add('new')
        why = "A weight we had before, plus the new stone, is a new weight."
        return cap, note or why, KEY
    return cap, note or why, KEY if note or top else 1.3


def build(stones, subtitle, notes=None):
    sc = Scene('#1049 Last Stone Weight II: two groups, almost equal', subtitle, side_width=270)
    legend = [(ACTIVE, 'this stone'), (style('window')[1], 'possible'), (style('good')[1], 'new or best')]
    seen = set()
    for e in trace(stones):
        k, dp, no = e['kind'], e['dp'], e['no']
        note = (notes or {}).get((no, e['w']) if k == 'new' else ('stone', no) if k == 'stone' else k, '')
        looks = {x: 'active' if x == no else 'window' if x < no else 'plain' for x in range(len(stones))}
        cells = {(0, w): 'window' if yes else 'muted' for w, yes in enumerate(dp)}
        links = []
        if k == 'new':
            cells[(0, e['w'])] = 'good'
            links = [dict(src=(0, e['w'] - e['stone']), dst=(0, e['w']), lift=-46, label=f"+{e['stone']}")]
        table = DPTableView([['yes' if yes else '' for yes in dp]], col_labels=list(range(len(dp))), styles=cells, links=links,
                            title='Can we make this weight?', max_cell=50, gap=5, font=14)
        main = [ArrayView(stones, looks, title='stones', cell=50, indices=False), table]
        if k == 'done':
            group = list(e['made'][e['w']])
            looks.clear()
            for x, s in enumerate(stones):
                looks[x] = 'good' if s in group else 'bad'
                if s in group:
                    group.remove(s)
            cells[(0, e['w'])] = 'good'
            light = e['made'][e['w']]
            other = [s for x, s in enumerate(stones) if looks[x] == 'bad']
            main.append(ChipsView([(str(s), 'good') for s in light], title=f'Lighter group: {sum(light)}', empty='(no stones)'))
            main.append(ChipsView([(str(s), 'bad') for s in other], title=f'The others: {sum(other)}'))
        rows = [(str(w), '+'.join(map(str, e['made'][w])) or 'no stones', 'good' if w == e.get('w') else None) for w in sorted(e['made'])]
        cap, sub, hold = words(e, stones, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'How to make it', headers=('weight', 'stones')),
                 counters={'limit': len(dp) - 1}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_smashing(s) == fill(s) == fill_from_each(s) == want
    assert by_smashing(HARD_FILL) == 1 and fill(HARD_FILL) == 5
    assert by_smashing(HARD_RETRY) == 1 and fill_from_each(HARD_RETRY) == 3
    return [
        (build(HARD_FILL, 'Hard example: stones = [5,4,3,3]. The largest stone blocks the best group. Answer: 1.', NOTES_FILL),
         "Fill the lighter group with the largest stones that still fit. That passes both of LeetCode's examples. Here you'd take the 5, and then "
         "nothing fits anymore: 5 against 10, so 5 would be left. With 4 and 3, it's 7 against 8, and only 1 is left."),
        (build(HARD_RETRY, 'Hard example: stones = [7,6,4,4,4]. Starting over with each stone doesn\'t help either. Answer: 1.', NOTES_RETRY),
         "To repair that, you could try every stone as the first one, and then take the largest that fits. Here you'd get to 11 at best, and answer 3. "
         "The best group is three times 4, so the 7 has to be left out although it fits. Only a list of all possible weights finds that."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: stones = [2,7,4,1,8,1]')
    finish(sc, 1049, "Watch the 4: it's put on top of every weight that was possible before, and 7 plus 4 is as close to half as you can get.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
