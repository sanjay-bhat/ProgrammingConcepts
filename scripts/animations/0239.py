#!/usr/bin/env python3
"""#239 Sliding Window Maximum: only the numbers that can still win stay in the line.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([1, 3, -1, -3, 5, 3, 6, 7], 3)                           # LeetCode example 1
SAMPLES = [(MAIN, [3, 3, 5, 5, 6, 7]), (([1], 1), [1])]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, index), or by the kind alone, and hold the frame.
# 1) Never dropping the front of the line.
HARD_OLD = ([7, 2, 4, 3, 1, 5], 3)
NOTES_OLD = {
    'start': "The 7 is never beaten by anything. So how does it ever get out of the line?",
    ('old', 3): "Nobody beat it. It simply isn't in the window anymore, and only its position tells us that.",
    ('answer', 3): "4 was second in line, so it's ready to take over.",
    ('old', 5): "The same thing again: the 4 leaves because of its age, and the 3 behind it will be beaten.",
    'done': "Forget to drop the front, and you'd get 7 four times.",
}
# 2) One maximum, replaced by the newcomer when it slides out.
HARD_HEIR = ([9, 4, 7, 2, 1, 6], 3)
NOTES_HEIR = {
    'start': "Is it enough to remember the largest number? What happens when the 9 slides out?",
    ('push', 2): "7 can't win now, because of the 9. But it's still going to be here when the 9 is gone.",
    ('old', 3): "Remember only one maximum, and now you'd be stuck: which number was the second largest?",
    ('answer', 3): "It's the 7, and it was already waiting right behind the 9.",
    'done': "Replace the 9 by the newcomer, and you'd get 9, 2, 2, 6.",
}


def by_looking(nums, k):
    """The slow, certain answer: look at every window."""
    return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]


def never_drop(nums, k):
    """First attempt 1: the same line, but nobody leaves because of age."""
    dq, out = deque(), []
    for i, v in enumerate(nums):
        while dq and nums[dq[-1]] <= v:
            dq.pop()
        dq.append(i)
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out


def one_maximum(nums, k):
    """First attempt 2: remember one maximum. When it slides out, the newcomer takes its place."""
    best, out = 0, []
    for i, v in enumerate(nums):
        if v >= nums[best] or best < i - k + 1:
            best = i
        if i >= k - 1:
            out.append(nums[best])
    return out


def trace(nums, k):
    events = []
    want = by_looking(nums, k)
    st = dict(dq=(), result=(), i=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], dq=list(st['dq']), result=list(st['result']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSlidingWindow(self, nums, k):
            dq = deque()
            result = []
            st.update(dq=dq, result=result)                      # display only
            rec('start')
            for i, v in enumerate(nums):
                st['i'] = i                                      # display only
                while dq and dq[0] < i - k + 1:
                    gone = dq[0]                                 # display only
                    dq.popleft()
                    rec('old', gone=gone)
                while dq and nums[dq[-1]] <= v:
                    gone = dq[-1]                                # display only
                    dq.pop()
                    rec('beaten', gone=gone)
                dq.append(i)
                rec('push')
                if i >= k - 1:
                    result.append(nums[dq[0]])
                    rec('answer')
            rec('done')
            return result

    assert Solution().maxSlidingWindow(nums, k) == want
    return events


def words(e, nums, k, note, seen):
    kind, i, first = e['kind'], e['i'], e['kind'] not in seen
    if kind == 'start':
        return (f"A window {k} wide moves along the list. We want the largest number in each window.",
                note or "Below the list, a line will form. It only holds numbers that can still become the largest.", KEY)
    if kind == 'done':
        return f"The answers are {', '.join(map(str, e['result']))}.", note or "Each number joined the line once and left it at most once.", END
    v = nums[i]
    if kind == 'old':
        return (f"The window has moved on, and the {nums[e['gone']]} at index {e['gone']} is outside. It leaves the front of the line.",
                note or "It was never beaten. It's just too old.", KEY)
    if kind == 'beaten':
        g = nums[e['gone']]
        return (f"{v} is {'larger than' if v > g else 'the same as'} {g}, so the {g} leaves the back of the line.",
                note or (f"The {v} will stay in the window longer. As long as the {g} is there, the {v} is there too." if first else ''), KEY if note or first else 1.2)
    if kind == 'push':
        return (f"{v} joins the back of the line.",
                note or (f"It's smaller than the {nums[e['dq'][-2]]}, but it will be there longer. It may still get its turn." if len(e['dq']) > 1 and 'wait' not in seen else ''),
                KEY if note or len(e['dq']) > 1 and 'wait' not in seen else 1.2)
    top = nums[e['dq'][0]]
    return f"The front of the line is the largest number in this window: {top}.", note or ("The first window is full now, so this is the first answer." if first else ''), KEY if note else STEP


def build(setup, subtitle, notes=None):
    nums, k = setup
    sc = Scene('#239 Sliding Window Maximum: a line of numbers that can still win', subtitle)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'newcomer'), (style('window')[1], 'in the window'), (style('good')[1], 'largest'), (REJECT, 'leaves the line')]
    show = lambda j: f'{nums[j]} (at {j})'
    for e in trace(nums, k):
        kind, i = e['kind'], e['i']
        note = notes.get((kind, i), notes.get(kind, ''))
        cells, window = {}, None
        if kind not in ('start', 'done'):
            window = (max(0, i - k + 1), i)
            cells = {x: 'window' for x in range(window[0], i + 1)}
            cells.update({x: 'muted' for x in range(window[0])})
            cells[i] = 'active'
        items = [(show(j), 'window') for j in e['dq']]
        if kind == 'push':
            items[-1] = (items[-1][0], 'active')
        if kind == 'answer':
            items[0] = (items[0][0], 'good')
            cells[e['dq'][0]] = 'good'
        if kind in ('old', 'beaten'):
            cells[e['gone']] = 'bad'
            items = [(show(e['gone']), 'bad')] + items if kind == 'old' else items + [(show(e['gone']), 'bad')]
        cap, sub, hold = words(e, nums, k, note, seen)
        seen.add(kind)
        if kind == 'push' and len(e['dq']) > 1:
            seen.add('wait')
        out = [(str(x), 'good') for x in e['result']]
        sc.frame([ArrayView(nums, cells, {'new': i} if i is not None and kind != 'done' else {}, window=window, title='nums'),
                  QueueView(items if kind != 'done' else [], 'The line (deque)', empty='(nobody yet)' if kind == 'start' else '(finished)'),
                  ChipsView(out, title='Answers')], cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for setup, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_looking(*setup) == never_drop(*setup) == one_maximum(*setup) == want
    assert by_looking(*HARD_OLD) == [7, 4, 4, 5] and never_drop(*HARD_OLD) == [7, 7, 7, 7]
    assert by_looking(*HARD_HEIR) == [9, 7, 7, 6] and one_maximum(*HARD_HEIR) == [9, 2, 2, 6]
    return [
        (build(HARD_OLD, 'Hard example: nums = [7,2,4,3,1,5], k = 3. Nobody beats the 7. Answer: [7,4,4,5].', NOTES_OLD),
         "Numbers that are beaten leave the back of the line. It's easy to forget that a winner has to leave the front when it gets too old. Both of "
         "LeetCode's examples pass without that. Here the 7 would stay forever, and you'd return 7 four times. The right answer is 7, 4, 4, 5."),
        (build(HARD_HEIR, 'Hard example: nums = [9,4,7,2,1,6], k = 3. Who comes after the 9? Answer: [9,7,7,6].', NOTES_HEIR),
         "Remember one maximum, and when it slides out, let the newcomer take its place. Both of LeetCode's examples pass. Here the 9 slides out "
         "when the 2 comes in, and you'd say 2, although a 7 is still in the window. The line keeps the 7 ready. The right answer is 9, 7, 7, 6."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: nums = [1,3,-1,-3,5,3,6,7], k = 3')
    finish(sc, 239, "Watch the 5 arrive: the 3 leaves at the front because it's too old, and then the 5 sends two others home from the back.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
