#!/usr/bin/env python3
"""#460 LFU Cache: one row of keys for each number of uses, oldest use first.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import OrderedDict, defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def calls(text):
    """'put 1 10, get 1' -> [('put', 1, 10), ('get', 1)]"""
    return [(w[0], *map(int, w[1:])) for w in (c.split() for c in text.split(','))]


SAMPLE = (2, calls('put 1 1, put 2 2, get 1, put 3 3, get 2, get 3, put 4 4, get 1, get 3, get 4'))     # LeetCode example 1
SAMPLE_ANSWER = [1, -1, 3, -1, 3, 4]

# Hard examples (interactive page only), each breaking first attempts that pass LeetCode's only sample.
# Notes are keyed by (number of the call, kind) or by kind, replace the second caption line and hold the frame.
# 1) Breaking a tie by the age of the key, or not counting an update as a use.
TIE = (3, calls('put 1 10, put 2 20, get 2, get 1, put 3 30, put 4 40, put 4 44, put 3 33, get 1, get 2'))
NOTES_TIE = {
    (4, 'move'): "Key 1 was put in first, but now it was used last. So it stands behind key 2.",
    (7, 'move'): "An update is a use as well. Without that, key 4 would be the next one to go.",
    (8, 'full'): "All three have been used twice. Key 1 is the oldest key, but key 2 is the one that hasn't been used for longest.",
    'done': "Break the tie by the age of the key and key 1 is thrown out. Don't count updates and key 4 is. Both are wrong here.",
}
# 2) Remembering the uses of a key that was thrown out, or not going back to 1 for a new key.
NEWCOMERS = (3, calls('put 1 10, get 1, put 2 20, put 3 30, get 3, put 4 40, put 5 50, put 2 22, put 5 55, get 2, get 3'))
NOTES_NEWCOMERS = {
    (6, 'insert'): "A new key always starts with one use. So the smallest number of uses goes back to 1, whatever it was before.",
    (7, 'full'): "Key 4 has only just arrived. It goes anyway, because the others have been used twice.",
    (8, 'insert'): "Key 2 was here before. But its count was thrown out with it, so it starts again at one use.",
    'done': "Remember the old counts, or forget to go back to 1, and get 2 returns 22. Key 2 should be gone.",
}


class ByTheRules:
    """The definition: look at every key, and throw out the one with the fewest uses, then the oldest use."""
    tie_by_age = updates_are_free = remembers = only_recency = False

    def __init__(self, capacity):
        self.capacity, self.keys, self.clock, self.old = capacity, {}, 0, {}

    def _use(self, key):
        self.clock += 1
        entry = self.keys[key]
        entry[1] += not self.only_recency
        if not self.tie_by_age:
            entry[2] = self.clock

    def get(self, key):
        if key not in self.keys:
            return -1
        self._use(key)
        return self.keys[key][0]

    def put(self, key, value):
        if key in self.keys:
            self.keys[key][0] = value
            if not self.updates_are_free:
                self._use(key)
            return
        if len(self.keys) >= self.capacity:
            victim = min(self.keys, key=lambda k: self.keys[k][1:])
            self.old[victim] = self.keys.pop(victim)[1]
        self.clock += 1
        self.keys[key] = [value, 1 + (self.old.get(key, 0) if self.remembers else 0), self.clock]


class TieByAge(ByTheRules):
    tie_by_age = True


class UpdatesAreFree(ByTheRules):
    updates_are_free = True


class RemembersOldCounts(ByTheRules):
    remembers = True


class OnlyRecency(ByTheRules):
    """Not LFU at all, but #146's LRU cache."""
    only_recency = True


class NeverGoesBackToOne:
    """The notebook's structure, without setting min_freq to 1 for a new key."""

    def __init__(self, capacity):
        self.capacity, self.least, self.keys, self.rows = capacity, 1, {}, defaultdict(OrderedDict)

    def _use(self, key, value):
        uses = self.keys[key][1]
        del self.rows[uses][key]
        if not self.rows[uses] and self.least == uses:
            self.least += 1
        self.rows[uses + 1][key] = None
        self.keys[key] = (value, uses + 1)

    def get(self, key):
        if key not in self.keys:
            return -1
        self._use(key, self.keys[key][0])
        return self.keys[key][0]

    def put(self, key, value):
        if key in self.keys:
            return self._use(key, value)
        if len(self.keys) >= self.capacity:
            del self.keys[self.rows[self.least].popitem(last=False)[0]]
        self.keys[key] = (value, 1)
        self.rows[1][key] = None


def answers(cache_class, problem):
    capacity, todo = problem
    cache, out = cache_class(capacity), []
    for name, *args in todo:
        got = getattr(cache, name)(*args)
        if name == 'get':
            out.append(got)
    return out


def trace(problem):
    capacity, todo = problem
    events, log = [], []
    now = {'call': 0}

    def rec(kind, cache, key=None, **kw):
        events.append(dict(kind=kind, call=now['call'], key=key, rows={f: list(r) for f, r in cache.freq_map.items() if r},
                           value={k: v for k, (v, _) in cache.key_map.items()}, least=cache.min_freq, log=list(log), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class LFUCache:
        def __init__(self, capacity: int):
            self.cap = capacity
            self.min_freq = 0
            self.key_map = {}
            self.freq_map = defaultdict(OrderedDict)
            rec('start', self)

        def get(self, key: int) -> int:
            if key not in self.key_map:
                log[-1][1] = '-1'                                   # display only
                rec('miss', self, key)
                return -1
            val, freq = self.key_map[key]
            log[-1][1] = str(val)                                   # display only
            self._touch(key, freq)
            self.key_map[key] = (val, freq + 1)
            return val

        def put(self, key: int, value: int) -> None:
            if self.cap == 0:
                return
            if key in self.key_map:
                _, freq = self.key_map[key]
                self._touch(key, freq)
                self.key_map[key] = (value, freq + 1)
                rec('update', self, key)
            else:
                if len(self.key_map) >= self.cap:
                    victim = next(iter(self.freq_map[self.min_freq]))                       # display only
                    rec('full', self, victim, together=len(self.freq_map[self.min_freq]))
                    evict_key, _ = self.freq_map[self.min_freq].popitem(last=False)
                    if not self.freq_map[self.min_freq]:
                        del self.freq_map[self.min_freq]
                    del self.key_map[evict_key]
                self.key_map[key] = (value, 1)
                self.freq_map[1][key] = None
                before = self.min_freq                                                      # display only
                self.min_freq = 1
                rec('insert', self, key, before=before)

        def _touch(self, key, freq):
            before = self.min_freq                                  # display only
            del self.freq_map[freq][key]
            if not self.freq_map[freq]:
                del self.freq_map[freq]
                if self.min_freq == freq:
                    self.min_freq += 1
            self.freq_map[freq + 1][key] = None
            rec('move', self, key, uses=freq + 1, before=before)

    cache, out = LFUCache(capacity), []
    for number, (name, *args) in enumerate(todo, 1):
        now['call'] = number
        log.append([f"{name} {', '.join(map(str, args))}", ''])
        got = getattr(cache, name)(*args)
        if name == 'get':
            out.append(got)
    assert out == answers(ByTheRules, problem)
    rec('done', cache, out=out)
    return events


times = lambda n: 'once' if n == 1 else 'twice' if n == 2 else f'{n} times'


def words(e, todo, notes):
    k, key = e['kind'], e['key']
    note = (notes or {}).get((e['call'], k)) or (notes or {}).get(k)
    if k == 'start':
        return ("The cache is empty. Every key will get a count of how often it's been used.",
                "Keys with the same count share a row. In a row, the one that hasn't been used for longest is on the left.", STEP)
    name = todo[e['call'] - 1][0]
    if k == 'miss':
        return f"Get {key}. It isn't in the cache, so return -1.", note or "", KEY if note else 1.2
    if k == 'move':
        what = f"Get {key}. It returns {e['value'][key]}, and that's one more use." if name == 'get' else f"Put {key} again. It's already here, and that's one more use."
        sub = f"It's been used {times(e['uses'])} now, so it moves to that row, on the right."
        if e['least'] != e['before']:
            sub += f" Its old row is empty, so the fewest uses are {e['least']} now."
        return what, note or sub, KEY if note else STEP
    if k == 'update':
        return f"Then it gets its new value, {e['value'][key]}.", note or "Nothing is thrown out, because no key was added.", KEY if note else 1.2
    if k == 'full':
        new = todo[e['call'] - 1][1]
        if e['together'] == 1:
            sub = f"The fewest uses are {e['least']}, and key {key} is the only one in that row. So it goes."
        else:
            sub = f"The fewest uses are {e['least']}, and {e['together']} keys share that row. The one on the left goes: key {key}."
        return f"Put {new}. It's a new key, but the cache is full.", note or sub, KEY
    if k == 'insert':
        full = f"Key {key} goes in with one use." if e['before'] else f"Put {key}. It goes in with one use."
        if len(e['value']) and name == 'put' and not note:
            sub = "A new key always starts in the first row, so the fewest uses are 1."
        else:
            sub = note or ""
        return (full if e['fresh'] else f"Put {key}. There's room, so it goes in with one use."), sub, KEY if note else STEP
    return f"All calls are done. The gets returned {e['out']}.", note or "Every call took a few steps, however many keys there are.", END


def build(problem, subtitle, notes=None):
    capacity, todo = problem
    sc = Scene('#460 LFU Cache', subtitle, side_width=250)
    legend = [(ACTIVE, 'used just now'), (style('bad')[1], 'has to go'), (style('gold')[1], 'fewest uses')]
    last = None
    for e in trace(problem):
        k, key = e['kind'], e['key']
        e['fresh'] = last == 'full'
        last = k
        main = []
        for uses in sorted(e['rows']):
            row = e['rows'][uses]
            st = {i: 'bad' if k == 'full' and x == key else 'active' if x == key and k != 'miss' else 'gold' if uses == e['least'] else 'plain'
                  for i, x in enumerate(row)}
            main.append(ArrayView(row, styles=st, title=f'used {uses}x', indices=False, cell=56, subs={i: f"= {e['value'][x]}" for i, x in enumerate(row)}))
        if not main:
            main = [TextView([('(no keys yet)', 'muted')], title='The cache')]
        rows = [(c, r or ('...' if i == len(e['log']) - 1 and c.startswith('get') else ''), 'active' if i == len(e['log']) - 1 and k != 'done' else None)
                for i, (c, r) in enumerate(e['log'])]
        cap, sub, hold = words(e, todo, notes)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'The calls', headers=('call', 'returns'), empty='(no calls yet)'),
                 counters={'fewest uses': e['least'] or '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    slips = (TieByAge, UpdatesAreFree, RemembersOldCounts, NeverGoesBackToOne, OnlyRecency)
    assert all(answers(c, SAMPLE) == SAMPLE_ANSWER for c in (ByTheRules, *slips))           # every slip passes the sample
    assert answers(ByTheRules, TIE) == [20, 10, 10, -1]
    assert answers(TieByAge, TIE) == [20, 10, -1, 20] and answers(UpdatesAreFree, TIE) == [20, 10, 10, 20]
    assert answers(ByTheRules, NEWCOMERS) == [10, 30, -1, 30]
    assert answers(RemembersOldCounts, NEWCOMERS) == [10, 30, 22, 30] and answers(NeverGoesBackToOne, NEWCOMERS) == [10, 30, 22, -1]
    return [
        (build(TIE, 'Room for 3 keys. Hard example: three keys with the same number of uses, and an update.', NOTES_TIE),
         "Three keys have been used twice when the cache is full. Break the tie by the age of the key, or don't count an update as a use, and "
         "the wrong key goes. Both slips pass LeetCode's sample. The gets return 20, 10, 10 and -1."),
        (build(NEWCOMERS, 'Room for 3 keys. Hard example: new keys keep pushing each other out.', NOTES_NEWCOMERS),
         "New keys push each other out while the popular ones stay. Remember the old counts, or forget that a new key starts at one use, and "
         "the wrong key stays. The gets return 10, 30, -1 and 30."),
    ]


def main():
    args = cli()
    sc = build(SAMPLE, 'Room for 2 keys. When it is full, the key with the fewest uses goes.')
    finish(sc, 460, "Watch put 4: keys 1 and 3 have both been used twice, so the one that hasn't been used for longest has to go.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
