#!/usr/bin/env python3
"""#793 Preimage Size of Factorial Zeroes Function: where does the block start, and where does the next one?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 5                                                        # LeetCode example 2
SAMPLES = [(0, 5), (MAIN, 0), (3, 5)]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (search, kind, mid) or 'start' / 'next' / 'done', and hold the frame.
# 1) "Every 6th value is skipped": 5, 11, 17, 23, 29. The next one is 30.
HARD_PATTERN = 30
NOTES_PATTERN = {
    'start': "The skipped values start with 5, 11, 17, 23, 29. That looks like every 6th one, and 30 wouldn't be in the list.",
    (1, 'zeros', 140): "Look at the third column. From 125 on, there's a third 5 to count in some numbers.",
    'next': "Both 29 and 30 lie inside this jump. 125 brings three zeros at once.",
    'done': "The count jumps from 28 to 31. With \"every 6th one\", or without counting the 125s, you'd say 5.",
}
# 2) "About one zero for every 4 numbers, so look at the first multiple of 5 from 4k on."
HARD_NEAR = 10
NOTES_NEAR = {
    'start': "There's about one zero for every 4 numbers. So why not just look at 40?",
    (2, 'few', 41): "And 40 is no better. There are only 9 zeros, so the block for 10 has to come later.",
    'done': "Look only at 40, and you'd find 9 zeros and answer 0. The block starts one step later, at 45.",
}


def zeros(n):
    c = 0
    while n:
        n //= 5
        c += n
    return c


def by_walking(k):
    """The slow, certain answer: try every x."""
    n = c = 0
    while zeros(n) <= k:
        c += zeros(n) == k
        n += 1
    return c


def every_sixth(k):
    """First attempt 1: 5, 11, 17, 23, 29 are skipped, so every 6th value is."""
    return 0 if k % 6 == 5 else 5


def only_5_and_25(k):
    """The same slip in another form: count the 5s and the 25s, and nothing else."""
    return sum(n // 5 + n // 25 == k for n in range(5 * k + 30))


def near_4k(k):
    """First attempt 2: look at the first multiple of 5 from 4k on."""
    n = -(-4 * k // 5) * 5
    return 5 if zeros(n) == k else 0


def trace(k):
    events = []
    st = {'search': 0, 'want': None, 'range': None, 'tried': [], 'bounds': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, search=st['search'], want=st['want'], range=st['range'],
                           tried=list(st['tried']), bounds=list(st['bounds']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def preimageSizeFZF(self, k: int) -> int:
            def trailing_zeros(n: int) -> int:
                count, p = 0, 5
                parts = []
                while p <= n:
                    count += n // p
                    parts.append((p, n // p))
                    p *= 5
                try:                                           # so the step is tied to the return line
                    return count
                finally:
                    rec('zeros', mid=n, parts=parts, count=count)

            def left_bound(k: int) -> int:
                lo, hi = 0, 5 * (k + 1)
                st.update(search=st['search'] + 1, want=k, range=(lo, hi), tried=[])
                rec('start' if st['search'] == 1 else 'next', top=hi)
                while lo < hi:
                    mid = lo + (hi - lo) // 2
                    if trailing_zeros(mid) >= k:
                        hi = mid
                        st['range'] = (lo, hi)
                        st['tried'].append((mid, zeros(mid), True))
                        rec('enough', mid=mid)
                    else:
                        lo = mid + 1
                        st['range'] = (lo, hi)
                        st['tried'].append((mid, zeros(mid), False))
                        rec('few', mid=mid)
                st['bounds'].append(lo)
                try:
                    return lo
                finally:
                    rec('bound', at=lo)

            rec('ask')
            try:
                return left_bound(k + 1) - left_bound(k)
            finally:
                rec('done')

    assert Solution().preimageSizeFZF(k) == by_walking(k)
    return events


def z(n):
    return f"{n} zero{'' if n == 1 else 's'}"


def words(e, k, notes, seen):
    kind, want = e['kind'], e['want']
    own = notes is None
    note = (notes or {}).get({'ask': 'start', 'done': 'done', 'next': 'next'}.get(kind)) or (notes or {}).get((e['search'], kind, e.get('mid')), '')
    first = kind not in seen
    seen.add(kind)
    if kind == 'ask':
        return (f"How many x are there whose factorial ends in exactly {z(k)}?",
                note or "They'd all stand next to each other. So we only look for the two ends of that block.", KEY if note else 2.8)
    if kind in ('start', 'next'):
        cap = f"{'First' if kind == 'start' else 'Second'} search: where does a factorial have at least {z(want)} for the first time?"
        why = "One more than k. That's where the block has to be over." if kind == 'start' else "The same search, with k itself. That's where the block starts."
        return cap, note or why, KEY if note else 2.4
    if kind == 'zeros':
        m, parts = e['mid'], e['parts']
        why = "One zero for each factor of 5. The table counts them." if first else ''
        return f"Try {m}, the middle. {m} factorial ends in {z(e['count'])}.", note or why, KEY if note else 2.4 if why else 1.3
    if kind == 'enough':
        why = f"{e['mid']} could be the first one, so it stays in the range." if first else ''
        return f"That's enough. The place we want is at {e['mid']} or before it.", note or why, KEY if note else 2.4 if why else 1.2
    if kind == 'few':
        why = "The count never goes down, so everything before it is out too." if first else ''
        return f"That's too few. The place we want comes after {e['mid']}.", note or why, KEY if note else 2.4 if why else 1.2
    if kind == 'bound':
        at = e['at']
        why = f"At {at - 1} there are {zeros(at - 1)}, and at {at} there are {zeros(at)}." if at and (own or zeros(at) - zeros(at - 1) > 1) else ''
        return f"{at} is the first with at least {z(want)}.", note or why, KEY if e['search'] == 2 else 2.2
    a, b = e['bounds'][1], e['bounds'][0]
    tail = "there is no such x" if a == b else f"there are {b - a} of them, from {a} to {b - 1}"
    return (f"{b} minus {a} is {b - a}, so {tail}.",
            note or "25 brings two zeros at once, so the count goes from 4 to 6, and 5 is skipped.", END)


def build(k, subtitle, notes=None):
    sc = Scene('#793 Preimage Size: where does the block start and end?', subtitle, side_width=250)
    legend = [(style('window')[1], 'it could be here'), (ACTIVE, 'the middle')]
    seen, last, top = set(), None, 5 * (k + 2)
    powers = [p for p in (5, 25, 125) if p <= top]
    for e in trace(k):
        kind = e['kind']
        if kind in ('start', 'next'):
            last = None
        if kind == 'zeros':
            last = e
        main = []
        if kind in ('ask', 'bound', 'done'):
            # a stretch of the two rows: x, and the zeros of x!
            at = {'ask': 0, 'bound': e.get('at'), 'done': e['bounds'][-1] if e['bounds'] else 0}[kind]
            xs = list(range(max(0, at - 3), max(0, at - 3) + 10))
            hit = {c: 'good' for c, x in enumerate(xs) if zeros(x) == k and kind == 'done'}
            if kind == 'bound':
                hit = {xs.index(at): 'active'}
            shown = [zeros(x) if kind != 'ask' or x < 6 else None for x in xs]
            main = [TextView([], title='x, and the zeros at the end of its factorial'),
                    DPTableView([xs, shown], row_labels=['x', 'zeros'], styles={(r, c): s for c, s in hit.items() for r in (0, 1)}, max_cell=50, gap=5, font=16)]
        else:
            main = [IntervalView([(*e['range'], '', 'window')], lo=0, hi=top, marker=e.get('mid'), title='Where the place we want can be')]
            if last:
                got = dict(last['parts'])
                main.append(DPTableView([[got.get(p, 0) for p in powers] + [last['count']]], row_labels=[f"{last['mid']}"],
                                        col_labels=[f'/ {p}' for p in powers] + ['zeros'],
                                        styles={(0, len(powers)): 'good' if last['count'] >= e['want'] else 'bad'}, max_cell=56, gap=12, font=17))
        rows = [(m, f"{c}, {'enough' if ok else 'too few'}", 'good' if ok else 'bad') for m, c, ok in e['tried']]
        cap, sub, hold = words(e, k, notes, seen)
        title = 'Tried' if e['want'] is None else f"At least {e['want']}"
        sc.frame(main, cap, sub, hold, side=MapView(rows, title, headers=('n', 'zeros of n!'), empty='(nothing tried yet)'),
                 counters={'k': k}, legend=legend if kind not in ('ask', 'bound', 'done') else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for k, want in SAMPLES:                                     # all first attempts pass LeetCode's examples
        assert by_walking(k) == every_sixth(k) == only_5_and_25(k) == near_4k(k) == want
    assert by_walking(HARD_PATTERN) == 0 and every_sixth(HARD_PATTERN) == only_5_and_25(HARD_PATTERN) == 5
    assert [k for k in range(30) if by_walking(k) == 0] == [5, 11, 17, 23, 29]
    assert by_walking(HARD_NEAR) == 5 and near_4k(HARD_NEAR) == 0 and zeros(40) == 9
    return [
        (build(HARD_PATTERN, 'Hard example: k = 30. Two values are skipped at once. Answer: 0.', NOTES_PATTERN),
         "The first values that are skipped are 5, 11, 17, 23 and 29. The rule \"every 6th one\" passes all of LeetCode's examples, and so does counting "
         "only the 5s and the 25s. Both say 5 here. But 125 brings three zeros at once, so 30 is skipped too, and the answer is 0."),
        (build(HARD_NEAR, 'Hard example: k = 10. The block comes later than you would guess. Answer: 5.', NOTES_NEAR),
         "There's about one zero for every 4 numbers, so it's tempting to only check the first multiple of 5 from 4 times k on. That passes all of "
         "LeetCode's examples. Here that's 40, which has 9 zeros, and you'd answer 0. The block goes from 45 to 49, so the answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: k = 5')
    finish(sc, 793, "Watch where the two searches end: both stop at 25, because the count jumps from 4 to 6 there, and nothing is left between them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
