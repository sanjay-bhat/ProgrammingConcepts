#!/usr/bin/env python3
"""#281 Zigzag Iterator: the lists that have something left stand in line.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import deque
from itertools import zip_longest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 2], [3, 4, 5, 6])                                    # LeetCode example 1
SAMPLES = [(MAIN, [1, 3, 2, 4, 5, 6]), (([1], []), [1]), (([], [1]), [1])]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, how often it has happened), or by the kind alone, and hold the frame.
# 1) Two positions and a turn, but only v1 is checked for its end, because it ends first in example 1.
HARD_SECOND = ([1, 2, 3, 4], [5])
NOTES_SECOND = {
    'start': "This time, v2 is the shorter one. In LeetCode's first example, it's v1.",
    ('next', 2): "From now on, next() won't come across v2 any more.",
    ('take', 4): "With a turn flag, it'd be v2's turn now. But v2 has nothing left.",
    'done': "Whoever only checks v1 for its end crashes after the 1, the 5 and the 2.",
}
# 2) Fetching the next value ahead, with 0 as the sign for 'nothing left'.
HARD_ZERO = ([5, 0, 8], [6])
NOTES_ZERO = {
    'start': "There's a 0 in the middle. It's a value like any other.",
    ('next', 2): "The next value is the 0. If 0 meant 'nothing left', we'd stop here, after two values.",
    ('take', 3): "The line isn't empty, so we go on. We never ask what the value is.",
    'done': "With 0 as the sign for the end, you'd only get 5 and 6.",
}


def take_turns(v1, v2):
    """The slow, certain answer: pair the lists up, and leave out the gaps."""
    gap = object()
    return [x for pair in zip_longest(v1, v2, fillvalue=gap) for x in pair if x is not gap]


def only_v1_ends(v1, v2):
    """First attempt 1: a turn flag. Only v1 is checked for its end."""
    i = j = turn = 0
    out = []
    while i < len(v1) or j < len(v2):
        if turn == 0 and i < len(v1):
            out.append(v1[i])
            i += 1
        elif j < len(v2):
            out.append(v2[j])
            j += 1
        else:
            return out + ['crash']
        turn = 1 - turn
    return out


def zero_means_over(v1, v2):
    """First attempt 2: fetch one value ahead, and use 0 for 'there is none'."""
    line, out = iter(take_turns(v1, v2)), []
    ahead = next(line, 0)
    while ahead:
        out.append(ahead)
        ahead = next(line, 0)
    return out


def trace(v1, v2):
    events, out, st = [], [], dict(asked=False)
    name = lambda items: 'v1' if items is v1 else 'v2'

    def rec(kind, it, **kw):
        events.append(dict(kind=kind, line=[(name(items), place) for items, place in it.queue], out=out[:], **kw))

    # ---- the notebook's class, with rec() calls added ----
    # (try/finally lets rec() run after a `return` line without changing that line)
    class ZigzagIterator:
        def __init__(self, v1, v2):
            self.queue = deque()
            for items in (v1, v2):
                if items:
                    self.queue.append((items, 0))
            rec('start', self)

        def next(self):
            items, place = self.queue.popleft()
            rec('take', self, who=name(items), place=place, val=items[place])
            if place + 1 < len(items):
                self.queue.append((items, place + 1))
                rec('again', self, who=name(items), place=place + 1, val=items[place + 1])
            try:
                return items[place]
            finally:
                out.append((name(items), items[place]))
                rec('next', self, who=name(items), place=place, val=items[place], over=place + 1 == len(items))

        def hasNext(self):
            try:
                return len(self.queue) > 0
            finally:
                if not st['asked'] or not self.queue:             # display only: the first and the last time
                    st['asked'] = True
                    rec('ask' if self.queue else 'done', self)

    it, got = ZigzagIterator(v1, v2), []
    while it.hasNext():
        got.append(it.next())
    assert got == take_turns(v1, v2)
    return events


def words(e, count, note):
    k = e['kind']
    hold = KEY if note or count == 1 else STEP
    if k == 'start':
        return "Both lists have values, so both get into the line.", note or "In the line, we keep each list with the place of its next value.", KEY
    if k == 'ask':
        return "Is there a value left? Yes, because the line isn't empty.", note or "hasNext() only looks. We'll show it again at the end.", KEY
    if k == 'take':
        alone = not e['line']
        return (f"next() takes {e['who']} out of the line. Its next value is the {e['val']}." if not alone else
                f"{e['who']} is the only one in the line, so it's in front again. Its next value is the {e['val']}.",
                note, hold)
    if k == 'again':
        return (f"After it comes the {e['val']}. So {e['who']} goes to the back of the line.",
                note or ("Its place moves one on. Now the other list is in front." if count == 1 else ''), hold)
    if k == 'next':
        if e['over']:
            return f"Return the {e['val']}. It was the last one, so {e['who']} stays out of the line.", note or ("A finished list never gets in our way again." if e['line'] else ''), KEY
        return f"Return the {e['val']}.", note, KEY if note else STEP
    return "The line is empty, so hasNext() is false.", note or "Everything is handed out, and no list was ever searched.", END


def build(example, subtitle, notes=None):
    v1, v2 = example
    sc = Scene('#281 Zigzag Iterator: whoever is in front gives a value', subtitle, side_width=0, width=860, height=620)
    legend = [(style('window')[1], 'v1'), (style('gold')[1], 'v2'), (ACTIVE, 'taken now'), (style('muted')[1], 'handed out')]
    colour = {'v1': 'window', 'v2': 'gold'}
    notes, counts, given = notes or {}, {}, {'v1': 0, 'v2': 0}
    for e in trace(v1, v2):
        k = e['kind']
        counts[k] = counts.get(k, 0) + 1
        cap, sub, hold = words(e, counts[k], notes.get((k, counts[k]), notes.get(k, '')))
        now = None
        if k == 'take':
            now = (e['who'], e['place'])
        elif k == 'again':
            now = (e['who'], e['place'] - 1)
        elif k == 'next':
            given[e['who']] += 1
        rows = []
        for who, items in (('v1', v1), ('v2', v2)):
            looks = {i: 'muted' if i < given[who] else colour[who] for i in range(len(items))}
            if now and now[0] == who:
                looks[now[1]] = 'active'
            rows.append(ArrayView(items, looks, title=who, indices=False, cell=46))
        line = [(f'{who}, next is {dict(v1=v1, v2=v2)[who][p]}', colour[who]) for who, p in e['line']]
        sc.frame(rows + [QueueView(line, title='The line', empty='(empty)'),
                         ChipsView([(str(v), colour[who]) for who, v in e['out']], title='Handed out', empty='(nothing yet)')],
                 cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for example, want in SAMPLES:
        assert take_turns(*example) == only_v1_ends(*example) == zero_means_over(*example) == want
    assert take_turns(*HARD_SECOND) == [1, 5, 2, 3, 4] and only_v1_ends(*HARD_SECOND) == [1, 5, 2, 'crash']
    assert take_turns(*HARD_ZERO) == [5, 6, 0, 8] and zero_means_over(*HARD_ZERO) == [5, 6]
    return [
        (build(HARD_SECOND, 'Hard example: v1 = [1,2,3,4], v2 = [5]. The second list ends first.', NOTES_SECOND),
         "Keep a turn, and check v1 for its end, because it's the shorter one in LeetCode's first example. All three examples pass. "
         "But here, v2 ends first, and the code reads past its end. The answer is 1, 5, 2, 3, 4."),
        (build(HARD_ZERO, 'Hard example: v1 = [5,0,8], v2 = [6]. There is a 0 in the middle.', NOTES_ZERO),
         "Fetch one value ahead, and use 0 for 'nothing left'. None of LeetCode's examples has a 0, so all three pass. "
         "But here, you'd stop after 5 and 6. The answer is 5, 6, 0, 8."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: v1 = [1,2], v2 = [3,4,5,6]')
    finish(sc, 281, "Watch v1 after the 2. It has nothing left, so it doesn't go back into the line, and v2 is in front every time.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
