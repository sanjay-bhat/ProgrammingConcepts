#!/usr/bin/env python3
"""#370 Range Addition: note where the values change, add up the notes at the end.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (5, [[1, 3, 2], [2, 4, 3], [0, 2, -2]])                   # LeetCode example 1
# Notes are keyed by (kind of step, number of the update or position), or by 'start' / 'turn' / 'done', and hold the frame.
NOTES_MAIN = {
    ('close', 0): "Position 3 still belongs to the range. So the values go back down one place later, at position 4.",
    ('close', 1): "The range reaches the last position. There's an extra place behind it, just for that.",
}
# Hard examples (interactive page only).
# 1) Setting a change instead of adding it. Passes LeetCode's first example.
HARD_SET = (6, [[1, 4, 5], [1, 2, 3], [3, 5, 2]])
NOTES_SET = {
    ('open', 1): "There was a plus 5 here already. Both updates start here, so both have to count.",
    ('open', 2): "One update has just stopped here, and another one starts. That's minus 3 plus 2.",
    'done': "Set the changes instead of adding them, and you'd return [0,3,3,5,5,0].",
}
# 2) Stopping at end, not at end + 1.
HARD_END = (6, [[2, 2, 4], [0, 5, 3], [4, 5, -2]])
NOTES_END = {
    ('close', 0): "This range is a single place. Stop at position 2 itself, and plus 4 and minus 4 cancel out.",
    ('close', 1): "The last position has to get the 3, too. So the minus 3 goes into the extra place.",
    'done': "Note the end of a range at end, not one later, and you'd return [3,3,3,3,1,0].",
}


def by_walking(length, updates):
    """The slow, certain answer: do what each update says."""
    a = [0] * length
    for start, end, inc in updates:
        for i in range(start, end + 1):
            a[i] += inc
    return a


def slip(length, updates, mistake):
    """The first attempts: 'set' the changes instead of adding them, or stop at 'end' itself."""
    changes = [0] * (length + 1)
    for start, end, inc in updates:
        if mistake == 'set':
            changes[start], changes[end + 1] = inc, -inc
        else:
            changes[start] += inc
            changes[end] -= inc
    return [sum(changes[:i + 1]) for i in range(length)]


def trace(length, updates):
    events = []
    st = dict(changes=[0] * (length + 1), values=[], u=-1, current=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, changes=list(st['changes']), values=list(st['values']), u=st['u'], current=st['current'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def getModifiedArray(self, length: int, updates: list[list[int]]) -> list[int]:
            changes = [0] * (length + 1)
            st['changes'] = changes                              # display only
            rec('start')
            for start, end, inc in updates:
                st['u'] += 1                                     # display only
                changes[start] += inc
                rec('open', at=start, inc=inc)
                changes[end + 1] -= inc
                rec('close', at=end + 1, inc=inc)

            result = [0] * length
            current = 0
            st['current'] = 0                                    # display only
            rec('turn')
            for i in range(length):
                current += changes[i]
                result[i] = current
                st['values'].append(current)                     # display only
                st['current'] = current                          # display only
                rec('walk', at=i, change=changes[i])
            try:                                                 # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().getModifiedArray(length, updates) == by_walking(length, updates)
    return events


def say(x, plus=True):
    return f'minus {-x}' if x < 0 else f'plus {x}' if plus else str(x)


def words(e, length, updates, note, seen):
    kind = e['kind']
    first_time = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("We won't touch the values yet. For each update, we only note where the values change.",
                note or f"There's room for {length} positions, and one extra place at the end.", KEY)
    if kind == 'turn':
        return ("All the notes are in. Now walk from left to right, and keep a running total of the changes.",
                note or "The running total at each position is its final value.", KEY)
    if kind == 'done':
        return f"The result is [{','.join(map(str, e['values']))}].", note or "Two notes for each update, and one walk at the end.", END
    if kind == 'walk':
        i, c, v = e['at'], e['change'], e['current']
        if c == 0:
            return f"Position {i}: no change here, so the value stays {say(v, False)}.", note, 1.3
        return (f"Position {i}: the change is {say(c)}. The running total is {say(v, False)}, and that's the value.",
                note or ("Everything that starts or stops here is in this one number." if first_time else ''), 1.8)
    start, end, inc = updates[e['u']]
    at, now = e['at'], e['changes'][e['at']]
    if kind == 'open':
        lead = f"Update {e['u'] + 1}: {say(inc)} for positions {start} to {end}. " if start != end else f"Update {e['u'] + 1}: {say(inc)}, only for position {start}. "
        return (f"{lead}Note {say(inc)} at position {at}{f', which makes {say(now)}' if now != inc else ''}.",
                note or ("From here on, the values are different by that much." if first_time else ''), KEY if note or first_time else 2.0)
    where = 'in the extra place' if at == length else f'at position {at}'
    return f"The range stops after position {end}. So note {say(-inc)} {where}{f', which makes {say(now)}' if now != -inc else ''}.", note, KEY if note else 2.0


def build(case, subtitle, notes=None):
    length, updates = case
    sc = Scene('#370 Range Addition: note where the values change', subtitle, height=560, side_width=230)
    legend = [(ACTIVE, 'now'), (style('window')[1], 'what this update covers'), (style('gold')[1], 'a note'), (style('good')[1], 'final value')]
    seen = set()
    sign = lambda x: f'+{x}' if x > 0 else str(x)
    for e in trace(length, updates):
        kind, at, u = e['kind'], e.get('at'), e['u']
        note = (notes or {}).get(kind if at is None else (kind, u if kind != 'walk' else at), '')
        looks = {(r, c): 'muted' for r in range(3) for c in range(length + 1)}
        cover = [None] * (length + 1)
        if kind in ('open', 'close'):
            start, end, inc = updates[u]
            for c in range(start, end + 1):
                cover[c] = sign(inc)
                looks[(0, c)] = 'window'
        for c, x in enumerate(e['changes']):
            if x:
                looks[(1, c)] = 'gold'
        for c in range(len(e['values'])):
            looks[(2, c)] = 'good'
        if at is not None:
            looks[(1, at)] = 'active'
            if kind == 'walk':
                looks[(2, at)] = 'active'
        rows = [cover, [sign(x) if x else 0 for x in e['changes']], e['values'] + [None] * (length + 1 - len(e['values']))]
        table = DPTableView(rows, row_labels=['update', 'changes', 'values'], col_labels=[str(j) for j in range(length)] + ['extra'], styles=looks, max_cell=68, font=20)
        side = [(f'{s} to {t}', sign(x), 'active' if k == u and kind in ('open', 'close') else 'muted' if k < u or kind in ('turn', 'walk', 'done') else None) for k, (s, t, x) in enumerate(updates)]
        cap, sub, hold = words(e, length, updates, note, seen)
        sc.frame(table, cap, sub, hold, side=MapView(side, 'Updates', headers=('range', 'add')),
                 counters=None if e['current'] is None else {'running total': e['current']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert by_walking(*MAIN) == slip(*MAIN, 'set') == [-2, 0, 3, 5, 3]   # the first attempt passes LeetCode's first example
    assert by_walking(*HARD_SET) == [0, 8, 8, 7, 7, 2] and slip(*HARD_SET, 'set') == [0, 3, 3, 5, 5, 0]
    assert by_walking(*HARD_END) == [3, 3, 7, 3, 1, 1] and slip(*HARD_END, 'end') == [3, 3, 3, 3, 1, 0]
    return [
        (build(HARD_SET, 'Hard example: length = 6, updates = [[1,4,5],[1,2,3],[3,5,2]]. Several changes in one place. Answer: [0,8,8,7,7,2].', NOTES_SET),
         "Set each change with an equals sign, and don't add it to what's there. That passes LeetCode's first example, where no two notes meet. Here, two updates "
         "start at position 1, and one stops where another starts. You'd return [0,3,3,5,5,0]. The right answer is [0,8,8,7,7,2]."),
        (build(HARD_END, 'Hard example: length = 6, updates = [[2,2,4],[0,5,3],[4,5,-2]]. A range of one place, and two that reach the end. Answer: [3,3,7,3,1,1].', NOTES_END),
         "Note the end of a range at its last position, and not one place later. An update for a single place then cancels itself out, and the last position "
         "loses its share. You'd return [3,3,3,3,1,0]. The right answer is [3,3,7,3,1,1]."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: length = 5, updates = [[1,3,2],[2,4,3],[0,2,-2]]', NOTES_MAIN)
    finish(sc, 370, "Watch the second note of each update. It goes one place after the end of the range, because the end itself still gets the number.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
