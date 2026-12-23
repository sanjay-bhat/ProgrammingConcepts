#!/usr/bin/env python3
"""#187 Repeated DNA Sequences: a window of 10 letters and a set of everything seen.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

DNA = "AAAAACCCCCAAAAACCCCCCAAAAAGGGTTT"              # LeetCode example 1
SAMPLES = [(DNA, ['AAAAACCCCC', 'CCCCCAAAAA']), ('A' * 13, ['AAAAAAAAAA'])]

# Hard example (interactive page only). The only repeat is the very last piece, and it overlaps the first.
# range(len(s) - 10) passes both samples and returns nothing here.
# Notes are keyed by (kind, position) or a kind; they replace the second caption line and hold the frame.
HARD = "GATTACAGATTACAGAT"
HARD_NOTES = {
    'start': "17 letters make 8 pieces, starting at positions 0 to 7.",
    ('new', 6): "Nothing has repeated so far. A loop that ends one step too early stops here, with an empty answer.",
    ('repeat', 7): "The last piece is the only repeat. It shares three letters with the first one, and that's allowed.",
    'done': "Write len(s) - 10 instead of len(s) - 9, and you'd return an empty list.",
}


def plain_solution(s):
    """The notebook's solution, to cross-check the traced run."""
    seen, result = set(), set()
    for i in range(len(s) - 9):
        sub = s[i:i+10]
        if sub in seen:
            result.add(sub)
        seen.add(sub)
    return sorted(result)


def one_too_few(s):
    """First attempt: the loop ends one piece early."""
    seen, result = set(), set()
    for i in range(len(s) - 10):
        sub = s[i:i+10]
        if sub in seen:
            result.add(sub)
        seen.add(sub)
    return sorted(result)


def trace(s):
    events, first, found = [], {}, []                 # where each piece was first seen; repeats in the order found

    def rec(kind, **kw):
        events.append(dict(kind=kind, seen=list(first), found=list(found), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findRepeatedDnaSequences(self, s: str) -> list[str]:
            seen = set()
            result = set()
            rec('start')
            for i in range(len(s) - 9):
                sub = s[i:i+10]
                if sub in seen:
                    result.add(sub)
                    if sub not in found:                       # display only
                        found.append(sub)
                    rec('repeat', at=i, sub=sub, first=first[sub])
                else:                                          # display only
                    first[sub] = i
                seen.add(sub)
                if first[sub] == i:                            # display only
                    rec('new', at=i, sub=sub)
            try:                                               # so the last step is tied to the return line
                return list(result)
            finally:
                rec('done')

    got = Solution().findRepeatedDnaSequences(s)
    assert sorted(got) == plain_solution(s)
    return events


def words(e, s, notes):
    k = e['kind']
    own = notes is None
    note = (notes or {}).get(k) or (notes or {}).get((k, e.get('at')), '')
    if k == 'start':
        return ("Find every stretch of 10 letters that appears more than once.",
                note or "Slide a window along the text, and write down every piece we see.", STEP)
    if k == 'new':
        if own and e['at'] == 0:
            return (f"The first piece is {e['sub']}. It's not in the set, so store it.", "There's nothing to compare with yet.", STEP)
        return (f"Position {e['at']}: {e['sub']} is new. Store it.", note, KEY if note else QUICK * 1.5)
    if k == 'repeat':
        return (f"Position {e['at']}: {e['sub']} is already in the set. It's a repeat.",
                note or f"It first came up at position {e['first']}. The set knew that without looking back through the text.", KEY)
    n = len(e['found'])
    return (f"That was the last piece. {'One piece repeats' if n == 1 else 'Two pieces repeat'}: {' and '.join(e['found'])}.",
            note or "One lookup for each position: O(n) time.", END)


def build(s, subtitle, notes=None):
    sc = Scene('#187 Repeated DNA: have I seen these 10 letters before?', subtitle)
    legend = [(style('window')[1], 'the window'), (style('good')[1], 'a repeat'), (style('gold')[1], 'where it was first')]
    per_row = len(s) if len(s) <= 20 else (len(s) + 1) // 2          # long texts wrap onto a second row
    cell = min(46, 850 // per_row - 5)
    for e in trace(s):
        k = e['kind']
        look, lo, hi = {}, 0, -1
        if k in ('new', 'repeat'):
            lo, hi = e['at'], e['at'] + 9
            if k == 'repeat':
                look.update({p: 'gold' for p in range(e['first'], e['first'] + 10)})
            look.update({p: 'window' if k == 'new' else 'good' for p in range(lo, hi + 1)})
        views = []
        for a in range(0, len(s), per_row):
            b = min(a + per_row, len(s)) - 1
            x, y = max(lo, a), min(hi, b)
            views.append(ArrayView(list(s[a:b + 1]), {p - a: st for p, st in look.items() if a <= p <= b}, indices=False, cell=cell,
                                   window=(x - a, y - a) if x <= y else None, subs={p - a: str(p) for p in range(a, b + 1)}))
        chips = [(p, 'good' if p in e['found'] else 'active' if k == 'new' and p == e['sub'] else None) for p in e['seen']]
        views.append(ChipsView(chips, f"pieces stored in seen: {len(e['seen'])}  (green: in result too)", empty='(nothing yet)', size=13, max_rows=4))
        cap, sub, hold = words(e, s, notes)
        sc.frame(views, cap, sub, hold, legend=legend, counters={'repeats': len(e['found'])})
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                    # the first attempt passes both samples
        assert plain_solution(s) == one_too_few(s) == want
    assert plain_solution(HARD) == ['GATTACAGAT'] and one_too_few(HARD) == []
    return (build(HARD, 'Hard example: s = "GATTACAGATTACAGAT". The only repeat is the last piece. Answer ["GATTACAGAT"].', HARD_NOTES),
            "The only repeat is the very last piece. End the loop one step too early, with len(s) - 10, and both samples pass, "
            "but here you'd return an empty list.")


def main():
    args = cli()
    sc = build(DNA, f's = "{DNA}"')
    finish(sc, 187, "Watch position 10: the set already holds those 10 letters, so it's a repeat, and nobody had to look back through the text.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
