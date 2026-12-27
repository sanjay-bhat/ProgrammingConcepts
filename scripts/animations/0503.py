#!/usr/bin/env python3
"""#503 Next Greater Element II: two laps around the circle, and a stack of those who still wait.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, 2, 3, 4, 3]                                           # LeetCode example 2
SAMPLES = [([1, 2, 1], [2, -1, 2]), (MAIN, [2, 3, 4, -1, 4])]
# Notes are keyed by (kind of step, step number, position answered), (kind, step number) or the kind alone, and hold the frame.
NOTES_MAIN = {
    ('none', 9): "Everybody has had a full round now. So whoever is still waiting has nobody larger.",
}

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# 1) One lap, and the largest number for everybody who's left.
HARD_LARGEST = [4, 6, 9, 5, 3]
NOTES_LARGEST = {
    'lap': "9, 5 and 3 are left. It's tempting to give the 9 to the other two, because it's the largest. But is it the first one they meet?",
    ('answer', 5, 4): "The 3 stands right before the start of the list, so it meets the 4 first. The 9 is still far away.",
    ('answer', 6, 3): "And the 5 meets the 6. Neither of them gets the 9.",
    'done': "Give the largest number to everybody who's left, and you'd return 9 for the 5 and for the 3.",
}
# 2) Keeping the answers by value, not by position.
HARD_VALUES = [5, 8, 1, 3, 1]
NOTES_VALUES = {
    'start': "The number 1 is there twice. Do both of them get the same answer?",
    ('answer', 3, 2): "This is the 1 at position 2. The other 1 comes later, and it has different numbers ahead of it.",
    ('answer', 5, 4): "The 1 at position 4 goes around and meets the 5. The first 1 has met the 3.",
    'done': "Store the answers by value, and there's only one entry for both 1s. You'd return 3 for each of them.",
}


def by_walking(nums):
    """The slow, certain answer: walk around the circle from every number."""
    n = len(nums)
    return [next((nums[(i + d) % n] for d in range(1, n) if nums[(i + d) % n] > nums[i]), -1) for i in range(n)]


def largest_for_the_rest(nums):
    """First attempt 1: one lap, and then the largest number for everybody who's left."""
    answer, waiting = [-1] * len(nums), []
    for i, x in enumerate(nums):
        while waiting and nums[waiting[-1]] < x:
            answer[waiting.pop()] = x
        waiting.append(i)
    for i in waiting:
        if nums[i] < max(nums):
            answer[i] = max(nums)
    return answer


def by_value(nums):
    """First attempt 2: values on the stack, and a table from each value to its answer."""
    larger, waiting = {}, []
    for x in nums + nums:
        while waiting and waiting[-1] < x:
            larger.setdefault(waiting.pop(), x)
        waiting.append(x)
    return [larger.get(x, -1) for x in nums]


def trace(nums):
    events = []
    st = dict(answer=[], waiting=[], step=None, i=None)

    def rec(kind, **kw):
        events.append({**st, 'answer': list(st['answer']), 'waiting': list(st['waiting']), 'kind': kind, **kw})

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def nextGreaterElements(self, nums: list[int]) -> list[int]:
            n = len(nums)
            answer = [-1] * n
            waiting = []
            st.update(answer=answer, waiting=waiting)            # display only
            rec('start')

            for step in range(2 * n):
                if step == n:                                    # display only
                    st['i'] = None                               # display only
                    rec('lap')
                i = step % n
                st.update(step=step, i=i)                        # display only
                rec('look')
                before = len(waiting)                            # display only
                while waiting and nums[waiting[-1]] < nums[i]:
                    j = waiting[-1]                              # display only
                    answer[waiting.pop()] = nums[i]
                    rec('answer', j=j)
                if step < n:
                    waiting.append(i)
                    rec('wait')
                elif len(waiting) == before or waiting[-1] == i:  # display only
                    rec('none')
            st['i'] = None                                       # display only
            try:                                                 # so the last step is tied to the return line
                return answer
            finally:
                rec('done')

    assert Solution().nextGreaterElements(list(nums)) == by_walking(nums)
    return events


def words(e, nums, note):
    kind, i, line = e['kind'], e['i'], e['waiting']
    if kind == 'start':
        return "Each number looks for the first larger one ahead. After the last number comes the first one again.", note or "Those who don't have an answer yet will wait on a stack.", KEY
    if kind == 'lap':
        n = len(line)
        left = f"{n} number{'s are' if n > 1 else ' is'} still waiting"
        return f"That's the end of the first lap, and {left}. So we walk around once more.", note or "Nobody new joins now. This lap is only for those who are left.", KEY
    if kind == 'done':
        return f"Two laps are done. The answer is {', '.join(map(str, e['answer']))}.", note or "Those who are still on the stack keep the minus 1 they started with.", END
    x = nums[i]
    if kind == 'look':
        if not line:
            return f"We start at position 0, with {x}. Nobody is waiting yet.", note, 1.2
        return f"We come to the {x} at position {i}. On top of the stack is a {nums[line[-1]]}.", note, 1.0
    if kind == 'answer':
        return f"{x} is larger, so it's the answer for the {nums[e['j']]} at position {e['j']}, which leaves the stack.", note, KEY if note else 1.6
    if kind == 'wait':
        rest = line[:-1]
        why = '' if not rest else f"The {nums[rest[-1]]} on the stack is {'equal' if nums[rest[-1]] == x else 'larger'}, so it goes on waiting. "
        return f"{why}The {x} joins the stack{' and waits, too' if rest else ', and waits for a larger one'}.", note, KEY if note else STEP
    top = nums[line[-1]]
    same = line[-1] == i
    return (f"The {top} meets itself, and it isn't larger than itself. So nothing happens." if same
            else f"This {x} is equal to the one on the stack, and equal isn't larger." if x == top
            else f"{x} isn't larger than the {top}, so nobody gets an answer here."), note, KEY if note else 1.2


def build(nums, subtitle, notes=None):
    n = len(nums)
    sc = Scene('#503 Next Greater Element II: two laps around', subtitle, height=560, side_width=250)
    notes = notes or {}
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'waiting'), (style('good')[1], 'just answered')]
    for e in trace(nums):
        kind, i, step = e['kind'], e['i'], e['step']
        note = notes.get((kind, step, e.get('j'))) if kind == 'answer' else notes.get(kind) or notes.get((kind, step))
        cells = {j: 'window' for j in e['waiting']}
        marks = {j: 'plain' if v != -1 else 'muted' for j, v in enumerate(e['answer'])}
        if i is not None:
            cells[i] = 'active'
        if kind == 'answer':
            cells[e['j']] = marks[e['j']] = 'good'
        if kind == 'done':
            marks = {j: 'good' for j in range(n)}
        lap = 1 if step is None or (step < n and kind != 'lap') else 2
        cap, sub, hold = words(e, nums, note or '')
        items = [(f'{nums[j]} at {j}', 'active' if j == i and kind == 'wait' else 'window') for j in e['waiting']]
        sc.frame([ArrayView(nums, cells, {'here': i} if i is not None else {}, title='nums  ', cell=66),
                  ArrayView(e['answer'], marks, title='answer', cell=66)], cap, sub, hold, legend=legend,
                 side=StackView(items, 'Waiting', note='newest on top', empty='(nobody)'), counters={'lap': lap})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_walking(nums) == largest_for_the_rest(nums) == by_value(nums) == want
    assert by_walking(HARD_LARGEST) == [6, 9, -1, 6, 4] and largest_for_the_rest(HARD_LARGEST) == [6, 9, -1, 9, 9]
    assert by_walking(HARD_VALUES) == [8, -1, 3, 5, 5] and by_value(HARD_VALUES) == [8, -1, 3, 5, 3]
    return [
        (build(HARD_LARGEST, 'Hard example: nums = [4,6,9,5,3]. The first larger one, not the largest. Answer: [6,9,-1,6,4].', NOTES_LARGEST),
         "Walk one lap, and give the largest number to everybody who's left. That passes both of LeetCode's examples. Here, the 5 and the 3 meet smaller "
         "numbers first, which are already large enough. You'd return 6, 9, -1, 9, 9. The right answer is 6, 9, -1, 6, 4."),
        (build(HARD_VALUES, 'Hard example: nums = [5,8,1,3,1]. The 1 is there twice. Answer: [8,-1,3,5,5].', NOTES_VALUES),
         "Put values on the stack, and store the answers in a table by value. That passes both of LeetCode's examples. Here, the two 1s have different "
         "answers. You'd return 3 for both. The right answer is 3 for the first one, and 5 for the second."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: nums = [1,2,3,4,3], and after the last 3 comes the 1 again', NOTES_MAIN)
    finish(sc, 503, "Watch the 3 at the end. It's still waiting after the first lap, and gets its answer in the second.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
