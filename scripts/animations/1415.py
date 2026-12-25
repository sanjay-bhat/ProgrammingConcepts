#!/usr/bin/env python3
"""#1415 The k-th Happy String: skip whole blocks of the sorted list.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The tree shows all happy strings, but the solution never
builds it. It only knows how many leaves are below each letter.
"""
import os
import sys
from itertools import product
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (3, 9)                                                    # LeetCode example 3
SAMPLES = [((1, 3), 'c'), ((1, 4), ''), (MAIN, 'cab')]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (position, letter) or by 'start' / 'done', and hold the frame.
# 1) Working out the letter with a division, and moving on by one if it's doubled.
HARD_INDEX = (3, 4)
NOTES_INDEX = {
    'start': "4 divided into blocks of 4, then 2, then 1. Can't we work out each letter directly?",
    (1, 'a'): "The a doesn't count here. So the first block is b, and the second one is c.",
    (1, 'c'): "Take it as number 1 in a, b, c, and you'd get b here. But it's the second allowed letter, so c.",
    'done': "Work out the letters directly, and only move on if one is doubled, and you'd return abc.",
}
# 2) Not checking if k is too large.
HARD_END = (3, 13)
NOTES_END = {
    'start': "There are only 12 strings with 3 letters. So number 13 doesn't exist.",
    (0, 'c'): "k is 1 now. That looks fine, but there's no letter left.",
    'done': "Don't check that a letter was found, and the loop would go on with k as 1. You'd return ab, with only two letters.",
}


def all_happy(n):
    """The slow, certain answer: every string in alphabetical order, without the ones that double a letter."""
    return [''.join(w) for w in product('abc', repeat=n) if all(a != b for a, b in zip(w, w[1:]))]


def by_index(n, k):
    """First attempt 1: (k - 1) // size is the letter. If it's the same as the last one, take the next letter."""
    if k > 3 * 2 ** (n - 1):
        return ''
    k, out = k - 1, ''
    for pos in range(n):
        size = 2 ** (n - 1 - pos)
        i, k = k // size, k % size
        out += 'abc'[i + 1] if out and 'abc'[i] == out[-1] else 'abc'[i]
    return out


def without_check(n, k):
    """First attempt 2: the notebook's loop, but without looking if a letter was found."""
    out = ''
    for pos in range(n):
        size = 2 ** (n - 1 - pos)
        for c in 'abc':
            if out.endswith(c):
                continue
            if k <= size:
                out += c
                break
            k -= size
    return out


def trace(n, k):
    events, st = [], dict(result=[], skipped=[])

    def rec(kind, k, **kw):
        events.append(dict(kind=kind, k=k, prefix=''.join(st['result']), skipped=list(st['skipped']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def getHappyString(self, n: int, k: int) -> str:
            result = []
            st['result'] = result
            prev = ''
            rec('start', k)

            for pos in range(n):
                subtree_size = 1 << (n - 1 - pos)
                placed = False
                for c in 'abc':
                    if c == prev:
                        rec('same', k, pos=pos, c=c)
                        continue
                    if k <= subtree_size:
                        result.append(c)
                        prev = c
                        placed = True
                        rec('take', k, pos=pos, c=c, size=subtree_size)
                        break
                    k -= subtree_size
                    st['skipped'].append(''.join(result) + c)
                    rec('skip', k, pos=pos, c=c, size=subtree_size)
                if not placed:
                    try:                                         # so the step is tied to the return line
                        return ''
                    finally:
                        rec('done', k, answer='')
            try:
                return ''.join(result)
            finally:
                rec('done', k, answer=''.join(result))

    happy = all_happy(n)
    assert Solution().getHappyString(n, k) == (happy[k - 1] if k <= len(happy) else '')
    return events


def words(e, n, k, note, seen):
    kind = e['kind']
    first = kind not in seen
    seen.add(kind)
    if kind == 'start':
        return f"All happy strings with {n} letters, in order from left to right. Which one is number {k}?", note or "The same letter never comes twice in a row. We don't build this tree, we only count.", KEY
    if kind == 'done':
        if e['answer']:
            return f"All {n} letters are found. Number {k} is {e['answer']}.", note or "One subtraction can skip a whole block. We never looked at the strings inside.", END
        return f"No letter fits. So there's no number {k}, and we return an empty string.", note, END
    c, size = e['c'], e.get('size')
    if kind == 'same':
        return f"{c.upper()} again? That's not allowed. Leave it out.", note or ("There's no block for it, so nothing is subtracted from k." if first else ''), KEY if note or first else 1.5
    after = f"{', '.join(e['prefix'] if kind == 'skip' else e['prefix'][:-1])}, then " if e['pos'] else ''
    many = 'one string starts' if size == 1 else f'{size} strings start'
    if kind == 'skip':
        return (f"{many.capitalize()} with {after}{c}. k is {e['k'] + size}, so skip {'it' if size == 1 else 'them all'}. Now k is {e['k']}.",
                note or (f"Two options for each letter still to come. So we know that it's {size}, without looking." if first else ''), KEY if first or note else 1.9)
    return f"{many.capitalize()} with {after}{c}. k is {e['k']}, so it's in here. Take the {c}.", note, KEY if first or note else 1.9


def build(case, subtitle, notes=None):
    n, k = case
    sc = Scene('#1415 The k-th Happy String: skip whole blocks', subtitle)
    legend = [(ACTIVE, 'this block'), (style('muted')[1], 'skipped'), (style('good')[1], 'taken')]
    leaves = all_happy(n)
    nodes, edges = {'': (0.5, 0)}, []
    for d in range(1, n + 1):
        for w in all_happy(d):
            below = [i for i, x in enumerate(leaves) if x.startswith(w)]
            nodes[w] = ((below[0] + below[-1]) / 2 / (len(leaves) - 1), d / n)
            edges.append((w[:-1], w))
    seen = set()
    for e in trace(n, k):
        kind = e['kind']
        cap, sub, hold = words(e, n, k, (notes or {}).get((e['pos'], e['c']) if 'c' in e else kind, ''), seen)
        look = {}
        for w in nodes:
            if any(w.startswith(s) for s in e['skipped']):
                look[w] = 'muted'
            elif w and e['prefix'].startswith(w):
                look[w] = 'good'
        if kind == 'skip':                                       # the block that has just been skipped
            look.update({w: 'active' for w in nodes if w.startswith(e['prefix'] + e['c'])})
        elif kind == 'take':
            look.update({w: 'active' for w in nodes if w.startswith(e['prefix'])})
        path = {(w[:-1], w): look[w] for w in nodes if w and look.get(w) in ('good', 'active')}
        tree = GraphView(nodes, edges, styles=look, edge_styles=path, text={w: w[-1:] for w in nodes},
                         labels={w: str(i + 1) for i, w in enumerate(leaves)}, height=300)
        sc.frame([tree], cap, sub, hold, counters={'k': e['k'], 'so far': e['prefix'] or '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_index(*case) == want
        assert without_check(*case) == want
    assert all_happy(3)[3] == 'acb' and by_index(*HARD_INDEX) == 'abc'
    assert len(all_happy(3)) == 12 and without_check(*HARD_END) == 'ab'
    return [
        (build(HARD_INDEX, 'Hard example: n = 3, k = 4. Answer: "acb".', NOTES_INDEX),
         "Divide k by the block size to get the letter, and if it's the same as the last one, take the next one. That passes all three of LeetCode's examples. "
         "Here, it returns abc instead of acb. After an a, the two blocks are b and c. So the second one is c, and not b."),
        (build(HARD_END, 'Hard example: n = 3, k = 13. Answer: "".', NOTES_END),
         "Leave out the check if a letter was found. That passes LeetCode's examples too, because the only one with a k that's too large has just one letter. "
         "Here, the first position stays empty, the loop goes on, and you'd return ab."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 3: n = 3, k = 9')
    finish(sc, 1415, "Watch k. Each block that we skip makes it smaller, by exactly the number of strings in the block. So one subtraction does the work of looking at all of them.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
