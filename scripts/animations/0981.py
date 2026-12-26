#!/usr/bin/env python3
"""#981 Time Based Key-Value Store: the last entry that isn't too late.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [('set', 'foo', 'bar', 1), ('get', 'foo', 1), ('get', 'foo', 3), ('set', 'foo', 'bar2', 4),
        ('get', 'foo', 4), ('get', 'foo', 5)]                    # LeetCode example 1
MAIN_ANSWER = ['bar', 'bar', 'bar2', 'bar2']

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), or by the kind alone, and hold the frame.
# 1) A plain dictionary that only keeps the newest value.
HARD_PAST = [('set', 'door', 'open', 10), ('set', 'lamp', 'on', 20), ('set', 'door', 'shut', 30), ('set', 'door', 'ajar', 40),
             ('set', 'door', 'open', 50), ('get', 'door', 35), ('get', 'door', 45), ('get', 'lamp', 60)]
NOTES_PAST = {
    'start': "Later, somebody asks what the door was like at time 35. By then, it has changed twice more.",
    (4, 'store'): "Four entries for the door, and none of them may be thrown away.",
    (5, 'answer'): "The door is open by now. But that wasn't the question. At time 35, it was shut.",
    (6, 'answer'): "Between 40 and 50, it was ajar. Only the full list can tell you that.",
    'done': "Keep only the newest value, and you'd say open both times.",
}
# 2) Letting the search end, and then taking the entry before the place where it stopped.
HARD_EARLY = [('set', 'a', 'v1', 5), ('set', 'a', 'v2', 8), ('set', 'a', 'v3', 12), ('set', 'a', 'v4', 15), ('set', 'a', 'v5', 21),
              ('get', 'a', 20), ('get', 'a', 4)]
NOTES_EARLY = {
    'start': "The first entry will be from time 5. The last question asks for time 4.",
    (5, 'answer'): "The search stopped right behind v4. Here, taking the entry before that place would give the same answer.",
    (6, 'answer'): "The search stopped at place 0. The entry before that is number minus 1, and in Python, that's the last one, v5.",
    'done': "Return the entry before the place where the search stops, and the last answer is v5 and not empty.",
}


def by_scanning(calls):
    """The slow, certain answer: look at every entry that isn't too late."""
    stored, out = [], []
    for op, key, *rest in calls:
        if op == 'set':
            stored.append((rest[1], key, rest[0]))
        else:
            fit = [(t, v) for t, k, v in stored if k == key and t <= rest[0]]
            out.append(max(fit)[1] if fit else '')
    return out


def newest_only(calls):
    """First attempt 1: one value per key, the newest one."""
    now, out = {}, []
    for op, key, *rest in calls:
        if op == 'set':
            now[key] = rest[0]
        else:
            out.append(now.get(key, ''))
    return out


def one_before(calls):
    """First attempt 2: search, and return the entry before the place where the search stopped."""
    history, out = {}, []
    for op, key, *rest in calls:
        if op == 'set':
            history.setdefault(key, []).append((rest[1], rest[0]))
            continue
        entries = history.get(key, [])
        lo, hi = 0, len(entries) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if entries[mid][0] <= rest[0]:
                lo = mid + 1
            else:
                hi = mid - 1
        out.append(entries[lo - 1][1] if entries else '')
    return out


def trace(calls):
    events = []
    st = dict(call=-1, out=[], history={}, best='', lo=0, hi=-1)

    def rec(kind, **kw):
        events.append(dict(kind=kind, call=st['call'], out=list(st['out']), best=st['best'], lo=st['lo'], hi=st['hi'],
                           history={k: list(v) for k, v in st['history'].items()}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class TimeMap:

        def __init__(self):
            self.history = {}
            st['history'] = self.history                         # display only
            rec('start')

        def set(self, key: str, value: str, timestamp: int) -> None:
            self.history.setdefault(key, []).append((timestamp, value))
            rec('store', key=key, value=value, time=timestamp)

        def get(self, key: str, timestamp: int) -> str:
            entries = self.history.get(key, [])
            best = ""
            lo, hi = 0, len(entries) - 1
            st.update(best=best, lo=lo, hi=hi)                   # display only
            rec('ask', key=key, time=timestamp)
            while lo <= hi:
                mid = (lo + hi) // 2
                if entries[mid][0] <= timestamp:
                    best = entries[mid][1]
                    st.update(best=best, lo=mid + 1)             # display only
                    rec('fits', key=key, time=timestamp, mid=mid)
                    lo = mid + 1
                else:
                    hi = mid - 1
                    st['hi'] = hi                                # display only
                    rec('late', key=key, time=timestamp, mid=mid)
            try:                                                 # so the step is tied to the return line
                return best
            finally:
                rec('answer', key=key, time=timestamp)

    store = TimeMap()
    for n, (op, *args) in enumerate(calls):
        st['call'] = n
        got = getattr(store, op)(*args)
        if op == 'get':
            st['out'].append(got)
    st['call'] = len(calls)
    rec('done')
    assert st['out'] == by_scanning(calls)
    return events


def words(e, note, first):
    k, key, t = e['kind'], e.get('key'), e.get('time')
    if k == 'start':
        return "Nothing is stored yet. Each key is going to get its own list of entries.", note or "Watch what happens when somebody asks for a time that has no entry.", KEY
    if k == 'done':
        return f"The answers were {', '.join(a or 'empty' for a in e['out'])}.", note or "Nobody had to go through a whole list. The entries were in order from the beginning.", END
    if k == 'store':
        size = len(e['history'][key])
        return (f"Store {e['value']} for {key} at time {t}. It goes to the end of the list.",
                note or ("The times only ever go up, so the list stays sorted by itself." if size == 2 else ''), KEY if note else STEP)
    entries = e['history'].get(key, [])
    if k == 'ask':
        n = len(entries)
        return (f"What was {key} at time {t}? There {'is one entry' if n == 1 else f'are {n} entries'} to look at.",
                note or ("We're looking for the last one that isn't too late. Nothing is found yet, so best is empty." if first else ''), KEY if note else STEP)
    if k == 'fits':
        when, value = entries[e['mid']]
        more = e['lo'] <= e['hi']
        return (f"The middle entry is from time {when}. That's {'exactly right' if when == t else f'not later than {t}'}, so remember {value}.",
                note or ("It could be the answer. But there may be a later one that fits as well, so go on to the right." if more else
                         "There's nothing left to the right of it."), KEY if first or note else STEP)
    if k == 'late':
        when = entries[e['mid']][0]
        return (f"The middle entry is from time {when}. That's later than {t}, so it's too late.",
                note or "Everything after it is too late as well. Go on to the left." if first else note, KEY if note or first else STEP)
    if not e['best']:
        return f"Nothing is left, and we've never found an entry. The answer for time {t} is empty.", note, KEY
    gap = t not in [when for when, _ in entries]
    return (f"Nothing is left to look at. The answer for time {t} is {e['best']}.",
            note or (f"There's no entry at time {t}. The last one before it still counts." if gap else ''), KEY if note or gap else STEP)


def build(calls, subtitle, notes=None):
    sc = Scene('#981 Time Based Key-Value Store: what was it at that time?', subtitle, side_width=230)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'still in question'), (style('good')[1], 'best so far')]
    keys = list(dict.fromkeys(c[1] for c in calls))
    for e in trace(calls):
        k, key = e['kind'], e.get('key')
        note = notes.get((e['call'], k), notes.get(k, ''))
        searching = k in ('ask', 'fits', 'late', 'answer')
        rows = []
        for name in keys:
            entries = e['history'].get(name, [])
            looks, marks = {}, {}
            if name == key and searching:
                looks = {i: 'window' if e['lo'] <= i <= e['hi'] else 'muted' for i in range(len(entries))}
                for i, (_, v) in enumerate(entries):
                    if e['best'] and i == e['lo'] - 1:
                        looks[i] = 'good'
                if 'mid' in e:
                    marks = {'middle': e['mid']}
                    if k == 'late':
                        looks[e['mid']] = 'bad'
            elif name == key:
                looks = {len(entries) - 1: 'active'}
            rows.append(ArrayView([t for t, _ in entries] or [None], styles=looks if entries else {0: 'muted'}, pointers=marks,
                                  subs={i: v for i, (_, v) in enumerate(entries)}, title=name, cell=62))
        chips = []
        asked = 0
        for n, (op, *args) in enumerate(calls):
            s = f"{op} {args[0]} {args[1]}" + (f" at {args[2]}" if op == 'set' else '')
            if op == 'get':
                if asked < len(e['out']) or (n == e['call'] and k == 'answer'):
                    got = e['out'][asked] if asked < len(e['out']) else e['best']
                    s += f" = {got or 'empty'}"
                asked += 1
            chips.append((s, 'active' if n == e['call'] else 'muted' if n < e['call'] else 'plain'))
        cap, sub, hold = words(e, note, k not in seen)
        seen.add(k)
        panel = [('key', key), ('time', str(e['time'])), ('best', e['best'] or 'empty', 'good' if e['best'] else 'plain')] if searching else []
        sc.frame(rows + [ChipsView(chips, title='Calls')], cap, sub, hold, legend=legend,
                 side=MapView(panel, 'The question', headers=('', ''), empty='(none right now)'),
                 counters={'stored': sum(len(v) for v in e['history'].values())})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_scanning(MAIN) == newest_only(MAIN) == one_before(MAIN) == MAIN_ANSWER      # both pass LeetCode's example
    assert by_scanning(HARD_PAST) == ['shut', 'ajar', 'on'] and newest_only(HARD_PAST) == ['open', 'open', 'on']
    assert by_scanning(HARD_EARLY) == ['v4', ''] and one_before(HARD_EARLY) == ['v4', 'v5']
    return [
        (build(HARD_PAST, 'Hard example: the door gets four entries, and then we ask about the past.', NOTES_PAST),
         "An ordinary dictionary keeps one value per key, the newest. That passes LeetCode's example, because nobody asks about an earlier time after "
         "the value has changed. Here, somebody does. You'd return open twice, and the right answers are shut and ajar."),
        (build(HARD_EARLY, 'Hard example: the last question is about a time before the first entry.', NOTES_EARLY),
         "Search first, and then return the entry just before the place where the search stopped. That passes LeetCode's example. But here everything is "
         "too late for time 4, so the search stops at the very beginning. In Python, the entry before that is the last one, and you'd return v5. "
         "The right answer is an empty string."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: two entries for foo, and four questions')
    finish(sc, 981, "Watch the question for time 3. There's no entry at that time, so the last one before it still counts.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
