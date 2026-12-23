#!/usr/bin/env python3
"""#132 Palindrome Partitioning II: a table of palindromes, then the fewest cuts for each prefix.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. For the longer hard examples the
table is shown a row at a time, stopping at the cells that look inside.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

WORD = 'aab'                                          # LeetCode example 1: answer 1
SAMPLES = [('aab', 1), ('a', 0), ('ab', 1)]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# 1) Biting the longest palindrome off the front takes aba and leaves c, a, b: 3 cuts. Answer 1.
HARD_FRONT = 'abacab'
# 2) Taking the longest palindrome anywhere picks aaaa and strands a and b: 2 cuts. Answer 1.
HARD_LONGEST = 'abaaaa'

# Notes replace the second caption line and hold the frame as a key moment.
# Keys: ('cell', i, j), ('row', i), ('whole', i), ('start', i), ('last', j, i).
NOTES_FRONT = {
    ('cell', 1, 5): "Five letters checked with one comparison and one lookup, because the inside was worked out one row ago.",
    ('whole', 2): "This is the piece a greedy cut would take, because it's the longest at the front. Here it's only one option.",
    ('last', 1, 5): "Only the first letter is in front of this piece, and it costs 0. A short first piece makes room for a long second one.",
    'done': "Cutting off the longest palindrome at the front gives aba | c | a | b, which is 3 cuts.",
}
NOTES_LONGEST = {
    ('cell', 2, 5): "This is the longest palindrome in the string. It's tempting to build the answer around it.",
    ('last', 2, 5): "Here's the tempting piece. What's left in front of it is ab, which needs a cut of its own.",
    ('last', 3, 5): "A shorter last piece wins, because aba in front of it is already a palindrome.",
    'done': "Starting from the longest palindrome gives a | b | aaaa, which is 2 cuts.",
}


class Solution:
    """The notebook's solution, to cross-check the traced run."""
    def minCut(self, s: str) -> int:
        n = len(s)
        is_pal = [[False]*n for _ in range(n)]
        for i in range(n-1, -1, -1):
            for j in range(i, n):
                is_pal[i][j] = s[i] == s[j] and (j - i <= 2 or is_pal[i+1][j-1])
        dp = list(range(n))
        for i in range(n):
            if is_pal[0][i]:
                dp[i] = 0
                continue
            for j in range(1, i+1):
                if is_pal[j][i]:
                    dp[i] = min(dp[i], dp[j-1] + 1)
        return dp[n-1]


def front_first(s):
    """First attempt: keep biting the longest palindrome off the front."""
    pieces = []
    while s:
        k = max(k for k in range(1, len(s) + 1) if s[:k] == s[:k][::-1])
        pieces.append(s[:k])
        s = s[k:]
    return pieces


def longest_first(s):
    """First attempt: take the longest palindrome anywhere, then do the same on each side."""
    if not s:
        return []
    size, start = max((j - i, -i) for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s[i:j] == s[i:j][::-1])
    i = -start
    return longest_first(s[:i]) + [s[i:i + size]] + longest_first(s[i + size:])


def trace(s, every):
    """every=True records each table cell and each last piece; False only the telling ones."""
    events, known, settled, came = [], set(), {}, {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, pal={c for c in known if is_pal[c[0]][c[1]]}, known=set(known),
                           settled=dict(settled), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    n = len(s)
    is_pal = [[False]*n for _ in range(n)]
    rec('start')
    for i in range(n-1, -1, -1):
        for j in range(i, n):
            is_pal[i][j] = s[i] == s[j] and (j - i <= 2 or is_pal[i+1][j-1])
            known.add((i, j))
            if every or (j - i > 2 and s[i] == s[j]):
                rec('cell', i=i, j=j, yes=is_pal[i][j])
            if not every and j == n-1:
                rec('row', i=i)
    dp = list(range(n))
    rec('cuts')
    for i in range(n):
        if is_pal[0][i]:
            dp[i] = 0
            settled[i], came[i] = 0, 0
            rec('whole', i=i)
            continue
        rec('worst', i=i, best=dp[i])
        for j in range(1, i+1):
            if is_pal[j][i]:
                old = dp[i]                                    # display only
                dp[i] = min(dp[i], dp[j-1] + 1)
                if dp[i] < old or i not in came:
                    came[i] = j
                rec('last', i=i, j=j, old=old, best=dp[i], front=dp[j-1])
            elif every:
                rec('no', i=i, j=j, best=dp[i])
        settled[i] = dp[i]
    ans = dp[n-1]
    pieces, end = [], n - 1
    while end >= 0:
        pieces.append((came[end], end))
        end = came[end] - 1
    rec('done', ans=ans, pieces=pieces[::-1])
    assert ans == Solution().minCut(s) == len(pieces) - 1
    assert all(s[a:b + 1] == s[a:b + 1][::-1] for a, b in pieces)
    return events


def plural(k):
    return f"{k} cut" if k == 1 else f"{k} cuts"


def words(e, s, notes):
    k, n = e['kind'], len(s)
    if k == 'start':
        return ("Step one: a table that says which pieces are palindromes. The row is where a piece starts, the column where it ends.",
                "Fill it from the bottom row up, so the inside of a piece is always worked out before the piece.", STEP)
    if k == 'cuts':
        return ("Step two: the fewest cuts for each prefix, from left to right.",
                "A prefix that's already a palindrome needs none. Otherwise, try every possible last piece.", STEP)
    if k == 'done':
        split = ' | '.join(s[a:b + 1] for a, b in e['pieces'])
        return (f"{split}. The answer is {plural(e['ans'])}.",
                notes.get('done', "Every last piece was tried, and each shorter answer was looked up, not worked out again."), END)
    if k == 'row':
        i = e['i']
        yes = [s[i:j + 1] for j in range(i, n) if (i, j) in e['pal']]
        listed = yes[0] if len(yes) == 1 else ', '.join(yes[:-1]) + ' and ' + yes[-1]
        cap = (f"Row {i}: of the pieces starting here, only {listed} is a palindrome." if len(yes) == 1
               else f"Row {i}: the palindromes starting here are {listed}.")
        note = notes.get(('row', i))
        return cap, note or '', KEY if note else STEP
    i = e['i']
    if k == 'cell':
        j, piece = e['j'], s[i:e['j'] + 1]
        note = notes.get((k, i, j))
        if i == j:
            return f"Row {i} starts with {piece} on its own. A single letter is always a palindrome.", '', QUICK if (i < n - 1) else STEP
        if s[i] != s[j]:
            return f"{piece}: the ends are {s[i]} and {s[j]}. They don't match, so it isn't a palindrome.", '', STEP
        if j - i <= 2:
            return f"{piece}: the ends match, and there's nothing inside left to check. It's a palindrome.", note or '', STEP
        inside = s[i + 1:j]
        end = "is a palindrome, so this one is too." if e['yes'] else "isn't a palindrome, so this one isn't either."
        return f"{piece}: the ends match. The table says {inside} {end}", note or '', KEY if note else STEP
    if k == 'whole':
        note = notes.get((k, i))
        cap = f"{s[:i + 1]} is a palindrome as it stands, so it needs 0 cuts."
        if not notes and i == 1:
            return cap, "Two letters in one piece. This stored 0 is about to be reused.", KEY
        return cap, note or '', KEY if note else STEP
    if k == 'worst':
        return (f"{s[:i + 1]} isn't a palindrome. Start from the worst case, a cut in every gap: {e['best']}.",
                "Now look for a better last piece.", STEP)
    if k == 'no':
        return f"Could the last piece be {s[e['j']:i + 1]}? The table says it isn't a palindrome, so no.", '', STEP
    j = e['j']
    total = e['front'] + 1
    cap = f"With {s[j:i + 1]} as the last piece: {plural(e['front'])} for {s[:j]}, plus 1, makes {total}."
    note = notes.get((k, j, i))
    if note:
        return cap, note, KEY
    if not notes:
        return cap, "The answer for aa was already stored, so this took one lookup and one addition.", KEY
    if total < e['old']:
        return cap, f"That beats {e['old']}, so keep it.", STEP
    return cap, f"No better than the {e['old']} we have.", STEP


def build(s, subtitle, notes=None):
    notes = notes or {}
    n = len(s)
    sc = Scene('#132 Palindrome Partitioning II: fewest cuts', subtitle, side_width=250)
    legend = [(ACTIVE, 'being checked'), (style('good')[1], 'palindrome'), (style('window')[1], 'already worked out')]
    for e in trace(s, every=not notes):
        k = e['kind']
        vals = [[('yes' if (r, c) in e['pal'] else 'no') if (r, c) in e['known'] else '' for c in range(n)] for r in range(n)]
        cells = {(r, c): 'good' if (r, c) in e['pal'] else 'muted' for r in range(n) for c in range(n)
                 if (r, c) in e['known'] or c < r}
        rings, arrows, letters, cuts, window, rows = [], [], {}, (), None, []
        if k == 'cell':
            i, j = e['i'], e['j']
            rings = [((i, j), ACTIVE)]
            letters = {x: 'window' for x in range(i, j + 1)}
            letters[i] = letters[j] = 'active'
            if j - i > 2 and s[i] == s[j]:
                cells[(i + 1, j - 1)] = 'window'
                arrows = [((i + 1, j - 1), (i, j))]
            rows = [('piece', s[i:j + 1], None), ('ends', f'{s[i]} and {s[j]}', 'active'),
                    ('inside', s[i + 1:j] or '-', 'window' if j - i > 2 else None),
                    ('palindrome', 'yes' if e['yes'] else 'no', 'good' if e['yes'] else 'bad')]
        elif k == 'row':
            i = e['i']
            rings = [((i, c), ACTIVE) for c in range(i, n)]
            letters = {x: 'active' if x == i else 'window' for x in range(i, n)}
        elif k in ('whole', 'worst'):
            i = e['i']
            letters = {x: 'good' if k == 'whole' else 'window' for x in range(i + 1)}
            rings = [((0, i), ACTIVE)]
        elif k in ('last', 'no'):
            i, j = e['i'], e['j']
            letters = {x: 'window' for x in range(j)}
            letters.update({x: 'active' for x in range(j, i + 1)})
            cuts, rings = (j,), [((j, i), ACTIVE)]
        elif k == 'done':
            for t, (a, b) in enumerate(e['pieces']):
                letters.update({x: ('good', 'gold', 'window')[t % 3] for x in range(a, b + 1)})
            cuts = tuple(a for a, _ in e['pieces'][1:])
        if k not in ('start', 'cell', 'row'):
            now = e.get('i')
            for x in range(n):
                if x in e['settled']:
                    hit = 'window' if k == 'last' and x == e['j'] - 1 else 'good' if x == now or (k == 'done' and x == n - 1) else None
                    rows.append((s[:x + 1], e['settled'][x], hit))
                elif x == now:
                    rows.append((s[:x + 1], f"{e['best']} so far", 'active'))
        side = MapView(rows, 'This piece' if k == 'cell' else 'Fewest cuts',
                       headers=('what', '') if k == 'cell' else ('prefix', 'cuts'), empty='(not started)')
        table = DPTableView(vals, row_labels=[f'{r} {c}' for r, c in enumerate(s)], col_labels=[f'{c} {x}' for c, x in enumerate(s)],
                            styles=cells, rings=rings, arrows=arrows, max_cell=64 if n < 4 else 52, font=14)
        cap, sub, hold = words(e, s, notes)
        sc.frame([ArrayView(list(s), styles=letters, cuts=cuts, cell=54 if n < 4 else 44), table], cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                           # both shortcuts pass all three samples
        assert Solution().minCut(s) == len(front_first(s)) - 1 == len(longest_first(s)) - 1 == want
    assert Solution().minCut(HARD_FRONT) == 1 and front_first(HARD_FRONT) == ['aba', 'c', 'a', 'b']
    assert Solution().minCut(HARD_LONGEST) == 1 and longest_first(HARD_LONGEST) == ['a', 'b', 'aaaa']
    return [
        (build(HARD_FRONT, 'Hard example: s = "abacab". The longest first bite is a mistake. Answer 1.', NOTES_FRONT),
         "Biting the longest palindrome off the front, again and again, passes all three LeetCode samples. Here it takes aba "
         "and needs 3 cuts. The answer is 1: a, then bacab."),
        (build(HARD_LONGEST, 'Hard example: s = "abaaaa". The longest palindrome of all is a trap. Answer 1.', NOTES_LONGEST),
         "Building the answer around the longest palindrome anywhere also passes the samples. Here that's aaaa, which strands "
         "a and b for 2 cuts. The answer is 1: aba, then aaa."),
    ]


def main():
    args = cli()
    sc = build(WORD, 's = "aab". The table answers "is it a palindrome?"; the list on the right counts cuts.')
    finish(sc, 132, "Watch the last step: the fewest cuts for `aa` was already stored, so adding `b` takes one lookup and one "
                    "addition.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
