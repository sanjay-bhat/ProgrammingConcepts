#!/usr/bin/env python3
"""#1146 Snapshot Array: each position keeps its own history, and a snapshot only counts up.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import bisect
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, [('set', 0, 5), ('snap',), ('set', 0, 6), ('get', 0, 0)])     # LeetCode example 1
MAIN_ANSWER = [None, 0, None, 5]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example, which takes only one snapshot.
# Notes are keyed by (number of the call, kind of step), or by the kind alone, and hold the frame.
# 1) Looking for an entry with exactly this snapshot number.
HARD_EXACT = (2, [('set', 0, 5), ('snap',), ('set', 1, 7), ('snap',), ('get', 0, 1), ('get', 1, 0), ('get', 1, 1)])
NOTES_EXACT = {
    'start': "What happens to a position that doesn't change between two snapshots?",
    (4, 'ask'): "There's no entry for snapshot 1 here. Does that mean the value was 0?",
    (4, 'found'): "No entry means nothing changed. So the value from snapshot 0 was still there.",
    'done': "Look for an entry with exactly this number, and the first answer would be 0 instead of 5.",
}
# 2) Histories that start empty.
HARD_START = (2, [('snap',), ('snap',), ('set', 0, 4), ('snap',), ('set', 0, 9), ('get', 0, 1), ('get', 0, 2)])
NOTES_START = {
    'start': "Do we need these zeros at the beginning? They look like a waste of memory.",
    (5, 'ask'): "4 and 9 were both written later. Without the 0 at the beginning, there would be nothing to find.",
    (5, 'found'): "In Python, position -1 of a list is the last entry. Without the 0, you'd get the newest value, the 9.",
    'done': "Leave out the zeros, and the first answer would be 9 instead of 0.",
}


def by_copying(length, calls):
    """The slow, certain answer: copy the whole array at each snapshot."""
    now, copies, out = [0] * length, [], []
    for op, *a in calls:
        if op == 'set':
            now[a[0]] = a[1]
            out.append(None)
        elif op == 'snap':
            copies.append(now[:])
            out.append(len(copies) - 1)
        else:
            out.append(copies[a[1]][a[0]])
    return out


def exact_number(length, calls):
    """First attempt 1: one dictionary per position, and get asks for exactly this snapshot number."""
    hist, snaps, out = [{} for _ in range(length)], 0, []
    for op, *a in calls:
        if op == 'set':
            hist[a[0]][snaps] = a[1]
        if op == 'snap':
            snaps += 1
        out.append(None if op == 'set' else snaps - 1 if op == 'snap' else hist[a[0]].get(a[1], 0))
    return out


def no_start(length, calls):
    """First attempt 2: the right search, but the histories start empty."""
    hist, snaps, out = [[] for _ in range(length)], 0, []
    for op, *a in calls:
        if op == 'set':
            h = hist[a[0]]
            if h and h[-1][0] == snaps:
                h[-1] = (snaps, a[1])
            else:
                h.append((snaps, a[1]))
            out.append(None)
        elif op == 'snap':
            snaps += 1
            out.append(snaps - 1)
        else:
            h = hist[a[0]]
            out.append(h[bisect.bisect_right(h, (a[1], float('inf'))) - 1][1] if h else 0)
    return out


def trace(length, calls):
    events = []
    want = by_copying(length, calls)
    st = dict(call=-1, out=[], me=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, call=st['call'], out=list(st['out']),
                           history=[list(h) for h in st['me'].history], snaps=getattr(st['me'], 'snap_count', 0), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class SnapshotArray:
        def __init__(self, length: int):
            st['me'] = self                                      # display only
            self.history = [[(0, 0)] for _ in range(length)]
            rec('start')
            self.snap_count = 0

        def set(self, index: int, val: int) -> None:
            h = self.history[index]
            if h[-1][0] == self.snap_count:
                old = h[-1][1]                                   # display only
                h[-1] = (self.snap_count, val)
                rec('replace', index=index, val=val, old=old)
            else:
                h.append((self.snap_count, val))
                rec('add', index=index, val=val)

        def snap(self) -> int:
            self.snap_count += 1
            rec('snap')
            return self.snap_count - 1

        def get(self, index: int, snap_id: int) -> int:
            h = self.history[index]
            rec('ask', index=index, snap_id=snap_id)
            pos = bisect.bisect_right(h, (snap_id, float('inf'))) - 1
            rec('found', index=index, snap_id=snap_id, pos=pos)
            return h[pos][1]

    array = SnapshotArray(length)
    for n, (op, *args) in enumerate(calls):
        st['call'] = n
        st['out'].append(getattr(array, op)(*args))
    st['call'] = len(calls)
    rec('done')
    assert st['out'] == want
    return events


def words(e, note, first):
    k, i, now = e['kind'], e.get('index'), e['snaps']
    if k == 'start':
        return ("Each position gets its own history. At the beginning, each one says: 0, from snapshot 0.",
                note or "We'll never copy the whole array. We only write down what changes.", KEY)
    if k == 'done':
        got = [str(x) for x, c in zip(e['out'], e['calls']) if c[0] == 'get']
        return (f"The get call returned {got[0]}." if len(got) == 1 else f"The get calls returned {', '.join(got)}."), note or "The 6 came after the snapshot, so it doesn't count.", END
    if k == 'replace':
        return (f"Set position {i} to {e['val']}. Its last entry also belongs to snapshot {now}, so we replace it.",
                note or (f"No snapshot has been taken since then, so nobody can ever ask for the {e['old']}." if first else ''), KEY if note or first else STEP)
    if k == 'add':
        return (f"Set position {i} to {e['val']}. Its last entry is from an earlier snapshot, so we add a new one.",
                note or ("The old entry stays. Somebody may still ask for it." if first else ''), KEY if note or first else STEP)
    if k == 'snap':
        return (f"Take a snapshot. It gets the number {now - 1}, and all we do is count up.",
                note or (f"Nothing is copied. From now on, new values belong to snapshot {now}." if first else ''), KEY if note or first else STEP)
    s = e['snap_id']
    if k == 'ask':
        return (f"What was at position {i} in snapshot {s}?",
                note or f"Look for the last entry that isn't newer than snapshot {s}.", KEY)
    since, val = e['history'][i][e['pos']]
    later = len(e['history'][i]) - 1 - e['pos']
    return (f"It's the entry from snapshot {since}, so the answer is {val}.",
            note or ("The entry to the right of it is newer. It didn't exist at that time." if later == 1 else ''), KEY if note or later else STEP)


def build(setup, subtitle, notes=None):
    length, calls = setup
    sc = Scene('#1146 Snapshot Array: one history for each position', subtitle)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'just written'), (style('window')[1], 'old enough'), (style('good')[1], 'the answer')]
    for e in trace(*setup):
        k, at = e['kind'], e.get('index')
        e['calls'] = calls
        rows = []
        for i, h in enumerate(e['history']):
            looks = {}
            if i == at and k in ('replace', 'add'):
                looks = {len(h) - 1: 'active'}
            if i == at and k == 'found':
                looks = {j: 'good' if j == e['pos'] else 'window' if j < e['pos'] else 'muted' for j in range(len(h))}
            elif k in ('ask', 'found') and i != at:
                looks = {j: 'muted' for j in range(len(h))}
            rows.append(ArrayView([v for _, v in h], looks, title=f'position {i}', indices=False, cell=56,
                                  subs={j: f'snap {s}' for j, (s, _) in enumerate(h)}))
        chips = []
        for n, (op, *a) in enumerate(calls):
            text = f"{op}({', '.join(map(str, a))})"
            if n < len(e['out']) and e['out'][n] is not None:
                text += f": {e['out'][n]}"
            chips.append((text, 'active' if n == e['call'] else 'good' if n < e['call'] and op == 'get' else 'plain' if n < e['call'] else 'muted'))
        note = notes.get((e['call'], k), notes.get(k, ''))
        cap, sub, hold = words(e, note, k not in seen)
        seen.add(k)
        sc.frame(rows + [ChipsView(chips, title='Calls')], cap, sub, hold, legend=legend, counters={'next snapshot': e['snaps']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_copying(*MAIN) == exact_number(*MAIN) == no_start(*MAIN) == MAIN_ANSWER
    assert by_copying(*HARD_EXACT)[-3:] == [5, 0, 7] and exact_number(*HARD_EXACT)[-3:] == [0, 0, 7]
    assert by_copying(*HARD_START)[-2:] == [0, 4] and no_start(*HARD_START)[-2:] == [9, 4]
    return [
        (build(HARD_EXACT, 'Hard example: two snapshots, and position 0 only changes before the first one.', NOTES_EXACT),
         "Note each change under the number of its snapshot, and let get look for exactly that number. That passes LeetCode's example, because there's only one "
         "snapshot there. Here position 0 doesn't change before snapshot 1, so there's no entry with that number, and you'd return 0. The value was still 5."),
        (build(HARD_START, 'Hard example: position 0 gets its first value after two snapshots.', NOTES_START),
         "Start with empty histories, and only write down what's set. That passes LeetCode's example. Here you're asked for a time before the first entry. "
         "The search returns position -1, and in Python that's the last entry. You'd return 9, a value from later. The right answer is 0."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: an array with 3 positions, 4 calls')
    finish(sc, 1146, "Watch the second set: the 5 isn't overwritten, because a snapshot was taken in between. That's why get still finds it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
