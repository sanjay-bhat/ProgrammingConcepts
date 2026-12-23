#!/usr/bin/env python3
"""#729 My Calendar I: keep the bookings sorted, and compare a new one with its two neighbours only.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import bisect
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

CALLS = [(10, 20), (15, 25), (20, 30)]                        # LeetCode example 1
WANT = [True, False, True]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's example.
# Notes are keyed by (kind, call number) or by kind, replace the second caption line and hold the frame.
# 1) Asking only whether one end of the new booking falls into an old one.
HARD_AROUND = [(10, 20), (30, 40), (25, 45), (20, 30)]
NOTES_AROUND = {
    ('find', 3): "Neither 25 nor 45 is taken. But is there really room?",
    ('no', 3): "It would swallow the whole booking from 30 to 40. Checking only its two ends misses that.",
    'done': "Check only the two ends, and you'd accept 25 to 45, and then turn down 20 to 30, which is fine.",
}
# 2) Looking only at the booking before.
HARD_RIGHT = [(30, 40), (10, 20), (20, 35), (20, 30)]
NOTES_RIGHT = {
    ('find', 3): "On the left, everything is fine. Is that enough?",
    ('no', 3): "The booking before is no problem, but this one runs into the booking after.",
    'done': "Look only at the booking before, and you'd accept 20 to 35, and then turn down 20 to 30.",
}


def one_by_one(calls, has_room):
    """Compare with the accepted bookings by a given rule, and keep what fits."""
    kept, out = [], []
    for start, end in calls:
        out.append(has_room(kept, start, end))
        if out[-1]:
            kept.append((start, end))
    return out


def no_overlap(kept, start, end):
    """The definition: one is over before the other starts."""
    return all(end <= a or b <= start for a, b in kept)


def ends_are_free(kept, start, end):
    """The first attempt that asks whether the new start or the new end is taken."""
    return not any(a <= start < b or a < end <= b for a, b in kept)


def left_is_over(kept, start, end):
    """The first attempt that looks at the booking before and forgets the one after."""
    return all(b <= start for _, b in sorted(b for b in kept if b[0] <= start)[-1:])


def trace(calls):
    events, answers = [], []

    def rec(kind, cal, idx=None, new=None):
        events.append(dict(kind=kind, idx=idx, new=new, call=len(answers) + 1, answers=list(answers),
                           starts=list(cal.starts), ends=list(cal.ends)))

    # ---- the notebook's solution, with rec() calls added ----
    class MyCalendar:
        def __init__(self):
            self.starts = [-1, float('inf')]
            self.ends   = [-1, float('inf')]
            rec('start', self)

        def book(self, start: int, end: int) -> bool:
            idx = bisect.bisect_right(self.starts, start)
            rec('find', self, idx, (start, end))
            if self.ends[idx - 1] <= start and end <= self.starts[idx]:
                self.starts.insert(idx, start)
                self.ends.insert(idx, end)
                rec('yes', self, idx, (start, end))
                try:                                            # so the last step is tied to the return line
                    return True
                finally:
                    if len(answers) == len(calls) - 1:
                        answers.append(True)
                        rec('done', self)
                        answers.pop()
            try:                                                # so the step is tied to the return line
                return False
            finally:
                rec('no', self, idx, (start, end))

    cal = MyCalendar()
    for start, end in calls:
        answers.append(cal.book(start, end))
    assert events[-1]['kind'] == 'done' and answers == one_by_one(calls, no_overlap)
    return events


def words(e, notes):
    kind, idx, new, starts, ends, turn = (e[x] for x in ('kind', 'idx', 'new', 'starts', 'ends', 'call'))
    note = (notes or {}).get('done' if kind == 'done' else (kind, turn))
    if kind == 'start':
        return "The calendar starts with two dividers that aren't bookings.", "Thanks to them, every new booking has a neighbour on both sides.", STEP
    if kind == 'done':
        yes = e['answers'].count(True)
        return f"{yes} of {len(e['answers'])} bookings were accepted.", note or "Each one was compared with its two neighbours, and with nothing else.", END
    start, end = new
    if kind == 'find':
        left = "the divider" if idx == 1 else f"{starts[idx - 1]} to {ends[idx - 1]}"
        right = "the divider" if idx == len(starts) - 1 else f"{starts[idx]} to {ends[idx]}"
        sides = "Its neighbours are the two dividers." if left == right else f"On its left is {left}, on its right {right}."
        hard_one = notes is None and idx > 1
        return (f"Someone asks for {start} to {end}. {sides}",
                note or (f"The one on the left is over at {ends[idx - 1]}. Is that early enough?" if hard_one else "Are both out of the way?"),
                KEY if note or hard_one else STEP)
    if kind == 'yes':
        touch = ends[idx - 1] == start or starts[idx + 1] == end
        return (f"There's room, so {start} to {end} is accepted.",
                "Two bookings may touch, because the end isn't included." if touch else "It goes between its neighbours, so the list stays sorted.", STEP)
    why = f"The one on the left is only over at {ends[idx - 1]}, and that's after {start}." if ends[idx - 1] > start else \
        f"The one on the right already starts at {starts[idx]}, and that's before {end}."
    return f"No room. {why}", note or "It's turned down, and nothing is stored.", KEY if note else STEP


def build(calls, subtitle, notes=None):
    sc = Scene('#729 My Calendar I', subtitle, side_width=220)
    legend = [(ACTIVE, 'neighbour'), (style('window')[1], 'new booking'), (style('good')[1], 'accepted'), (style('bad')[1], 'turned down')]
    for e in trace(calls):
        kind, idx, new = e['kind'], e['idx'], e['new']
        near = (idx - 1, idx) if kind == 'find' else ()
        if kind == 'no':                                       # the neighbour that's in the way
            near = (idx - 1,) if e['ends'][idx - 1] > new[0] else (idx,)
        pick = lambda i: 'active' if i in near else 'good' if kind == 'yes' and i == idx or kind == 'done' else 'plain'
        rows = list(enumerate(zip(e['starts'], e['ends'])))
        kept = [(s, t, f'{s}-{t}', pick(i)) for i, (s, t) in rows[1:-1]]
        ask = [(*new, f'{new[0]}-{new[1]}', 'window' if kind == 'find' else 'bad')] if kind in ('find', 'no') else []
        if kind == 'start':                                    # show the first request
            ask = [(*calls[0], f'{calls[0][0]}-{calls[0][1]}', 'window')]
        table = [('divider', x, pick(i) if near and i in near else 'muted') if i in (0, len(rows) - 1) else (s, t, pick(i))
                 for i, (s, t) in rows for x in [-1 if i == 0 else '∞']]
        cap, sub, hold = words(e, notes)
        title = {'start': 'The first request', 'find': 'Accepted, and the new one last', 'no': 'Accepted, and the new one last'}
        sc.frame([IntervalView(kept + ask, 0, 50, title=title.get(kind, 'Accepted'))], cap, sub, hold, side=MapView(table, 'The sorted list', headers=('start', 'end')),
                 counters={'answers': ', '.join('yes' if a else 'no' for a in e['answers'])} if e['answers'] else {}, legend=legend)
    return sc


def hard():
    """Harder calls for the interactive page (scripts/motion_build.py)."""
    for rule in (no_overlap, ends_are_free, left_is_over):     # both first attempts pass LeetCode's example
        assert one_by_one(CALLS, rule) == WANT
    for calls, wrong in ((HARD_AROUND, ends_are_free), (HARD_RIGHT, left_is_over)):
        assert one_by_one(calls, no_overlap) == [True, True, False, True]
        assert one_by_one(calls, wrong) == [True, True, True, False]
    return [
        (build(HARD_AROUND, 'Hard example: a new booking that contains an old one.', NOTES_AROUND),
         "Someone asks for 25 to 45, and there's a booking from 30 to 40. Neither end of the new one is taken, so a check of the two ends "
         "says yes. The right answers are yes, yes, no, yes, and with that check you'd get yes, yes, yes, no."),
        (build(HARD_RIGHT, 'Hard example: a new booking that only clashes with the one after it.', NOTES_RIGHT),
         "In LeetCode's example, every clash comes from the left. Here, 20 to 35 has room on the left and runs into 30 to 40. If you only "
         "look at the booking before, you get yes, yes, yes, no instead of yes, yes, no, yes."),
    ]


def main():
    args = cli()
    sc = build(CALLS, 'book(10,20), book(15,25), book(20,30). Accept a booking only if there\'s room.')
    finish(sc, 729, "Watch the two neighbours: the booking before has to be over, and the one after mustn't have started.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
