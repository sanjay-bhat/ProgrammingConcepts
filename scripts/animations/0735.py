#!/usr/bin/env python3
"""#735 Asteroid Collision: whoever flies left meets the newest survivor first.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [3, 5, -6, 2, -1, 4]                                      # LeetCode example 4
SAMPLES = [([5, 10, -5], [5, 10]), ([8, -8], []), ([10, 2, -5], [10]), (MAIN, [-6, 2, 4])]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, place in the row), or by the kind alone, and hold the frame.
# 1) Two equal ones explode, but the new one goes on fighting.
HARD_EQUAL = [4, 2, 7, -7, 3]
NOTES_EQUAL = {
    'start': "The two 7s are the same size. And there are two small ones waiting behind them.",
    ('both', 3): "This is the moment that counts. The new 7 is larger than the 2 as well, but it's gone. It can't fight any more.",
    ('gone', 3): "The 2 and the 4 are safe. Let the dead 7 fight on, and it would take both of them along.",
    'done': "Forget to stop after an equal pair, and only the last 3 would be left.",
}
# 2) Comparing the sizes without looking at the direction of the one on top.
HARD_SAME = [-4, 3, -9, 5, -5, 2]
NOTES_SAME = {
    'start': "Two large ones fly left here. Does the larger one catch the smaller one?",
    ('win', 2): "Next would be the 4. It's smaller, but it flies left as well, at the same speed.",
    ('stay', 2): "So they never meet. Only a top that flies right can be hit.",
    'done': "Compare only the sizes, and the 9 would've destroyed the 4. You'd return -9, 2.",
}


def one_by_one(asteroids):
    """The slow, certain answer: find two that fly towards each other, let them crash, start again."""
    row = list(asteroids)
    while True:
        i = next((i for i in range(len(row) - 1) if row[i] > 0 > row[i + 1]), None)
        if i is None:
            return row
        left, right = row[i], row[i + 1]
        row[i:i + 2] = [left] if left > -right else [right] if left < -right else []


def fights_on(asteroids):
    """First attempt 1: after an equal pair, the loop doesn't stop."""
    stack = []
    for asteroid in asteroids:
        alive = True
        while asteroid < 0 and stack and stack[-1] > 0:
            if stack[-1] > -asteroid:
                alive = False
                break
            if stack[-1] == -asteroid:
                alive = False
            stack.pop()
        if alive:
            stack.append(asteroid)
    return stack


def only_sizes(asteroids):
    """First attempt 2: doesn't ask if the top flies right."""
    stack = []
    for asteroid in asteroids:
        alive = True
        while alive and asteroid < 0 and stack:
            top = abs(stack[-1])
            if top <= -asteroid:
                stack.pop()
            if top >= -asteroid:
                alive = False
        if alive:
            stack.append(asteroid)
    return stack


def trace(asteroids):
    events = []
    at = dict(i=-1, on=[], dead=[])                              # display only: places in the row

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=at['i'], on=list(at['on']), dead=list(at['dead']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def asteroidCollision(self, asteroids: list[int]) -> list[int]:
            stack = []
            rec('start')

            for asteroid in asteroids:
                at['i'] += 1                                     # display only
                rec('new')
                alive = True
                rounds = 0                                       # display only

                while alive and asteroid < 0 and stack and stack[-1] > 0:
                    top = stack[-1]
                    rounds += 1                                  # display only
                    foe = at['on'][-1]                           # display only
                    if top <= -asteroid:
                        stack.pop()
                        at['dead'].append(at['on'].pop())        # display only
                        rec('win' if top < -asteroid else 'both', foe=foe, rounds=rounds)
                    if top >= -asteroid:
                        alive = False
                        at['dead'].append(at['i'])               # display only
                        rec('lose' if top > -asteroid else 'gone', foe=foe, rounds=rounds)

                if alive:
                    stack.append(asteroid)
                    at['on'].append(at['i'])                     # display only
                    rec('stay', rounds=rounds)
            at['i'] = -1                                         # display only
            try:                                                 # so the last step is tied to the return line
                return stack
            finally:
                rec('done')

    assert Solution().asteroidCollision(asteroids) == one_by_one(asteroids)
    return events


def words(e, row, note, seen):
    kind, i = e['kind'], e['i']
    if kind == 'start':
        return ("They all fly at the same speed. We go through the row, and keep the survivors on a stack.",
                note or "Two only meet if the left one flies right, and the right one flies left.", KEY)
    if kind == 'done':
        left = ', '.join(str(row[j]) for j in e['on'])
        return (f"Everybody has had a turn. The survivors are {left}." if left else "Everybody has had a turn. Nobody is left.",
                note or "Each asteroid went on the stack at most once, and came off at most once.", END)
    size = abs(row[i])
    if kind == 'new':
        way = 'right' if row[i] > 0 else 'left'
        return f"The next one has size {size}, and flies to the {way}.", note, KEY if note else 1.4
    if kind == 'stay':
        if row[i] > 0:
            return (f"It can't hit anybody we've seen. The {size} joins the survivors.",
                    note or ("The ones before it are behind it, or fly away from it." if 'right' not in seen else ''), KEY if note else STEP)
        if e['on'][:-1]:
            return f"The next survivor flies left, too, so there's no more crash. The {size} joins the survivors.", note, KEY
        return (f"{'Nobody is left' if e['rounds'] else 'There is nobody'} on that side. The {size} joins the survivors.", note or "It flies left, so none of the later ones can meet it.", KEY)
    foe = abs(row[e['foe']])
    if kind == 'win':
        return (f"It meets the newest survivor, the {foe}. That one is smaller, and explodes." if e['rounds'] == 1 else f"It flies on, and meets the {foe}. That one explodes, too.",
                note or (f"The {size} is still alive, so it goes on to the next one." if 'win' not in seen else ''), KEY)
    if kind == 'both':
        return f"It meets the {foe}. They're the same size, so the old {foe} explodes.", note, KEY
    if kind == 'gone':
        return f"And the new {size} explodes as well. So the loop stops here.", note, KEY
    return f"It meets the {foe}, which is larger. The {size} explodes, and the {foe} flies on.", note, KEY


def build(row, subtitle, notes=None):
    sc = Scene('#735 Asteroid Collision: survivors on a stack', subtitle, side_width=250, height=500)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'the new one'), (style('window')[1], 'survivor'), (style('bad')[1], 'just exploded')]
    face = lambda j: f'{row[j]} →' if row[j] > 0 else f'← {-row[j]}'
    before = set()
    for e in trace(row):
        kind, i = e['kind'], e['i']
        note = notes.get(kind) or notes.get((kind, i), '')
        cells = {j: 'window' for j in e['on']}
        cells.update({j: 'muted' for j in e['dead']})
        if i >= 0 and i not in e['dead'] and kind != 'stay':
            cells[i] = 'active'
        if kind == 'stay':
            cells[i] = 'good'
        cells.update({j: 'bad' for j in set(e['dead']) - before})
        before = set(e['dead'])
        cap, sub, hold = words(e, row, note, seen)
        seen.add(kind)
        if kind == 'stay' and row[i] > 0:
            seen.add('right')
        sc.frame([ArrayView([face(j) for j in range(len(row))], cells, {'new': i} if i >= 0 else {}, title='row', cell=74, indices=False,
                            subs={j: 'exploded' for j in e['dead']}),
                  ChipsView([(face(j), 'window') for j in e['on']], title='Still flying, from left to right', size=18, empty='(nobody)')],
                 cap, sub, hold, legend=legend, side=StackView([(face(j), 'window') for j in e['on']], 'Survivors', empty='(nobody)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for row, want in SAMPLES:                                    # both first attempts pass LeetCode's examples
        assert one_by_one(row) == fights_on(row) == only_sizes(row) == want
    assert one_by_one(HARD_EQUAL) == [4, 2, 3] and fights_on(HARD_EQUAL) == [3]
    assert one_by_one(HARD_SAME) == [-4, -9, 2] and only_sizes(HARD_SAME) == [-9, 2]
    return [
        (build(HARD_EQUAL, 'Hard example: asteroids = [4,2,7,-7,3]. Two of the same size. Answer: [4,2,3].', NOTES_EQUAL),
         "Remove both when they're the same size, but forget to stop the loop. That passes all of LeetCode's examples. Here, the destroyed 7 "
         "goes on and takes the 2 and the 4 along, and you'd return only the 3. The right answer is 4, 2, 3."),
        (build(HARD_SAME, 'Hard example: asteroids = [-4,3,-9,5,-5,2]. Two fly left. Answer: [-4,-9,2].', NOTES_SAME),
         "Compare the sizes, and forget to ask if the top of the stack flies right. That passes all of LeetCode's examples, too. Here, the 9 would "
         "destroy the 4, although they fly in the same direction, and you'd return -9, 2. The right answer is -4, -9, 2."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 4: asteroids = [3,5,-6,2,-1,4]. The arrow shows where each one flies.')
    finish(sc, 735, "Watch the 6 fly to the left. It meets the newest survivor first, then the one before it, straight down the stack.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
