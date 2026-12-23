#!/usr/bin/env python3
"""#214 Shortest Palindrome: match s against its own reverse to find the palindrome at its front.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

TEXT = 'aacecaaa'                                     # LeetCode example 1: aaacecaaa
SAMPLES = [(TEXT, 'aaacecaaa'), ('abcd', 'dcbabcd')]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, position), replace the second caption line and hold the frame.
# 1) Leaving out the '#': the match runs across the join and comes out longer than s.
HARD_JOIN = 'aabba'
NOTES_JOIN = {
    ('miss', 5): "This is the wall. Without it, the a from the reverse would come next, and the match could run across the join.",
    ('set', 10): "The last number is 2, for the aa. Without the hash it would be 6, which is longer than the string itself.",
    'done': "Leave the hash out, and you'd return abbaaabba, with an a too many.",
}
# 2) Counting matching letters with two pointers: 2 letters agree, but 'ad' isn't a palindrome.
HARD_COUNT = 'adcba'
NOTES_COUNT = {
    ('miss', 2): "The c doesn't match the start. Letters that agree only count if they're in one unbroken run.",
    ('set', 10): "Only the a. Counting agreeing letters with two pointers finds the d as well, and says 2.",
    'done': "Trust that 2, and you'd return abcadcba, which isn't even a palindrome.",
}


def plain_solution(s):
    """The notebook's solution, to cross-check the traced run."""
    rev = s[::-1]
    return rev[:len(s) - fail_table(s + '#' + rev)[-1]] + s


def fail_table(text):
    fail = [0] * len(text)
    for i in range(1, len(text)):
        j = fail[i - 1]
        while j > 0 and text[i] != text[j]:
            j = fail[j - 1]
        if text[i] == text[j]:
            j += 1
        fail[i] = j
    return fail


def brute(s):
    """Test every front part, longest first."""
    for k in range(len(s), -1, -1):
        if s[:k] == s[:k][::-1]:
            return s[k:][::-1] + s


def without_hash(s):
    """First attempt 1: glue s and its reverse together with nothing in between."""
    rev = s[::-1]
    return rev[:len(s) - fail_table(s + rev)[-1]] + s


def count_with_pointers(s):
    """First attempt 2: walk s backwards, move j forward on every match, and trust j."""
    j = 0
    for i in range(len(s) - 1, -1, -1):
        if s[i] == s[j]:
            j += 1
        if j == len(s):
            break
    return s[j:][::-1] + s


def trace(s):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def shortestPalindrome(self, s: str) -> str:
            rev = s[::-1]
            combined = s + '#' + rev
            rec('glue', text=combined)
            fail = [0] * len(combined)
            for i in range(1, len(combined)):
                j = fail[i - 1]
                while j > 0 and combined[i] != combined[j]:
                    was = j                                    # display only
                    j = fail[j - 1]
                    rec('fall', i=i, was=was, j=j, text=combined, fail=fail[:i])
                at = j                                         # display only
                if combined[i] == combined[j]:
                    j += 1
                fail[i] = j
                rec('set' if j else 'miss', i=i, at=at, j=j, text=combined, fail=fail[:i + 1])
            pal_len = fail[-1]
            rec('length', p=pal_len, text=combined, fail=fail[:])
            try:                                               # so the step is tied to the return line
                return rev[:len(s) - pal_len] + s
            finally:
                rec('done', p=pal_len, answer=rev[:len(s) - pal_len] + s)

    assert Solution().shortestPalindrome(s) == plain_solution(s) == brute(s)
    return events


def letters(n):
    return '1 letter' if n == 1 else f'{n} letters'


def words(e, s, notes, seen):
    k, own = e['kind'], notes is None
    note = (notes or {}).get(k if k in ('glue', 'length', 'done') else (k, e['i']))
    hold = KEY if note else STEP
    if k == 'glue':
        return ("Write the string, a hash, and then the string backwards.",
                "A palindrome at the front reads the same backwards, so it's at both ends of this text.", KEY)
    if k == 'fall':
        c = 'the hash' if e['text'][e['i']] == '#' else f"this {e['text'][e['i']]}"
        cap = f"After {letters(e['was'])}, {c} doesn't fit. Fall back to the next shorter start: {letters(e['j'])}."
        if e['j'] == 0:
            cap = f"After {letters(e['was'])}, {c} doesn't fit, and there's no shorter start to fall back to."
        if own and e['j'] and 'fall' not in seen:
            seen.add('fall')
            return cap, "Position 1 in the table says so: these letters end with one a, which is also how the text starts.", KEY
        return cap, note or '', KEY if note else 1.1
    if k == 'miss':
        i = e['i']
        if e['text'][i] == '#':
            return "Nothing equals the hash, so the match is 0 here.", note or "It's a wall: no match can run from one half into the other.", KEY
        return f"This {e['text'][i]} doesn't match the first letter, so write 0.", note or '', KEY if note else 0.9
    if k == 'set':
        c, j = e['text'][e['i']], e['j']
        cap = f"This {c} matches letter {e['at']}. So the last {letters(j)} here, {e['text'][:j]}, are also how the text starts." if j > 1 else \
            f"This {c} matches letter 0, the first one. Write 1."
        return cap, note or '', KEY if note else 1.0
    if k == 'length':
        p, n = e['p'], len(s)
        return (f"The last number is {p}. " + (f"The first {p} letters of s, {s[:p]}, are a palindrome." if p > 1 else f"Only the first letter of s, {s[0]}, is a palindrome."),
                f"That leaves {s[p:]}, which needs a mirror image in front.", KEY)
    return (f"Put {s[e['p']:][::-1]} in front: {e['answer']}.",
            note or "One pass over the glued text, and no letter was ever checked from scratch: O(n) time.", END)


def build(s, subtitle, notes=None):
    sc = Scene('#214 Shortest Palindrome: match it against its reverse', subtitle)
    legend = [(ACTIVE, 'this letter'), (style('gold')[1], 'compared with'), (style('good')[1], 'the two ends that match')]
    n, total, seen = len(s), 2 * len(s) + 1, set()
    size = min(56, (800 - 5 * total) // total)
    for e in trace(s):
        k = e['kind']
        if k == 'done':
            a, extra = e['answer'], n - e['p']
            st = {i: 'active' if i < extra else 'good' if i < extra + e['p'] else 'window' for i in range(len(a))}
            views = [ArrayView(list(a), st, title='answer', indices=False, cell=size),
                     ChipsView([('added in front', 'active'), ('palindrome at the front of s', 'good'), ('the rest of s', 'window')], title='What each part is')]
        else:
            text, st, ptr = e['text'], {n: 'gold' if k == 'glue' else 'muted'}, {}
            fail = e.get('fail', [])
            if k in ('fall', 'set', 'miss'):
                i, j = e['i'], e['j']
                if k == 'set':
                    st.update({x: 'good' for x in range(j)})
                    st.update({x: 'good' for x in range(i - j + 1, i + 1)})
                    ptr = {'i': i, 'j': e['at']}
                else:
                    st.update({x: 'good' for x in range(j)})
                    st.update({x: 'good' for x in range(i - j, i)})
                    st[j] = 'gold'
                    ptr = {'i': i, 'j': j}
                    st[i] = 'active'
            if k == 'length':
                st.update({x: 'good' for x in range(e['p'])})
                st.update({x: 'good' for x in range(total - e['p'], total)})
            ft = {}
            if k == 'fall':
                ft = {e['was'] - 1: 'gold'}
            elif k in ('set', 'miss'):
                ft = {e['i']: 'active'}
            elif k == 'length':
                ft = {total - 1: 'good'}
            table = fail + [None] * (total - len(fail))
            views = [ArrayView(list(text), st, pointers=ptr, title='text', cell=size),
                     ArrayView(table, {**{x: 'muted' for x in range(len(fail), total)}, **ft}, title='fail', indices=False, cell=size)]
        cap, sub, hold = words(e, s, notes, seen)
        sc.frame(views, cap, sub, hold, legend=legend if k != 'done' else None,
                 counters={'match': e['j']} if 'j' in e else {'match': e.get('p', 0)})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                    # both shortcuts pass both samples
        assert plain_solution(s) == without_hash(s) == count_with_pointers(s) == want
    assert plain_solution(HARD_JOIN) == 'abbaabba' and without_hash(HARD_JOIN) == 'abbaaabba'
    assert fail_table(HARD_JOIN + '#' + HARD_JOIN[::-1])[-1] == 2 and fail_table(HARD_JOIN + HARD_JOIN[::-1])[-1] == 6
    assert plain_solution(HARD_COUNT) == 'abcdadcba' and count_with_pointers(HARD_COUNT) == 'abcadcba'
    return [
        (build(HARD_JOIN, 'Hard example: s = "aabba". Here the hash in the middle matters. Answer "abbaabba".', NOTES_JOIN),
         "It starts and ends with the same letters. Glue the string to its reverse with no hash in between, and both samples pass, "
         "but here the match runs across the join and you return abbaaabba. The answer is abbaabba."),
        (build(HARD_COUNT, 'Hard example: s = "adcba". Letters that agree aren\'t always a palindrome. Answer "abcdadcba".', NOTES_COUNT),
         "Two letters agree when you walk in from the end, but they don't make a palindrome. Counting matches with two pointers passes "
         "both samples and returns abcadcba here. The answer is abcdadcba."),
    ]


def main():
    args = cli()
    sc = build(TEXT, 's = "aacecaaa". Add as few letters as possible in front to make a palindrome.')
    finish(sc, 214, "Watch the last number in the table: it's 7, so the first 7 letters are a palindrome already, and only one "
                    "letter has to be added.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
