#!/usr/bin/env python3
"""#739 Daily Temperatures: a warm day answers all the colder days that were waiting for it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [73, 74, 75, 71, 69, 72, 76, 73]                          # LeetCode example 1
SAMPLES = [(MAIN, [1, 1, 4, 2, 1, 1, 0, 0]), ([30, 40, 50, 60], [1, 1, 1, 0]), ([30, 60, 90], [1, 1, 0])]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, day), or by the kind alone, and hold the frame.
# 1) Taking an equal temperature for a warmer one.
HARD_EQUAL = [70, 70, 68, 70, 71]
NOTES_EQUAL = {
    'start': "Three of the five days have 70 degrees. Does 70 end the wait of another 70?",
    ('stay', 1): "Equal isn't warmer. So the first day goes on waiting, right below this one.",
    ('stay', 3): "The 68 has its answer. The two older days with 70 degrees are still waiting, and now there are three.",
    ('answer', 0): "This is the day that goes wrong when equal counts as warmer: it would've been sent home on day 1.",
    'done': "Count equal days as warmer, and you'd return 1, 2, 1, 1, 0.",
}
# 2) Putting the temperatures on the stack, and looking up the day afterwards.
HARD_WHICH = [60, 75, 60, 70, 60, 80]
NOTES_WHICH = {
    'start': "It's 60 degrees on three of the days. When a 60 finds its warmer day, which one is it?",
    ('answer', 0): "This is the first 60. It's done, and it should never be touched again.",
    ('answer', 2): "The stack says day 2, so there's no doubt. If it only said 60, you'd look for a 60 in the list, and find day 0.",
    ('answer', 4): "The third 60. Its answer belongs to day 4, and the stack still knows that.",
    'done': "With temperatures on the stack, all the answers for 60 land on day 0. You'd return 5, 4, 0, 2, 0, 0.",
}


def by_looking(temps):
    """The slow, certain answer: walk forward from each day."""
    return [next((j - i for j in range(i + 1, len(temps)) if temps[j] > t), 0) for i, t in enumerate(temps)]


def equal_counts(temps):
    """First attempt 1: the same stack, but an equal day ends the wait, too."""
    answer, stack = [0] * len(temps), []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] <= t:
            j = stack.pop()
            answer[j] = i - j
        stack.append(i)
    return answer


def temperatures_waiting(temps):
    """First attempt 2: temperatures on the stack. The day is looked up when it's needed."""
    answer, stack = [0] * len(temps), []
    for i, t in enumerate(temps):
        while stack and stack[-1] < t:
            j = temps.index(stack.pop())
            answer[j] = i - j
        stack.append(t)
    return answer


def trace(temperatures):
    events = []
    st = dict(answer=[], stack=[], i=None, set=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], answer=list(st['answer']), stack=list(st['stack']), set=list(st['set']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def dailyTemperatures(self, temperatures: list[int]) -> list[int]:
            answer = [0] * len(temperatures)
            stack = []
            st.update(answer=answer, stack=stack)                # display only
            rec('start')

            for i, temp in enumerate(temperatures):
                st['i'] = i                                      # display only
                if stack:                                        # display only: the first day has nobody to ask
                    rec('ask')
                left = 0                                         # display only
                while stack and temperatures[stack[-1]] < temp:
                    j = stack.pop()
                    answer[j] = i - j
                    st['set'].append(j)                          # display only
                    left += 1                                    # display only
                    rec('answer', j=j, left=left)
                stack.append(i)
                rec('stay', left=left)
            st['i'] = None                                       # display only
            try:                                                 # so the last step is tied to the return line
                return answer
            finally:
                rec('done')

    assert Solution().dailyTemperatures(temperatures) == by_looking(temperatures)
    return events


def days(n):
    return f'{n} day' + ('s' if n != 1 else '')


def words(e, temps, note, seen):
    kind, i = e['kind'], e['i']
    if kind == 'start':
        return ("For each day: how long until it's warmer? The answers start with 0.",
                note or "Days that are still waiting will be put on a stack. Whoever is warmer gives them their answer.", KEY)
    if kind == 'done':
        left = [temps[j] for j in e['stack']]
        return (f"All the days are done. The answer is {', '.join(map(str, e['answer']))}.",
                note or f"{len(left)} day{'s are' if len(left) > 1 else ' is'} still on the stack. It never got warmer for them, so they keep the 0.", END)
    t = temps[i]
    if kind == 'ask':
        return f"Day {i} has {t} degrees. Is that warmer than the {temps[e['stack'][-1]]} on top of the stack?", note, KEY if note else 1.1
    if kind == 'answer':
        j = e['j']
        big = e['left'] == 2 and 'many' not in seen
        return (f"Yes, {t} is warmer than {temps[j]}. Day {j} waited {days(i - j)}, and leaves the stack.",
                note or ("One warm day can answer several others, so we ask the next one, too." if big else ''), KEY if note or big else 1.6)
    under = e['stack'][:-1]
    if not under:
        sub = "The stack was empty, so nobody had to be asked." if i == 0 else "Nobody else is waiting." if e['left'] else ''
        return f"Day {i} goes on the stack, and waits for something warmer than {t}.", note or sub, KEY if note else STEP
    top = temps[under[-1]]
    why = f"The {top} below it is {'just as warm' if top == t else 'warmer'}, so it stays."
    deep = len(under) > 1 and 'sorted' not in seen
    return (f"{why} Day {i} goes on top.",
            note or ("The days on the stack never get warmer from bottom to top. So if the top one stays, they all stay." if deep else ''), KEY if note or deep else STEP)


def build(temps, subtitle, notes=None):
    sc = Scene('#739 Daily Temperatures: days that wait for a warmer one', subtitle, side_width=250)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'today'), (style('window')[1], 'waiting'), (style('good')[1], 'just answered')]
    for e in trace(temps):
        kind, i = e['kind'], e['i']
        note = notes.get(kind) or notes.get((kind, e.get('j', i)), '')
        cells = {j: 'window' for j in e['stack']}
        cells.update({j: 'muted' for j in e['set']})
        answers = {j: 'plain' if j in e['set'] else 'muted' for j in range(len(temps))}
        if i is not None:
            cells[i] = 'active'
        if kind == 'answer':
            cells[e['j']] = answers[e['j']] = 'good'
        if kind == 'done':
            answers = {j: 'good' for j in range(len(temps))}
        items = [(f'day {j}: {temps[j]}', 'active' if j == i else 'window') for j in e['stack']]
        cap, sub, hold = words(e, temps, note, seen)
        seen.add(kind)
        if kind == 'answer' and e['left'] == 2:
            seen.add('many')
        if kind == 'stay' and len(e['stack']) > 2:
            seen.add('sorted')
        sc.frame([ArrayView(temps, cells, {'today': i} if i is not None else {}, title='temp', cell=52),
                  ArrayView(e['answer'], answers, title='wait', cell=52)], cap, sub, hold, legend=legend,
                 side=StackView(items, 'Waiting', note='newest on top', empty='(nobody)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for temps, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_looking(temps) == equal_counts(temps) == temperatures_waiting(temps) == want
    assert by_looking(HARD_EQUAL) == [4, 3, 1, 1, 0] and equal_counts(HARD_EQUAL) == [1, 2, 1, 1, 0]
    assert by_looking(HARD_WHICH) == [1, 4, 1, 2, 1, 0] and temperatures_waiting(HARD_WHICH) == [5, 4, 0, 2, 0, 0]
    return [
        (build(HARD_EQUAL, 'Hard example: temperatures = [70,70,68,70,71]. Equal days. Answer: [4,3,1,1,0].', NOTES_EQUAL),
         "Write less-or-equal in place of less, and all of LeetCode's examples still pass, because no two equal days ever meet there. Here, the first "
         "70 would be answered by the second one, and you'd return 1, 2, 1, 1, 0. The right answer is 4, 3, 1, 1, 0."),
        (build(HARD_WHICH, 'Hard example: temperatures = [60,75,60,70,60,80]. Three times 60. Answer: [1,4,1,2,1,0].', NOTES_WHICH),
         "Put the temperatures on the stack, and look up the day later. That passes all of LeetCode's examples. Here, there are three days with 60 degrees, "
         "and you'd always find the first one. You'd return 5, 4, 0, 2, 0, 0. The right answer is 1, 4, 1, 2, 1, 0."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: temperatures = [73,74,75,71,69,72,76,73]')
    finish(sc, 739, "Watch day 5 arrive with 72 degrees. It answers two days that were waiting, and stops at the 75.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
