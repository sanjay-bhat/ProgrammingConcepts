#!/usr/bin/env python3
"""#275 H-Index II: the list is sorted, so binary search for the answer itself.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

PAPERS = [0, 1, 3, 5, 6]                              # LeetCode example 1
SAMPLES = [(PAPERS, 3), ([1, 2, 100], 2)]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, mid), replace the second caption line and hold the frame.
# 1) Finding the right paper, then returning its citations instead of the number of papers.
HARD_RETURN = [0, 0, 1, 2, 2, 7, 8, 9, 12, 15, 20]
NOTES_RETURN = {
    ('yes', 6): "The 7 we looked at is only a test that this group passed. The answer is the size of the group.",
    'done': "Return the citations of the paper you stopped at and you'd say 7. But only 6 papers have 7 or more.",
}
# 2) Starting with hi = n - 1, as in an ordinary binary search, so n itself is never tried.
HARD_ALL = [9, 9, 10, 12, 15, 17, 20, 22, 30]
NOTES_ALL = {
    ('mid', 9): "All 9 papers at once. This is the try that gets lost if the search starts with hi at 8.",
    'done': "Start hi at n - 1 and the search stops at 8. The answer is a count, and a count can be all of them.",
}


def plain_solution(citations):
    """The definition: the biggest h with at least h papers of h or more citations."""
    return max(h for h in range(len(citations) + 1) if sum(c >= h for c in citations) >= h)


def returns_citations(citations):
    """The first attempt that finds the right paper and returns its citations."""
    n = len(citations)
    return next((citations[i] for i in range(n) if citations[i] >= n - i), 0)


def never_tries_n(citations):
    """The first attempt that starts the search with hi = n - 1."""
    n = len(citations)
    lo, hi = 0, n - 1
    while lo < hi:
        mid = lo + (hi - lo + 1) // 2
        if citations[n - mid] >= mid:
            lo = mid
        else:
            hi = mid - 1
    return lo


def trace(papers):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def hIndex(self, citations: list[int]) -> int:
            n = len(citations)
            lo, hi = 0, n
            rec('start', lo=lo, hi=hi)
            while lo < hi:
                mid = lo + (hi - lo + 1) // 2
                rec('mid', lo=lo, hi=hi, mid=mid)
                if citations[n - mid] >= mid:
                    lo = mid
                    rec('yes', lo=lo, hi=hi, mid=mid)
                else:
                    hi = mid - 1
                    rec('no', lo=lo, hi=hi, mid=mid)
            try:                                                # so the step is tied to the return line
                return lo
            finally:
                rec('done', lo=lo, hi=hi)

    assert Solution().hIndex(papers) == plain_solution(papers)
    return events


def words(e, papers, notes):
    k, n, lo, hi, m = e['kind'], len(papers), e['lo'], e['hi'], e.get('mid')
    note = (notes or {}).get('done' if k == 'done' else (k, m))
    if k == 'start':
        return (f"The answer is some number of papers, from 0 to {n}.",
                "The list is sorted, so the best h papers are always the last h.", STEP)
    if k == 'mid':
        c = papers[n - m]
        group = "the last paper" if m == 1 else f"the last {m} papers"
        return (f"Try {m}, halfway between {lo} and {hi}{', rounded up' if (lo + hi) % 2 else ''}. Look at {group}. " + (f"It has {c}." if m == 1 else f"The weakest has {c}."),
                note or "", KEY if note else STEP)
    if k == 'yes':
        c = papers[n - m]
        cap = f"{c} is at least {m}, so all {m} papers pass." if m > 1 else f"{c} is at least 1, so 1 works."
        cap += f" The answer is {m} or more."
        if note:
            return cap, note, KEY
        if notes is None and m == 3:
            return cap, "One look settles it. The others are to its right, so they have at least as many.", KEY
        return cap, f"Everything below {m} is out." if lo < hi else "", STEP
    if k == 'no':
        c = papers[n - m]
        return (f"{c} is less than {m}, so {m} doesn't work. Neither does anything bigger.",
                note or "A bigger group would need more citations, and its weakest paper would have no more than this one.", KEY if note or (notes is None and m == 4) else STEP)
    return (f"There's only one number left. The h-index is {lo}.",
            note or "", END)


def build(papers, subtitle, notes=None):
    n = len(papers)
    sc = Scene('#275 H-Index II: binary search for the answer', subtitle, side_width=250)
    legend = [(ACTIVE, 'the paper we look at'), (style('window')[1], 'the group'), (style('good')[1], 'works')]
    size = min(58, 510 // (n + 1))
    tries = 0
    for e in trace(papers):
        k, lo, hi, m = e['kind'], e['lo'], e['hi'], e.get('mid')
        tries += k == 'mid'
        ps, hs = {}, {x: 'muted' for x in range(n + 1) if not lo <= x <= hi}
        win = None
        if m:
            ps = {x: 'good' if k == 'yes' else 'window' for x in range(n - m, n)}
            ps[n - m] = {'mid': 'active', 'yes': 'good', 'no': 'bad'}[k]
            win = (n - m, n - 1)
            hs[m] = {'mid': 'active', 'yes': 'good', 'no': 'bad'}[k]
        if k == 'done':
            ps, hs[lo] = {x: 'good' for x in range(n - lo, n)}, 'good'
            win = (n - lo, n - 1) if lo else None
        pt = {'lo': lo, 'hi': hi}
        if k == 'mid':
            pt['mid'] = m
        main = [TextView(['Citations, sorted'], size=14), ArrayView(papers, styles=ps, cell=size, window=win),
                TextView(['Possible answers'], size=14), ArrayView(list(range(n + 1)), styles=hs, cell=size, indices=False, pointers=pt)]
        rows = [('lo', lo, None), ('hi', hi, None)]
        if m:
            c, ok = papers[n - m], papers[n - m] >= m
            rows += [('mid', m, 'active'), ('weakest', c, 'active')]
            if k != 'mid':
                rows.append((f'{c} >= {m}?', 'yes' if ok else 'no', 'good' if ok else 'bad'))
        cap, sub, hold = words(e, papers, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'The search', headers=('name', 'value')), counters={'tries': tries}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for papers, want in SAMPLES:                               # both first attempts pass both samples
        assert plain_solution(papers) == returns_citations(papers) == never_tries_n(papers) == want
    assert plain_solution(HARD_RETURN) == 6 and returns_citations(HARD_RETURN) == 7
    assert plain_solution(HARD_ALL) == 9 and never_tries_n(HARD_ALL) == 8
    return [
        (build(HARD_RETURN, f'citations = {HARD_RETURN}. Hard example.', NOTES_RETURN),
         "Is the answer the number of papers, or the citations of the one you stopped at? In both samples they're the same number. "
         "Here, returning the citations gives 7. The answer is 6."),
        (build(HARD_ALL, f'citations = {HARD_ALL}. Hard example.', NOTES_ALL),
         "Every paper counts. Starting the search with hi at n - 1, as in an ordinary binary search, passes both samples, but here "
         "it gives 8. The answer is 9."),
    ]


def main():
    args = cli()
    sc = build(PAPERS, f'citations = {PAPERS}, sorted. Find the biggest h with at least h papers of h or more citations.')
    finish(sc, 275, "Watch how one paper answers for a whole group: if the weakest of the last 3 has 3 citations, all three do.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
