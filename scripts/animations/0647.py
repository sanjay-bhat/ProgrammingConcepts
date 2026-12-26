#!/usr/bin/env python3
"""#647 Palindromic Substrings: stand on every middle, open outwards, count every step that matches.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

S = 'aaa'                                                 # LeetCode example 2: 6
SAMPLES = [('abc', 3), ('aaa', 6)]

# Notes are keyed by ('match' or 'stop', left, right), replace the second caption line and hold the frame.
MAIN_NOTES = {
    ('match', 0, 1): "This middle has no letter on it at all. Leave the gaps out and every even-length palindrome goes missing.",
    ('match', 0, 2): "We only compared the two outer letters. The one between them was already counted a step ago.",
    'done': "Five middles that count, and every step that matched was one palindrome.",
}
# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) Comparing only the first and the last letter of each substring.
HARD1 = 'abacab'
NOTES1 = {
    ('stop', 1, 3): "So \"abaca\" is no palindrome, although it starts and ends with an a. Comparing only the ends would count it.",
    ('match', 2, 4): "The c is a better middle. An a on each side.",
    ('match', 1, 5): "And a b on each side of that. Five letters, and we only ever looked at one pair at a time.",
    'done': "Comparing only the first and last letter of each piece answers 10. The extra one is \"abaca\".",
}
# 2) Counting the substrings that also appear in the reversed string.
HARD2 = 'abccdba'
NOTES2 = {
    ('stop', 0, 1): "\"ab\" isn't a palindrome. It does appear in the reversed string, but that one is the \"ba\" from the other end.",
    ('match', 2, 3): "The two c's share a gap in the middle. This is the only palindrome here with more than one letter.",
    ('stop', 1, 4): "It looked so close. The a's match and the b's match, but the d is in the way.",
    ('stop', 5, 6): "The same trick again: \"ba\" also appears in the reversed string, and it isn't a palindrome.",
    'done': "Counting what also appears in the reversed string answers 10, because it lets \"ab\" and \"ba\" through.",
}


def plain_solution(s):
    """The notebook's solution, to cross-check the traced run."""
    def expand(left, right):
        found = 0
        while left >= 0 and right < len(s) and s[left] == s[right]:
            found += 1
            left -= 1
            right += 1
        return found
    count = 0
    for i in range(len(s)):
        count += expand(i, i)
        count += expand(i, i + 1)
    return count


def pieces(s):
    return [s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)]


def ends_match(s):
    """First attempt 1: a piece counts if its first and last letters are the same."""
    return sum(p[0] == p[-1] for p in pieces(s))


def in_reverse(s):
    """First attempt 2: a piece counts if it also appears in the reversed string."""
    return sum(p in s[::-1] for p in pieces(s))


def trace(s):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def countSubstrings(self, s: str) -> int:
            seen = []                                         # display only
            def expand(left: int, right: int) -> int:
                found = 0
                mid = (left, right)                           # display only
                while left >= 0 and right < len(s) and s[left] == s[right]:
                    found += 1
                    seen.append((left, right))                # display only
                    rec('match', left=left, right=right, mid=mid, seen=seen[:], found=found)
                    left -= 1
                    right += 1
                rec('stop', left=left, right=right, mid=mid, seen=seen[:], found=found)
                return found

            count = 0
            rec('start', left=None, right=None, mid=None, seen=[], found=0)
            for i in range(len(s)):
                count += expand(i, i)
                count += expand(i, i + 1)
            rec('done', left=None, right=None, mid=None, seen=seen[:], found=0)
            assert count == len(seen)
            return count

    assert Solution().countSubstrings(s) == plain_solution(s)
    return events


def words(e, s, notes):
    k, l, r = e['kind'], e['left'], e['right']
    note = notes.get('done' if k == 'done' else (k, l, r))
    if k == 'start':
        return "Every palindrome has a middle: a letter, or the gap between two letters.", "We'll stand on each middle in turn and open outwards.", STEP
    if k == 'done':
        return f"The string has {len(e['seen'])} palindromic substrings.", note, END
    a, b = e['mid']
    if k == 'match':
        if l == r:
            cap = f"The middle is letter {l}. A single \"{s[l]}\" is a palindrome."
        else:
            cap = f"Positions {l} and {r} are both \"{s[l]}\", so \"{s[l:r + 1]}\" is a palindrome."
        return cap, note or '', KEY if note else 0.9 if l == r else STEP
    if l < 0 or r >= len(s):
        if a != b and b >= len(s):
            cap = "There's no gap after the last letter, so there's nothing to open."
        else:
            cap = "One step further out is off the string. This middle is finished."
    else:
        what = f"the gap between {a} and {b}" if a != b else f"letter {a}"
        cap = (f"The gap between {a} and {b} has \"{s[a]}\" and \"{s[b]}\" beside it. They don't match." if a != b and not e['found']
               else f"One {'more ' if e['found'] > 1 or a != b else ''}step out from {what}: \"{s[l]}\" and \"{s[r]}\" don't match. Stop.")
    return cap, note or '', KEY if note else QUICK * 2


def build(s, subtitle, notes):
    n = len(s)
    sc = Scene('#647 Palindromic Substrings: count from the middle', subtitle, side_width=310, height=520)
    legend = [(style('good')[1], 'a palindrome'), (ACTIVE, 'the middle'), (REJECT, "don't match")]
    for e in trace(s):
        k, l, r = e['kind'], e['left'], e['right']
        st, ptr, cuts = {}, {}, ()
        if k in ('match', 'stop'):
            a, b = e['mid']
            inner = (l, r) if k == 'match' else (l + 1, r - 1)
            for x in range(inner[0], inner[1] + 1):
                st[x] = 'good'
            if k == 'stop' and l >= 0 and r < n:
                st[l] = st[r] = 'bad'
            if a != b and b < n:
                cuts = (b,)
            elif a == b and k == 'stop':
                st[a] = 'active'
            ptr = {'left': l, 'right': r}
        cap, sub, hold = words(e, s, notes)
        arr = ArrayView(list(s), styles=st, pointers=ptr, cuts=cuts, cell=62)
        new = len(e['seen']) - 1 if k == 'match' else -1
        chips = ChipsView([(s[x:y + 1], 'good' if i == new or k == 'done' else None) for i, (x, y) in enumerate(e['seen'])],
                          title='Palindromes found', max_rows=5)
        sc.frame([arr], cap, sub, hold, side=chips, counters={'count': len(e['seen'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                    # both shortcuts pass both samples
        assert plain_solution(s) == ends_match(s) == in_reverse(s) == want
    assert plain_solution(HARD1) == 9 and ends_match(HARD1) == 10
    assert plain_solution(HARD2) == 8 and in_reverse(HARD2) == 10
    return [
        (build(HARD1, 's = "abacab". One piece starts and ends with the same letter and still isn\'t a palindrome. Answer 9.', NOTES1),
         "A palindrome starts and ends with the same letter, but that isn't enough. Checking only the ends passes both samples "
         "and answers 10 here, because it lets \"abaca\" through. The answer is 9."),
        (build(HARD2, 's = "abccdba". It starts with ab and ends with ba, but the middle is broken. Answer 8.', NOTES2),
         "Reversing the string and counting the pieces that appear in both passes both samples. Here it answers 10, because "
         "\"ab\" finds the \"ba\" from the far end. The answer is 8."),
    ]


def main():
    args = cli()
    sc = build(S, 's = "aaa". Count every stretch that reads the same in both directions.', MAIN_NOTES)
    finish(sc, 647, "Watch the middle letter open twice: \"a\" was already counted, so one look at the two outer letters is enough to count \"aaa\".",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
