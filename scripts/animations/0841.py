#!/usr/bin/env python3
"""#841 Keys and Rooms: go where the keys lead you, and count the rooms that you can open.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [[1], [2], [3], []]                                       # LeetCode example 1
SAMPLES = [(MAIN, True), ([[1, 3], [3, 0, 1], [2], [0]], False)]
SPOT_MAIN = [(0.05, 0.15), (0.65, 0.15), (0.95, 0.85), (0.35, 0.85)]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, room) or (kind, room, key), or by the kind alone, and hold the frame.
# 1) Checking only if each room's key lies in some other room.
HARD_CIRCLE = [[1, 2], [0, 2], [], [4], [5], [3]]
SPOT_CIRCLE = [(0.05, 0.1), (0.4, 0.1), (0.22, 0.9), (0.62, 0.1), (0.96, 0.1), (0.79, 0.9)]
NOTES_CIRCLE = {
    'start': "Every room has an arrow that leads to it from another room. So each key exists. Is that enough?",
    ('known', 1, 0): "Room 1 leads back to room 0. If we went there again, we'd go round in circles without end.",
    'done': "Rooms 3, 4 and 5 have each other's keys, but we'd have to be inside already. Looking for missing keys, you'd say true.",
}
# 2) Going through the rooms once, in the order of their numbers.
HARD_ORDER = [[4], [], [1], [2, 0], [3, 2]]
SPOT_ORDER = [(0.05, 0.1), (0.95, 0.9), (0.95, 0.1), (0.5, 0.9), (0.5, 0.1)]
NOTES_ORDER = {
    'start': "Walk past the doors from 0 to 4. You couldn't open 1, 2 or 3 yet, and at door 4 you'd be at the end already.",
    ('new', 4, 3): "This key opens a room with a smaller number. A single walk from 0 to 4 has passed that door before.",
    ('enter', 2): "The keys send us backwards through the numbers, and that's fine.",
    'done': "Go past the doors only once, and rooms 1, 2 and 3 are still closed at the end. You'd say false.",
}


def by_rounds(rooms):
    """The slow, certain answer: go round all the doors until nothing new opens."""
    have = {0}
    for _ in rooms:
        for i, keys in enumerate(rooms):
            if i in have:
                have |= set(keys)
    return len(have) == len(rooms)


def keys_exist(rooms):
    """First attempt 1: the key of every room but room 0 lies in some other room."""
    return all(any(r in keys for i, keys in enumerate(rooms) if i != r) for r in range(1, len(rooms)))


def one_round(rooms):
    """First attempt 2: go past the doors once, in order."""
    have, been = {0}, 0
    for i, keys in enumerate(rooms):
        if i in have:
            been += 1
            have |= set(keys)
    return been == len(rooms)


def trace(rooms):
    events, entered = [], []
    st = dict(known=[], count=0, waiting=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, known=list(st['known']), entered=list(entered), waiting=list(st['waiting']), count=st['count'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def canVisitAllRooms(self, rooms: list[list[int]]) -> bool:
            n = len(rooms)
            visited = [False] * n
            visited[0] = True
            to_enter = [0]
            count = 1
            st.update(known=[0], waiting=to_enter, count=1)      # display only
            rec('start')

            while to_enter:
                room = to_enter.pop()
                entered.append(room)                             # display only
                rec('enter', room=room)
                for key in rooms[room]:
                    if not visited[key]:
                        visited[key] = True
                        count += 1
                        to_enter.append(key)
                        st['known'].append(key)                  # display only
                        st['count'] = count                      # display only
                        rec('new', room=room, key=key)
                    else:
                        if visited[key]:                         # display only
                            rec('known', room=room, key=key)
            try:                                                 # so the last step is tied to the return line
                return count == n
            finally:
                rec('done')

    answer = Solution().canVisitAllRooms(rooms)
    assert answer == by_rounds(rooms)
    events[-1]['answer'] = answer
    return events


def words(e, rooms, note, seen):
    kind, r, k = e['kind'], e.get('room'), e.get('key')
    if kind == 'start':
        return ("Only room 0 is open. It's the first one on the list of rooms that we can enter.",
                note or "An arrow from one room to another means: here lies a key to that room.", KEY)
    if kind == 'enter':
        text = {0: "It's empty.", 1: "There's one key."}.get(len(rooms[r]), f"There are {len(rooms[r])} keys.")
        return (f"Take room {r} from the list, and go in. {text}",
                note or ("This was the last room on the list, so nothing is left to do." if not rooms[r] and not e['waiting'] else ''), KEY if note else STEP)
    if kind == 'new':
        return (f"The key to room {k} is new. Room {k} joins the list, and that makes {e['count']} rooms.",
                note or ("We count it as soon as we have its key. So a second key to this room can't count it again." if 'new' not in seen else ''),
                KEY if note or 'new' not in seen else STEP)
    if kind == 'known':
        return (f"The key to room {k} is no use. We can open that room already.",
                note, KEY if note else STEP)
    n = len(rooms)
    if e['answer']:
        return f"The list is empty, and we've counted all {n} rooms. The answer is true.", note or "Every room was entered once, and every key was looked at once.", END
    return f"The list is empty, but we've only counted {e['count']} of {n} rooms. The answer is false.", note, END


def build(rooms, spots, subtitle, notes=None):
    sc = Scene('#841 Keys and Rooms: go where the keys lead you', subtitle, height=540, side_width=250)
    notes, seen = notes or {}, set()
    f = lambda x: f'r{x}'
    arrows = [(f(i), f(k)) for i, keys in enumerate(rooms) for k in keys]
    legend = [(ACTIVE, 'we are here'), (style('good')[1], 'entered'), (style('gold')[1], 'can be opened'), (style('muted')[1], 'locked')]
    for e in trace(rooms):
        kind, r, k = e['kind'], e.get('room'), e.get('key')
        note = notes.get(kind) or notes.get((kind, r)) or notes.get((kind, r, k), '')
        colour = {f(x): 'good' if x in e['entered'] else 'gold' if x in e['known'] else 'muted' for x in range(len(rooms))}
        if kind == 'done':
            colour.update({f(x): 'bad' for x in range(len(rooms)) if x not in e['known']})
        used = {(f(i), f(j)): 'good' for i in e['entered'] for j in rooms[i]}
        if k is not None:
            used[(f(r), f(k))] = 'active'
        rings = [(f(r), ACTIVE)] if r is not None else []
        cap, sub, hold = words(e, rooms, note, seen)
        seen.add(kind)
        sc.frame(GraphView({f(x): p for x, p in enumerate(spots)}, arrows, directed=True, split=True, styles=colour, edge_styles=used,
                           text={f(x): x for x in range(len(rooms))}, rings=rings, height=250),
                 cap, sub, hold, legend=legend, counters={'rooms': f"{e['count']} / {len(rooms)}"},
                 side=StackView([(f'room {x}', 'gold') for x in e['waiting']], 'Rooms to enter', note='next one on top'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for rooms, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_rounds(rooms) == keys_exist(rooms) == one_round(rooms) == want
    assert by_rounds(HARD_CIRCLE) is False and keys_exist(HARD_CIRCLE) is True
    assert by_rounds(HARD_ORDER) is True and one_round(HARD_ORDER) is False
    return [
        (build(HARD_CIRCLE, SPOT_CIRCLE, 'Hard example: rooms = [[1,2],[0,2],[],[4],[5],[3]]. Answer: false.', NOTES_CIRCLE),
         "Check if the key to every room lies in some other room. That passes both of LeetCode's examples. Here, every key exists, and you'd say true. "
         "But three of the rooms only have each other's keys, and nobody can get into the first one of them. The answer is false."),
        (build(HARD_ORDER, SPOT_ORDER, 'Hard example: rooms = [[4],[],[1],[2,0],[3,2]]. Answer: true.', NOTES_ORDER),
         "Go through the rooms once, from the first to the last, and enter each one that you have a key for. That passes both of LeetCode's examples, too. "
         "Here, the keys lead backwards, and you'd say false. The answer is true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, SPOT_MAIN, 'LeetCode example 1: rooms = [[1],[2],[3],[]]')
    finish(sc, 841, "Watch the list of rooms to enter. Every new key puts one room on it, and when it's empty, there's nowhere left to go.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
