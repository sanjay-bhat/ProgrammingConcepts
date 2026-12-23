#!/usr/bin/env python3
"""#731 My Calendar II: write down the changes, add them up, and never let the count reach 3.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [(10, 20), (50, 60), (10, 40), (5, 15), (5, 10), (25, 55)]            # LeetCode example 1
WANT = [True, True, True, False, True, True]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's example.
# Notes are keyed by (call, kind) or (call, 'step', time), or 'done', and hold the frame.
# 1) Only looking at the two ends of the new event.
HARD_INSIDE = [(10, 30), (15, 20), (5, 40), (20, 35)]
NOTES_INSIDE = {
    (3, 'put'): "Nothing is running at 5, and nothing at 40. If you only check the two ends, this one looks fine.",
    (3, 'step', 15): "The crowded stretch is in the middle of the new event, far from both of its ends.",
    (4, 'step', 20): "One event ends at 20 and the new one starts there. The two changes cancel out.",
    'done': "Check only the ends, and you'd accept 5 to 40. Then you'd turn down 20 to 35, although it fits.",
}
# 2) Deleting the entries of a rejected event instead of undoing its changes.
HARD_SHARED = [(10, 20), (10, 30), (10, 15), (12, 18)]
NOTES_SHARED = {
    (3, 'no'): "Two other events start at 10 as well. Delete the entry, and you'd lose them too.",
    (4, 'step', 10): "The two events that start at 10 are still counted, because we only took back our own change.",
    'done': "Delete the entry for 10 after the third call, and you'd say yes to the fourth.",
}


def by_counting(calls):
    """The slow, certain answers: count the running events at every start."""
    kept, out = [], []
    for a, b in calls:
        new = kept + [(a, b)]
        ok = all(sum(x <= t < y for x, y in new) < 3 for t, _ in new)
        kept = new if ok else kept
        out.append(ok)
    return out


def ends_only(calls):
    """First attempt 1: how many events are running at the new one's start, and at its end?"""
    kept, out = [], []
    for a, b in calls:
        ok = sum(x <= a < y for x, y in kept) < 2 and sum(x < b <= y for x, y in kept) < 2
        if ok:
            kept.append((a, b))
        out.append(ok)
    return out


def deleting(calls):
    """First attempt 2: the notebook's code, but a no deletes the two entries."""
    delta, out = {}, []
    for a, b in calls:
        delta[a] = delta.get(a, 0) + 1
        delta[b] = delta.get(b, 0) - 1
        cur, ok = 0, True
        for v in sorted(delta):
            cur += delta[v]
            if cur >= 3:
                del delta[a], delta[b]
                ok = False
                break
        out.append(ok)
    return out


def trace(calls):
    events, st = [], {'call': 0, 'kept': [], 'answers': [], 'run': {}}

    def rec(kind, delta, **kw):
        events.append(dict(kind=kind, delta=dict(sorted(delta.items())), call=st['call'], kept=list(st['kept']),
                           answers=list(st['answers']), run=dict(st['run']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class MyCalendarTwo:
        def __init__(self):
            self.delta: dict[int, int] = {}

        def book(self, start: int, end: int) -> bool:
            st['call'] += 1
            st['run'] = {}
            self.delta[start] = self.delta.get(start, 0) + 1
            self.delta[end]   = self.delta.get(end,   0) - 1
            rec('put', self.delta, new=(start, end))
            cur = 0
            for v in sorted(self.delta):
                cur += self.delta[v]
                st['run'][v] = cur
                rec('step', self.delta, new=(start, end), v=v, cur=cur)
                if cur >= 3:
                    self.delta[start] -= 1
                    self.delta[end]   += 1
                    st['answers'].append(False)
                    rec('no', self.delta, new=(start, end))
                    return False
            st['answers'].append(True)
            st['kept'].append((start, end))
            try:                                               # so the step is tied to the return line
                return True
            finally:
                rec('yes', self.delta, new=(start, end))

    cal = MyCalendarTwo()
    rec('start', cal.delta)
    got = [cal.book(a, b) for a, b in calls]
    st['run'] = {}
    rec('done', cal.delta)
    assert got == by_counting(calls)
    return events


def words(e, notes, seen):
    k, n = e['kind'], e['call']
    own = notes is None
    note = (notes or {}).get('done' if k == 'done' else (n, k, e['v']) if k == 'step' else (n, k))
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Two events may run at the same time, but never three.",
                "We'll only write down what changes: one more at a start, one less at an end.", STEP * 1.6)
    if k == 'done':
        yes = sum(e['answers'])
        return f"All {n} calls are answered: {yes} yes, {n - yes} no.", note or "The map never knew which event is which. It only counted.", END
    a, b = e['new']
    if k == 'put':
        why = "We put it in as if the answer was yes, and then we check." if own and first else ''
        return f"Book {a} to {b}: one more at {a}, one less at {b}.", note or why, KEY if note else 2.0 if why else STEP
    if k == 'step':
        v, cur, d = e['v'], e['cur'], e['delta'][e['v']]
        what = 'no change' if d == 0 else f"{abs(d)} {'more' if d > 0 else 'less'}"
        runs = {0: 'Nothing is running', 1: 'One event is running', 2: 'Two events are running', 3: 'Three events are running'}[cur]
        cap = f"At {v}: {what}. {runs}{', and that is one too many' if cur == 3 else ''}."
        if cur == 3:
            return cap, note or "We don't have to look any further.", KEY
        if own and n == 5 and v == 10:
            note = "Two events start at 10, and the new one ends there. So it's one more, and never three."
        return cap, note or '', KEY if note else QUICK * 1.5
    if k == 'no':
        return (f"The answer is no. Take back our own two changes, at {a} and at {b}.",
                note or "The map is as it was before. The entries stay, even if they're 0 now.", KEY)
    why = "It overlaps two other events, but one after the other." if own and n == 6 else ''
    return f"The count never reached 3, so the answer is yes. {a} to {b} stays.", note or why, KEY if note or why else STEP


def build(calls, subtitle, notes=None):
    sc = Scene('#731 My Calendar II: count the changes', subtitle, side_width=250)
    legend = [(ACTIVE, 'new event, being checked'), (style('window')[1], 'booked'), (style('bad')[1], 'three at once')]
    lo, hi = min(a for a, _ in calls), max(b for _, b in calls)
    lo = 0 if lo < 10 else lo
    seen = set()
    for e in trace(calls):
        k, d = e['kind'], e['delta']
        testing = k in ('put', 'step', 'no')
        full = k == 'step' and e['cur'] == 3 or k == 'no'
        bars = [(a, b, f'{a}-{b}', 'good' if k == 'yes' and (a, b) == e['new'] else 'window') for a, b in e['kept']]
        if testing:
            a, b = e['new']
            bars.append((a, b, f'{a}-{b}', 'bad' if full else 'active'))
        main = [IntervalView(bars, lo=lo, hi=hi, marker=e.get('v'))]
        if d:
            times = list(d)
            sign = lambda x: f'+{x}' if x > 0 else str(x)
            styles, rings = {}, []
            for c, t in enumerate(times):
                if k in ('put', 'no') and t in e['new']:
                    styles[0, c] = 'active'
                elif d[t] == 0:
                    styles[0, c] = 'muted'
                if t in e['run']:
                    styles[1, c] = 'bad' if e['run'][t] >= 3 else 'window'
                if t == e.get('v'):
                    rings = [((0, c), ACTIVE), ((1, c), ACTIVE)]
            main.append(DPTableView([[sign(d[t]) for t in times], [e['run'].get(t) if k != 'done' else None for t in times]][:1 if k == 'done' else 2],
                                    row_labels=['change', 'running'][:1 if k == 'done' else 2], col_labels=times, styles=styles, rings=rings, max_cell=48, gap=6))
        rows = [(f'{a}-{b}', 'yes' if ok else 'no', 'good' if ok else 'bad') for (a, b), ok in zip(calls, e['answers'])]
        if k in ('put', 'step'):
            rows.append((f'{e["new"][0]}-{e["new"][1]}', '...', 'active'))
        cap, sub, hold = words(e, notes, seen)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Calls', headers=('book', 'answer')),
                 counters={'running': e['cur']} if k == 'step' else None, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_counting(MAIN) == ends_only(MAIN) == deleting(MAIN) == WANT       # both first attempts pass the example
    assert by_counting(HARD_INSIDE) == [True, True, False, True] and ends_only(HARD_INSIDE) == [True, True, True, False]
    assert by_counting(HARD_SHARED) == [True, True, False, False] and deleting(HARD_SHARED) == [True, True, False, True]
    return [
        (build(HARD_INSIDE, 'Hard example: the third event covers a crowded stretch. Answers: yes, yes, no, yes.', NOTES_INSIDE),
         "It's tempting to ask only what's running when the new event starts, and when it ends. That passes LeetCode's example. Here it "
         "accepts 5 to 40, although two events are already running in the middle of it."),
        (build(HARD_SHARED, 'Hard example: three events start at the same time. Answers: yes, yes, no, no.', NOTES_SHARED),
         "After a no, you could delete the event's two times from the map. That passes LeetCode's example. Here two other events start at 10 as well, "
         "so they'd be forgotten, and the fourth call would get a yes. The right answer is no."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: six events, one after the other. Is there room?')
    finish(sc, 731, "Watch the fourth call: the count reaches 3 at time 10, so the event is taken out again, and the fifth call finds the map as it was.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
