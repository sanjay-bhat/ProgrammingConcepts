#!/usr/bin/env python3
"""#216 Combination Sum III: pick digits upwards, carry what's still needed, undo and try the next.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, 7)                                         # LeetCode example 1: [[1,2,4]]
SAMPLES = [((3, 7), [[1, 2, 4]]), ((3, 9), [[1, 2, 6], [1, 3, 5], [2, 3, 4]]), ((4, 1), [])]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, picked digits), replace the second caption line and hold the frame.
# 1) range(start, 9) stops at 8, so the 9 is never picked: the only answer is lost.
HARD_NINE = (2, 17)
NOTES_NINE = {
    ('miss', (1, 9)): "The loop really does have to reach the 9. In Python that means range(start, 10).",
    ('hit', (8, 9)): "The very last pair to be tried is the only one that works.",
    'done': "Write range(start, 9), and the 9 is never picked. You'd return an empty list.",
}
# 2) Looping up to n instead of 9 picks 'digits' like 10 when n is large enough.
HARD_TEN = (3, 13)
NOTES_TEN = {
    ('done-node', (1, 2)): "We still need 10 here, but there's no digit 10. The loop has to stop at 9 even when more is needed.",
    'done': "Loop up to n, and you'd also get 1, 2 and 10. That adds up to 13, but 10 isn't a digit.",
}


def search(k, n, top):
    """The notebook's solution, with the largest digit it may pick as a parameter."""
    result = []

    def backtrack(start, remain, curr):
        if len(curr) == k:
            if remain == 0:
                result.append(curr[:])
            return
        for i in range(start, top + 1):
            if i > remain:
                break
            curr.append(i)
            backtrack(i + 1, remain - i, curr)
            curr.pop()

    backtrack(1, n, [])
    return result


def plain_solution(k, n):
    return search(k, n, 9)


def stop_at_eight(k, n):
    """First attempt 1: range(start, 9), which never reaches the 9."""
    return search(k, n, 8)


def up_to_n(k, n):
    """First attempt 2: range(start, n + 1), because nothing above n can fit."""
    return search(k, n, n)


def trace(k, n):
    events, calls = [], []

    def rec(kind, curr, **kw):
        events.append(dict(kind=kind, curr=list(curr), result=[r[:] for r in result], calls=list(calls), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    result = []

    def backtrack(start: int, remain: int, curr: list[int]):
        calls.append((start, remain))
        if len(curr) == k:
            if remain == 0:
                result.append(curr[:])
                rec('hit', curr, start=start, remain=remain)
            else:
                rec('miss', curr, start=start, remain=remain)
            calls.pop()
            return
        rec('enter', curr, start=start, remain=remain)
        cut = None                                             # display only
        for i in range(start, 10):
            if i > remain:
                cut = i                                        # display only
                rec('cut', curr, start=start, remain=remain, i=i)
                break
            curr.append(i)
            backtrack(i + 1, remain - i, curr)
            curr.pop()
        if cut is None and curr:
            rec('done-node', curr, start=start, remain=remain)
        calls.pop()

    backtrack(1, n, [])
    rec('done', [], start=None, remain=None)
    assert result == plain_solution(k, n)
    return events


def plus(xs):
    return ' plus '.join(map(str, xs))


def words(e, k, n, notes, seen):
    kd, c, r = e['kind'], e['curr'], e['remain']
    own = notes is None
    note = (notes or {}).get('done' if kd == 'done' else (kd, tuple(c)))
    hold = KEY if note else STEP
    first = kd not in seen
    seen.add(kd)
    if kd == 'enter':
        if not c:
            return (f"Pick {k} different digits that add up to {n}. We start by needing all {n}.",
                    "Each digit must be bigger than the one before, so no group can turn up twice.", STEP)
        rest = f"start from {e['start']}" if e['start'] <= 9 else "there are no digits left to try"
        return f"Pick {c[-1]}. We still need {r}, and the next digit must be bigger, so {rest}.", note or '', hold if own or note else 0.9
    if kd == 'miss':
        return f"Pick {c[-1]}. That's {k} digits, but we still need {r}. Not a match.", note or '', KEY if note else 0.7
    if kd == 'hit':
        return (f"Pick {c[-1]}. {plus(c)} makes {n}, with nothing left over. Save a copy.",
                note or ("A copy, because this one list keeps changing as we go on." if first else ''), KEY if note or first else STEP)
    if kd == 'cut':
        what = f"Next would be {e['i']}, but we only need {r}. " if r else f"Nothing more is needed, but we don't have {k} digits. "
        tail = "Stop, and undo the last pick." if c else "Stop: we've tried every first digit that fits."
        if first:
            return what + tail, "Every digit after it is bigger still, so none of them can fit either.", KEY
        return what + tail, note or '', KEY if note else 0.9
    if kd == 'done-node':
        if e['start'] > 9:
            return "No digit is bigger than 9. Undo it and move on.", note or '', KEY if note else 0.7
        return f"That was the 9, the last digit. Undo the {c[-1]} and move on.", note or '', KEY if note else 0.7
    m = len(e['result'])
    return (f"Every first digit has been tried. {'One group works' if m == 1 else f'{m} groups work'}.",
            note or "At most 512 calls for any input, because there are only 512 different groups of digits.", END)


def fmt(xs):
    return ' + '.join(map(str, xs))


def build(k, n, subtitle, notes=None):
    sc = Scene('#216 Combination Sum III: pick upwards, undo, try the next', subtitle, side_width=290)
    legend = [(style('good')[1], 'picked'), (ACTIVE, 'just picked'), (style('bad')[1], 'too big'), (style('muted')[1], 'not allowed: must go up')]
    seen = set()
    for e in trace(k, n):
        kd, c = e['kind'], e['curr']
        st, ptr = {}, {}
        if kd == 'done':
            st = {d - 1: 'muted' for d in range(1, 10)}
        else:
            st.update({d - 1: 'muted' for d in range(1, min(e['start'], 10))})
            st.update({d - 1: 'good' for d in c})
            if kd in ('enter', 'miss', 'hit') and c:
                st[c[-1] - 1] = 'active' if kd != 'hit' else 'good'
            if kd == 'cut':
                st.update({d - 1: 'bad' for d in range(e['i'], 10)})
            if kd == 'enter' and e['start'] <= 9:
                ptr = {'start': e['start'] - 1}
        digits = ArrayView(list(range(1, 10)), st, pointers=ptr, title='digits', indices=False, cell=48)
        slots = ArrayView(c + [None] * (k - len(c)), {j: ('good' if j < len(c) else 'muted') for j in range(k)}, title='picked', indices=False, cell=48)
        chips = ChipsView([(fmt(r), 'good') for r in e['result']], 'Groups found', empty='(none yet)', max_rows=3)
        views = [digits, slots, chips] if kd != 'done' else [chips]
        stack = [f'start {s}, still need {r}' for s, r in e['calls']]
        cap, sub, hold = words(e, k, n, notes, seen)
        sc.frame(views, cap, sub, hold, side=StackView(stack, 'Calls, one per pick', base=f'k = {k}, n = {n}', empty='(finished)'),
                 counters={'still need': e['remain']} if kd != 'done' else {'groups': len(e['result'])}, legend=legend if kd != 'done' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (k, n), want in SAMPLES:                               # both shortcuts pass all three samples
        assert plain_solution(k, n) == stop_at_eight(k, n) == up_to_n(k, n) == want
    assert plain_solution(*HARD_NINE) == [[8, 9]] and stop_at_eight(*HARD_NINE) == []
    assert len(plain_solution(*HARD_TEN)) == 7 and len(up_to_n(*HARD_TEN)) == 8 and [1, 2, 10] in up_to_n(*HARD_TEN)
    return [
        (build(*HARD_NINE, 'Hard example: k = 2, n = 17. The only answer needs the 9. Answer [[8,9]].', NOTES_NINE),
         "The only answer needs the 9. Python's range(start, 9) stops at 8, and all three samples still pass, because none of their "
         "answers has a 9 in it. Here it returns an empty list. The answer is [[8,9]]."),
        (build(*HARD_TEN, 'Hard example: k = 3, n = 13. The sum is bigger than the largest digit. Answer: 7 groups.', NOTES_TEN),
         "The target is bigger than the largest digit. Looping up to n, and not to 9, passes all three samples, but here it returns "
         "8 groups, one of them being 1, 2 and 10. The answer has 7."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'k = 3, n = 7: pick 3 different digits from 1 to 9 that add up to 7.')
    finish(sc, 216, "Watch the first time a digit is too big: every digit after it is bigger still, so the whole rest of the row is "
                    "skipped at once.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
