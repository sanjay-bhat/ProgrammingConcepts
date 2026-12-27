#!/usr/bin/env python3
"""#307 Range Sum Query - Mutable: a Fenwick tree, drawn as blocks above the numbers.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

# A call is ('sum', left, right) or ('update', index, val).
LEETCODE = ([1, 3, 5], [('sum', 0, 2), ('update', 1, 2), ('sum', 0, 2)])
MAIN_TAB = 'Main example'                                        # LeetCode's list has 3 numbers: too few to see the blocks
MAIN = ([3, 1, 4, 1, 5, 9, 2, 6], [('sum', 2, 6), ('update', 4, 8), ('sum', 2, 6)])

# Notes are keyed by (kind of step, number of the call), and hold the frame. For 'read' and 'write', the block is added.
# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# 1) Doubling i on the way up.
HARD_DOUBLE = ([2, 7, 1, 8, 3, 6, 4, 5], [('update', 0, 5), ('sum', 0, 5), ('update', 4, 9), ('sum', 0, 5)])
NOTES_DOUBLE = {
    ('write', 0, 8): "1, 2, 4, 8. It looks as if i simply doubles each time.",
    ('write', 2, 6): "Double the 5, and you'd be at 10, which doesn't exist. Block 6 would never hear about the change. We add the block's size, and that's 1 here.",
    ('answer', 3): "Double i on the way up, and block 6 still holds the old sum. You'd answer 30.",
}
# 2) Stopping one short: i < n.
HARD_SHORT = ([4, 1, 5, 2, 3, 3, 1, 2], [('update', 2, 9), ('sum', 0, 6), ('sum', 0, 7)])
NOTES_SHORT = {
    ('write', 0, 8): "This is the last block, and it counts, too. Write i < n in the loop, and it's left out.",
    ('answer', 1): "This one is right either way, since block 8 isn't needed.",
    ('answer', 2): "Leave out the last block in the update, and you'd answer 21, as if nothing had changed.",
}


def plain(nums, calls):
    """The slow, certain answer: change the list, add up the range."""
    a, out = nums[:], []
    for name, x, y in calls:
        if name == 'update':
            a[x] = y
        else:
            out.append(sum(a[x:y + 1]))
    return out


def wrong(nums, calls, mistake):
    """The same tree with one slip in update: 'double' the number of the block, or stop one 'short'."""
    n, a, tree, out = len(nums), nums[:], [0] * (len(nums) + 1), []
    for i in range(1, n + 1):
        tree[i] = sum(nums[i - (i & -i):i])

    def first(count):
        total = 0
        while count > 0:
            total += tree[count]
            count -= count & -count
        return total

    for name, x, y in calls:
        if name == 'sum':
            out.append(first(y + 1) - first(x))
            continue
        change, a[x], i = y - a[x], y, x + 1
        while i < n if mistake == 'short' else i <= n:
            tree[i] += change
            i += i if mistake == 'double' else i & -i
    return out


def trace(nums, calls):
    events, answers = [], []
    st = dict(call=None, k=-1, parts=[], blocks=[])

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, nums=obj.nums[:], tree=obj.tree[:], call=st['call'], k=st['k'],
                           parts=[p[:] for p in st['parts']], blocks=st['blocks'][:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class NumArray:

        def __init__(self, nums: list[int]):
            self.nums = nums[:]
            self.n = len(nums)
            self.tree = [0] * (self.n + 1)
            rec('start', self)
            for i in range(1, self.n + 1):
                self.tree[i] += nums[i - 1]
                bigger = i + (i & -i)
                if bigger <= self.n:
                    self.tree[bigger] += self.tree[i]
                rec('build', self, i=i, bigger=bigger if bigger <= self.n else None)

        def update(self, index: int, val: int) -> None:
            old = self.nums[index]                               # display only
            change = val - self.nums[index]
            self.nums[index] = val
            rec('change', self, old=old, change=change)
            i = index + 1
            while i <= self.n:
                self.tree[i] += change
                st['blocks'].append(i)                           # display only
                rec('write', self, i=i, change=change)
                i += i & -i

        def sumRange(self, left: int, right: int) -> int:
            try:                                                 # so the step is tied to the return line
                return self.first(right + 1) - self.first(left)
            finally:
                rec('answer', self)

        def first(self, count: int) -> int:
            total = 0
            st['parts'].append([])                               # display only
            asked = count                                        # display only
            if count == 0:                                       # display only
                rec('nothing', self)
            while count > 0:
                total += self.tree[count]
                st['parts'][-1].append(self.tree[count])         # display only
                st['blocks'].append(count)                       # display only
                rec('read', self, i=count, total=total, asked=asked, more=count - (count & -count) > 0)
                count -= count & -count
            return total

    obj = NumArray(nums)
    for st['k'], st['call'] in enumerate(calls):
        st['parts'], st['blocks'] = [], []
        name, x, y = st['call']
        if name == 'update':
            obj.update(x, y)
        else:
            answers.append(obj.sumRange(x, y))
    assert answers == plain(nums, calls)
    return events


def covers(i):
    a = i - (i & -i) + 1
    return f'number {i}' if a == i else f'numbers {a} to {i}'


def words(e, notes, seen, n):
    kind = e['kind']
    own = not notes
    note = notes.get((kind, e['k'], e['i']) if kind in ('read', 'write') else (kind, e['k']), '')
    first_time = own and kind not in seen
    seen.add(kind)
    if kind == 'start':
        return ("The list is at the bottom. Above it, there's room for sums of blocks: some of 1 number, some of 2, 4 and 8.",
                "Block 6 is the one that ends at number 6. Every block has the number of the place where it ends.", KEY)
    if kind == 'build':
        i, b = e['i'], e['bigger']
        tail = f"Hand it on to block {b}, which contains it." if b else 'No larger block contains it.'
        return f"Block {i} covers {covers(i)}. Its sum is {e['tree'][i]}. {tail}", '', STEP if own else 0.9
    if kind == 'change':
        _, x, v = e['call']
        d = e['change']
        return (f"update({x}, {v}): position {x} is number {x + 1}. It goes from {e['old']} to {v}, so the change is {d if d >= 0 else f'minus {-d}'}.",
                note or "Store the new number. Now find the blocks that contain it.", KEY)
    if kind == 'write':
        i, d = e['i'], e['change']
        last = i + (i & -i) > n
        return (f"Block {i} covers {covers(i)}, so it changes by {d if d >= 0 else f'minus {-d}'}. Now it's {e['tree'][i]}.",
                note or (f"That was the last one. Only {len(e['blocks'])} of the {n} blocks contain this number." if last and own else
                         "But larger blocks contain this number, too." if len(e['blocks']) == 1 else
                         f"We came here from block {e['blocks'][-2]}, by adding its size." if not last else ''),
                KEY if note or (last and own) else 2.0)
    if kind == 'nothing':
        return "Nothing comes before position 0, so there's nothing to take away.", note, STEP
    if kind == 'read':
        i, part, k = e['i'], len(e['parts']), len(e['parts'][-1])
        lead = '' if k > 1 else (f"sumRange{e['call'][1:]}: begin with the first {e['asked']} numbers. " if part == 1 else
                                 f"Now the first {e['asked']} numbers, which come before the range. ")
        so = f"That makes {e['total']}." if k > 1 else ''
        sub = (f"Its size is {i & -i}. Take that away from {i}, and the next block is {i - (i & -i)}." if e['more'] else
               'Now every number is in there exactly once.' if k > 1 else '')
        return f"{lead}Block {i} covers {covers(i)}: {e['tree'][i]}. {so}".strip(), note or sub, KEY if note or first_time else 1.8
    a, b = (sum(p) for p in e['parts'])
    done = own and e['k'] == 2
    text = f"{a} minus {b} is {a - b}." if b else f"The sum is {a}."
    return (f"{text} That's the answer to sumRange{e['call'][1:]}.",
            note or ("The update repaired 3 blocks, and the sum is right again." if done else ''), END if done else KEY)


def build(case, subtitle, notes=None):
    nums, calls = case
    n = len(nums)
    sizes = sorted({i & -i for i in range(1, n + 1)}, reverse=True)
    row = {s: r for r, s in enumerate(sizes)}
    sc = Scene('#307 Range Sum Query, Mutable: blocks of all sizes', subtitle, height=640, side_width=250)
    legend = [(ACTIVE, 'this block'), (style('good')[1], 'added'), (style('bad')[1], 'taken away'), (style('window')[1], 'other blocks'), (style('gold')[1], 'the range')]
    seen = set()
    for e in trace(nums, calls):
        kind, now = e['kind'], e.get('i')
        ready = n if kind not in ('start', 'build') else now or 0
        values = [[None] * n for _ in sizes] + [e['nums']]
        looks = {(r, c): 'muted' for r in range(len(sizes)) for c in range(n)}
        plus = set(e['blocks'][:len(e['parts'][0])]) if e['parts'] else set(e['blocks'])
        minus = set(e['blocks'][len(e['parts'][0]):]) if e['parts'] else set()
        for i in range(1, n + 1):
            r = row[i & -i]
            if i <= ready:
                values[r][i - 1] = e['tree'][i]
            elif e['tree'][i]:
                values[r][i - 1] = e['tree'][i]
            look = 'active' if i == now else 'bad' if i in minus - plus else 'good' if i in plus else 'window' if i <= ready else None
            if kind == 'answer' and i in plus & minus:
                look = 'gold'                                    # added and taken away again
            for c in range(i - (i & -i), i):
                if look:
                    looks[(r, c)] = look
        if kind == 'build' and e['bigger']:
            looks[(row[e['bigger'] & -e['bigger']], e['bigger'] - 1)] = 'plain'
        if e['call']:
            name, x, y = e['call']
            for c in range(x, x + 1 if name == 'update' else y + 1):
                looks[(len(sizes), c)] = 'active' if name == 'update' else 'gold'
        table = DPTableView(values, row_labels=[f'size {s}' for s in sizes] + ['nums'], col_labels=[str(i) for i in range(1, n + 1)], styles=looks, max_cell=58, font=20)
        line = ' '
        if e['call'] and e['call'][0] == 'sum':
            sides = [' + '.join(map(str, p)) if p else '0' for p in e['parts']]
            line = f'({sides[0]})' + (f' - ({sides[1]})' if len(sides) > 1 else '')
            if kind == 'answer':
                line += f" = {sum(e['parts'][0]) - sum(e['parts'][1])}"
        elif e['call']:
            line = f"change: {e['change']:+d}"
        else:
            line = 'building the blocks'
        rows, answers = [], iter(plain(nums, calls))
        for k, (name, x, y) in enumerate(calls):
            out = next(answers) if name == 'sum' else 'done'
            finished = k < e['k'] or (k == e['k'] and (kind == 'answer' or (kind == 'write' and now + (now & -now) > n)))
            rows.append((f"{'sumRange' if name == 'sum' else 'update'}({x},{y})", str(out) if finished else '...' if k == e['k'] else '', 'active' if k == e['k'] else None))
        cap, sub, hold = words(e, notes or {}, seen, n)
        sc.frame([table, TextView([line], size=20)], cap, sub, hold, side=MapView(rows, 'Calls', headers=('call', 'answer')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for slip in ('double', 'short'):                             # both first attempts pass LeetCode's example
        assert wrong(*LEETCODE, slip) == plain(*LEETCODE) == [9, 8]
    assert plain(*HARD_DOUBLE) == [30, 36] and wrong(*HARD_DOUBLE, 'double') == [30, 30]
    assert plain(*HARD_SHORT) == [23, 25] and wrong(*HARD_SHORT, 'short') == [23, 21]
    return [
        (build(HARD_DOUBLE, 'Hard example: nums = [2,7,1,8,3,6,4,5]. Two updates, at position 0 and position 4. Answers: 30 and 36.', NOTES_DOUBLE),
         "Double i to find the next block. That's right for number 1, and it passes LeetCode's example. But number 5 is in block 6, and 5 doubled is 10. "
         "You'd answer 30 twice. The second answer is 36."),
        (build(HARD_SHORT, 'Hard example: nums = [4,1,5,2,3,3,1,2]. The sum of the whole list, after an update. Answers: 23 and 25.', NOTES_SHORT),
         "Let the loop in update run while i < n. LeetCode's example has only 3 numbers, and its update never gets to block 3. With 8 numbers, block 8 covers "
         "the whole list, and it would never be updated. You'd answer 21. The right answer is 25."),
    ]


def main():
    args = cli()
    assert plain(*MAIN) == [21, 24]
    sc = build(MAIN, 'nums = [3,1,4,1,5,9,2,6]: a sum, an update, and the same sum again. The blocks count from 1.')
    finish(sc, 307, "Watch the update: number 5 is inside only three blocks, so only three sums change. Then watch how few blocks the new sum needs.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
