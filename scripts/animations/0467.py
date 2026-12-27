#!/usr/bin/env python3
"""#467 Unique Substrings in Wraparound String: for each letter, keep the longest run that ends with it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. LeetCode's longest example has three letters, so the main
example is a longer one. The list of pieces is only shown, the solution never builds it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = 'zabbyza'
SAMPLES = [('a', 1), ('cac', 2), ('zab', 6)]
ALPHABET = 'abcdefghijklmnopqrstuvwxyz'

# Notes are keyed by (kind, index) or by the kind, and hold the frame.
NOTES_MAIN = {
    ('run', 1): "In the endless alphabet, there's an a after each z.",
    ('keep', 2): "One piece for each length, and there can't be another one with these lengths that ends with a b.",
    ('keep', 3): "The piece b is inside the longer run already. So nothing changes.",
    ('keep', 6): "a and za were there before. Only yza is new, and the number grows by exactly 1.",
}
# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
HARD_RUNS = 'abcbcd'                                    # 1) add up the pieces of each different run
NOTES_RUNS = {
    ('keep', 2): "Up to here, that's 6 pieces: all pieces of the run abc.",
    ('keep', 4): "bc is in both runs. If you count each run by itself, you count it twice.",
    'done': "Two runs with 6 pieces each would be 12. But b, c and bc are in both of them.",
}
HARD_LAST = 'wxyzyza'                                   # 2) store the last run instead of the longest
NOTES_LAST = {
    ('run', 4): "We've seen y before, at the end of a longer run.",
    ('keep', 4): "If you overwrite the 3 with this 1, you lose xy and wxy.",
    ('keep', 5): "The same here: overwriting would throw away xyz and wxyz.",
    'done': "Storing the last run instead of the longest would give 9.",
}


def by_runs(s):
    """First attempt: L * (L + 1) / 2 pieces for each different run."""
    runs = [s[0]]
    for a, b in zip(s, s[1:]):
        if (ord(b) - ord(a)) % 26 == 1:
            runs[-1] += b
        else:
            runs.append(b)
    return sum(len(r) * (len(r) + 1) // 2 for r in set(runs))


def by_last(s):
    """First attempt: each letter remembers its last run, not its longest."""
    last, run = {}, 0
    for i, c in enumerate(s):
        run = run + 1 if i and (ord(c) - ord(s[i - 1])) % 26 == 1 else 1
        last[c] = run
    return sum(last.values())


def pieces(s):
    """Every substring, looked up in the endless alphabet."""
    base = ALPHABET * (len(s) // 26 + 2)
    return {s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s[i:j] in base}


def trace(s):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findSubstringInWraproundString(self, s: str) -> int:
            longest = [0] * 26
            rec('start', i=None, run=0, longest=longest[:])
            run = 0

            for i in range(len(s)):
                letter = ord(s[i]) - ord('a')
                if i > 0 and (ord(s[i - 1]) - ord('a') + 1) % 26 == letter:
                    run += 1
                    rec('run', i=i, run=run, longest=longest[:])
                else:
                    run = 1
                    rec('run', i=i, run=run, longest=longest[:])
                old = longest[letter]                                           # display only
                longest[letter] = max(longest[letter], run)
                rec('keep', i=i, run=run, longest=longest[:], old=old)

            rec('done', i=None, run=run, longest=longest[:])
            return sum(longest)

    assert Solution().findSubstringInWraproundString(s) == len(pieces(s))
    return events


def an(c):
    return 'an ' + c if c in 'aefhilmnorsx' else 'a ' + c


def words(e, s, notes):
    k, i = e['kind'], e['i']
    note = notes.get((k, i), notes.get(k, ''))
    hold = KEY if note else STEP
    if k == 'start':
        return "For each letter, we want the longest run that ends with it.", note or "In a run, each letter follows the one before it in the alphabet.", KEY
    if k == 'done':
        nums = [x for x in e['longest'] if x]
        return f"Add up the numbers: {' + '.join(map(str, nums))} = {sum(nums)} different pieces.", note, END
    c = s[i]
    if k == 'run':
        if not i:
            return f"The first letter is {an(c)}. It's a run of length 1.", note, hold
        if e['run'] > 1:
            return f"The {c} comes right after the {s[i - 1]}, so the run grows to {e['run']}: {s[i - e['run'] + 1:i + 1]}.", note, hold
        return f"The {c} doesn't come right after the {s[i - 1]}. So a new run starts, with length 1.", note, hold
    piece = s[i - e['run'] + 1:i + 1]
    if e['old'] >= e['run']:
        return f"For {c}, we have a run of {e['old']} already. {e['run']} isn't longer, so {e['old']} stays.", note, KEY
    n = e['run']
    ends = [piece[-j:] for j in range(1, n + 1)]
    if n == 1:
        return f"For {c}, 1 is the longest so far. The only piece that ends with {c} is {c} itself.", note, hold
    return f"For {c}, {n} is the longest so far. {n} pieces end with {c}: {', '.join(ends[:-1])} and {ends[-1]}.", note, hold


def build(s, subtitle, notes):
    sc = Scene('#467 Wraparound String: count by last letter', subtitle, height=540, side_width=210)
    legend = [(ACTIVE, 'this letter, new pieces'), (style('window')[1], 'the current run'), (style('good')[1], 'pieces we have')]
    order = []
    for c in s:
        if c not in order:
            order.append(c)
    order.sort()
    for e in trace(s):
        k, i, run = e['kind'], e['i'], e['run']
        cap, sub, hold = words(e, s, notes)
        looks = {}
        if i is not None:
            looks = {j: 'window' for j in range(i - run + 1, i)}
            looks[i] = 'active'
        chips = []
        for c in order:
            n = e['longest'][ord(c) - 97]
            p = ord(c) - 97
            for m in range(1, n + 1):
                word = ''.join(ALPHABET[(p - j) % 26] for j in range(m - 1, -1, -1))
                chips.append((word, 'active' if k == 'keep' and c == s[i] and m > e['old'] else 'good'))
        rows = [(f'ends with {c}', e['longest'][ord(c) - 97] or '-', 'active' if i is not None and k == 'keep' and c == s[i] else None) for c in order]
        sc.frame([ArrayView(list(s), styles=looks, window=(i - run + 1, i) if i is not None else (0, -1), title='s', cell=54),
                  ChipsView(chips, 'Different pieces', '(none yet)', size=17)],
                 cap, sub, hold, side=MapView(rows, 'Longest run', ('', 'length')), legend=legend, counters={'run': run, 'pieces': sum(e['longest'])})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_runs(s) == by_last(s) == want == len(pieces(s))
    assert by_runs(HARD_RUNS) == 12 and len(pieces(HARD_RUNS)) == 9
    assert by_last(HARD_LAST) == 9 and len(pieces(HARD_LAST)) == 13
    return [
        (build(HARD_RUNS, 'Hard example: two runs that overlap. s = "abcbcd". Answer: 9.', NOTES_RUNS),
         "Split the string into runs, throw away equal runs, and add up the pieces of each. That passes all three of LeetCode's examples. "
         "But different runs can contain the same pieces. Here, you'd return 12 instead of 9."),
        (build(HARD_LAST, 'Hard example: the long run comes first. s = "wxyzyza". Answer: 13.', NOTES_LAST),
         "If each letter stores the last run instead of the longest one, all three of LeetCode's examples still pass. "
         "Here, y and z come up again in a shorter run, and you'd return 9 instead of 13."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 's = "zabbyza". Which pieces of it are in ...xyzabc...xyzabc... ?', NOTES_MAIN)
    finish(sc, 467, "Watch the number for each letter: it's the length of the longest run that ends there, and also the number of different pieces with this last letter.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
