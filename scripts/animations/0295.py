#!/usr/bin/env python3
"""#295 Find Median from Data Stream: lower half in a max-heap, upper half in a
min-heap. Each number passes through the lower heap, its top crosses over, and
one number moves back if the upper heap got bigger.

The trace comes from running the notebook's Python MedianFinder with a recorder
added; the algorithm lines are unchanged. The calls are LeetCode's example.
"""
import heapq
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

OPS = [('addNum', 1), ('addNum', 2), ('findMedian', None), ('addNum', 3), ('findMedian', None)]   # LeetCode

# Hard examples (interactive page only). Notes are keyed by (kind, number) for adds,
# ('median', how many numbers so far) or 'start' / 'done', and replace that frame's second
# caption line, or both lines if it's a pair (held as a KEY moment).
# 1) A falling stream. Putting each number in the half it belongs to and only moving items
#    out of the upper heap passes LeetCode's sample, but here everything piles up in the
#    lower heap and the median stays at 8. Answers: 6.5, 5, 3.5.
HARD1 = [('addNum', 8), ('addNum', 5), ('findMedian', None), ('addNum', 2), ('findMedian', None),
         ('addNum', 1), ('findMedian', None)]
HARD1_NOTES = {
    'start': ("Lower half: a max-heap. Upper half: a min-heap. Their tops are the two middle numbers.",
              "The numbers will keep falling this time, so every new one belongs in the lower half."),
    ('cross', 5): "5 belongs in the lower half, but 8 has to leave it. Without this step both would stay in the lower heap.",
    ('median', 2): "Had nothing moved 8 out of the lower heap, its top would still be 8, and that would be the answer.",
    ('back', 2): "5 went up and came straight back. That's how the lower heap keeps its one extra number.",
    ('median', 4): "Two on each side, even though every number that arrived was smaller than all the ones before it.",
    'done': "Moving numbers only out of the upper heap would have answered 8 all three times.",
}
# 2) Numbers jump around, with negatives and a repeat. Keeping the numbers in arrival order
#    and reading the middle one passes LeetCode's sample, which arrives sorted, but answers
#    -7 after three numbers here. Answers: 4, 4, 4.
HARD2 = [('addNum', 4), ('addNum', -7), ('addNum', 4), ('findMedian', None), ('addNum', 10), ('findMedian', None),
         ('addNum', -3), ('findMedian', None)]
HARD2_NOTES = {
    'start': ("Lower half: a max-heap. Upper half: a min-heap. Their tops are the two middle numbers.",
              "These numbers arrive out of order, and one of them arrives twice."),
    ('median', 3): "In arrival order the middle number is -7. In sorted order it's 4.",
    ('median', 4): "The two 4s sit on opposite sides of the split. Equal numbers are allowed on both sides.",
    ('cross', -3): "-3 stays in the lower half, and a 4 crosses instead. The new number isn't always the one that moves.",
    'done': "The heaps never sort everything. They only keep the two middle numbers on top.",
}


class Row(View):
    """Two heaps side by side, each with a caption above it."""

    def __init__(self, left, right, titles):
        self.left, self.right, self.titles = left, right, titles

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = (x0 + x1) / 2
        for (a, b), v, t in (((x0, mid - 14), self.left, self.titles[0]), ((mid + 14, x1), self.right, self.titles[1])):
            p.text((a, y0 + 8), t, 'bold', 15)
            v.draw(p, (a + 30, y0 + 34, min(b - 10, a + 30 + 160), min(y1, y0 + 200)))
        self.used = 230


def trace(ops):
    events, log = [], []
    st = {'m': None}

    def rec(kind, **kw):
        m = st['m']
        events.append(dict(kind=kind, small=[-v for v in m.small], large=list(m.large), log=list(log), **kw))

    def answered(med):                 # recorder only
        log.append(('findMedian()', str(med), 'good'))
        rec('median', med=med)

    # ---- the notebook's solution, with rec() calls added ----
    class MedianFinder:
        def __init__(self):
            self.small = []  # max-heap (negated)
            self.large = []  # min-heap

        def addNum(self, num: int) -> None:
            heapq.heappush(self.small, -num)
            rec('into_small', num=num)
            heapq.heappush(self.large, -heapq.heappop(self.small))
            rec('cross', num=num)
            if len(self.large) > len(self.small):
                heapq.heappush(self.small, -heapq.heappop(self.large))
                rec('back', num=num)
            else:
                rec('balanced', num=num)

        def findMedian(self) -> float:
            if len(self.small) > len(self.large):
                try:
                    return -self.small[0]
                finally:
                    answered(-self.small[0])
            try:
                return (-self.small[0] + self.large[0]) / 2.0
            finally:
                answered((-self.small[0] + self.large[0]) / 2.0)

    st['m'] = MedianFinder()
    rec('start')
    for op, arg in ops:
        if op == 'addNum':
            st['m'].addNum(arg)
            log.append((f'addNum({arg})', 'null'))
        else:
            st['m'].findMedian()
    rec('done')
    return events


def words(e, seen, notes=None):
    cap, sub, hold = _words(e)
    if notes is None:
        return cap, sub, hold
    k, s, l = e['kind'], e['small'], e['large']
    if k == 'into_small':
        seen['top'] = max(s)
    if k == 'cross':
        cap = f"Move the lower heap's top, {seen['top']}, across. It's the biggest number in the lower half."
        sub = "So everything left behind is still at most as big as everything above."
    if k == 'median' and len(s) == len(l):
        cap = f"findMedian(): even count, so average the two tops, {max(s)} and {min(l)}: {e['med']}."
    if k == 'done':
        meds = [row[1] for row in e['log'] if row[0].startswith('find')]
        cap = f"Done. The medians were {', '.join(meds[:-1])} and {meds[-1]}."
    if sub in seen:                                        # explained once is enough
        sub = ""
    seen[sub] = True
    hold = END if k == 'done' else STEP
    note = notes.get((k, e['num']) if 'num' in e else (('median', len(s) + len(l)) if k == 'median' else k))
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k == 'done' else KEY
    return cap, sub, hold


def _words(e):
    k = e['kind']
    s, l = e['small'], e['large']
    if k == 'start':
        return ("Lower half: a max-heap. Upper half: a min-heap. Their tops are the two middle numbers.",
                "Rules: everything lower <= everything upper; lower has the same count or one more.", STEP)
    if k == 'into_small':
        return (f"addNum({e['num']}): push {e['num']} into the lower heap first.",
                "We don't compare it to anything; the next step sorts out which half it belongs in.", STEP)
    if k == 'cross':
        return (f"Move the lower heap's top across. Whatever crosses is the biggest of the lower half,",
                "so everything left behind is still <= everything in the upper half.", KEY if e['num'] == 3 else STEP)
    if k == 'back':
        return (f"Now the upper heap has more ({len(l) + 1} vs {len(s) - 1}): move its top, {max(s)}, back down.",
                "That restores the size rule without breaking the order rule.", KEY if e['num'] in (1, 3) else STEP)
    if k == 'balanced':
        return (f"Sizes are {len(s)} and {len(l)}: balanced, nothing to move.", "", STEP)
    if k == 'median':
        if len(s) > len(l):
            return (f"findMedian(): odd count, so the lower heap holds the extra one. Its top: {e['med']}.",
                    "No searching or sorting: the answer is sitting on top.", KEY)
        return (f"findMedian(): even count, so average the tops: ({s and max(s)} + {min(l)}) / 2 = {e['med']}.", "", KEY)
    return ("Done: null, null, 1.5, null, 2.",
            "Each add is at most five heap operations, about log n steps each; findMedian is O(1).", END)


def build(ops, notes=None):
    seen = {}
    sc = Scene('#295 Find Median: two heaps, one per half',
               'Each heap is drawn as a tree over its array, with its top at the root.')
    legend = [(style('good')[1], 'lower half (max-heap)'), (style('window')[1], 'upper half (min-heap)'),
              (ACTIVE, 'top / just moved')]
    for e in trace(ops):
        def view(vals, st, top_is_max):
            if not vals:
                return TextView(['(empty)'])
            arr = list(vals)
            styles = {i: st for i in range(len(arr))}
            return TreeView(arr, styles=styles, rings=[(0, ACTIVE)])
        small_arr = e['small']   # the real heap arrays, so the tree is the heap's actual layout
        large_arr = e['large']
        row = Row(view(small_arr, 'good', True), view(large_arr, 'window', False),
                  (f'lower half ({len(small_arr)})  top = largest', f'upper half ({len(large_arr)})  top = smallest'))
        cap, sub, hold = words(e, seen, notes)
        sc.frame(row, cap, sub, hold, side=MapView(e['log'], 'Calls so far', headers=('call', 'returns'),
                                                   empty='(no calls yet)'),
                 counters={'count': len(e['small']) + len(e['large'])}, legend=legend)
    return sc


def one_way(ops):
    """First attempt: put each number in its half, and only ever move numbers out of the upper heap."""
    low, high, out = [], [], []
    for op, num in ops:
        if op == 'addNum':
            (low if not low or num <= max(low) else high).append(num)
            if len(high) > len(low):
                low.append(high.pop(high.index(min(high))))
        else:
            out.append(max(low) if len(low) > len(high) else (max(low) + min(high)) / 2)
    return out


def arrival_order(ops):
    """First attempt: keep the numbers as they came and read the middle."""
    nums, out = [], []
    for op, num in ops:
        if op == 'addNum':
            nums.append(num)
        else:
            mid = len(nums) // 2
            out.append(nums[mid] if len(nums) % 2 else (nums[mid - 1] + nums[mid]) / 2)
    return out


def prove():
    """The first attempts pass LeetCode's sample and get the hard examples wrong."""
    answers = lambda ops: [e['med'] for e in trace(ops) if e['kind'] == 'median']
    assert answers(OPS) == one_way(OPS) == arrival_order(OPS) == [1.5, 2]
    assert answers(HARD1) == [6.5, 5, 3.5] and one_way(HARD1) == [8, 8, 8]
    assert answers(HARD2) == [4, 4, 4] and arrival_order(HARD2) == [-7, -1.5, 4]


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(HARD1, HARD1_NOTES),
             "The numbers keep falling. Only move numbers out of the upper heap and LeetCode's sample passes, but "
             "here everything piles up in the lower heap and the median is stuck at 8. The answers are 6.5, 5 and 3.5."),
            (build(HARD2, HARD2_NOTES),
             "The numbers arrive out of order. Reading the middle of the list as it came passes LeetCode's sample, "
             "which arrives sorted, but here it says -7 after three numbers. The median is 4.")]


def main():
    args = cli()
    sc = build(OPS)
    finish(sc, 295, "Watch addNum(3): 3 goes into the lower heap, crosses straight to the upper heap as its "
                    "biggest number, and then 2 comes back down to keep the halves balanced.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
