#!/usr/bin/env python3
"""#1031 Maximum Sum of Two Non-Overlapping Subarrays: move the right window, remember the best left one.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ([0, 6, 5, 2, 2, 5, 1, 9, 4], 1, 2)                       # LeetCode example 1
SAMPLES = [(*MAIN, 20), ([3, 8, 1, 3, 2, 1, 8, 9, 0], 3, 2, 29), ([2, 1, 5, 6, 0, 9, 5, 0, 3, 8], 4, 3, 31)]
NOTES_MAIN = {('sum', 2, 8): "The best left window was found four steps ago. It was enough to remember its sum."}

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (step, order, i), (step, order) or 'done', and hold the frame.
# 1) Trying only one order, with secondLen on the left.
HARD_ORDER = ([8, 0, 1, 5, 6], 1, 2)
NOTES_ORDER = {
    ('order', 1): "The 8 at the very beginning is the best single value. It can only be used if the single window is on the left.",
    ('sum', 1, 5): "8 on the left, and 5 and 6 on the right. That's hard to beat.",
    ('order', 2): "This is the only order that some solutions try. Watch how far it gets.",
    'done': "With the window of length 2 on the left only, you'd answer 14. The first order found 19.",
}
# 2) Taking the best window of firstLen first, and the best of what's left afterwards.
HARD_BEST = ([2, 7, 8, 7, 1, 2, 0], 1, 2)
NOTES_BEST = {
    ('order', 1): "The best single value is the 8. If you take it first, the two 7s are cut off from each other.",
    ('sum', 1, 4): "The 7 alone, and the pair 8 and 7. The 8 is worth more in the pair.",
    ('sum', 2, 4): "The same total with the windows the other way round: the pair 7 and 8, and the other 7.",
    'done': "Take the 8 first, and the best pair that's left is 2 and 7. You'd answer 17.",
}


def by_trying(nums, x, y):
    """The slow, certain answer: every pair of windows that don't overlap."""
    n = len(nums)
    return max(sum(nums[i:i+x]) + sum(nums[j:j+y]) for i in range(n - x + 1) for j in range(n - y + 1)
               if i + x <= j or j + y <= i)


def one_order(nums, x, y):
    """First attempt 1: secondLen on the left, firstLen on the right, and nothing else."""
    n = len(nums)
    return max(sum(nums[j:j+y]) + sum(nums[i:i+x]) for i in range(n - x + 1) for j in range(n - y + 1) if j + y <= i)


def best_first(nums, x, y):
    """First attempt 2: the best window of firstLen, then the best one of secondLen in what's left."""
    n = len(nums)
    i = max(range(n - x + 1), key=lambda i: sum(nums[i:i+x]))
    return sum(nums[i:i+x]) + max(sum(nums[j:j+y]) for j in range(n - y + 1) if i + x <= j or j + y <= i)


def trace(nums, firstLen, secondLen):
    events = []
    st = {'order': 0, 'left': None, 'pair': None, 'results': []}

    def rec(kind, **kw):
        events.append(dict(kind=kind, order=st['order'], left=st['left'], pair=st['pair'], results=[tuple(r) for r in st['results']], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maxSumTwoNoOverlap(self, nums, firstLen, secondLen):
            n = len(nums)
            prefix = [0] * (n + 1)
            for i in range(n):
                prefix[i + 1] = prefix[i] + nums[i]
            rec('prefix', prefix=prefix[:])

            def max_with(a, b):
                result = max_a = 0
                st.update(order=st['order'] + 1, left=None, pair=None)
                st['results'].append([a, 0])
                rec('order', a=a, b=b)
                for i in range(a + b, n + 1):
                    old = max_a
                    new = prefix[i - b] - prefix[i - b - a]
                    max_a = max(max_a, prefix[i - b] - prefix[i - b - a])
                    if max_a > old or st['left'] is None:
                        st['left'] = (i - b - a, i - b)
                        rec('left', a=a, b=b, i=i, max_a=max_a, result=result)
                    was = result
                    result = max(result, max_a + prefix[i] - prefix[i - b])
                    if result > was:
                        st['pair'] = (st['left'], (i - b, i))
                        st['results'][-1][1] = result
                    rec('sum', a=a, b=b, i=i, max_a=max_a, result=result, right=prefix[i] - prefix[i - b], better=result > was, new=new)
                if st['order'] == 2:
                    rec('done', answer=max(r for _, r in st['results']))
                return result

            return max(max_with(firstLen, secondLen), max_with(secondLen, firstLen))

    assert Solution().maxSumTwoNoOverlap(nums, firstLen, secondLen) == by_trying(nums, firstLen, secondLen) == events[-1]['answer']
    return events


def words(e, nums, note):
    k = e['kind']
    if k == 'prefix':
        return ("First, write down the running totals. Each one is the sum of all values before that place.",
                "Then the sum of any window is one subtraction: the total at its end minus the total at its start.", STEP * 1.6)
    if k == 'order':
        first = e['order'] == 1
        return (f"{'First' if first else 'Now the other'} order: the window of length {e['a']} is on the left, the one of length {e['b']} on the right.",
                note or ("Move the right window along, and remember the best left one." if first else "The names first and second say nothing about the order, so this has to be tried too."), KEY)
    if k == 'left':
        return (f"A new place for the left window, right before the other one. Its sum is {e['max_a']}, the best so far.", note, KEY if note else 1.3)
    if k == 'sum':
        cap = f"The right window has {e['right']}. With the best left one, {e['max_a']}, that's {e['max_a'] + e['right']}."
        sub = '' if e['better'] else f"The best for this order stays {e['result']}."
        return cap, note or sub, KEY if note else 1.4 if e['better'] else 0.9
    r = e['results']
    return (f"Both orders are done: {r[0][1]} and {r[1][1]}. The answer is {e['answer']}.",
            note or "Each order took one pass, and no pair of windows was missed.", END)


def build(data, subtitle, notes=None):
    nums, x, y = data
    sc = Scene('#1031 Two windows without overlap: remember the best left one', subtitle, side_width=250)
    legend = [(style('good')[1], 'best left window'), (ACTIVE, 'right window')]
    notes, pairs = notes or {}, {}
    for e in trace(nums, x, y):
        k = e['kind']
        note = next((notes[q] for q in (k, (k, e['order']), (k, e['order'], e.get('i'))) if q in notes), '')
        styles, counters = {}, {}
        left, right = e['left'], (e['i'] - e['b'], e['i']) if 'i' in e else None
        if k == 'done':
            left, right = pairs[1 if e['results'][0][1] == e['answer'] else 2]
        if left:
            styles.update({q: 'good' for q in range(*left)})
        if right:
            styles.update({q: 'active' for q in range(*right)})
        arr = ArrayView(nums, styles=styles, title='nums', cell=52)
        if k == 'prefix':
            main = [arr, ArrayView(e['prefix'], title='totals', cell=46, styles={q: 'window' for q in range(len(e['prefix']))})]
        else:
            main = [arr]
            if left and right:
                show = lambda w: ' + '.join(map(str, nums[w[0]:w[1]])) + (f' = {sum(nums[w[0]:w[1]])}' if w[1] - w[0] > 1 else '')
                main.append(TextView([(f'left:  {show(left)}', 'good'), (f'right: {show(right)}', 'active')], size=17))
        if k == 'sum' and e['better']:
            pairs[e['order']] = e['pair']
        rows = [(f'length {a}', f'{r}', 'good' if k == 'done' and r == e['answer'] else None) for a, r in e['results']]
        if 'max_a' in e:
            counters = {'best left': e['max_a'], 'result': e['result']}
        if k == 'done':
            counters = {'answer': e['answer']}
        cap, sub, hold = words(e, nums, note)
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Best of each order', headers=('on the left', 'best sum'), empty='(none yet)'),
                 counters=counters, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for nums, x, y, want in SAMPLES:                            # both first attempts pass LeetCode's examples
        assert one_order(nums, x, y) == best_first(nums, x, y) == by_trying(nums, x, y) == want
    assert by_trying(*HARD_ORDER) == 19 and one_order(*HARD_ORDER) == 14
    assert by_trying(*HARD_BEST) == 22 and best_first(*HARD_BEST) == 17
    return [
        (build(HARD_ORDER, f'Hard example: nums = {HARD_ORDER[0]}, lengths 1 and 2. Only one of the two orders works. Answer: 19.', NOTES_ORDER),
         "Put only the second length on the left, and all three of LeetCode's examples come out right. Here, the best single value is the 8 at the "
         "beginning, and nothing fits to its left. You'd answer 14. The other order finds 19."),
        (build(HARD_BEST, f'Hard example: nums = {HARD_BEST[0]}, lengths 1 and 2. The best value sits in the best pair. Answer: 22.', NOTES_BEST),
         "Take the best window of the first length, and then the best one in what's left. That passes all three examples too. Here, it takes the 8 and "
         "cuts the best pair in two, and you'd answer 17. The answer is 22."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'nums = {MAIN[0]}, firstLen = {MAIN[1]}, secondLen = {MAIN[2]}', NOTES_MAIN)
    finish(sc, 1031, "Watch the best left window: it stays on 6 and 5 while the right one moves on, until the 9 comes along.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
