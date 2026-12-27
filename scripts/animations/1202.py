#!/usr/bin/env python3
"""#1202 Smallest String With Swaps: linked positions form a group, and each group hands out its letters in order.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ("dcab", [[0, 3], [1, 2], [0, 2]])                        # LeetCode example 2
SAMPLES = [("dcab", [[0, 3], [1, 2]], "bacd"), (*MAIN, "abcd"), ("cba", [[0, 1], [1, 2]], "abc")]
SPOT = {3: (0.05, 0.45), 0: (0.27, 0.45), 2: (0.49, 0.45), 1: (0.71, 0.45)}

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, pair or position), or by the kind alone, and hold the frame.
# 1) A pair is added to the first group that knows one of its positions.
HARD_JOIN = ("fedcba", [[0, 3], [1, 4], [3, 4], [2, 5]])
SPOT_JOIN = {0: (0.05, 0.1), 3: (0.27, 0.1), 4: (0.49, 0.1), 1: (0.71, 0.1), 2: (0.05, 0.9), 5: (0.27, 0.9)}
NOTES_JOIN = {
    ('join', (1, 4)): "Two groups of two. So far, nobody links them.",
    ('join', (3, 4)): "Position 4 doesn't come alone. It brings position 1 with it, although the pair doesn't mention it.",
    'sorted': "b, c, e and f are shared by four positions, so any of them can get any of these letters.",
    'done': "Add only position 4 to the first group, and position 1 never gets to see the c. You'd return beacfd.",
}
# 2) A rule for letters instead of positions.
HARD_TWICE = ("cbcaba", [[0, 2], [2, 4], [3, 5], [1, 3]])
SPOT_TWICE = {0: (0.08, 0.1), 2: (0.36, 0.1), 4: (0.64, 0.1), 1: (0.08, 0.9), 3: (0.36, 0.9), 5: (0.64, 0.9)}
NOTES_TWICE = {
    'start': "Some letters occur more than once this time: two c, two b and two a.",
    'sorted': "The first group has c, c and b. Which of the two c moves away, and which one stays?",
    ('take', 0): "Position 0 had a c, and it gets the b.",
    ('take', 2): "Position 2 had a c as well, but it keeps one. The same letter, and two different results.",
    'done': "With a rule for each letter, both c would turn into the same letter. You'd return cacbcb, and that has three c's.",
}


def by_all_strings(s, pairs):
    """The slow, certain answer: collect every string that swaps can reach."""
    seen, todo = {s}, [s]
    for t in todo:
        for a, b in pairs:
            u = list(t)
            u[a], u[b] = u[b], u[a]
            u = ''.join(u)
            if u not in seen:
                seen.add(u)
                todo.append(u)
    return min(seen)


def first_group_only(s, pairs):
    """First attempt 1: a pair joins the first group that has one of its positions; two groups are never merged."""
    groups, out = [], list(s)
    for a, b in pairs:
        for g in groups:
            if a in g or b in g:
                g |= {a, b}
                break
        else:
            groups.append({a, b})
    for g in groups:
        for i, letter in zip(sorted(g), sorted(out[j] for j in g)):
            out[i] = letter
    return ''.join(out)


def letter_rule(s, pairs):
    """First attempt 2: per group, a table 'this letter becomes that letter'."""
    group = [{i} for i in range(len(s))]
    for a, b in pairs:
        both = group[a] | group[b]
        for i in both:
            group[i] = both
    out = []
    for i, letter in enumerate(s):
        mine = [s[j] for j in sorted(group[i])]
        out.append(dict(zip(mine, sorted(mine)))[letter])
    return ''.join(out)


def trace(s, pairs):
    events = []
    st = dict(parent=list(range(len(s))), letters=None, result=[])

    def leader(x):                                               # display only: find() without its shortcut
        while st['parent'][x] != x:
            x = st['parent'][x]
        return x

    def rec(kind, **kw):
        head = [leader(i) for i in range(len(s))]
        lists = None if st['letters'] is None else {h: st['letters'][h][:] for h in head}
        events.append(dict(kind=kind, head=head, lists=lists, result=list(st['result']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def smallestStringWithSwaps(self, s: str, pairs: list[list[int]]) -> str:
            n = len(s)
            parent = list(range(n))
            size = [1] * n
            st['parent'] = parent                                # display only
            rec('start')

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            k = -1                                               # display only
            for a, b in pairs:
                k += 1                                           # display only
                a, b = find(a), find(b)
                old = size[a] + size[b] if a != b else 0         # display only
                if a != b:
                    if size[a] < size[b]:
                        a, b = b, a
                    parent[b] = a
                    size[a] += size[b]
                    rec('join', k=k, big=old)
                else:                                            # display only
                    rec('known', k=k)

            letters = [[] for _ in range(n)]
            for i in range(n):
                letters[find(i)].append(s[i])
            for group in letters:
                group.sort(reverse=True)
            st['letters'] = letters                              # display only
            rec('sorted')

            result = []
            st['result'] = result                                # display only
            for i in range(n):
                result.append(letters[find(i)].pop())
                rec('take', i=i)
            try:                                                 # so the last step is tied to the return line
                return ''.join(result)
            finally:
                rec('done')

    assert Solution().smallestStringWithSwaps(s, pairs) == by_all_strings(s, pairs)
    return events


def listed(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def words(e, s, pairs, note, seen):
    kind, first = e['kind'], e['kind'] not in seen
    if kind == 'start':
        return f"{len(s)} positions, with a letter in each. The number below is the position.", note or "Each position is a group of its own at first.", KEY
    if kind in ('join', 'known'):
        a, b = pairs[e['k']]
        group = [i for i in range(len(s)) if e['head'][i] == e['head'][a]]
        if kind == 'known':
            return f"The pair {a}, {b}: both positions are in the same group already.", note, STEP
        if len(group) == 2:
            return f"The pair {a}, {b} links two positions. They're a group now.", note or ("Their letters can trade places." if first else ''), KEY if note or first else STEP
        return f"The pair {a}, {b} joins two groups. Positions {listed(group)} are all linked now.", note or "Their letters can be put into any order, some of them by a detour.", KEY
    if kind == 'sorted':
        return "Each group puts its letters into a list, sorted backwards. The smallest letter is at the end.", note or "The swaps themselves don't matter anymore.", KEY
    if kind == 'take':
        i = e['i']
        letter, left = e['result'][i], e['lists'][e['head'][i]]
        tail = 'That was its last one.' if not left else 'The next one in line is ' + left[-1] + '.'
        return f"Position {i} takes the smallest letter that its group has left: {letter}. {tail}", note or ("We go from left to right, so the front gets the smallest letters." if first else ''), KEY if note or first else STEP
    return f"Every position has its letter. The answer is {''.join(e['result'])}.", note, END


def build(s, pairs, spots, subtitle, notes=None):
    n = len(s)
    sc = Scene('#1202 Smallest String With Swaps: group the positions, sort each group', subtitle, height=640, side_width=250)
    notes, seen = notes or {}, set()
    spots = {str(i): (x * 1.35, y) for i, (x, y) in spots.items()}
    legend = [(ACTIVE, 'this pair / this position'), (style('region1')[1], 'same colour = same group')]
    for e in trace(s, pairs):
        kind, k, i = e['kind'], e.get('k'), e.get('i')
        key = tuple(pairs[k]) if k is not None else i
        note = notes.get(kind) or notes.get((kind, key), '')
        done = len(pairs) if e['lists'] is not None else k if k is not None else 0
        chips = [(f'{a}, {b}', 'active' if j == k else 'good' if j < done else 'plain') for j, (a, b) in enumerate(pairs)]
        drawn = pairs[:done + (k is not None)]
        shade = {j: f"region{e['head'][j]}" for j in range(n)}
        hot = {(str(a), str(b)): 'active' if j == k else shade[a] for j, (a, b) in enumerate(drawn)}
        rings = [(str(j), ACTIVE) for j in (pairs[k] if k is not None else [i] if i is not None else [])]
        graph = GraphView(spots, [(str(a), str(b)) for a, b in drawn], styles={str(j): shade[j] for j in range(n)}, edge_styles=hot,
                          text={str(j): s[j] for j in range(n)}, labels={str(j): j for j in range(n)}, rings=rings, height=190)
        res = e['result']
        array = ArrayView([res[j] if j < len(res) else '' for j in range(n)], styles={j: shade[j] if j < len(res) else 'muted' for j in range(n)}, title='result', cell=46)
        side = None
        if e['lists'] is not None:
            rows = [(listed(j for j in range(n) if e['head'][j] == h), ' '.join(e['lists'][h]) or '-', shade[h]) for h in dict.fromkeys(e['head'])]
            side = MapView(rows, title='Letters of each group', headers=('positions', 'letters left'))
        cap, sub, hold = words(e, s, pairs, note, seen)
        seen.add(kind)
        sc.frame([ChipsView(chips, 'pairs'), graph, array], cap, sub, hold, legend=legend, counters={'groups': len(set(e['head']))},
                 side=side or MapView([], title='Letters of each group', headers=('positions', 'letters left'), empty='(later)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, pairs, want in SAMPLES:                               # both first attempts pass LeetCode's examples
        assert by_all_strings(s, pairs) == first_group_only(s, pairs) == letter_rule(s, pairs) == want
    assert by_all_strings(*HARD_JOIN) == 'bcaefd' and first_group_only(*HARD_JOIN) == 'beacfd'
    assert by_all_strings(*HARD_TWICE) == 'bacacb' and letter_rule(*HARD_TWICE) == 'cacbcb'
    return [
        (build(*HARD_JOIN, SPOT_JOIN, 'Hard example: s = "fedcba", and the third pair links two groups. Answer: "bcaefd".', NOTES_JOIN),
         "Put each pair into the first group that knows one of its positions. That passes all of LeetCode's examples. But here, the pair 3, 4 links two groups that both exist "
         "already. If you only add position 4 to the first one, you'd return beacfd. The answer is bcaefd."),
        (build(*HARD_TWICE, SPOT_TWICE, 'Hard example: s = "cbcaba", where letters occur twice. Answer: "bacacb".', NOTES_TWICE),
         "Sort the letters of a group, and note which letter turns into which one. That passes all of LeetCode's examples, because no letter occurs twice in them. Here, "
         "there are two of each, and you'd return cacbcb. The answer is bacacb."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, SPOT, 'LeetCode example 2: s = "dcab", pairs = [[0,3],[1,2],[0,2]]')
    finish(sc, 1202, "Watch the third pair. It joins the two groups, and from then on, all four letters can go anywhere.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
