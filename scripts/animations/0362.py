#!/usr/bin/env python3
"""#362 Design Hit Counter: 300 slots that get used again and again.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

H, G = 'hit', 'getHits'
MAIN = [(H, 1), (H, 2), (H, 3), (G, 4), (H, 300), (G, 300), (G, 301)]           # LeetCode's example
MAIN_OUT = [3, 4, 3]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), or by 'start' / 'done', and hold the frame.
# 1) A slot gets the new time, but its old count stays.
HARD_REUSE = [(H, 5), (H, 5), (H, 120), (G, 304), (H, 305), (G, 305), (G, 420)]
NOTES_REUSE = {
    'start': "Seconds 5 and 305 are exactly 300 apart. So they share a slot.",
    (3, 'answer'): "Second 5 is 299 seconds ago, so its two hits still count, just barely.",
    (4, 'reset'): "Write down the new time but keep the old 2, and two hits from second 5 would suddenly look brand new.",
    (5, 'answer'): "With the old count, slot 5 would hold 3, and you'd return 4.",
    'done': "One line makes the difference: when a slot changes hands, its count starts again at 0.",
}
# 2) Remembering the seconds, and not how often each one came up.
HARD_SAME = [(H, 7), (H, 7), (H, 7), (G, 7), (H, 306), (H, 306), (G, 306), (G, 307)]
NOTES_SAME = {
    'start': "Several hits can come in the same second. How many do you count then?",
    (1, 'count'): "Second 7 again. The slot keeps its time, and only the count goes up.",
    (3, 'answer'): "If you only remember the seconds, there's just one: 7. You'd return 1.",
    (6, 'answer'): "Two seconds with a hit, but five hits.",
    'done': "Remember only the seconds, and you'd return 1, 2 and 1.",
}


def by_list(calls):
    """The slow, certain answer: keep every hit, and look at all of them each time."""
    seen, out = [], []
    for what, t in calls:
        if what == H:
            seen.append(t)
        else:
            out.append(sum(t - 300 < x <= t for x in seen))
    return out


def no_reset(calls):
    """First attempt 1: the slots, but the count is never set back to 0."""
    times, hits, out = [0] * 300, [0] * 300, []
    for what, t in calls:
        if what == H:
            times[t % 300] = t
            hits[t % 300] += 1
        else:
            out.append(sum(hits[i] for i in range(300) if t - times[i] < 300))
    return out


def only_seconds(calls):
    """First attempt 2: a set with all the seconds in which something happened."""
    seen, out = set(), []
    for what, t in calls:
        if what == H:
            seen.add(t)
        else:
            out.append(sum(t - 300 < x <= t for x in seen))
    return out


def trace(calls):
    events = []
    st = dict(at=-1, out=[], log=[])

    def rec(kind, **kw):
        me = st.get('me')
        events.append(dict(kind=kind, at=st['at'], out=list(st['out']), log=list(st['log']),
                           times=list(me.times) if me else [0] * 300, hits=list(me.hits) if me else [0] * 300, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class HitCounter:
        def __init__(self):
            self.times = [0] * 300
            self.hits  = [0] * 300
            rec('start')

        def hit(self, timestamp: int) -> None:
            slot = timestamp % 300
            rec('slot', t=timestamp, slot=slot)
            if self.times[slot] != timestamp:
                self.times[slot] = timestamp
                self.hits[slot]  = 0
                rec('reset', t=timestamp, slot=slot, was=events[-1]['times'][slot], had=events[-1]['hits'][slot])
            self.hits[slot] += 1
            st['log'].append(timestamp)                         # display only
            rec('count', t=timestamp, slot=slot)

        def getHits(self, timestamp: int) -> int:
            try:                                                # so the step is tied to the return line
                return sum(
                    self.hits[i]
                    for i in range(300)
                    if timestamp - self.times[i] < 300
                )
            finally:
                st['out'].append(sum(self.hits[i] for i in range(300) if timestamp - self.times[i] < 300))   # display only
                rec('answer', t=timestamp)

    c = st['me'] = HitCounter()
    got = []
    for k, (what, t) in enumerate(calls):
        st['at'] = k
        r = getattr(c, what)(t)
        if what == G:
            got.append(r)
    rec('done')
    assert got == by_list(calls) == st['out']
    return events


def words(e, note, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("There are 300 slots, one for each second of the last five minutes. All of them are empty.",
                note or 'Each slot remembers a time, and how many hits came at that time.', KEY if note else 2.8)
    if k == 'done':
        return f"The answers were {', '.join(map(str, e['out'][:-1]))} and {e['out'][-1]}.", note or 'We never stored a single hit, only 300 times and 300 counts.', END
    t = e['t']
    if k == 'slot':
        s = e['slot']
        return (f"A hit at second {t}. {t} modulo 300 is {s}, so it belongs in slot {s}.",
                note or ("Modulo gives the remainder of a division. After slot 299, it starts again at slot 0." if first or t == 300 else ''), KEY if note or t == 300 else 2.0 if first else 1.2)
    if k == 'reset':
        if e['had']:
            return (f"Slot {e['slot']} still belongs to second {e['was']}. That's over, so we write down {t} and set the count back to 0.", note, KEY)
        return (f"The slot doesn't belong to second {t} yet. Write down the time, and start counting at 0.", note, KEY if note else 1.8 if first else 0.9)
    if k == 'count':
        n = e['hits'][e['slot']]
        return f"Add one. Second {t} now has {n} hit{'' if n == 1 else 's'}.", note, KEY if note else 1.2 if first else 0.9
    used = [i for i in range(300) if e['hits'][i]]
    old = [i for i in used if t - e['times'][i] >= 300]
    r = e['out'][-1]
    if old:
        i = old[0]
        why = f"Second {e['times'][i]} is {t - e['times'][i]} seconds ago, so it doesn't count anymore."
        if t - e['times'][i] == 300:
            why = f"Second {e['times'][i]} is exactly 300 seconds ago, and that's one too many."
        return f"How many at second {t}? Skip the old slots and add up the others: {r}.", note or why, KEY
    return f"How many at second {t}? All the slots are recent enough, so add up everything: {r}.", note or ("We look at all 300 slots, every time." if first else ''), KEY if note else 2.4


def build(calls, subtitle, notes=None):
    sc = Scene('#362 Design Hit Counter: 300 slots, used again and again', subtitle, side_width=280)
    legend = [(ACTIVE, 'this slot'), (style('good')[1], 'counts'), (style('muted')[1], 'too old')]
    show = sorted({t % 300 for w, t in calls if w == H} | {0, 1, 299})
    seen = set()
    for e in trace(calls):
        k, at = e['kind'], e['at']
        note = (notes or {}).get(k if k in ('start', 'done') else (at, k), '')
        looks, rows, title, heads = {}, [], 'This hit', ('', '')
        chips = [(str(x), 'window') for x in e['log']]
        if k in ('slot', 'reset', 'count'):
            c = show.index(e['slot'])
            looks = {(0, c): 'active', (1, c): 'active'}
            rows = [('time', str(e['t'])), ('modulo 300', str(e['slot']), 'active'), ('slot has', f"time {e['times'][e['slot']]}"), ('count', str(e['hits'][e['slot']]))]
        if k == 'answer':
            title, heads = f"getHits({e['t']})", ('slot', 'how long ago')
            for c, i in enumerate(show):
                if e['hits'][i]:
                    ago = e['t'] - e['times'][i]
                    look = 'good' if ago < 300 else 'muted'
                    looks[0, c] = looks[1, c] = look
                    rows.append((str(i), f"{ago}" + ('' if ago < 300 else ', too old'), look))
            chips = [(str(x), 'good' if e['t'] - x < 300 else 'muted') for x in e['log']]
        if k == 'done':
            title, heads = 'The answers', ('call', 'answer')
            rows = [(f'getHits({t})', str(r), 'good') for (w, t), r in zip([c for c in calls if c[0] == G], e['out'])]
        if k == 'start':
            title, rows = 'Each slot has', [('time', '0 at first'), ('count', '0 at first')]
        cap, sub, hold = words(e, note, seen)
        table = [[e['times'][i] for i in show], [e['hits'][i] for i in show]]
        sc.frame([DPTableView(table, row_labels=['time', 'hits'], col_labels=[str(i) for i in show], styles=looks, max_cell=60, gap=8,
                              title=f'The slots ({len(show)} of 300)'),
                  ChipsView(chips, 'All hits so far (we do not store them)')],
                 cap, sub, hold, side=MapView(rows, title, headers=heads), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_list(MAIN) == no_reset(MAIN) == only_seconds(MAIN) == MAIN_OUT    # both first attempts pass LeetCode's example
    assert by_list(HARD_REUSE) == [3, 2, 1] and no_reset(HARD_REUSE) == [3, 4, 3]
    assert by_list(HARD_SAME) == [3, 5, 2] and only_seconds(HARD_SAME) == [1, 2, 1]
    return [
        (build(HARD_REUSE, 'Hard example: hits at 5, 5, 120 and 305, and the questions at 304, 305 and 420. Answers: 3, 2, 1.', NOTES_REUSE),
         "In LeetCode's example, no slot is ever used for a second time. So it passes even if you write the new time into a slot and simply go on counting. "
         "Here seconds 5 and 305 share a slot. If the old count stays, the answers are 3, 4, 3 and not 3, 2, 1."),
        (build(HARD_SAME, 'Hard example: three hits at 7, two hits at 306. Answers: 3, 5, 2.', NOTES_SAME),
         "Put every timestamp into a set, and count those that are recent enough. That passes the example, because no second comes up twice there. "
         "But a set keeps each second only once. Here you'd return 1, 2, 1, and the right answers are 3, 5, 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, "LeetCode's example: three hits, a question at 4, a hit at 300, and questions at 300 and 301")
    finish(sc, 362, "Watch the last question: second 1 is exactly 300 seconds ago, so its slot is skipped, although nobody has cleaned it up.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
