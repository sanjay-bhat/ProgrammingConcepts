#!/usr/bin/env python3
"""#1010 Pairs of Songs With Total Durations Divisible by 60: look into the partner's box.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [30, 20, 150, 100, 40]                                    # LeetCode example 1
EXAMPLE_2 = [60, 60, 60]
# Notes are keyed by (kind of step, position), or by 'start' / 'done', and hold the frame.
NOTES_MAIN = {
    ('look', 2): "The first song is in box 30, too. 30 plus 150 is 180, so that's 3 full minutes.",
}
# Hard examples (interactive page only).
# 1) Only noting that a rest came up. Passes LeetCode's first example.
HARD_SET = [40, 100, 160, 20, 80, 30, 90, 150]
NOTES_SET = {
    ('look', 3): "Three songs are in that box, and each one makes a pair with this song. A yes or no would only give us one.",
    ('look', 7): "30 is its own partner. Two songs are in the box already, so that's two pairs.",
    'done': "Only note that a rest came up, and not how often, and you'd return 4.",
}
# 2) Looking for whole minutes up to the longest song only. Passes both of LeetCode's examples.
HARD_TOTAL = [420, 480, 60, 500, 460, 40]
NOTES_TOTAL = {
    ('look', 0): "The rest is 0, and 60 minus 0 is 60. There's no box 60, so take the rest again: a 0 needs another 0.",
    ('look', 1): "Together, that's 900 seconds, much longer than any single song. It still counts.",
    ('look', 4): "500 plus 460 is 960. With the rests, we don't have to know how long the total is.",
    'done': "Look for totals of 60, 120 and so on up to 480, because no song is longer than 500, and you'd return 1.",
}


def by_trying(time):
    """The slow, certain answer: try all pairs."""
    return sum((time[i] + time[j]) % 60 == 0 for i in range(len(time)) for j in range(i + 1, len(time)))


def yes_or_no(time):
    """First attempt 1: a set of the rests seen so far."""
    seen, pairs = set(), 0
    for t in time:
        pairs += (60 - t % 60) % 60 in seen
        seen.add(t % 60)
    return pairs


def short_totals(time):
    """First attempt 2: look for the totals 60, 120, ... up to the longest possible song."""
    return sum(time[i] + time[j] in range(60, 501, 60) for i in range(len(time)) for j in range(i + 1, len(time)))


def trace(time):
    events = []
    st = dict(count=[0] * 60, pairs=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=list(st['count']), pairs=st['pairs'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numPairsDivisibleBy60(self, time: List[int]) -> int:
            count = [0] * 60
            st['count'] = count                                  # display only
            pairs = 0
            rec('start')
            i = -1                                               # display only

            for t in time:
                i += 1                                           # display only
                rest = t % 60
                rec('rest', i=i, t=t, rest=rest)
                pairs += count[(60 - rest) % 60]
                st['pairs'] = pairs                              # display only
                rec('look', i=i, t=t, rest=rest, need=(60 - rest) % 60, found=count[(60 - rest) % 60])
                count[rest] += 1
                rec('store', i=i, t=t, rest=rest)
            try:                                                 # so the step is tied to the return line
                return pairs
            finally:
                rec('done')

    assert Solution().numPairsDivisibleBy60(time) == by_trying(time)
    return events


def words(e, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("Which songs fill whole minutes together? There are 60 boxes, one for each rest from 0 to 59.",
                note or "We only draw the boxes that have songs in them.", KEY)
    if kind == 'done':
        return f"All songs are done. There are {e['pairs']} pairs.", note or "Each pair was found once, by its later song.", END
    t, rest = e['t'], e['rest']
    if kind == 'rest':
        full = t // 60
        return (f"The next song has {t} seconds. That's {full} full minute{'s' if full != 1 else ''} and {rest} seconds, so the rest is {rest}." if full else
                f"The next song has {t} seconds. That's less than a minute, so the rest is {rest}.",
                note or ("Full minutes don't matter. Only the rest does." if first_time else ''), KEY if note or first_time else 1.8)
    if kind == 'store':
        n = e['count'][rest]
        return f"Now this song goes into box {rest}. There {'are' if n > 1 else 'is'} {n} in it.", note or ("Look first, and store after that. Otherwise, a rest of 30 would find itself." if first_time else ''), KEY if note else 2.0 if first_time else 1.2
    found, need = e['found'], e['need']
    if not found:
        return f"It needs a song with rest {need}. Box {need} is empty, so there's no pair yet.", note, KEY if note else 1.6
    return (f"It needs a song with rest {need}. There {'are' if found > 1 else 'is'} {found} in box {need}, so that's {found} new pair{'s' if found > 1 else ''}.",
            note, KEY if note or 'found' not in seen else 2.2)


def build(time, subtitle, notes=None):
    n = len(time)
    sc = Scene("#1010 Pairs of Songs: look into the partner's box", subtitle, height=520, side_width=230)
    legend = [(ACTIVE, 'this song'), (style('good')[1], 'fits with it'), (style('window')[1], 'in its box')]
    seen = set()
    for e in trace(time):
        kind, i = e['kind'], e.get('i', -1)
        note = (notes or {}).get(kind if i < 0 else (kind, i), '')
        known = n if kind == 'done' else i + 1
        rests = [t % 60 if j < known else None for j, t in enumerate(time)]
        looks, links = {}, []
        for j in range(n):
            looks[(1, j)] = 'window' if j < known else 'muted'
            if j < known:
                looks[(0, j)] = 'window'
        if kind not in ('start', 'done'):
            looks[(0, i)] = looks[(1, i)] = 'active'
        if kind == 'look':
            partners = [j for j in range(i) if time[j] % 60 == e['need']]
            for j in partners:
                looks[(0, j)] = looks[(1, j)] = 'good'
                links.append(dict(src=(1, j), dst=(1, i), lift=-24 - 12 * (i - j), color=style('good')[1]))
        table = DPTableView([list(time), rests], row_labels=['seconds', 'rest'], col_labels=[str(j) for j in range(n)], styles=looks, links=links, max_cell=68, font=20)
        side = []
        for r in range(60):
            if e['count'][r]:
                look = 'good' if kind == 'look' and r == e['need'] else 'active' if kind == 'store' and r == e['rest'] else None
                side.append((f'box {r}', str(e['count'][r]), look))
        cap, sub, hold = words(e, note, seen)
        if kind == 'look' and e['found']:
            seen.add('found')
        sc.frame(table, cap, sub, hold, side=MapView(side, 'Songs so far', headers=('rest', 'songs'), empty='(all empty)'), counters={'pairs': e['pairs']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_trying(MAIN) == yes_or_no(MAIN) == short_totals(MAIN) == 3
    assert by_trying(EXAMPLE_2) == short_totals(EXAMPLE_2) == 3   # the second first attempt passes both examples
    assert by_trying(HARD_SET) == 9 and yes_or_no(HARD_SET) == 4
    assert by_trying(HARD_TOTAL) == 5 and short_totals(HARD_TOTAL) == 1
    return [
        (build(HARD_SET, 'Hard example: time = [40,100,160,20,80,30,90,150]. Several partners at once. Answer: 9.', NOTES_SET),
         "Only note that a rest came up, as in Two Sum, and add 1 when the partner is there. That passes LeetCode's first example. Here, some songs have two or "
         "three partners. You'd return 4. The right answer is 9."),
        (build(HARD_TOTAL, 'Hard example: time = [420,480,60,500,460,40]. Long songs, and songs of whole minutes. Answer: 5.', NOTES_TOTAL),
         "Look for totals of 60, 120, 180 and so on, and stop at the longest possible song. That passes both of LeetCode's examples. But two long songs together "
         "can be nearly 1,000 seconds. You'd return 1. The right answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: time = [30,20,150,100,40]', NOTES_MAIN)
    finish(sc, 1010, "Watch the song with 150 seconds. Only its rest of 30 counts, and there's a song in box 30 already.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
