#!/usr/bin/env python3
"""#386 Lexicographical Numbers: walk the tree of digits, and work out each next number from the last.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 13                                                       # LeetCode's first example
SAMPLES = [13, 2]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (kind, number) or 'done', and hold the frame.
HARD_EQUAL = 20                                                 # 1) "cur * 10 < n"
NOTES_EQUAL = {
    ('down', 20): "20 is exactly n, and it still belongs to the answer. With \"less than n\", we'd go on to 3 here.",
    ('add', 20): "It's the only number that starts with a 2, besides the 2 itself.",
    'done': "With \"less than n\", the 20 is missing, and since the loop runs 20 times, the 1 comes up again at the end.",
}
HARD_UP = 191                                                   # 2) going up only once
UP_SHOWN = {1, 10, 100, 101, 19, 190, 191, 2, 20, 21, 9, 90, 99}
NOTES_UP = {
    ('up', 19): "That's the first step up. But we can't go to the right from 19 either.",
    ('up', 1): "The second step up, right after the first. That's why the code needs a loop here.",
    ('next', 2): "With a single step up, we'd stand at 19 and go on to 20. The 2 would be missing.",
    'done': "All 191 numbers are there. A version that goes up only once leaves out the 2.",
}


def first_try(n, equal=True, loop=True):
    """equal=False: times 10 has to be less than n. loop=False: at most one step up."""
    out, cur = [], 1
    for _ in range(n):
        out.append(cur)
        if cur * 10 <= n if equal else cur * 10 < n:
            cur *= 10
        else:
            while cur % 10 == 9 or cur + 1 > n:
                cur //= 10
                if not loop:
                    break
            cur += 1
    return out


def trace(n, shown=None):
    """shown: the numbers that get their own steps (default: all). The code runs for all of them."""
    events = []

    def rec(kind, cur, result, **kw):
        if kind == 'done' or (len(result) < n and kw.get('was', cur) in shown and cur in shown) or (kind == 'add' and cur in shown):
            events.append(dict(kind=kind, cur=cur, count=len(result), out=list(result), **kw))
    shown = shown or set(range(n + 1))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def lexicalOrder(self, n: int) -> list[int]:
            result = []
            cur = 1
            for _ in range(n):
                result.append(cur)
                rec('add', cur, result)
                was = cur                                       # display only
                if cur * 10 <= n:
                    cur *= 10
                    rec('down', cur, result, was=was)
                else:
                    while cur % 10 == 9 or cur + 1 > n:
                        before = cur                            # display only
                        cur //= 10
                        rec('up', cur, result, was=was, before=before)
                    cur += 1
                    rec('next', cur, result, was=was, before=cur - 1)
            rec('done', cur, result)
            return result

    out = Solution().lexicalOrder(n)
    assert out == sorted(range(1, n + 1), key=str)
    return events


def words(e, n, note, seen, skipped):
    k, c = e['kind'], e['cur']
    first = k not in seen
    seen.add(k)
    if k == 'add':
        if first:
            return "Start with 1 and write it down.", "After a number come all the numbers that start with it.", KEY
        cap = f"Write down {c}."
        if skipped:
            cap = f"Some numbers later, we write down {c}. It's number {e['count']} of {n}."
        return cap, note, KEY if note else 1.0
    if k == 'down':
        return f"Add a zero: {c} isn't larger than {n}, so we go down to {c}.", note or ("It's the first number that starts with 1." if first else ''), KEY if note or first else STEP
    if k == 'up':
        b = e['before']
        why = f"{b} ends in 9, so it's the last one in its row." if b % 10 == 9 else f"{b + 1} is larger than {n}, so there's nothing to the right of {b}."
        return f"{why} Go up to {c}.", note or ("That's a division by 10. The last digit falls off." if first else ''), KEY if note or first else STEP
    if k == 'next':
        b = e['before']
        if b != e['was']:
            cap = f"Now go to the right, from {b} to {c}."
        else:
            cap = f"{b * 10} is larger than {n}, so we can't go down. Go to the right, to {c}."
        return cap, note, KEY if note else STEP if first or b != e['was'] else 1.2
    return f"{n} numbers are written down, so we're finished.", note or "The code still makes a last move, but nobody needs that number.", END


def tree(n, shown):
    """Positions and lines of the shown part of the digit tree."""
    pos, edges, leaves = {}, [], [0]
    nums = sorted((v for v in shown if v), key=str)

    def place(v, depth):
        kids = [c for c in nums if (c // 10 or 'top') == v and c != v]
        edges.extend((str(v), str(c)) for c in kids)
        xs = [place(c, depth + 1) for c in kids]
        if not xs:
            xs = [leaves[0]]
            leaves[0] += 1
        pos[str(v)] = (sum(xs) / len(xs), depth)
        return pos[str(v)][0]

    place('top', 0)
    wide, deep = max(1, leaves[0] - 1), max(d for _, d in pos.values())
    return {v: (x / wide, y / deep) for v, (x, y) in pos.items()}, edges, deep


def build(n, subtitle, notes=None, shown=None):
    every = shown is None
    pos, edges, deep = tree(n, shown or set(range(1, n + 1)))
    tall = 60 + 74 * deep
    sc = Scene('#386 Lexicographical Numbers: down, right, or up first', subtitle, height=(420 if n > 13 and every else 380) + tall)
    legend = [(ACTIVE, 'we are here'), (style('good')[1], 'written down'), (style('plain')[1], 'still to come')]
    seen, notes, last = set(), notes or {}, 0
    names = {v: 'start' if v == 'top' else v for v in pos}
    for e in trace(n, shown):
        k, c = e['kind'], e['cur']
        note = notes.get('done' if k == 'done' else (k, c), '')
        cap, sub, hold = words(e, n, note, seen, k == 'add' and e['count'] > last + 1)
        last = e['count']
        written = {str(v) for v in e['out']}
        look = {v: 'good' if v in written else 'muted' if v == 'top' else 'plain' for v in pos}
        way = {}
        if k != 'done':
            look['top' if c == 0 else str(c)] = 'active'
        if k == 'down':
            way = {(str(c // 10), str(c)): 'active'}
        if k == 'up':
            way = {(str(c), str(e['before'])): 'active'}
        out = e['out']
        if every:
            chips = [(str(v), 'good') for v in out]
        else:
            some = out if len(out) < 13 else out[:4] + ['...'] + out[-8:]
            chips = [(str(v), 'good' if v != '...' else 'muted') for v in some]
        sc.frame([GraphView(pos, edges, styles=look, edge_styles=way, text=names, height=tall),
                  ChipsView(chips, title=f'Written down: {len(out)} of {n}', empty='(nothing yet)')], cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    sure = {n: sorted(range(1, n + 1), key=str) for n in (*SAMPLES, HARD_EQUAL, HARD_UP)}
    for n in SAMPLES:                                           # both attempts pass LeetCode's examples
        assert first_try(n) == first_try(n, equal=False) == first_try(n, loop=False) == sure[n]
    wrong = first_try(HARD_EQUAL, equal=False)
    assert 20 not in wrong and wrong[0] == wrong[-1] == 1 and first_try(HARD_EQUAL) == sure[HARD_EQUAL]
    wrong = first_try(HARD_UP, loop=False)
    assert 2 not in wrong and wrong[wrong.index(191) + 1] == 20 and first_try(HARD_UP) == sure[HARD_UP]
    return [
        (build(HARD_EQUAL, 'Hard example: n = 20. Ten times 2 is exactly n.', NOTES_EQUAL),
         "A \"less than\" instead of \"at most\" passes both of LeetCode's examples. For n = 20, it loses the 20 itself."),
        (build(HARD_UP, 'Hard example: n = 191, with two steps up in a row. The tree shows only some of the numbers.', NOTES_UP, UP_SHOWN),
         "In LeetCode's examples, one step up is always enough. From 191, it takes two: first because of n, and then because of the 9. "
         "The code runs for all 191 numbers, and we look at the interesting ones."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'n = 13')
    finish(sc, 386, "Watch the way from 13 to 2: there's no 14, so it goes up to 1 first, and then to the right.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
