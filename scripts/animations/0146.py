#!/usr/bin/env python3
"""#146 LRU Cache: the map finds the entry, the list knows which one is the oldest.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. OrderedDict is a hash map and a doubly linked list in one,
and the frames draw both of them.
"""
import os
import sys
from collections import OrderedDict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (2, [('put', 1, 1), ('put', 2, 2), ('get', 1), ('put', 3, 3), ('get', 2), ('put', 4, 4),
            ('get', 1), ('get', 3), ('get', 4)])                 # LeetCode example 1
MAIN_ANSWER = [None, None, 1, None, -1, None, -1, 3, 4]

# Hard examples (interactive page only). Both first attempts pass LeetCode's example, which never writes a key twice.
# Notes are keyed by (number of the call, kind of step), or by the kind alone, and hold the frame.
# 1) Writing a new value without moving the key to the front.
HARD_UPDATE = (2, [('put', 1, 1), ('put', 2, 2), ('put', 1, 10), ('put', 3, 3), ('get', 1), ('get', 2)])
NOTES_UPDATE = {
    'start': "Key 1 is going to be written twice. Does the second time count as using it? Yes.",
    (2, 'promote'): "In a Python dict, a key keeps its old place when you only write a new value. So this move has to be done.",
    (3, 'evict'): "Key 2 is the one that goes. Without the move, it would've been key 1.",
    'done': "Forget to move key 1, and the last two answers are -1 and 2, and not 10 and -1.",
}
# 2) Making room before looking whether the key is there already.
HARD_ROOM = (3, [('put', 1, 1), ('put', 2, 2), ('put', 3, 3), ('get', 1), ('put', 3, 30), ('get', 2), ('put', 4, 4), ('get', 1), ('get', 3)])
NOTES_ROOM = {
    'start': "Later, key 3 gets a new value while the cache is full. Does anybody have to leave?",
    (4, 'write'): "Still three entries, so nobody has to leave. Make room first, and key 2 would be gone for no reason.",
    (5, 'hit'): "Key 2 is still here, as it should be.",
    (6, 'evict'): "This time it's a new key, so one really has to go. Key 1 was used longest ago.",
    'done': "Make room before you look for the key, and get(2) returns -1 instead of 2.",
}


def by_clock(capacity, calls):
    """The slow, certain answer: note the time of each use, and search for the oldest one."""
    store, out = {}, []                                          # key -> [value, time of last use]
    for now, (op, key, *value) in enumerate(calls):
        if op == 'get':
            if key in store:
                store[key][1] = now
            out.append(store[key][0] if key in store else -1)
        else:
            store[key] = [value[0], now]
            if len(store) > capacity:
                del store[min(store, key=lambda k: store[k][1])]
            out.append(None)
    return out


def first_attempt(capacity, calls, room_first=False):
    """Either writes without moving the key, or makes room before looking for the key."""
    cache, out = OrderedDict(), []
    for op, key, *value in calls:
        if op == 'get':
            if key in cache:
                cache.move_to_end(key)
            out.append(cache.get(key, -1))
            continue
        if room_first:
            if len(cache) == capacity:
                cache.popitem(last=False)
            cache[key] = value[0]
            cache.move_to_end(key)
        else:
            cache[key] = value[0]
            if len(cache) > capacity:
                cache.popitem(last=False)
        out.append(None)
    return out


def trace(capacity, calls):
    events = []
    want = by_clock(capacity, calls)
    st = dict(call=-1, out=[], cache=OrderedDict())

    def rec(kind, **kw):
        events.append(dict(kind=kind, call=st['call'], out=list(st['out']), items=list(st['cache'].items()), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class LRUCache:
        def __init__(self, capacity):
            self.capacity = capacity
            self.cache = OrderedDict()
            st['cache'] = self.cache                             # display only
            rec('start')

        def get(self, key):
            if key not in self.cache:
                rec('miss', key=key)
                return -1
            self.cache.move_to_end(key)
            rec('hit', key=key)
            return self.cache[key]

        def put(self, key, value):
            fresh = key not in self.cache                        # display only
            if key in self.cache:
                self.cache.move_to_end(key)
                rec('promote', key=key, value=value)
            self.cache[key] = value
            rec('write', key=key, value=value, fresh=fresh)
            if len(self.cache) > self.capacity:
                gone = next(iter(self.cache))                    # display only
                self.cache.popitem(last=False)
                rec('evict', key=key, gone=gone)

    cache = LRUCache(capacity)
    for n, (op, *args) in enumerate(calls):
        st['call'] = n
        st['out'].append(getattr(cache, op)(*args))
    st['call'] = len(calls)
    rec('done')
    assert st['out'] == want
    return events


def words(e, capacity, note, first):
    k, key, size = e['kind'], e.get('key'), len(e['items'])
    if k == 'start':
        return (f"An empty cache with room for {capacity}. The list goes from the newest use to the oldest.",
                note or "The map finds an entry by its key. The list knows whose turn it is to leave.", KEY)
    if k == 'done':
        got = [str(x) for x in e['out'] if x is not None]
        return f"The get calls returned {', '.join(got)}.", note or "No call ever had to search. That's why each one takes the same time, however full the cache is.", END
    if k == 'miss':
        return f"get({key}): key {key} isn't in the map, so return -1.", note, KEY if note or first else STEP
    if k == 'hit':
        return (f"get({key}): the map finds it. It moves to the front, and we return {dict(e['items'])[key]}.",
                note or ("Reading counts as using, so it's the newest one now." if first else ''), KEY if note or first else STEP)
    if k == 'promote':
        return f"put({key}, {e['value']}): the key is already there. Move it to the front first.", note or "Writing counts as using, too.", KEY
    if k == 'write':
        if not e['fresh']:
            return f"put({key}, {e['value']}): write the new value. The number of entries stays the same.", note, KEY if note else STEP
        if size > capacity:
            return (f"put({key}, {e['value']}): the new entry goes to the front. Now there are {size}, one too many.",
                    note or "Somebody has to leave. Who was used longest ago?", KEY)
        return f"put({key}, {e['value']}): a new entry, right at the front.", note or ("The map gets the key, and points to the entry." if first else ''), STEP
    return (f"The last one in the list leaves: key {e['gone']}. It goes from the list and from the map.",
            note or ("It wasn't necessary to search for it. It's always the one next to the tail." if first else ''), KEY if note or first else STEP)


def build(setup, subtitle, notes=None):
    capacity, calls = setup
    sc = Scene('#146 LRU Cache: a map to find it, a list to know its age', subtitle, side_width=230)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'just used'), (REJECT, 'has to leave'), (ListView.EXTRA, 'way back')]
    for e in trace(capacity, calls):
        k, key = e['kind'], e.get('key')
        note = notes.get((e['call'], k), notes.get(k, ''))
        first = k not in seen
        seen.add(k)
        nodes = e['items'][::-1]                                 # newest use first
        names = ['head'] + [f'{a}:{b}' for a, b in nodes] + ['tail']
        looks = {0: 'muted', len(names) - 1: 'muted'}
        rows = []
        for n, (a, b) in enumerate(nodes, 1):
            st = 'active' if a == key else 'bad' if n > capacity else 'plain'
            looks[n] = st
            rows.append((str(a), f'entry {a}:{b}', *([st] if st != 'plain' else [])))
        chips = []
        for n, (op, *args) in enumerate(calls):
            s = f"{op} {','.join(map(str, args))}"
            if op == 'get' and (n < e['call'] or n == e['call'] and k in ('hit', 'miss')):
                got = e['out'][n] if n < e['call'] else (-1 if k == 'miss' else dict(e['items'])[key])
                s += f' = {got}'
            chips.append((s, 'active' if n == e['call'] else 'muted' if n < e['call'] else 'plain'))
        cap, sub, hold = words(e, capacity, note, first)
        links = [(i + 1, i) for i in range(len(names) - 1)]
        sc.frame([ListView(names, nxt=[i + 1 for i in range(len(names) - 1)] + [None], styles=looks, null=False, extra=links, room=10,
                           pointers={'newest': 1, 'oldest': len(names) - 2} if nodes else {}),
                  ChipsView(chips, title='Calls')], cap, sub, hold,
                 side=MapView(rows, 'Map', headers=('key', 'points to')), legend=legend, counters={'entries': f"{len(nodes)} of {capacity}"})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_clock(*MAIN) == first_attempt(*MAIN) == first_attempt(*MAIN, room_first=True) == MAIN_ANSWER
    assert by_clock(*HARD_UPDATE)[-2:] == [10, -1] and first_attempt(*HARD_UPDATE)[-2:] == [-1, 2]
    assert by_clock(*HARD_ROOM)[5] == 2 and first_attempt(*HARD_ROOM, room_first=True)[5] == -1
    return [
        (build(HARD_UPDATE, 'Hard example: room for 2, and key 1 is written twice.', NOTES_UPDATE),
         "Move a key to the front when it's read, but on a second put, only write the new value. That passes LeetCode's example, because no key is written "
         "twice there. Here key 1 keeps its old place and gets thrown out. You'd return -1 and 2, and the right answers are 10 and -1."),
        (build(HARD_ROOM, 'Hard example: room for 3, and a full cache gets an update.', NOTES_ROOM),
         "When the cache is full, make room first, and then write. That passes LeetCode's example too. But an update doesn't need any room. Here key 2 "
         "would be thrown out, although nothing new came in, and get(2) would return -1. The right answer is 2. So write first, and then count."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: room for 2 entries, 9 calls')
    finish(sc, 146, "Watch get(1): reading moves key 1 to the front, and that's why key 2 has to leave when key 3 arrives.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
