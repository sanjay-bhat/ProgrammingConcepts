#!/usr/bin/env python3
"""#274 H-Index: count the papers at each number of citations, then add up from the top.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PAPERS = [3, 0, 6, 1, 5]                              # LeetCode example 1
SAMPLES = [(PAPERS, 3), ([1, 3, 1], 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, index), replace the second caption line and hold the frame.
# 1) Assuming the answer has to be one of the citation counts.
HARD_VALUE = [7, 2, 9, 6, 0, 8, 1]
NOTES_VALUE = {
    ('check', 5): "No paper has exactly 5 citations. We still have to ask, because the answer doesn't have to be in the list.",
    ('found', 4): "No paper has exactly 4 citations, and 4 is still the answer.",
    'done': "Only try numbers that are in the list and you'd say 2: 6 fails, and the next one down is 2.",
}
# 2) Taking the average, which two famous papers blow up.
HARD_FAMOUS = [1000, 1, 0, 847, 4, 1, 0]
NOTES_FAMOUS = {
    ('put', 0): "With 7 papers the answer can't be above 7. So 1,000 citations count for no more than 7 do.",
    ('check', 4): "The two famous papers count as two papers here, and nothing more.",
    'done': "The average is 264, and the middle value is 1. Neither of them counts papers.",
}


def plain_solution(citations):
    """The definition: the biggest h with at least h papers of h or more citations."""
    return max(h for h in range(len(citations) + 1) if sum(c >= h for c in citations) >= h)


def only_listed(citations):
    """The first attempt that only tries numbers in the list."""
    return max((c for c in citations if sum(x >= c for x in citations) >= c), default=0)


def average(citations):
    return sum(citations) // len(citations)


def middle(citations):
    return sorted(citations)[len(citations) // 2]


def trace(papers):
    events, now = [], {'at': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, bucket=list(bucket), total=total, **now, **kw))

    bucket, total = [], 0

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def hIndex(self, citations: list[int]) -> int:
            nonlocal bucket, total
            n = len(citations)
            bucket = [0] * (n + 1)
            rec('start')
            now['at'] = -1                                      # display only
            for c in citations:
                bucket[min(c, n)] += 1
                now['at'] += 1                                  # display only
                rec('put', c=c, i=min(c, n))
            total = 0
            for i in range(n, -1, -1):
                total += bucket[i]
                if total >= i:
                    try:                                        # so the step is tied to the return line
                        return i
                    finally:
                        rec('found', i=i)
                        rec('done', i=i)
                rec('check', i=i)
            return 0

    assert Solution().hIndex(papers) == plain_solution(papers)
    return events


def words(e, papers, notes):
    k, i, n, t = e['kind'], e.get('i'), len(papers), e['total']
    note = (notes or {}).get('done' if k == 'done' else (k, e['at'] if k == 'put' else i))
    pl = lambda q: f"{q} paper has" if q == 1 else f"{q} papers have"
    if k == 'start':
        return (f"One box for each possible answer, from 0 to {n}. Each will hold a number of papers.",
                f"There are {n} papers, so the answer can't be above {n}.", STEP)
    if k == 'put':
        c = e['c']
        cap = (f"This paper has {c:,} citations. That's more than {n}, so it goes in the last box." if c > n else
               f"This paper has {c} citation{'' if c == 1 else 's'}. Add 1 to box {c}.")
        if note:
            return cap, note, KEY
        if notes is None and c > n:
            return cap, f"With only {n} papers, 6 citations are no more useful than {n}.", KEY
        return cap, "", 0.9
    if k == 'check':
        return (f"Could it be {i}? Only {pl(t)} {i} or more citations. We'd need {i}, so no.",
                note or ("Now add up the boxes, starting from the right." if i == n else "Move one box to the left."), KEY if note else STEP)
    if k == 'found':
        return (f"Could it be {i}? {pl(t)} {i} or more citations, and {i} is what we need. Yes.",
                note or "We came down from the top, so the first number that works is the biggest.", KEY)
    return (f"The h-index is {i}: at least {i} papers have {i} or more citations.",
            note or "Two passes over a short list. Nothing had to be sorted.", END)


def build(papers, subtitle, notes=None):
    n = len(papers)
    sc = Scene('#274 H-Index: count the papers, then add up from the top', subtitle, side_width=270)
    legend = [(ACTIVE, 'now'), (style('window')[1], 'counted so far'), (style('good')[1], 'papers in the answer')]
    for e in trace(papers):
        k, i, at = e['kind'], e.get('i'), e['at']
        ps, bs = {}, {}
        if k == 'put':
            ps = {x: 'muted' for x in range(at)} | {at: 'active'}
            bs = {i: 'active'}
        elif k in ('check', 'found', 'done'):
            ok = 'good' if k in ('found', 'done') else 'window'
            ps = {x: ok if c >= i else 'muted' for x, c in enumerate(papers)}
            bs = {x: ok for x in range(i + 1, n + 1)} | {i: 'good' if ok == 'good' else 'active'}
        size = min(62, 540 // (n + 1))
        main = [TextView(['Citations of each paper'], size=14), ArrayView(papers, styles=ps, cell=size, indices=False),
                TextView([f'How many papers have this many citations ({n} means {n} or more)'], size=14),
                ArrayView(e['bucket'], styles=bs, cell=size, window=(i, n) if k in ('check', 'found', 'done') else None)]
        if k in ('start', 'put'):
            rows = [('papers', n, None), ('counted', (at if at is not None else -1) + 1, 'active' if k == 'put' else None)]
        else:
            rows = [('try i =', i, 'active' if k == 'check' else 'good'), ('total', e['total'], 'window' if k == 'check' else 'good'),
                    ('enough?', 'yes' if e['total'] >= i else 'no', 'good' if e['total'] >= i else 'bad')]
        cap, sub, hold = words(e, papers, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Counting papers' if k in ('start', 'put') else 'Is i possible?', headers=('name', 'value')),
                 counters={'h-index': i if k in ('found', 'done') else '?'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for papers, want in SAMPLES:                               # all three shortcuts pass both samples
        assert plain_solution(papers) == only_listed(papers) == average(papers) == middle(papers) == want
    assert plain_solution(HARD_VALUE) == 4 and only_listed(HARD_VALUE) == 2
    assert plain_solution(HARD_FAMOUS) == 3 and average(HARD_FAMOUS) == 264 and middle(HARD_FAMOUS) == 1
    return [
        (build(HARD_VALUE, f'citations = {HARD_VALUE}. Hard example: the answer is not in the list.', NOTES_VALUE),
         "The answer isn't one of the numbers in the list. Trying only the numbers you were given passes both samples, but here "
         "it gives 2. The answer is 4."),
        (build(HARD_FAMOUS, f'citations = {HARD_FAMOUS}. Hard example: two very famous papers.', NOTES_FAMOUS),
         "Two papers are far more famous than the rest. Taking the average passes both samples, but here it gives 264, with only "
         "7 papers. The answer is 3."),
    ]


def main():
    args = cli()
    sc = build(PAPERS, f'citations = {PAPERS}. Find the biggest h with at least h papers of h or more citations.')
    finish(sc, 274, "Watch the total catch up with the number we're trying: at 5 there are 2 papers, at 4 still 2, and at 3 there are 3.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
