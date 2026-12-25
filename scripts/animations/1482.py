#!/usr/bin/env python3
"""#1482 Minimum Number of Days to Make m Bouquets: guess a day, and count along the row.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [(([1, 10, 3, 10, 2], 3, 1), 3), (([1, 10, 3, 10, 2], 3, 2), -1), (([7, 7, 7, 7, 12, 7, 7], 2, 3), 12)]
MAIN = SAMPLES[2][0]                                             # LeetCode example 3

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, day, flower), ('verdict', day), or by 'start' / 'done', and hold the frame.
# 1) Cut the row into fixed blocks of k.
HARD_BLOCKS = ([12, 3, 2, 10, 4, 1], 2, 2)
NOTES_BLOCKS = {
    'start': "Cut the row into pairs from the left: 12 and 3, 2 and 10, 4 and 1. Is that the best you can do?",
    ('bouquet', 6, 2): "This one starts at the second flower. With fixed pairs, 3 and 2 would never be in the same bouquet.",
    'done': "Cut the row into fixed pairs, and you'd wait until day 10.",
}
# 2) Take the earliest bouquet first, then the next one that still fits.
HARD_EARLIEST = ([9, 4, 3, 8, 12, 11], 2, 2)
NOTES_EARLIEST = {
    'start': "The earliest pair is 4 and 3, on day 4. Would you take it?",
    ('bouquet', 9, 1): "On day 9, the 4 goes with the 9. That leaves the 3 for the 8.",
    ('bouquet', 9, 3): "So the 4 and the 3 end up in different bouquets, and there are two of them.",
    'done': "Take 4 and 3 first, and the next pair is only ready on day 12.",
}


def count(bloom, k, day):
    total = run = 0
    for d in bloom:
        run = run + 1 if d <= day else 0
        if run == k:
            total, run = total + 1, 0
    return total


def by_days(bloom, m, k):
    """The slow, certain answer: every day on which something opens."""
    return next((d for d in sorted(set(bloom)) if count(bloom, k, d) >= m), -1)


def fixed_blocks(bloom, m, k):
    """First attempt 1: blocks of k from the left, and then the m-th block that's ready."""
    ready = sorted(max(bloom[i:i + k]) for i in range(0, len(bloom) - k + 1, k))
    return ready[m - 1] if len(ready) >= m else -1


def earliest_first(bloom, m, k):
    """First attempt 2: always take the bouquet that's ready first and doesn't overlap with the others."""
    taken = []
    for day, i in sorted((max(bloom[i:i + k]), i) for i in range(len(bloom) - k + 1)):
        if all(abs(i - j) >= k for j in taken):
            taken.append(i)
        if len(taken) == m:
            return day
    return -1


def trace(bloomDay, m, k):
    events = []
    st = dict(lo=1, hi=max(bloomDay), mid=None, run=[], done=[], tried=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, lo=st['lo'], hi=st['hi'], mid=st['mid'], run=st['run'][:],
                           done=[b[:] for b in st['done']], tried=st['tried'][:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minDays(self, bloomDay: list[int], m: int, k: int) -> int:
            if m * k > len(bloomDay):
                return -1
            lo, hi = 1, max(bloomDay)
            rec('start')
            while lo < hi:
                mid = lo + (hi - lo) // 2
                st.update(mid=mid, run=[], done=[])             # display only
                rec('guess')
                bouquets = consecutive = 0
                i, shut = -1, []                                # display only
                for d in bloomDay:
                    i += 1                                      # display only
                    if d <= mid:
                        consecutive += 1
                        st['run'].append(i)                     # display only
                        if consecutive == k:
                            bouquets += 1
                            consecutive = 0
                            st['done'].append(st['run'])        # display only
                            st['run'] = []                      # display only
                            rec('bouquet', i=i, d=d)
                        else:                                   # display only
                            rec('open', i=i, d=d)
                    else:
                        lost = st['run']                        # display only
                        consecutive = 0
                        st['run'] = []                          # display only
                        shut.append(i)                          # display only
                        if i + 1 == len(bloomDay) or bloomDay[i + 1] <= mid:    # display only
                            rec('closed', i=i, shut=shut[:], lost=lost)
                        if i + 1 < len(bloomDay) and bloomDay[i + 1] <= mid:    # display only
                            shut = []
                st['tried'].append((mid, bouquets))             # display only
                if bouquets >= m:
                    hi = mid
                    st['hi'] = hi                               # display only
                    rec('verdict', yes=True, count=bouquets)
                else:
                    lo = mid + 1
                    st['lo'] = lo                               # display only
                    rec('verdict', yes=False, count=bouquets)
            st.update(mid=lo, run=[], done=[])                  # display only
            rec('done')
            return lo

    assert Solution().minDays(bloomDay, m, k) == by_days(bloomDay, m, k)
    return events


def spell(count, one, many=None):
    return f"{count} {one if count == 1 else many or one + 's'}"


def words(e, case, note, seen):
    bloom, m, k = case
    kind, mid = e['kind'], e['mid']
    if kind == 'start':
        return (f"We need {spell(m, 'bouquet')} of {spell(k, 'neighbor')} each. The answer is a day from {e['lo']} to {e['hi']}.",
                note or "Flowers stay open. So if one day is late enough, every later day is as well.", KEY)
    if kind == 'guess':
        return f"Guess the middle: day {mid}. How many bouquets can we make?", note, KEY if note else 1.5
    if kind == 'open':
        n = len(e['run'])
        return f"This one opened on day {e['d']}. {'That makes ' + str(n) + ' in a row.' if n > 1 else 'It starts a new row.'}", note, KEY if note else 1
    if kind == 'bouquet':
        first = 'bouquet' not in seen
        return (f"That's {k} in a row, so it's bouquet number {len(e['done'])}. Start counting again.",
                note or ("Each flower can only be used once." if first else ''), KEY if note or first else 1.6)
    if kind == 'closed':
        shut = [bloom[i] for i in e['shut']]
        if len(shut) == len(bloom):
            return f"On day {mid}, no flower is open yet.", note, 1.5
        what = f"This one is closed until day {shut[0]}" if len(shut) == 1 else f"These {len(shut)} are still closed"
        if e['lost']:
            first = 'broken' not in seen
            seen.add('broken')
            return (f"{what}. That breaks the row, and we start again at 0.",
                    note or (f"The {'single flower' if len(e['lost']) == 1 else str(len(e['lost'])) + ' flowers'} before it can't be in a bouquet with the ones behind it." if first else ''), KEY if note or first else 1.6)
        return f"{what}. The count stays at 0.", note, KEY if note else 1.2
    if kind == 'verdict':
        first = ('yes' if e['yes'] else 'no') not in seen
        seen.add('yes' if e['yes'] else 'no')
        got = f"Day {mid} gives us {spell(e['count'], 'bouquet')}"
        if e['yes']:
            return f"{got}. That's enough, so day {mid} is the latest we need.", note or ("It may be the answer, so it stays in. Everything after it is out." if first else ''), KEY if note or first else 1.9
        return f"{got}, and we need {m}. Too early, so go on from day {e['lo']}.", note or (f"All the days before are too early as well, and day {mid} itself is out." if first else ''), KEY if note or first else 1.9
    return f"Only day {e['lo']} is left. That's the first day with {spell(m, 'bouquet')}.", note or "Every day before it was too early.", END


def build(case, subtitle, notes=None):
    bloom, m, k = case
    top = max(bloom)
    sc = Scene('#1482 Bouquets: guess a day and check it', subtitle, side_width=240, height=540)
    legend = [(ACTIVE, 'in a row'), (style('good')[1], 'bouquet'), (style('bad')[1], 'closed'), (style('window')[1], 'days still possible')]
    seen = set()
    for e in trace(*case):
        kind, mid = e['kind'], e['mid']
        key = kind if kind in ('start', 'done') else (kind, mid) if kind in ('guess', 'verdict') else (kind, mid, e['i'])
        cap, sub, hold = words(e, case, (notes or {}).get(key, ''), seen)
        seen.add(kind)
        look = {}
        if kind != 'start':
            look = {i: 'muted' for i, d in enumerate(bloom) if d > mid}
        look.update({i: 'active' for i in e['run']})
        look.update({i: 'good' for b in e['done'] for i in b})
        if kind == 'closed':
            look.update({i: 'bad' for i in e['shut']})
        if kind == 'done':
            left, spots = m, []
            run = []
            for i, d in enumerate(bloom):
                run = run + [i] if d <= mid else []
                if len(run) == k and left:
                    spots, run, left = spots + run, [], left - 1
            look.update({i: 'good' for i in spots})
        here = {'here': e['i']} if kind in ('open', 'bouquet', 'closed') else {}
        flowers = ArrayView(bloom, styles=look, pointers=here, title='opens on', cell=58)
        days = {d: 'window' if e['lo'] <= d + 1 <= e['hi'] else 'muted' for d in range(top)}
        if kind not in ('start', 'verdict'):
            days[mid - 1] = 'good' if kind == 'done' else 'active'
        if kind == 'verdict' and e['yes']:
            days[mid - 1] = 'good'
        line = ArrayView(list(range(1, top + 1)), styles=days, title='day', indices=False)
        rows = [(f'day {d}', f'{c}, ' + ('enough' if c >= m else 'too few'), 'good' if c >= m else 'bad') for d, c in e['tried']]
        sc.frame([flowers, line], cap, sub, hold, legend=legend,
                 counters={'bouquets': f"{m if kind == 'done' else len(e['done'])} of {m}"},
                 side=MapView(rows, 'Days we tried', headers=('day', 'bouquets'), empty='(none yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_days(*case) == fixed_blocks(*case) == earliest_first(*case) == want
    assert by_days(*HARD_BLOCKS) == 4 and fixed_blocks(*HARD_BLOCKS) == 10
    assert by_days(*HARD_EARLIEST) == 9 and earliest_first(*HARD_EARLIEST) == 12
    return [
        (build(HARD_BLOCKS, 'Hard example: a bouquet can start anywhere in the row. Answer: 4.', NOTES_BLOCKS),
         "Cut the row into fixed blocks of k, and see when enough of them are open. That passes all three of LeetCode's examples. "
         "Here, the best bouquet is 3 and 2, across two blocks. You'd return 10, and the answer is 4."),
        (build(HARD_EARLIEST, 'Hard example: the earliest bouquet is in the way. Answer: 9.', NOTES_EARLIEST),
         "Take the bouquet that's ready first, and then the next one that still fits. That passes all three examples too. "
         "Here, the pair 4 and 3 leaves the 9 alone on the left. You'd return 12, and the answer is 9."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: 2 bouquets of 3 flowers each')
    finish(sc, 1482, "Watch day 9: six flowers are open, but the closed one breaks the row, and there's only one bouquet.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
