#!/usr/bin/env python3
"""#1400 Construct K Palindrome Strings: every lonely letter needs a middle.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The solution only says true or false. When it's true, the
script also builds one possible set of palindromes from the same counts, so there's something to see.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('annabelle', 2)                                          # LeetCode example 1
SAMPLES = [(MAIN, True), (('leetcode', 3), False), (('true', 4), True)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# 1) Checking only the lower limit.
HARD_TOO_MANY = ('racecar', 8)
NOTES_TOO_MANY = {
    'start': "racecar is a palindrome already. But we need 8 of them.",
    'check': "The lower limit is fine: one lonely letter, and room for eight. But there are only 7 letters.",
    'done': "Check only that there are enough middles, and you'd say true here.",
}
# 2) At most one palindrome for each different letter.
HARD_SPLIT = ('aabbbb', 5)
NOTES_SPLIT = {
    'start': "Only two different letters, but five palindromes. Can that work?",
    'check': "No letter is alone, so there's no lower limit to worry about. And 6 letters are enough for 5.",
    'split': "Three pairs would only give three palindromes. So we cut some of them. A single letter is a palindrome too.",
    'done': "Allow only one palindrome for each different letter, and you'd say false.",
}


def by_splitting(s, k):
    """The slow, certain answer: try every group that the first letter could belong to."""
    if not s or k <= 0:
        return not s and k == 0
    first, rest = s[0], s[1:]
    for pick in range(1 << len(rest)):
        group = first + ''.join(c for i, c in enumerate(rest) if pick >> i & 1)
        if sum(group.count(c) % 2 for c in set(group)) <= 1 and by_splitting(''.join(c for i, c in enumerate(rest) if not pick >> i & 1), k - 1):
            return True
    return False


def first_attempt(s, k, per_letter=False):
    odd = sum(s.count(c) % 2 for c in set(s))
    return odd <= k and (not per_letter or k <= len(set(s)))


def one_way(freq, k):
    """Build k palindromes from the counts. Yields (kind, letter, the palindromes so far)."""
    done = [c for c, f in freq.items() if f % 2]
    pairs = [c for c, f in freq.items() for _ in range(f // 2)]
    if done:
        yield 'middles', None, list(done)
    while len(done) < k:
        c = pairs.pop(0)
        if len(done) + 1 + len(pairs) >= k:
            done.append(c + c)
            yield 'pair', c, list(done)
        else:
            done += [c, c]
            yield 'split', c, list(done)
    for c in pairs:
        done[0] = c + done[0] + c
        yield 'wrap', c, list(done)
    assert len(done) == k and all(p == p[::-1] for p in done) and sorted(''.join(done)) == sorted(c for c, f in freq.items() for _ in range(f))


def trace(s, k):
    events, st = [], dict(freq={}, seen=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, freq=dict(st['freq']), seen=list(st['seen']), **kw))

    class Counter(dict):
        """Counts like Python's own, and records each letter and each look at a count."""

        def __init__(self, s):
            rec('start')
            for i, c in enumerate(s):
                self[c] = st['freq'][c] = self.get(c, 0) + 1
                rec('count', i=i, c=c)

        def values(self):
            for c, f in self.items():
                st['seen'].append(c)
                rec('look', c=c)
                yield f

    # ---- the notebook's solution, with a recording Counter ----
    class Solution:
        def canConstruct(self, s: str, k: int) -> bool:
            freq = Counter(s)
            odd = sum(1 for f in freq.values() if f % 2 == 1)

            try:                                                 # so the step is tied to the return line
                return odd <= k <= len(s)
            finally:
                ok = odd <= k <= len(s)
                rec('check', odd=odd, ok=ok)
                for kind, c, sofar in one_way(freq, k) if ok else ():
                    rec(kind, c=c, sofar=sofar, odd=odd, ok=ok)
                rec('done', odd=odd, ok=ok, sofar=sofar if ok else [])

    assert Solution().canConstruct(s, k) == by_splitting(''.join(sorted(s)), k)
    return events


def words(e, s, k, note):
    kind = e['kind']
    n = len(s)
    if kind == 'start':
        return f"Can we use all the letters of {s} to make {k} palindromes?", note or "Any order is fine. First, count how often each letter occurs.", KEY
    if kind == 'count':
        f = e['freq'][e['c']]
        return f"Letter {e['c']}: that's {f}.", "Two of the same letter are a pair." if f == 2 and sum(v == 2 for v in e['freq'].values()) == 1 else '', 0.6
    if kind == 'look':
        f = e['freq'][e['c']]
        if f % 2 == 0:
            return f"{e['c']} occurs {'twice' if f == 2 else f'{f} times'}. {'Both' if f == 2 else 'All'} have a partner.", '', 1.0
        lone = sum(e['freq'][c] % 2 for c in e['seen'])
        return (f"{e['c']} occurs {'once. It' if f == 1 else f'{f} times. One of them'} has no partner, so it needs a middle.",
                "A palindrome has only one middle. So each lonely letter needs a palindrome of its own." if lone == 1 else '', KEY if lone == 1 else 1.4)
    odd = e['odd']
    if kind == 'check':
        return (f"We need at least {odd or 1}, and we can make at most {n}. {k} is {'in between' if e['ok'] else 'too few' if k < odd else 'too many'}, so the answer is {str(e['ok']).lower()}.",
                note or "Now let's see what it could look like.", KEY)
    if kind == 'done':
        if e['ok']:
            return f"That's {k} palindromes, and every letter is used. True!", note or "The solution never builds them. It only knows that it can be done.", END
        return "The answer is false.", note, END
    c = e['c']
    if kind == 'middles':
        return f"Each lonely letter gets a palindrome of its own. That's {odd} so far.", note, 1.7
    if kind == 'pair':
        return f"We need {k}, so the pair {c} {c} stands alone. That's {len(e['sofar'])}.", note, 1.7
    if kind == 'split':
        return f"Cut a pair: {c} and {c}. That makes {len(e['sofar'])}.", note, KEY
    return f"Wrap the pair {c} {c} around the first one. It's still a palindrome.", note, 1.4


def build(case, subtitle, notes=None):
    s, k = case
    sc = Scene('#1400 Construct K Palindromes: every lonely letter needs a middle', subtitle)
    legend = [(style('good')[1], 'only pairs'), (ACTIVE, 'one is alone')]
    letters = list(dict.fromkeys(s))
    used = set()
    for e in trace(s, k):
        kind = e['kind']
        note = '' if kind in used else (notes or {}).get(kind, '')
        used.add(kind)
        cap, sub, hold = words(e, s, k, note)
        i = e.get('i', -1 if kind == 'start' else len(s))
        row = ArrayView(list(s), {j: 'active' if j == i else 'muted' if j < i else 'plain' for j in range(len(s))} if kind in ('start', 'count') else {}, indices=False, cell=46)
        marks = {}
        for j, c in enumerate(letters):
            if c in e['seen']:
                marks[0, j] = marks[1, j] = 'active' if e['freq'][c] % 2 else 'good'
            elif c == e.get('c'):
                marks[1, j] = 'window'
        table = DPTableView([[c if c in e['freq'] else None for c in letters], [e['freq'].get(c) for c in letters]], row_labels=['letter', 'count'],
                            styles=marks, rings=[((1, letters.index(e['c'])), CURSOR)] if kind == 'look' else (), max_cell=50, font=22, gap=6)
        views = [row, table]
        if 'sofar' in e and e['sofar']:
            views.append(ChipsView([(p, 'good') for p in e['sofar']], title='Palindromes', size=20))
        lonely = sum(e['freq'][c] % 2 for c in e['seen'])
        sc.frame(views, cap, sub, hold, legend=legend, counters={'alone': lonely, 'k': k, 'letters': len(s)})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for (s, k), want in SAMPLES:                                # both first attempts pass LeetCode's examples
        assert first_attempt(s, k) == first_attempt(s, k, per_letter=True) == want
    assert by_splitting(*HARD_TOO_MANY) is False and first_attempt(*HARD_TOO_MANY) is True
    assert by_splitting(*HARD_SPLIT) is True and first_attempt(*HARD_SPLIT, per_letter=True) is False
    return [
        (build(HARD_TOO_MANY, 'Hard example: s = "racecar", k = 8. Answer: false.', NOTES_TOO_MANY),
         "Count the lonely letters, and check that k is at least that many. That passes all three of LeetCode's examples. Here, it says true, although 7 letters "
         "can't make 8 palindromes. There's an upper limit too."),
        (build(HARD_SPLIT, 'Hard example: s = "aabbbb", k = 5. Answer: true.', NOTES_SPLIT),
         "Add an upper limit, but take the number of different letters. That also passes LeetCode's examples. Here, there are only two different letters, so you'd "
         "say false. But the same letter can be in several palindromes, and a pair can be cut in two."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "annabelle", k = 2')
    finish(sc, 1400, "Watch the b. It has no partner, so it can only be a middle. Each palindrome has just one of those, and that's where the lower limit comes from.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
