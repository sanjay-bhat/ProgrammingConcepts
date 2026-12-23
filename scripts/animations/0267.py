#!/usr/bin/env python3
"""#267 Palindrome Permutation II: arrange half of the letters, then mirror.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The tree's nodes are the letters
chosen so far; red nodes are repeated letters the code refused to try again.
"""
import os
import sys
from collections import Counter
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

WORD = 'aabb'                                         # LeetCode example 1
SAMPLES = [(WORD, ['abba', 'baab']), ('abc', [])]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) Trying every copy of a letter: the same palindromes come out again and again.
HARD_COPIES = 'aaaabbbb'
NOTES_COPIES = {
    'half': "Two a's and two b's in the half. If the two a's count as different, there are 24 orders. As letters, only 6.",
    'done': "Without the skip, the same code returns 24 strings here, and each of these 6 appears four times.",
}
# 2) Putting every copy of the odd letter in the middle.
HARD_MIDDLE = 'aaabbcc'
NOTES_MIDDLE = {
    'middle': "There are three a's. It's tempting to put all three in the middle, but only the spare one has to be there.",
    'half': "One pair of a's is left over, so an a joins the half like any other letter.",
    'done': "With all three a's stuck in the middle, you'd find only 2 of these 6.",
}


def plain_solution(s):
    """The notebook's solution, to cross-check the traced run."""
    count = Counter(s)
    odd_chars = [c for c, v in count.items() if v % 2 == 1]
    if len(odd_chars) > 1:
        return []
    mid = odd_chars[0] if odd_chars else ''
    half = []
    for c, v in sorted(count.items()):
        half.extend([c] * (v // 2))
    result = []

    def backtrack(path, remaining):
        if not remaining:
            h = ''.join(path)
            result.append(h + mid + h[::-1])
            return
        prev = None
        for i, c in enumerate(remaining):
            if c == prev:
                continue
            prev = c
            backtrack(path + [c], remaining[:i] + remaining[i + 1:])
    backtrack([], half)
    return result


def first_attempt(s, skip=True, whole_middle=False):
    """The same search with one thing wrong: no duplicate skip, or every odd copy in the middle."""
    count = Counter(s)
    odd = [c for c, v in count.items() if v % 2]
    if len(odd) > 1:
        return []
    mid = (odd[0] * (count[odd[0]] if whole_middle else 1)) if odd else ''
    half = [c for c, v in sorted(count.items()) for _ in range(0 if whole_middle and c in odd else v // 2)]
    out = []

    def go(path, left):
        if not left:
            out.append(path + mid + path[::-1])
            return
        prev = None
        for i, c in enumerate(left):
            if skip and c == prev:
                continue
            prev = c
            go(path + c, left[:i] + left[i + 1:])
    go('', half)
    return out


def trace(s):
    events, spot = [], [()]           # spot[-1]: the tree node the running call stands on

    def rec(kind, path=(), remaining=(), **kw):
        events.append(dict(kind=kind, path=list(path), remaining=list(remaining), at=spot[-1],
                           result=list(result), mid=mid, half=list(half), **kw))

    result, mid, half = [], None, []
    given = s

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def generatePalindromes(self, s: str) -> list[str]:
            nonlocal result, mid, half
            count = Counter(s)
            rec('count', counts=sorted(count.items()))
            odd_chars = [c for c, v in count.items() if v % 2 == 1]
            rec('odd', counts=sorted(count.items()), odd=list(odd_chars))
            if len(odd_chars) > 1:
                return []
            mid = odd_chars[0] if odd_chars else ''
            rec('middle', counts=sorted(count.items()), odd=list(odd_chars))
            half = []
            for c, v in sorted(count.items()):
                half.extend([c] * (v // 2))
            rec('half', counts=sorted(count.items()), odd=list(odd_chars))
            result = []

            def backtrack(path, remaining):
                if path:                                            # display only: the call has just been made
                    rec('take', path, remaining, c=path[-1])
                if not remaining:
                    h = ''.join(path)
                    result.append(h + mid + h[::-1])
                    rec('record', path, remaining)
                    return
                prev = None
                for i, c in enumerate(remaining):
                    if c == prev:
                        rec('skip', path, remaining, i=i, node=spot[-1] + (i,), c=c)
                        continue
                    prev = c
                    spot.append(spot[-1] + (i,))                    # display only
                    backtrack(path + [c], remaining[:i] + remaining[i+1:])
                    spot.pop()                                      # display only
                if path:                                            # display only
                    rec('back', path, remaining)
            backtrack([], half)
            try:                                                    # so the step is tied to the return line
                return result
            finally:
                rec('done')

    assert Solution().generatePalindromes(given) == plain_solution(given)
    return events


def layout(events):
    """Tree positions for every node the run touches: {node: (x, y)}, edges, letters."""
    kids, letter = {(): []}, {(): 'start'}
    for e in events:
        node = e['at'] if e['kind'] == 'take' else e.get('node')
        if node and node not in kids:
            kids[node[:-1]].append(node)
            kids[node], letter[node] = [], e['c']
    xs, leaves = {}, [0]

    def walk(n):
        for c in kids[n]:
            walk(c)
        if kids[n]:
            xs[n] = (xs[kids[n][0]] + xs[kids[n][-1]]) / 2
        else:
            xs[n] = leaves[0]
            leaves[0] += 1
    walk(())
    deep = max(map(len, kids)) or 1
    wide = max(1, leaves[0] - 1)
    pos = {n: (0.5 if leaves[0] == 1 else 0.04 + 0.92 * xs[n] / wide, len(n) / deep) for n in kids}
    return pos, [(a, b) for a in kids for b in kids[a]], letter


def words(e, notes, first):
    k, path = e['kind'], ''.join(e['path'])
    note = (notes or {}).get(k)
    if k == 'count':
        return ("Count the letters: " + ', '.join(f"{v} of {c}" for c, v in e['counts']) + ".",
                "Only the counts matter. The order they came in doesn't.", STEP)
    if k == 'odd':
        n = len(e['odd'])
        return (("No letter appears an odd number of times, so a palindrome is possible." if n == 0 else
                 f"Exactly one letter, {e['odd'][0]}, appears an odd number of times. That's allowed."),
                "Left and right must match, so letters go in pairs. Only the middle can take a single one.", STEP)
    if k == 'middle':
        if not e['mid']:
            return ("Every letter has a partner, so there's no middle letter.", note or "", STEP)
        return (f"One {e['mid']} has no partner, so it goes in the middle.", note or "", KEY)
    if k == 'half':
        return (f"Take one from every pair: {' '.join(e['half'])}. We only arrange these.",
                note or "The other half has no choices left. It has to be the mirror image.", KEY)
    if k == 'take':
        left = ' '.join(e['remaining']) or 'nothing'
        return (f"Put {e['c']} in place {len(path)}. Still to place: {left}.", "", STEP if len(path) == 1 else 1.0)
    if k == 'skip':
        return (f"Skip this {e['c']}. We've already tried {e['c']} in this place.",
                "Another copy of the same letter would only build the same strings again." if first else "", KEY if first else 0.8)
    if k == 'record':
        return (f"The half is full: {path}. Mirror it to get {e['result'][-1]}.",
                "The mirror is free. There was nothing left to decide." if len(e['result']) == 1 else "",
                KEY if len(e['result']) == 1 else STEP)
    if k == 'back':
        return (f"Everything after {path} has been tried, so go back a step.", "", 0.7)
    n = len(e['result'])
    return (f"Done. {n} palindromes, and each was built exactly once.",
            note or "We arranged half the letters and never built a string that wasn't a palindrome.", END)


def build(s, subtitle, notes=None):
    events = trace(s)
    where, links, letter = layout(events)
    n, h = len(s), len(s) // 2
    sc = Scene('#267 Palindrome Permutation II: arrange half, then mirror', subtitle, side_width=230)
    legend = [(ACTIVE, 'letter just placed'), (style('window')[1], 'chosen so far'),
              (style('good')[1], 'finished'), (style('bad')[1], 'skipped copy')]
    seen, bad, done, skipped = {()}, set(), set(), False
    for e in events:
        k = e['kind']
        first = k == 'skip' and not skipped
        skipped = skipped or k == 'skip'
        if k == 'take':
            seen.add(e['at'])
        if k == 'skip':
            seen.add(e['node'])
            bad.add(e['node'])
        if k in ('record', 'back'):
            done.add(e['at'])
        cap, sub, hold = words(e, notes, first)
        chosen = [e['at'][:x] for x in range(len(e['at']) + 1)]
        if k in ('count', 'odd', 'middle', 'half'):
            rows = []
            for c, v in e['counts']:
                rows.append((c, f'{v} of them' if k != 'half' else f'{v // 2} in the half', 'gold' if v % 2 and k != 'count' else None))
            cells = list(s) if k in ('count', 'odd') else [None] * n
            st = {}
            if e['mid'] and k in ('middle', 'half'):
                cells[h], st[h] = e['mid'], 'gold'
            main = [ArrayView(cells, styles=st, title='s' if k in ('count', 'odd') else 'answer', cell=52, indices=False),
                    MapView(rows, 'Letters', headers=('letter', 'count'))]
            if k == 'half':
                main.insert(0, ArrayView(e['half'], styles={x: 'window' for x in range(h)}, title='half', cell=52, indices=False))
        else:
            styles = {x: 'good' for x in done}
            styles.update({x: 'bad' for x in bad})
            styles.update({x: 'window' for x in chosen})
            if k == 'record':
                styles.update({x: 'good' for x in chosen[1:]})
            if k == 'done':
                styles[()] = 'good'
            es = {(chosen[x], chosen[x + 1]): 'active' for x in range(len(chosen) - 1)}
            rings = [(e['at'], ACTIVE)] if k == 'take' else [(e['node'], REJECT)] if k == 'skip' else []
            tree = GraphView({x: where[x] for x in where if x in seen}, [x for x in links if x[1] in seen],
                             styles=styles, edge_styles=es, rings=rings, text=letter, height=250)
            cells, st = [None] * n, {}
            if e['mid']:
                cells[h], st[h] = e['mid'], 'gold'
            word = e['path'] if k != 'done' else e['result'][-1][:h]
            for x, c in enumerate(word):
                cells[x] = c
                st[x] = 'good' if k in ('record', 'done') else 'window'
                if k in ('record', 'done'):
                    cells[n - 1 - x], st[n - 1 - x] = c, 'good'
            if k == 'take':
                st[len(word) - 1] = 'active'
            main = [tree, ArrayView(cells, styles=st, title='answer', cell=48, indices=False)]
        side = StackView([(r, 'good') for r in e['result']], 'Palindromes', empty='(none yet)')
        sc.frame(main, cap, sub, hold, side=side, counters={'found': len(e['result'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                    # both wrong versions pass both samples
        assert plain_solution(s) == first_attempt(s, skip=False) == first_attempt(s, whole_middle=True) == want
    assert len(plain_solution(HARD_COPIES)) == 6 and len(first_attempt(HARD_COPIES, skip=False)) == 24
    assert len(plain_solution(HARD_MIDDLE)) == 6 and len(first_attempt(HARD_MIDDLE, whole_middle=True)) == 2
    return [
        (build(HARD_COPIES, f's = "{HARD_COPIES}". Hard example: repeated letters inside the half. Answer: 6 palindromes.', NOTES_COPIES),
         "The half has repeated letters in it. Trying every copy passes both samples, but here it returns 24 strings, "
         "with each palindrome listed four times. There are only 6."),
        (build(HARD_MIDDLE, f's = "{HARD_MIDDLE}". Hard example: three copies of the odd letter. Answer: 6 palindromes.', NOTES_MIDDLE),
         "One letter appears three times. Putting all three copies in the middle passes both samples, but here it finds "
         "only 2 palindromes. There are 6."),
    ]


def main():
    args = cli()
    sc = build(WORD, f's = "{WORD}". Find every palindrome that uses all of these letters.')
    finish(sc, 267, "Watch the first half fill up: the moment it's done, the second half is just its mirror image, with nothing left to decide.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
