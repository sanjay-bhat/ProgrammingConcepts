#!/usr/bin/env python3
"""#1191 K-Concatenation Maximum Sum: two copies show every border, and the copies in between only add their total.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MOD = 10**9 + 7
MAIN = ([1, -2, 1], 5)                                           # LeetCode example 2
SAMPLES = [(([1, 2], 3), 9), (MAIN, 2), (([-1, -2], 7), 0)]

# Hard examples (interactive page only). The first attempts pass all three of LeetCode's examples.
# Notes are keyed by the kind of step, or by (kind, position), and hold the frame.
# 1) A positive total: taking all of the copies, from the first number to the last.
HARD_ALL = ([4, -5, 4], 3)
NOTES_ALL = {
    'start': "The total is above 0, so every copy pays off. Does that mean that we take all 9 numbers?",
    ('step', 3): "Across the border, 4 and 4 stand next to each other. Within one copy, you'd never see that.",
    'extra': "A copy in the middle has to be taken as a whole, with the minus 5. It still adds 3.",
    'done': "All 9 numbers make only 9. It's better to leave out the first two and the last two.",
}
# 2) Forgetting that k can be 1.
HARD_ONE = ([4, -1, -6, 5], 1)
NOTES_ONE = {
    'start': "There's only one copy here. None of LeetCode's examples has that.",
    'single': "With two copies, 5 and 4 would meet at the border and make 9. But there's no second copy.",
    'done': "Skip the check for k = 1, and you'd get 9 from the two copies, or 7 if you subtract a total for the copy that's missing.",
}


def by_repeating(arr, k):
    """The slow, certain answer: build the long array and try every piece. Returns (sum, start, end)."""
    long = arr * k
    best = (0, 0, 0)
    for i in range(len(long)):
        total = 0
        for j in range(i, len(long)):
            total += long[j]
            if total > best[0]:
                best = total, i, j + 1
    return best


def best_sum(arr):
    now = best = 0
    for x in arr:
        now = max(now + x, 0)
        best = max(best, now)
    return best


def take_all(arr, k):
    """First attempt: a positive total means that everything is taken."""
    return k * sum(arr) if sum(arr) > 0 else best_sum(arr * min(k, 2))


def no_check(arr, k, minus=False):
    """First attempt: always two copies, also for k = 1."""
    extra = (k - 2 if minus else max(k - 2, 0)) * sum(arr)
    return best_sum(arr * 2) + (extra if sum(arr) > 0 else 0)


def trace(arr, k):
    events = []
    want = by_repeating(arr, k)[0] % MOD
    st = dict(cur=None, best=None, piece=None, top=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        MOD = 10**9 + 7

        def kConcatenationMaxSum(self, arr, k):
            total = sum(arr)
            rec('start', total=total)

            def kadane(reps):
                max_sum = cur = 0
                st.update(cur=0, best=0, piece=(0, 0), top=(0, 0))      # display only
                at = 0                                          # display only
                for _ in range(reps):
                    for x in arr:
                        was = cur                               # display only
                        cur = max(cur + x, 0)
                        a = st['piece'][0] if was else at       # display only
                        st.update(cur=cur, piece=(a, at + 1) if cur else (at + 1, at + 1))      # display only
                        old = max_sum                           # display only
                        max_sum = max(max_sum, cur)
                        if max_sum > old:                       # display only
                            st.update(best=max_sum, top=st['piece'])
                        rec('step', total=total, at=at, x=x, was=was, better=max_sum > old, reps=reps)
                        at += 1                                 # display only
                return max_sum

            if k == 1:
                ans = kadane(1) % self.MOD
                rec('single', total=total)
                rec('done', total=total, extra=0, ans=ans)
                return ans

            double_max = kadane(2)
            rec('double', total=total)
            extra = max(k - 2, 0) * total if total > 0 else 0
            rec('extra', total=total, extra=extra)

            try:                                                # so the step is tied to the return line
                return (double_max + extra) % self.MOD
            finally:
                rec('done', total=total, extra=extra, ans=(double_max + extra) % self.MOD)

    assert Solution().kConcatenationMaxSum(arr, k) == want
    return events


def words(e, arr, k):
    kind, n = e['kind'], len(arr)
    if kind == 'start':
        return (f"One copy adds up to {e['total']}. " + ("And one copy is all we have." if k == 1 else f"There are {k} copies, one after the other."),
                "We only walk through two of them. That's enough to see everything that can happen at a border." if k > 1 else '', KEY)
    if kind == 'step':
        x, i = e['x'], e['at']
        cross = i == n
        if e['cur'] == 0:
            return (f"Add {x} to {e['was']}: that isn't above 0. So drop everything, and start again with an empty piece.", '', 1.8)
        lead = 'The second copy starts. ' if cross else ''
        return (f"{lead}Add {x}: the piece that ends here has a sum of {e['cur']}." + (" That's the best so far." if e['better'] else ''),
                "The piece goes on across the border between the copies." if cross and e['was'] else '', KEY if cross and e['was'] else 1.5)
    if kind == 'double':
        return f"With two copies, the best piece has a sum of {e['best']}.", '' if e['top'][1] <= n or e['top'][0] >= n else 'It lies across the border: the end of one copy, and the start of the next.', STEP
    if kind == 'single':
        return f"With a single copy, that's all there is. The best piece has a sum of {e['best']}.", '', STEP
    if kind == 'extra':
        m = k - 2
        if e['total'] > 0:
            return f"Now put the other {'copy' if m == 1 else f'{m} copies'} in between. {f"It adds the total, {e['total']}." if m == 1 else f"Each one adds the total, {e['total']}. That's {e['extra']} more."}", '', KEY
        return (f"There are {m} more copies. But the total of a copy is {e['total']}, so taking them in brings nothing.",
                "A piece that runs through a whole copy can't gain anything from it.", KEY)
    tail = f": {e['best']} + {e['extra']}" if e['extra'] else ''
    _, a, b = by_repeating(arr, k)
    where = f"The best piece runs from copy {a // n + 1} into copy {(b - 1) // n + 1}." if a // n < (b - 1) // n else ''
    return f"The answer is {e['ans']}{tail}.", where, END


def build(run, subtitle, notes=None):
    arr, k = run
    n = len(arr)
    sc = Scene('#1191 K-Concatenation Maximum Sum', subtitle, side_width=230)
    legend = [(style('window')[1], 'the piece that ends here'), (style('good')[1], 'the best piece')]
    for e in trace(arr, k):
        kind = e['kind']
        copies = 1 if k == 1 else 2
        values, looks, pointers = arr * copies, {}, {}
        title, cuts = 'Two copies are enough' if copies == 2 else 'The only copy', [n] if copies == 2 else []
        if kind == 'step':
            looks = {j: 'window' for j in range(*e['piece'])}
            looks[e['at']] = 'active' if e['cur'] else 'bad'
            if e['better']:
                looks = {j: 'good' for j in range(*e['top'])}
            pointers = {'x': e['at']}
        elif kind in ('double', 'single', 'extra'):
            looks = {j: 'good' for j in range(*e['top'])}
        elif kind == 'done':
            total, a, b = by_repeating(arr, k)
            assert total == e['ans']
            values, cuts, title = arr * k, [n * j for j in range(1, k)], f"All {k} copies, and the best piece" if k > 1 else 'The best piece'
            looks = {j: 'good' for j in range(a, b)}
        cap, sub, hold = words(e, arr, k)
        note = (notes or {}).get((kind, e['at']) if kind == 'step' else kind)
        if note:
            sub, hold = note, max(hold, KEY)
        rows = [('total', str(e['total']))]
        if e['cur'] is not None:
            rows += [('cur', str(e['cur'])), ('max_sum', str(e['best']), 'good')]
        if 'extra' in e and k > 1:
            rows.append(('extra', str(e['extra']), *(['good'] if e['extra'] else [])))
        if kind == 'done':
            rows.append(('answer', str(e['ans']), 'good'))
        sc.frame([TextView([], title=title), ArrayView(values, looks, pointers, cuts=cuts, cell=None if len(values) > 9 else 58)], cap, sub, hold, legend=legend,
                 side=MapView(rows, 'Numbers', headers=('name', 'value')))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for x, want in SAMPLES:                                     # the first attempts pass LeetCode's examples
        assert by_repeating(*x)[0] == take_all(*x) == no_check(*x) == no_check(*x, minus=True) == want
    assert by_repeating(*HARD_ALL)[0] == 11 and take_all(*HARD_ALL) == 9
    assert by_repeating(*HARD_ONE)[0] == 5 and no_check(*HARD_ONE) == 9 and no_check(*HARD_ONE, minus=True) == 7
    return [
        (build(HARD_ALL, 'Hard example: arr = [4,-5,4], k = 3. The total is positive, but the ends hurt. Answer: 11.', NOTES_ALL),
         "If the total of a copy is positive, take all the copies, and return k times the total. That passes all three of LeetCode's examples. Here it gives 9. "
         "But nobody makes you start with the first number. Start with the last 4 of the first copy and stop after the first 4 of the last one, and you get 11."),
        (build(HARD_ONE, 'Hard example: arr = [4,-1,-6,5], k = 1. There is no second copy. Answer: 5.', NOTES_ONE),
         "Always walk through two copies. That passes all three examples, because k is at least 3 in all of them. With k = 1, there's no border, "
         "but your code would still join the 5 and the 4 and return 9. The right answer is 5."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: arr = [1,-2,1], k = 5')
    finish(sc, 1191, "Watch the start of the second copy: the 1 at the end of one copy and the 1 at the start of the next belong together.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
