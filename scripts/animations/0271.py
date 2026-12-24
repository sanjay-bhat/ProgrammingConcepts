#!/usr/bin/env python3
"""#271 Encode and Decode Strings: say how long the next string is, then count it off.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['Hello', 'World']                                        # LeetCode example 1
SAMPLES = [MAIN, ['']]

# Hard examples (interactive page only). Both first attempts pass both of LeetCode's examples.
# Notes are keyed by (kind of step, number of the string), or by the kind alone, and hold the frame.
# 1) Joining with a separator.
HARD_HASH = ['C#', '', '3#x']
NOTES_HASH = {
    'encode': "There are five # signs now. Three are ours, and two belong to the strings. How can that work?",
    ('take', 0): "The # at the end is part of the string. We never looked at it, we only counted two characters.",
    ('take', 1): "A length of 0 means: take nothing. That's how an empty string survives.",
    ('take', 2): "This string looks like one of our own labels. It doesn't matter, because we only count.",
    'done': "Join with a # and split at each #, and you'd get five strings back.",
}
# 2) The length without a sign after it.
HARD_DIGITS = ['12eggs', '7']
NOTES_DIGITS = {
    'encode': "Without our # sign, this would start with 612. How long would the first string be?",
    ('find', 0): "The # says where the number stops. The 1 behind it is part of the string.",
    ('take', 0): "The 12 belongs to the string, and it comes out unharmed.",
    'done': "Leave out the # sign, and you'd read a length of 612, and get one string back: eggs17.",
}


def join_and_split(strs):
    """First attempt 1: a separator between the strings."""
    return '#'.join(strs).split('#')


def bare_length(strs):
    """First attempt 2: the length, directly followed by the string."""
    s, i, out = ''.join(f'{len(x)}{x}' for x in strs), 0, []
    while i < len(s):
        digits = re.match(r'\d+', s[i:]).group()
        i += len(digits)
        out.append(s[i:i + int(digits)])
        i += int(digits)
    return out


def trace(strs):
    events = []
    st = dict(s='', i=0, result=[], n=0)

    def rec(kind, **kw):
        events.append(dict(kind=kind, s=st['s'], i=st['i'], result=list(st['result']), n=st['n'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Codec:
        def encode(self, strs):
            rec('start')
            try:                                                 # so the step is tied to the return line
                return ''.join(f'{len(s)}#{s}' for s in strs)
            finally:
                st['s'] = ''.join(f'{len(s)}#{s}' for s in strs)     # display only
                rec('encode')

        def decode(self, s):
            result = []
            st['result'] = result                                # display only
            i = 0
            rec('receive')
            while i < len(s):
                j = s.index('#', i)
                rec('find', j=j)
                length = int(s[i:j])
                rec('length', j=j, length=length)
                result.append(s[j + 1:j + 1 + length])
                rec('take', j=j, length=length)
                i = j + 1 + length
                st['i'], st['n'] = i, st['n'] + 1                # display only
                rec('jump', j=j, length=length)
            try:                                                 # so the step is tied to the return line
                return result
            finally:
                rec('done')

    codec = Codec()
    assert codec.decode(codec.encode(strs)) == strs
    return events


def words(e, strs, note):
    k, n = e['kind'], e['n']
    if k == 'start':
        return "Turn this list into one single string, and later back into the same list.", "The strings may contain any character. So no character is safe as a separator.", KEY
    if k == 'encode':
        return "In front of each string, write its length and a # sign. Then glue everything together.", note or "It's like a label on a parcel that says how much is inside.", KEY
    if k == 'receive':
        return "The other side only gets this one string. It starts reading at index 0.", "A label always starts at i.", STEP
    if k == 'find':
        return f"Look for the first # sign from index {e['i']} on. It's at index {e['j']}.", note or ("From here on there are only digits up to our own # sign. So it can't be the wrong one." if n == 0 else ''), KEY if note or n == 0 else STEP
    if k == 'length':
        return f"The label says {e['length']}. So the next string has {e['length']} character{'' if e['length'] == 1 else 's'}.", note, STEP
    if k == 'take':
        got = strs[n]
        return (f"Count off {e['length']}. That's the string {got}." if got else "Count off 0. That's an empty string.",
                note or ("We didn't look at the characters. We only counted them." if n == 0 else ''), KEY if note or n == 0 else STEP)
    if k == 'jump':
        end = e['i'] == len(e['s'])
        return (f"Jump behind it, to index {e['i']}. {'That is the end.' if end else 'The next label starts there.'}", '', STEP if n == 1 else 1.1)
    many = 'Both strings are back' if len(strs) == 2 else f"All {len(strs)} strings are back"
    return f"{many}, exactly as they were.", note or "Each character was written once and read once.", END


def build(strs, subtitle, notes=None):
    sc = Scene('#271 Encode and Decode Strings: a label with the length', subtitle)
    notes = notes or {}
    legend = [(style('gold')[1], 'label'), (style('good')[1], 'taken'), (ACTIVE, 'looking at')]
    named = lambda x: x if x else '(empty)'
    tint = lambda n: f'region{(1, 2, 4)[n]}'                     # not the gold of the labels
    owner, labels, at = {}, set(), 0                             # which characters are labels, and which belong to a string
    for n, x in enumerate(strs):
        width = len(str(len(x))) + 1
        labels.update(range(at, at + width))
        owner.update({p: n for p in range(at + width, at + width + len(x))})
        at += width + len(x)
    for e in trace(strs):
        k, i, n = e['kind'], e['i'], e['n']
        note = notes.get((k, n), notes.get(k, ''))
        cells, pointers = {}, {}
        if k in ('encode', 'done'):
            cells = {p: 'gold' if p in labels else tint(owner[p]) for p in range(len(e['s']))}
        elif k != 'start':
            cells = {p: 'muted' for p in range(i)}
            pointers = {'i': i} if i < len(e['s']) else {}
            if k in ('find', 'length', 'take'):
                j = e['j']
                pointers['j'] = j
                cells.update({p: 'gold' for p in range(i, j)})
                cells[j] = 'active' if k == 'find' else 'gold'
                if k == 'take':
                    cells.update({p: 'good' for p in range(j + 1, j + 1 + e['length'])})
        sent = [(named(x), tint(p)) for p, x in enumerate(strs)]
        got = [(named(x), tint(p)) for p, x in enumerate(e['result'])]
        cap, sub, hold = words(e, strs, note)
        main = [ChipsView(sent, title='The list')]
        if k != 'start':
            main.append(ArrayView(list(e['s']), cells, pointers, title='string'))
        if k not in ('start', 'encode'):
            main.append(ChipsView(got, title='Decoded so far' if k != 'done' else 'Decoded'))
        sc.frame(main, cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for strs in SAMPLES:                                         # both first attempts pass LeetCode's examples
        assert join_and_split(strs) == bare_length(strs) == strs
    assert join_and_split(HARD_HASH) == ['C', '', '', '3', 'x']
    assert bare_length(HARD_DIGITS) == ['eggs17']
    return [
        (build(HARD_HASH, 'Hard example: ["C#", "", "3#x"]. The strings contain # signs, and one is empty.', NOTES_HASH),
         "Join the strings with a sign in between, and split there later. That passes both of LeetCode's examples. But the strings may contain that sign "
         "themselves. With a # you'd get five strings back here, and not three. With the length in front, nobody has to look inside a string."),
        (build(HARD_DIGITS, 'Hard example: ["12eggs", "7"]. The strings start with digits.', NOTES_DIGITS),
         "Write the length in front, but leave out the # sign. It looks unnecessary, and both of LeetCode's examples pass. Here the length 6 and the 12 from "
         "the string grow together to 612. You'd get a single string back, eggs17. The # sign ends the number."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: ["Hello","World"]')
    finish(sc, 271, "Watch how the decoder takes a string: it reads the length, counts off that many characters, and never looks at what they are.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
