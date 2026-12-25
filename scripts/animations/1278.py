#!/usr/bin/env python3
"""#1278 Palindrome Partitioning III: first the cost of every part, then the best place for the last cut.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. While the costs are filled in, the cost table is the main
view. After that, the best results take its place, and the costs move to the side.
"""
import os
import sys
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('aabbc', 3)                                              # LeetCode example 2
SAMPLES = [(('abc', 2), 1), (MAIN, 0), (('leetcode', 8), 0)]

# Hard examples (interactive page only). Each breaks first attempts that pass all three of LeetCode's examples.
# Notes are keyed by 'one' (the whole string as one part) or 'done'.
# 1) "Exactly k parts" is not "at most k parts".
HARD_EXACT = ('level', 2)
NOTES_EXACT = {
    'one': "It's a palindrome already. But that's one part, and we need two.",
    'done': "If you accept fewer parts, you'd return 0. With exactly two parts, there's no way around two changes.",
}
# 2) Cut off the longest palindrome at the front, or count insertions, as in a similar problem.
HARD_FRONT = ('cabbage', 2)
NOTES_FRONT = {
    'one': "Only one part, so all three pairs have to match: c and e, a and g, b and a. None of them does.",
    'done': "Cut off the palindrome at the front, and you'd pay 3 for the rest. Pay 1 at the front, and the rest is free.",
}


def changes(t):
    return sum(t[i] != t[-1 - i] for i in range(len(t) // 2))


def insertions(t):
    """What the similar problem asks for: the fewest letters to insert."""
    return 0 if len(t) < 2 else insertions(t[1:-1]) if t[0] == t[-1] else 1 + min(insertions(t[1:]), insertions(t[:-1]))


def by_cutting(s, k, price=changes):
    """The slow, certain answer: every way to cut."""
    return min(sum(price(s[a:b]) for a, b in zip((0,) + q, q + (len(s),))) for q in combinations(range(1, len(s)), k - 1))


def from_the_front(s, k):
    """The greedy first attempt: always cut off the longest palindrome."""
    total = 0
    while k > 1:
        size = max(x for x in range(1, len(s) - k + 2) if not changes(s[:x]))
        s, k = s[size:], k - 1
    return total + changes(s)


def trace(s, k):
    events, st = [], {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, cost=[list(r) for r in st['cost']], dp=[list(r) for r in st['dp']] if 'dp' in st else None, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def palindromePartition(self, s: str, k: int) -> int:
            n = len(s)
            cost = [[0] * n for _ in range(n)]
            st['cost'] = cost                                   # display only
            rec('start')
            for length in range(2, n + 1):
                for i in range(n - length + 1):
                    j = i + length - 1
                    cost[i][j] = (0 if s[i] == s[j] else 1) + (cost[i+1][j-1] if length > 2 else 0)
                    rec('cost', a=i, b=j)

            INF = float('inf')
            dp = [[INF] * (k + 1) for _ in range(n + 1)]
            st['dp'] = dp                                       # display only
            dp[0][0] = 0
            rec('base')

            for j in range(1, k + 1):
                for i in range(j, n + 1):
                    for m in range(j - 1, i):
                        if dp[m][j - 1] < INF:
                            dp[i][j] = min(dp[i][j], dp[m][j-1] + cost[m][i-1])
                            rec('try', i=i, j=j, m=m, now=dp[i][j])

            try:                                                # so the step is tied to the return line
                return dp[n][k]
            finally:
                rec('done')

    assert Solution().palindromePartition(s, k) == by_cutting(s, k)
    return events


def parts_of(s, best, i, j):
    """The parts of the best result for the first i letters in j parts, as (from, to) with 'to' excluded."""
    out = []
    while j:
        m = best[i, j]
        out.append((m, i))
        i, j = m, j - 1
    return out[::-1]


def quoted(s, parts):
    return ' | '.join(f'"{s[a:b]}"' for a, b in parts)


def plural(x, word):
    return f"{x} {word}{'' if x == 1 else 's'}"


def build(case, subtitle, notes=None):
    s, k = case
    n, notes = len(s), notes or {}
    sc = Scene('#1278 Palindrome Partitioning III: where to put the last cut', subtitle, side_width=330)
    done_cost, best, tries = set(), {}, {}
    events = trace(s, k)

    def letters(looks, cuts=()):
        return ArrayView(list(s), looks, cuts=cuts, cell=52)

    def costs(looks, size=56):
        vals = [[(0 if a == b else e['cost'][a][b]) if a == b or (a, b) in done_cost else None for b in range(n)] for a in range(n)]
        shade = {(a, b): 'muted' for a in range(n) for b in range(a)}
        return DPTableView(vals, row_labels=[f'{a} {c}' for a, c in enumerate(s)], col_labels=[f'{b} {c}' for b, c in enumerate(s)], styles={**shade, **looks},
                           max_cell=size, font=19 if size > 46 else 16, gap=6, title='Changes for the part from row to column')

    def results(looks):
        vals = [['-' if e['dp'][i][j] == float('inf') else e['dp'][i][j] for i in range(n + 1)] for j in range(k + 1)]
        return DPTableView(vals, row_labels=[plural(j, 'part') for j in range(k + 1)], col_labels=[str(i) for i in range(n + 1)], styles=looks,
                           max_cell=52, font=20, gap=6, title='Fewest changes for the first 0, 1, 2, ... letters')

    side_note = TextView(['compare the outer two letters', 'differ: 1, equal: 0', 'then add the cost of the', 'part between them'], title='How to fill it')
    for x, e in enumerate(events):
        kind = e['kind']
        if kind == 'start':
            sc.frame([letters({}), costs({(a, a): 'good' for a in range(n)})], f"Cut \"{s}\" into exactly {plural(k, 'part')}, all of them palindromes. How many letters have to change?",
                     "First, write down what each possible part would cost. A single letter is always a palindrome, so it costs 0.", 3.8, side=side_note)
        elif kind == 'cost':
            a, b = e['a'], e['b']
            done_cost.add((a, b))
            same, inner = s[a] == s[b], b - a > 1
            looks = {(a, b): 'good'}
            if inner:
                looks[a + 1, b - 1] = 'window'
            row = {t: 'window' for t in range(a + 1, b)}
            row.update({a: 'good' if same else 'bad', b: 'good' if same else 'bad'})
            c = e['cost'][a][b]
            cap = f"\"{s[a:b + 1]}\": {s[a]} and {s[b]} {'are equal' if same else 'differ'}" + (f", and \"{s[a + 1:b]}\" costs {e['cost'][a + 1][b - 1]}. That makes {c}." if inner else f". That makes {c}.")
            whole = b - a == n - 1 and 'one' in notes
            first = len(done_cost) == 1
            sub = notes['one'] if whole else "One change is enough for a pair, because the two letters only have to be equal." if first else ''
            sc.frame([letters(row), costs(looks)], cap, sub, KEY if whole else 2.4 if first else 1.1, side=side_note)
        elif kind == 'base':
            sc.frame([letters({}), results({(0, 0): 'good'})], "Now the cuts. No letters in no parts costs nothing. That's the only thing we know at the start.",
                     "A dash means that it isn't possible, or that we haven't looked yet.", 2.3, side=costs({}, 46))
        elif kind == 'try':
            i, j, m = e['i'], e['j'], e['m']
            value = e['dp'][m][j - 1] + e['cost'][m][i - 1]
            if (i, j) not in best or value < tries[i, j]:
                best[i, j], tries[i, j] = m, value
            final = (i, j) == (n, k)
            if not final and m < i - 1:
                continue                                        # every try only for the last entry, otherwise the winner
            if not final:
                m = best[i, j]
            before = parts_of(s, best, m, j - 1)
            row = {t: 'window' for t in range(m)}
            row.update({t: 'good' for t in range(m, i)})
            row.update({t: 'muted' for t in range(i, n)})
            front, last = e['dp'][m][j - 1], e['cost'][m][i - 1]
            sub, hold = '', 1.4
            if j == 1:
                cap = f"{'The first letter' if i == 1 else f'First {i} letters'} in 1 part: \"{s[:i]}\" costs {last}."
                if i == 1:
                    sub, hold = "With only one part, there's nothing to cut. We can look the cost up in the table.", 2.3
            elif final:
                cap = f"All letters in {plural(j, 'part')}, last part \"{s[m:i]}\": {front} + {last} = {front + last}."
                if best[i, j] == m:
                    sub = f"The front is {quoted(s, before)}. This is the best cut so far."
                    hold = KEY if value == e['dp'][n][k] and all(q['now'] == value for q in events[x:] if q['kind'] == 'try') else 2.0
                else:
                    sub, hold = f"That's not better than {tries[i, j]}.", 1.5
            else:
                cap = f"First {plural(i, 'letter')} in {j} parts: the best last part is \"{s[m:i]}\", with {front} + {last} = {front + last}."
                if i == j == 2:
                    sub, hold = "Blue is everything before the last cut. Its best result is one row further up.", 2.3
            looks = {(j, i): 'good', (j - 1, m): 'window'}
            sc.frame([letters(row, cuts=[a for a, _ in before[1:]] + ([m] if m else [])), results(looks)], cap, sub, hold, side=costs({(m, i - 1): 'good'}, 46))
        else:
            parts = parts_of(s, best, n, k)
            row = {t: f'region{q}' for q, (a, b) in enumerate(parts) for t in range(a, b)}
            sc.frame([letters(row, cuts=[a for a, _ in parts[1:]]), results({(k, n): 'good'})], f"{quoted(s, parts)} needs {plural(e['dp'][n][k], 'change')}, and no other way to cut needs fewer.",
                     notes.get('done', "Every place for the last cut was tried, and every front was already the best one."), END, side=costs({(a, b - 1): 'good' for a, b in parts}, 46))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    at_most = lambda s, k: min(by_cutting(s, x) for x in range(1, k + 1))
    inserting = lambda s, k: by_cutting(s, k, insertions)
    for case, want in SAMPLES:
        assert by_cutting(*case) == at_most(*case) == inserting(*case) == from_the_front(*case) == want
    assert by_cutting(*HARD_EXACT) == 2 and at_most(*HARD_EXACT) == 0
    assert by_cutting(*HARD_FRONT) == 1 and from_the_front(*HARD_FRONT) == 3 and inserting(*HARD_FRONT) == 2
    return [
        (build(HARD_EXACT, 'Hard example: s = "level", k = 2. A palindrome that has to be cut anyway. Answer: 2.', NOTES_EXACT),
         "The word is a palindrome already, so is the answer 0? Only if you read \"exactly k parts\" as \"at most k parts\". "
         "That mistake passes all three of LeetCode's examples. Here, the cut destroys the palindrome, and the right answer is 2."),
        (build(HARD_FRONT, 'Hard example: s = "cabbage", k = 2. It pays to change a letter early. Answer: 1.', NOTES_FRONT),
         "Cutting off the longest palindrome at the front sounds sensible, and it passes all three of LeetCode's examples. Here, that's only the c, and the rest costs 3. "
         "If you count insertions and not changes, you pass the examples as well, and you'd return 2 here. The right answer is 1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: s = "aabbc", k = 3')
    finish(sc, 1278, "First, every possible part gets a price. Then watch the last cut: a blue front that's already solved, plus one green part.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
