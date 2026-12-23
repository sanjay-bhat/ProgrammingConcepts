#!/usr/bin/env python3
"""#394 Decode String: put the unfinished text on a pile at [, and take it back at ].

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = '3[a2[c]]'                                               # LeetCode example 2
SAMPLES = [('3[a]2[bc]', 'aaabcbc'), (MAIN, 'accaccacc'), ('2[abc]3[cd]ef', 'abcabccdcdcdef')]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by position in the string, or 'done', and hold the frame.
# 1) Reading only one digit of a count.
HARD_DIGITS = '2[b12[a]]'
NOTES_DIGITS = {
    3: "So far it looks like one a. But the number isn't finished.",
    4: "The 1 becomes 10, and the 2 is added. If each digit replaced the one before, the count would be 2 now.",
    7: "Twelve times a, after the b. With only the last digit, there would be two.",
    'done': "Reading only one digit gives baabaa.",
}
# 2) Pushing the text only if there is some.
HARD_EMPTY = 'x2[3[y]]'
NOTES_EMPTY = {
    4: "The text is empty, and it still goes on the pile. Skip it, and the two brackets share a single text.",
    6: "The inner bracket gets its own empty text back. If that had been skipped, it would take the x.",
    7: "The x comes back now, once. It stands outside, so it isn't repeated.",
    'done': "If the empty text isn't pushed, the x lands inside the group, and you get xyyyxyyy.",
}


def by_replacing(s):
    """The slow, certain answer: write out an innermost group until no bracket is left."""
    while '[' in s:
        s = re.sub(r'(\d+)\[([a-z]*)\]', lambda m: int(m[1]) * m[2], s)
    return s


def one_digit(s):
    """First attempt 1: num = digit."""
    stack, cur, num = [], '', 0
    for c in s:
        if c.isdigit():
            num = int(c)
        elif c == '[':
            stack.append((cur, num))
            cur, num = '', 0
        elif c == ']':
            prev, repeat = stack.pop()
            cur = prev + cur * repeat
        else:
            cur += c
    return cur


def skip_empty(s):
    """First attempt 2: two stacks, and an empty text isn't pushed."""
    texts, counts, cur, num = [], [], '', 0
    for c in s:
        if c.isdigit():
            num = num * 10 + int(c)
        elif c == '[':
            if cur:
                texts.append(cur)
            counts.append(num)
            cur, num = '', 0
        elif c == ']':
            cur = (texts.pop() if texts else '') + cur * counts.pop()
        else:
            cur += c
    return cur


def trace(s):
    events = []
    st = {'i': None}

    def rec(kind, stack, cur, num, **kw):
        events.append(dict(kind=kind, stack=list(stack), cur=cur, num=num, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def decodeString(self, s: str) -> str:
            stack = []
            cur = ""
            num = 0
            rec('start', stack, cur, num)
            for c in s:
                st['i'] = 0 if st['i'] is None else st['i'] + 1
                if c.isdigit():
                    num = num * 10 + int(c)
                    rec('digit', stack, cur, num)
                elif c == '[':
                    stack.append((cur, num))
                    rec('push', stack, cur, num)
                    cur = ""
                    num = 0
                    rec('clear', stack, cur, num)
                elif c == ']':
                    inner = cur
                    prev, repeat = stack.pop()
                    rec('pop', stack, cur, num, prev=prev, repeat=repeat)
                    cur = prev + cur * repeat
                    rec('join', stack, cur, num, prev=prev, repeat=repeat, inner=inner)
                else:
                    cur += c
                    rec('letter', stack, cur, num)
            st['i'] = None
            rec('done', stack, cur, num)
            return cur

    assert Solution().decodeString(s) == by_replacing(s)
    return events


def say(t):
    return t if t else 'the empty text'


def words(e, s, note, seen):
    k = e['kind']
    first = k not in seen
    seen.add(k)
    c = s[e['i']] if e['i'] is not None else ''
    if k == 'start':
        return "Read the string once, from left to right.", "The text is empty, there's no count yet, and the pile is empty.", 2.0
    if k == 'digit':
        return f"{c} is a digit. The count is {e['num']} now.", note or ("Ten times the old count, plus the digit." if first else ''), KEY if note else 1.4
    if k == 'push':
        cap = f"An opening bracket: put {say(e['cur'])} and the count {e['num']} on the pile."
        return cap, note or "This text isn't finished, but something smaller has to be done first.", KEY if note or first or e['cur'] else 1.8
    if k == 'clear':
        return "Start with an empty text for the inside of the bracket.", '', 1.0
    if k == 'letter':
        return f"{c} is a letter. Add it to the text: {e['cur']}.", '', 1.2
    if k == 'pop':
        return (f"A closing bracket. Take the top of the pile: {say(e['prev'])}, and {e['repeat']} times.",
                "The bracket that was opened last is closed first, so it's always the top one." if first else '', KEY if first else 1.7)
    if k == 'join':
        what = f"{e['prev']}, then {e['inner']} {e['repeat']} times" if e['prev'] else f"{e['inner']}, {e['repeat']} times"
        return f"Write {what}: {e['cur']}.", note or "Only the inner text is repeated.", KEY if note else 2.0
    return f"The string is over and the pile is empty. The answer is {e['cur']}.", note or "Each bracket was opened once and closed once.", END


def build(s, subtitle, notes=None):
    sc = Scene('#394 Decode String: put the unfinished text aside', subtitle)
    legend = [(ACTIVE, 'being read'), (style('window')[1], 'going to or from the pile'), (style('good')[1], 'just written')]
    seen = set()
    for e in trace(s):
        k, i = e['kind'], e['i']
        note = (notes or {}).get('done' if k == 'done' else i if k in ('digit', 'push', 'join') else None, '')
        st = {j: 'muted' for j in range(len(s) if i is None and k == 'done' else i or 0)}
        if i is not None:
            st[i] = 'active'
        cur = f'cur = "{e["cur"]}"'
        look = 'good' if k in ('letter', 'join', 'done') else 'window' if k == 'push' else 'plain'
        lines = [(cur, look), (f'num = {e["num"]}', 'active' if k == 'digit' else 'window' if k == 'push' else 'plain')]
        if k == 'pop':
            lines += ['', (f'next: "{e["prev"]}" + "{e["cur"]}" * {e["repeat"]}', 'window')]
        elif k == 'join':
            lines += ['', (f'= "{e["prev"]}" + "{e["inner"]}" * {e["repeat"]}', 'good')]
        pile = [f'"{t}"  then x {n}' for t, n in e['stack']]
        if k == 'push':
            pile[-1] = (pile[-1], 'window')
        cap, sub, hold = words(e, s, note, seen)
        sc.frame([ArrayView(list(s), styles=st, pointers={'c': i}, title='s', cell=48), TextView(lines, title='Now', size=20)],
                 cap, sub, hold, side=StackView(pile, title='The pile (stack)', note='text before the bracket, and the count'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert one_digit(s) == skip_empty(s) == by_replacing(s) == want
    assert by_replacing(HARD_DIGITS) == ('b' + 'a' * 12) * 2 and one_digit(HARD_DIGITS) == 'baabaa'
    assert by_replacing(HARD_EMPTY) == 'xyyyyyy' and skip_empty(HARD_EMPTY) == 'xyyyxyyy'
    return [
        (build(HARD_DIGITS, f'Hard example: s = "{HARD_DIGITS}". A count with two digits.', NOTES_DIGITS),
         "All of LeetCode's examples have counts with one digit, so it works to keep only the last one. Here that turns 12 into 2, and you'd "
         "get baabaa. The answer is a b and twelve a's, written twice."),
        (build(HARD_EMPTY, f'Hard example: s = "{HARD_EMPTY}". There is no text between the two brackets. Answer: xyyyyyy.', NOTES_EMPTY),
         "It's tempting to put the text on the pile only if there is some. Then the inner bracket takes back the x, which belongs to the outer "
         "one, and you'd get xyyyxyyy. The answer is xyyyyyy, with a single x."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f's = "{MAIN}"')
    finish(sc, 394, "Watch the second opening bracket: the a isn't finished, so it goes on the pile and comes back when the inner bracket closes.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
