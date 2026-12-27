#!/usr/bin/env python3
"""#432 All O`one Data Structure: one row of words, sorted by count, with the borders of each group.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403


def calls(text):
    """'inc a, max' -> [('inc', 'a'), ('getMaxKey',)]"""
    names = {'max': 'getMaxKey', 'min': 'getMinKey'}
    return [(names.get(w[0], w[0]), *w[1:]) for w in (c.split() for c in text.split(','))]


MAIN = calls('inc hello, inc hello, max, min, inc leet, max, min')               # LeetCode's only example
MAIN_ANSWER = ['hello', 'hello', 'hello', 'leet']

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), and hold the frame.
# 1) Swapping with the neighbour instead of the edge of the group.
HARD_TIE = calls('inc a, inc b, inc c, inc d, inc d, max, inc c, inc c, max, min')
NOTES_TIE = {
    (4, 'up'): "Four words are tied now. It doesn't matter who stands where among them.",
    (5, 'swap'): "Swap with the neighbour c instead, and the d would be behind two words that have less.",
    (6, 'max'): "With a swap by only one place, a would still be in front, and it has just 1.",
    (7, 'swap'): "The first word of its group is b now, because the d has left that group.",
}
# 2) Remembering only the best word, and not who's next.
HARD_DOWN = calls('inc a, inc a, inc a, inc b, inc b, max, dec a, dec a, max, min, dec a, max, min')
NOTES_DOWN = {
    (6, 'max'): "If you only remember that a is the best one, that's fine up to here.",
    (8, 'down'): "The a has dropped below b. Who's the best one now? With the row, that's no question.",
    (9, 'max'): "If you only remembered the best word, you'd still say a here.",
    (11, 'gone'): "The word with the lowest count is always at the end. So there's no gap in the row.",
}


def by_search(todo):
    """The slow, certain answer: the counts, searched for every question. Gives the set of right answers."""
    bag, out = Counter(), []
    for name, *key in todo:
        if name == 'inc':
            bag[key[0]] += 1
        elif name == 'dec':
            bag[key[0]] -= 1
            bag = +bag
        else:
            best = (max if name == 'getMaxKey' else min)(bag.values(), default=0)
            out.append({k for k, c in bag.items() if c == best} or {''})
    return out


def neighbour_swap(todo):
    """First attempt 1: the row is sorted by swapping with the next word, once."""
    row, count, out = [], {}, []
    for name, *key in todo:
        if name in ('inc', 'dec'):
            k, step = key[0], 1 if name == 'inc' else -1
            if k not in count:
                row.append(k)
            count[k] = count.get(k, 0) + step
            i = row.index(k)
            j = i - step
            if 0 <= j < len(row) and (count[row[j]] - count[k]) * step < 0:
                row[i], row[j] = row[j], row[i]
        else:
            out.append(row[0 if name == 'getMaxKey' else -1])
    return out


def only_the_best(todo):
    """First attempt 2: remember the best and the lowest word, and compare them with each word that changes."""
    count, out, best, low = {}, [], '', ''
    for name, *key in todo:
        if name in ('inc', 'dec'):
            k = key[0]
            count[k] = count.get(k, 0) + (1 if name == 'inc' else -1)
            if count[k] >= count.get(best, 0):
                best = k
            if not low or count[k] <= count[low]:
                low = k
        else:
            out.append(best if name == 'getMaxKey' else low)
    return out


def trace(todo):
    events = []
    st = {'call': 0}

    def rec(kind, o, key='', **kw):
        events.append(dict(kind=kind, key=key, row=list(o.row), count=dict(o.count), group=dict(o.group), **st, **kw))

    # ---- the notebook's class, with rec() calls added ----
    class AllOne:

        def __init__(self):
            self.row = []
            self.place = {}
            self.count = {}
            self.group = {}

        def inc(self, key: str) -> None:
            if key not in self.count:
                self.place[key] = len(self.row)
                self.count[key] = 0
                self.group[0] = (len(self.row), len(self.row))
                self.row.append(key)
                rec('new', self, key)
            c = self.count[key]
            first, last = self.group[c]
            other = self.row[first]                                 # display only
            self._swap(self.place[key], first)
            if other != key:                                        # display only
                rec('swap', self, key, other=other, c=c, edge='first')
            if first == last:
                del self.group[c]
            else:
                self.group[c] = (first + 1, last)
            start = self.group[c + 1][0] if c + 1 in self.group else first
            self.group[c + 1] = (start, first)
            self.count[key] = c + 1
            rec('up', self, key, c=c + 1, alone=first == last, swapped=other != key)

        def dec(self, key: str) -> None:
            c = self.count[key]
            first, last = self.group[c]
            other = self.row[last]                                  # display only
            self._swap(self.place[key], last)
            if other != key:                                        # display only
                rec('swap', self, key, other=other, c=c, edge='last')
            if first == last:
                del self.group[c]
            else:
                self.group[c] = (first, last - 1)
            end = self.group[c - 1][1] if c - 1 in self.group else last
            self.group[c - 1] = (last, end)
            self.count[key] = c - 1
            rec('down', self, key, c=c - 1, alone=first == last, swapped=other != key)
            if c == 1:
                self.row.pop()
                del self.place[key]
                del self.count[key]
                del self.group[0]
                rec('gone', self, key)

        def getMaxKey(self) -> str:
            try:                                                    # so the step is tied to the return line
                return self.row[0] if self.row else ""
            finally:
                rec('max', self, self.row[0] if self.row else '')

        def getMinKey(self) -> str:
            try:
                return self.row[-1] if self.row else ""
            finally:
                rec('min', self, self.row[-1] if self.row else '')

        def _swap(self, i, j):
            self.row[i], self.row[j] = self.row[j], self.row[i]
            self.place[self.row[i]] = i
            self.place[self.row[j]] = j

    o, out = AllOne(), []
    for st['call'], (name, *key) in enumerate(todo, 1):
        got = getattr(o, name)(*key)
        if name.startswith('get'):
            out.append(got)
    assert all(a in right for a, right in zip(out, by_search(todo), strict=True))
    return events, out


def words(e, note, seen):
    k, key, row = e['kind'], e['key'], e['row']
    new = k not in seen
    if k == 'new':
        return (f"inc({key}): it's a new word. It starts at the end of the row, with a count of 0.",
                note or ("From there, it goes up like any other word." if new else ""), KEY if new or note else STEP)
    if k == 'swap':
        side = 'higher' if e['edge'] == 'first' else 'lower'
        verb = 'inc' if e['edge'] == 'first' else 'dec'
        return (f"{verb}({key}): it swaps with {e['other']}, the {e['edge']} word of the group with count {e['c']}.",
                note or f"They're tied, so that changes nothing. But now {key} is next to the {side} group.", KEY)
    if k in ('up', 'down'):
        verb = 'inc' if k == 'up' else 'dec'
        cap = f"Now the count of {key} is {e['c']}, and the border of the group moves by one place." if e['swapped'] else \
              f"Then it goes up by one, so the count of {key} is 1 now." if k == 'up' and e['c'] == 1 else \
              f"{verb}({key}): it's at the edge of its group already, so its count just becomes {e['c']}."
        same = sum(v == e['c'] for v in e['count'].values())
        sub = "It's the only word in its group." if same == 1 else f"There are {same} words with a count of {e['c']}, and they stand together."
        return cap, note or sub, KEY if note else STEP
    if k == 'gone':
        return f"A count of 0 means that {key} is gone. It's at the end of the row, so we cut it off.", note or "", KEY
    what, where = ('getMaxKey', 'first') if k == 'max' else ('getMinKey', 'last')
    sub = "It's the only word, so it's the maximum and the minimum." if len(row) == 1 else f"One look, however long the row is. Its count is {e['count'][key]}."
    return f"{what}(): the {where} word of the row is {key}. That's the answer.", note or sub, KEY


def build(todo, subtitle, notes=None):
    sc = Scene('#432 All O`one Data Structure: one row in groups', subtitle, side_width=230, height=545 if todo is MAIN else 590)
    events, _ = trace(todo)
    notes, seen = notes or {}, set()
    # each count keeps its own colour, and the groups in the side panel have the same ones
    paint = lambda c: 'muted' if c == 0 else f'region{(1, 0, 3, 4, 2, 5)[(c - 1) % 6]}'
    for i, e in enumerate(events):
        k, key, row = e['kind'], e['key'], e['row']
        cap, sub, hold = words(e, notes.get((e['call'], k), ''), seen)
        seen.add(k)
        looks = {j: paint(e['count'][w]) for j, w in enumerate(row)}
        ptr = {}
        if key in row:
            ptr[{'max': 'max', 'min': 'min'}.get(k, 'here')] = row.index(key)
        if k == 'swap':
            ptr['swapped'] = row.index(e['other'])
        groups = [(f'count {c}', f'{a}' if a == b else f'{a} to {b}', paint(c)) for c, (a, b) in sorted(e['group'].items(), reverse=True)]
        log = []
        for j in range(e['call']):
            name, *arg = todo[j]
            now = j == e['call'] - 1
            answer = next((x['key'] for x in events if x['call'] == j + 1 and x['kind'] in ('max', 'min')), None)
            log.append((f"{name}({arg[0] if arg else ''})" + (f' → {answer}' if answer is not None else ''), 'active' if now else 'plain'))
        view = ArrayView(row, styles=looks, subs={j: f"count {e['count'][w]}" for j, w in enumerate(row)}, pointers=ptr, cell=84, title='row') if row \
            else TextView([('(no words)', 'muted')], title='row')
        sc.frame([view, ChipsView(log, title='Calls', max_rows=4)], cap, sub, END if i == len(events) - 1 else hold,
                 side=MapView(groups, 'Groups', headers=('words with', 'their places'), empty='(none)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert trace(MAIN)[1] == neighbour_swap(MAIN) == only_the_best(MAIN) == MAIN_ANSWER          # both pass LeetCode's example
    assert trace(HARD_TIE)[1][:2] == ['d', 'c'] and neighbour_swap(HARD_TIE)[0] == 'a'
    assert trace(HARD_DOWN)[1] == ['a', 'b', 'a', 'b', 'b'] and only_the_best(HARD_DOWN)[1] == 'a'
    return [
        (build(HARD_TIE, 'Hard example: four words are tied, and the last one goes up', NOTES_TIE),
         "Swap a word with its neighbour when its count goes up, and LeetCode's example still passes. But with four words tied, one place "
         "isn't enough. Then a is still in front, and the maximum is wrong."),
        (build(HARD_DOWN, 'Hard example: the best word goes down', NOTES_DOWN),
         "LeetCode's example never calls dec. If you only remember the best word, you don't know who's next when it goes down, "
         "and you'd still return a when b has more."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'inc hello twice, ask, inc leet, and ask again')
    finish(sc, 432, "Watch the two ends of the row. The word with the highest count is always first, and the one with the lowest is always last.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
