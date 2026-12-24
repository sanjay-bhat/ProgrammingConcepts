#!/usr/bin/env python3
"""#1186 Maximum Subarray Sum with One Deletion: two running sums, one with everything and one with a gap.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [1, -2, 0, 3]                                             # LeetCode example 1
SAMPLES = [(MAIN, 4), ([1, -2, -2, 3], 3), ([-1, -1, -1, -1], -1)]

# Hard examples (interactive page only). The first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind, index), or by the kind, and hold the frame.
# 1) Deleting the smallest number of the whole array.
HARD_SMALLEST = [4, -3, 6, -9, 1]
NOTES_SMALLEST = {
    'start': "The smallest number is minus 9. Should we delete that one?",
    ('gone', 1): "Minus 3 isn't the smallest number here. But it stands between 4 and 6, so it's the one that hurts.",
    ('best', 2): "4 and 6 without the minus 3 make 10.",
    ('gone', 3): "Leave out the minus 9, and you get 7 so far. It's the smallest number, but it was easy to stay away from it anyway.",
    'done': "Delete the smallest number first, and you'd get 8.",
}
# 2) Always deleting something.
HARD_NONE = [-4, 3, 5, 2, -6]
NOTES_NONE = {
    'start': "All the good numbers are next to each other. Is there anything that we'd want to delete?",
    ('best', 3): "Both rows have 10. In the second one, only the minus 4 in front is gone, and nobody wanted that anyway.",
    'done': "Always delete one, and take the best parts on both sides. Then you'd get 5.",
}


def by_trying(arr):
    """The slow, certain answer: every subarray, whole and without its smallest number."""
    best = max(arr)
    for i in range(len(arr)):
        for j in range(i + 2, len(arr) + 1):
            part = arr[i:j]
            best = max(best, sum(part), sum(part) - min(part))
    return best


def best_sum(arr):
    now = best = arr[0]
    for x in arr[1:]:
        now = max(now + x, x)
        best = max(best, now)
    return best


def without_smallest(arr):
    """First attempt: delete the smallest number of all, if that helps."""
    i = arr.index(min(arr))
    rest = arr[:i] + arr[i + 1:]
    return max([best_sum(arr)] + ([best_sum(rest)] if rest else []))


def always_delete(arr):
    """First attempt: for each deleted number, the best sum that ends before it plus the best one that starts after it."""
    n = len(arr)
    left, right = arr[:], arr[:]
    for i in range(1, n):
        left[i] = max(arr[i], left[i - 1] + arr[i])
        right[n - 1 - i] = max(arr[n - 1 - i], right[n - i] + arr[n - 1 - i])
    return max([left[i - 1] + right[i + 1] for i in range(1, n - 1)] + [max(arr)])


def trace(arr):
    events = []
    want = by_trying(arr)
    st = dict(keep=[], gone=[], part=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, keep=list(st['keep']), gone=list(st['gone']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def maximumSum(self, arr):
            no_delete = arr[0]
            one_delete = 0
            result = arr[0]
            st.update(keep=[no_delete], gone=[one_delete])      # display only
            keep, gone, top = [0], [], [0]                      # display only: the indices behind each number
            rec('start', i=0, result=result, part=top, out=None)

            for i in range(1, len(arr)):
                a, b = one_delete + arr[i], no_delete           # display only
                one_delete = max(one_delete + arr[i], no_delete)
                gone = gone + [i] if a >= b else keep           # display only
                st['gone'].append(one_delete)                   # display only
                rec('gone', i=i, a=a, b=b, result=result, part=gone)
                a, b = no_delete + arr[i], arr[i]               # display only
                no_delete = max(no_delete + arr[i], arr[i])
                keep = keep + [i] if a > b else [i]             # display only
                st['keep'].append(no_delete)                    # display only
                rec('keep', i=i, a=a, b=b, result=result, part=keep)

                old = result                                    # display only
                result = max(result, no_delete, one_delete)
                if result > old:                                # display only
                    top = gone if one_delete == result else keep
                    if no_delete == result:
                        top = keep
                    assert sum(arr[j] for j in top) == result
                rec('best', i=i, old=old, result=result, part=top)
            try:                                                # so the step is tied to the return line
                return result
            finally:
                rec('done', i=len(arr) - 1, result=result, part=top)

    assert Solution().maximumSum(arr) == want
    return events


def words(e, arr):
    k, i = e['kind'], e['i']
    x = arr[i]
    if k == 'start':
        return (f"Two sums that end at index 0. With everything kept, it's {x}.",
                "The second row has one number left out. There's nothing to leave out yet, so it starts at 0.", KEY)
    if k == 'done':
        nums = [str(arr[j]) for j in e['part']]
        hole = [arr[j] for j in range(e['part'][0], e['part'][-1] + 1) if j not in e['part']]
        return (f"The largest sum is {e['result']}: {' + '.join(nums) if len(nums) > 1 else nums[0]}." + (f" The {hole[0]} is deleted." if hole else ' Nothing is deleted.'), '', END)
    if k == 'gone':
        return (f"One gone: leave out {x} itself, and keep {e['b']} from above. Or add it to the old gap sum: {e['a']}.",
                f"{max(e['a'], e['b'])} is larger, so {'the gap is here now' if e['b'] > e['a'] else 'the gap stays further back'}." if e['a'] != e['b'] else "Both are the same.", KEY if e['b'] > e['a'] else 1.9)
    if k == 'keep':
        return (f"Everything kept. Go on with the old sum: {e['a']}. Or start again at {x}. We take {max(e['a'], e['b'])}.",
                '' if e['a'] > e['b'] else "What came before only drags the sum down, so forget it.", 1.8)
    if e['result'] > e['old']:
        return f"{e['result']} is the best sum so far.", '', 1.6
    return f"Neither of the two beats {e['result']}, so the best sum stays.", '', 1.2


def build(arr, subtitle, notes=None):
    n = len(arr)
    sc = Scene('#1186 Maximum Subarray Sum with One Deletion', subtitle, side_width=230)
    legend = [(style('good')[1], 'in the sum'), (REJECT, 'left out'), (ACTIVE, 'new sum')]
    for e in trace(arr):
        k, i, part = e['kind'], e['i'], e['part']
        cells = {j: 'good' for j in part}
        cells.update({j: 'bad' for j in range(part[0], part[-1] + 1) if j not in part})
        if k == 'gone' and i not in part:
            cells[i] = 'bad'                                    # the newest number is the gap
        rows = [e['keep'] + [None] * (n - len(e['keep'])), e['gone'] + [None] * (n - len(e['gone']))]
        looks, links = {}, []
        if k == 'gone':
            looks[1, i] = 'active'
            links = [dict(src=(1, i - 1), dst=(1, i), cross=e['a'] < e['b']), dict(src=(0, i - 1), dst=(1, i), cross=e['b'] < e['a'])]
        if k == 'keep':
            looks[0, i] = 'active'
            links = [dict(src=(0, i - 1), dst=(0, i), cross=e['a'] <= e['b'])]
        if k == 'best' and e['result'] > e['old']:
            looks[0 if e['keep'][-1] == e['result'] else 1, i] = 'good'
        if k == 'done':
            r, c = next((r, c) for r in (0, 1) for c in range(n) if rows[r][c] == e['result'] and (r or c or n == 1 or rows[0][0] == e['result']))
            looks[r, c] = 'good'
        cap, sub, hold = words(e, arr)
        note = (notes or {}).get(k if k in ('start', 'done') else (k, i))
        if note:
            sub, hold = note, max(hold, KEY)
        side = MapView([('no_delete', str(e['keep'][-1])), ('one_delete', str(e['gone'][-1])), ('result', str(e['result']), 'good')], 'Three numbers', headers=('name', 'value'))
        sc.frame([ArrayView(arr, cells, {'i': i} if k not in ('done',) else {}, title='arr', cell=58),
                  DPTableView(rows, row_labels=['all kept', 'one gone'], col_labels=[f'to {c}' for c in range(n)], styles=looks, links=links, gap=30,
                              title='Best sum that ends at each index')], cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for a, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert by_trying(a) == without_smallest(a) == always_delete(a) == want
    assert by_trying(HARD_SMALLEST) == 10 and without_smallest(HARD_SMALLEST) == 8
    assert by_trying(HARD_NONE) == 10 and always_delete(HARD_NONE) == 5
    return [
        (build(HARD_SMALLEST, 'Hard example: arr = [4,-3,6,-9,1]. The smallest number is not the one to delete. Answer: 10.', NOTES_SMALLEST),
         "Delete the smallest number of the array, and look for the best subarray in what's left. That passes all three of LeetCode's examples. Here the smallest number is minus 9, "
         "but it's at the edge of the good part. Without it you'd get 8. The minus 3 stands in the way, and without that one, you get 10."),
        (build(HARD_NONE, 'Hard example: arr = [-4,3,5,2,-6]. The best thing is to delete nothing. Answer: 10.', NOTES_NONE),
         "For each number, delete it, and add up the best sums on its left and on its right. All three examples come out right. But it says 'at most one'. "
         "Here 3, 5 and 2 are next to each other, and every deletion only costs you something. You'd return 5 and not 10."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: arr = [1,-2,0,3]')
    finish(sc, 1186, "Watch the second row at index 1: its number comes straight from the row above, because the minus 2 is simply left out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
