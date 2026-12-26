#!/usr/bin/env python3
"""#621 Task Scheduler: the most frequent task makes the rounds, and the others fill the gaps.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The solution only calculates a length. The schedule itself
is drawn beside it by schedule(), and checked against the rule and against the answer.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('AAABBB', 2)                                             # LeetCode example 1
SAMPLES = [(MAIN, 8), (('ACABDB', 1), 6), (('AAABBB', 3), 10)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, letter), or by the kind alone, and hold the frame.
# 1) Going through the tasks in the given order, and taking the first one that's allowed.
HARD_ORDER = ('ABCDDD', 2)
NOTES_ORDER = {
    'start': "The rare tasks come first in the list. Should they also be done first?",
    'most': "D needs the most room, so D goes first. Not A, although A is the first in the list.",
    ('fill', 'A'): "A, B and C are useful here. They fill slots in which the processor would have to wait anyway.",
    'idle': "Only one slot of waiting is left.",
    'done': "Do A, B and C first, and the three Ds are left alone at the end: A B C D _ _ D _ _ D. That's 10.",
}
# 2) Working in rounds of n + 1 slots, and always filling them from the most frequent letter down.
HARD_ROUNDS = ('AAABBCCDD', 2)
NOTES_ROUNDS = {
    'start': "With n = 2, a round needs 3 slots. But there are 4 different letters.",
    'frame': "7 slots for 9 tasks? That can't be enough. We'll see where the others go.",
    ('fill', 'C'): "Now the gaps are full, and D is still missing.",
    ('fill', 'D'): "There's no gap left, so the rounds get longer. That's allowed: the copies only move further apart.",
    'done': "Keep every round at 3 slots, and D is left over for the end: A B C A B C D A _ D. That's 10.",
}


def letters_by_count(tasks):
    return sorted(set(tasks), key=lambda x: (-tasks.count(x), x))


def by_searching(tasks, n):
    """The slow, certain answer: go through all possible states, one time slot after the other."""
    counts = tuple(tasks.count(x) for x in letters_by_count(tasks))
    now = {(counts, (0,) * len(counts))}                         # copies left, and how long each letter must still wait
    slots = 0
    while not any(not any(left) for left, _ in now):
        after = set()
        for left, wait in now:
            less = tuple(max(0, w - 1) for w in wait)
            after.add((left, less))
            for i in range(len(left)):
                if left[i] and wait[i] == 0:
                    after.add((left[:i] + (left[i] - 1,) + left[i + 1:], less[:i] + (n,) + less[i + 1:]))
        now, slots = after, slots + 1
    return slots


def in_given_order(tasks, n):
    """First attempt 1: in each slot, take the first task of the list that's allowed."""
    left, last, slot = list(tasks), {}, 0
    while left:
        for i, t in enumerate(left):
            if t not in last or slot - last[t] > n:
                last[t] = slot
                left.pop(i)
                break
        slot += 1
    return slot


def fixed_rounds(tasks, n):
    """First attempt 2: rounds of n + 1 slots, each filled from the most frequent letter down."""
    left, slots = [tasks.count(x) for x in letters_by_count(tasks)], 0
    while any(left):
        used = 0
        for i in range(len(left)):
            if left[i] and used <= n:
                left[i] -= 1
                used += 1
        slots += n + 1 if any(left) else used
    return slots


def schedule(tasks, n):
    """The rounds after each letter is put in: tied letters in every round, the others down the columns."""
    letters = letters_by_count(tasks)
    most = tasks.count(letters[0])
    rounds, at, stages = [[] for _ in range(most)], 0, []
    for x in letters:
        if tasks.count(x) == most:
            for r in rounds:
                r.append(x)
        else:
            for _ in range(tasks.count(x)):
                rounds[at % (most - 1)].append(x)
                at += 1
        stages.append((x, [list(r) for r in rounds]))
    line = []
    for r in rounds[:-1]:
        line += r + ['_'] * (n + 1 - len(r))
    line += rounds[-1]
    assert all(x == '_' or x not in line[max(0, i - n):i] for i, x in enumerate(line))
    assert sorted(x for x in line if x != '_') == sorted(tasks)
    return stages, line


def trace(tasks, n):
    events = []
    stages, line = schedule(tasks, n)
    st = dict(count={}, rounds=None, frame=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, count=dict(st['count']), rounds=st['rounds'], frame=st['frame'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def leastInterval(self, tasks: list[str], n: int) -> int:
            count = [0] * 26
            rec('start')
            for t in tasks:
                count[ord(t) - ord('A')] += 1
                st['count'][t] = count[ord(t) - ord('A')]        # display only
            rec('count')

            most = max(count)
            st['rounds'] = stages[0][1]                          # display only
            rec('most', most=most, letter=stages[0][0])
            tied = count.count(most)
            st['rounds'] = stages[tied - 1][1]                   # display only
            rec('tied', tied=tied, most=most, letters=[x for x, _ in stages[:tied]])

            frame = (most - 1) * (n + 1) + tied
            st['frame'] = frame                                  # display only
            rec('frame', most=most, tied=tied)
            for x, rounds in stages[tied:]:                      # display only
                before, st['rounds'] = st['rounds'], rounds      # display only
                rec('fill', letter=x, before=before)             # display only
            if '_' in line:                                      # display only
                rec('idle', empty=line.count('_'))               # display only
            try:                                                 # so the last step is tied to the return line
                return max(len(tasks), frame)
            finally:
                rec('done', line=line)

    assert Solution().leastInterval(list(tasks), n) == by_searching(tasks, n) == len(line)
    return events


def words(e, tasks, n, note):
    kind = e['kind']
    if kind == 'start':
        return (f"There are {len(tasks)} tasks. Between two equal letters, there must be at least {n} other slots.",
                note or "We only need the length of the schedule, so the code won't build one. The picture does, to show why it's right.", KEY)
    if kind == 'count':
        said = [f"{x} {('once', 'twice', '3 times')[c - 1]}" for x, c in e['count'].items()]
        return (f"Count the letters: {', '.join(said[:-1])} and {said[-1]}.", note, STEP + .6)
    if kind == 'most':
        m = e['most']
        return (f"{e['letter']} occurs {m} times, and nothing occurs more often. So it makes {m} rounds.",
                note or f"A round needs {n + 1} slots, so that the next {e['letter']} is far enough away. Only the last round doesn't.", KEY)
    if kind == 'tied':
        if e['tied'] == 1:
            return (f"No other letter occurs {e['most']} times. So the last round has only one slot.", note, STEP + .6)
        return (f"{' and '.join(e['letters'])} both occur {e['most']} times. So both of them are in every round, and in the last one, too.", note, KEY)
    if kind == 'frame':
        m = e['most'] - 1
        return (f"The frame has {m} full rounds of {n + 1} slots, plus {e['tied']} in the last one. That's {e['frame']}.",
                note or "No schedule can be shorter than that, whatever the order is.", KEY)
    if kind == 'fill':
        x, k = e['letter'], e['count'][e['letter']]
        room = all(len(r) <= n + 1 for r in e['rounds'][:-1])
        return (f"{x} goes into {'a gap' if k == 1 else 'the gaps, one in each full round'}." if room else f"{x} goes to the end of the full rounds.",
                note, KEY if note else STEP)
    if kind == 'idle':
        k = e['empty']
        return (f"There are no other tasks, so {k} slot{'s' if k > 1 else ''} stay{'' if k > 1 else 's'} empty. The processor has to wait.", note, KEY)
    big = len(tasks) > e['frame']
    return (f"The frame has {e['frame']} slots, and there are {len(tasks)} tasks. The larger one is the answer: {max(len(tasks), e['frame'])}.",
            note or ("" if big else "The gaps were enough for all the tasks, so the frame decides."), END)


def build(case, subtitle, notes=None):
    tasks, n = case
    sc = Scene('#621 Task Scheduler: rounds and gaps', subtitle, side_width=230)
    notes = notes or {}
    letters = letters_by_count(tasks)
    colour = {x: ('good', 'gold', 'region4', 'region5')[i] for i, x in enumerate(letters)}
    events = trace(tasks, n)
    wide = max(n + 1, max(len(r) for r in events[-1]['rounds']))
    most = len(events[-1]['rounds'])
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'empty slot'), (style('muted')[1], 'not needed')]
    for e in events:
        kind = e['kind']
        note = notes.get(kind) or notes.get((kind, e.get('letter')), '')
        values, styles, rings = [], {}, []
        for r in range(most):
            row = e['rounds'][r] if e['rounds'] else []
            values.append([])
            for c in range(wide):
                if c < len(row):
                    values[r].append(row[c])
                    styles[r, c] = colour[row[c]]
                elif e['rounds'] and r < most - 1 and c <= n:
                    values[r].append('')
                    styles[r, c] = 'window'
                else:
                    values[r].append('')
                    styles[r, c] = 'muted'
                if (kind in ('most', 'fill') and c < len(row) and row[c] == e['letter']) or (kind == 'tied' and c < len(row) and r == most - 1) \
                        or (kind == 'idle' and styles[r, c] == 'window'):
                    rings.append(((r, c), ACTIVE))
        rows = [(x, str(c), 'active' if kind == 'most' and x == e['letter'] or kind == 'tied' and x in e['letters'] else colour[x])
                for x, c in e['count'].items()]
        counters = {'tasks': len(tasks)}
        if e['frame'] is not None:
            counters['frame'] = e['frame']
        cap, sub, hold = words(e, tasks, n, note)
        line = schedule(tasks, n)[1]
        order = [ArrayView(['' if x == '_' else x for x in line], {i: 'window' if x == '_' else colour[x] for i, x in enumerate(line)},
                           title='in order', indices=False)] if kind in ('idle', 'done') else []
        sc.frame([TableView(values, row_labels=[f'round {r + 1}' for r in range(most)], col_labels=[f'slot {c + 1}' for c in range(wide)],
                           styles=styles, rings=rings)] + order,
                 cap, sub, hold, legend=legend, counters=counters,
                 side=MapView(rows, 'How often', headers=('task', 'count'), empty='(not counted yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_searching(*case) == in_given_order(*case) == fixed_rounds(*case) == want
    assert by_searching(*HARD_ORDER) == 7 and in_given_order(*HARD_ORDER) == 10
    assert by_searching(*HARD_ROUNDS) == 9 and fixed_rounds(*HARD_ROUNDS) == 10
    return [
        (build(HARD_ORDER, 'Hard example: tasks = A, B, C, D, D, D, n = 2. Answer: 7.', NOTES_ORDER),
         "Go through the tasks in the given order, and always take the first one that's allowed. That passes all of LeetCode's examples. Here, it uses up "
         "the rare tasks at the start. Then there's nothing left to put between the Ds, and you'd need 10 slots. The right answer is 7."),
        (build(HARD_ROUNDS, 'Hard example: tasks = A, A, A, B, B, C, C, D, D, n = 2. Answer: 9.', NOTES_ROUNDS),
         "Work in rounds of exactly n + 1 slots, and fill each one with the most frequent letters. That also passes all of LeetCode's examples. Here, D never "
         "gets a turn until the end, and then it has to wait. You'd need 10 slots. The right answer is 9, without a single empty slot."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: tasks = A, A, A, B, B, B, n = 2. One row is one round.')
    finish(sc, 621, "Watch the most frequent task. It makes the rounds, and the empty slots between its copies decide how long everything takes.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
