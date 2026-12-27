#!/usr/bin/env python3
"""#443 String Compression: one finger reads a whole group, the other one writes its short form.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = list('aabbccc')                                           # LeetCode example 1
SAMPLES = [('aabbccc', 'a2b2c3'), ('a', 'a'), ('abbbbbbbbbbbb', 'ab12')]

# The hard example (interactive page only). Counting each letter in the whole array passes all of
# LeetCode's examples, because no letter comes back there. Notes are keyed by (kind of step, how
# many of that kind) and hold the frame.
HARD = list('aabbbbbbbbbbacc')
HARD_NOTES = {
    ('start', 1): "There's a letter that comes back later, a group of ten, and a single one.",
    ('counted', 2): "Ten is the first size with two digits. And the second one is a 0, which mustn't get lost.",
    ('digit', 3): "Put 10 into one place, or peel the digits off from the back, and you'd get something else.",
    ('counted', 3): "This a has nothing to do with the two at the front. Count per letter, and you'd have three of them.",
    ('letter', 3): "The old b in this place is overwritten. It was counted long ago, so nothing is lost.",
    ('single', 1): "With a 1 behind it, somebody might read it as part of a number. The rule says: no number for one.",
    ('done', 1): "Count each letter in the whole array, and you'd get a3b10c2, with a length of 7.",
}


def by_new_string(chars):
    """The slow, certain answer: build the result somewhere else."""
    groups = [(c, len(list(g))) for c, g in itertools.groupby(chars)]
    return ''.join(c + (str(k) if k > 1 else '') for c, k in groups)


def count_per_letter(chars):
    """First attempt: one count for each letter in the whole array."""
    counts = {}
    for c in chars:
        counts[c] = counts.get(c, 0) + 1
    return ''.join(c + (str(k) if k > 1 else '') for c, k in counts.items())


def trace(given):
    chars = list(given)
    events = []
    st = dict(write=0, read=0, start=None, count=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, chars=list(chars), **{**st, **kw}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def compress(self, chars: List[str]) -> int:
            write = 0
            read = 0
            rec('start')

            while read < len(chars):
                start = read
                st.update(start=start, count=None)               # display only
                while read < len(chars) and chars[read] == chars[start]:
                    read += 1
                    st['read'] = read                            # display only
                    if read - start < 4:    # display only: hurry through long groups
                        rec('read')
                rec('counted', size=read - start)

                chars[write] = chars[start]
                write += 1
                st['write'] = write                              # display only
                rec('letter')

                count = read - start
                st['count'] = count                              # display only
                if count > 1:
                    for digit in str(count):
                        chars[write] = digit
                        write += 1
                        st['write'] = write                      # display only
                        rec('digit')
                else:
                    rec('single')
            try:                                                 # so the last step is tied to the return line
                return write
            finally:
                rec('done')

    n = Solution().compress(chars)
    assert ''.join(chars[:n]) == by_new_string(given)
    return events


ORDER = {1: 'first', 2: 'second', 3: 'third'}


def words(e, note, count, given):
    kind, read, write, start = e['kind'], e['read'], e['write'], e['start']
    hold = KEY if note else STEP
    if kind == 'start':
        return ("Two fingers on the same array. One reads ahead, the other one writes.",
                note or "First count a whole group, then write its short form.", KEY)
    if kind == 'done':
        return (f"Everything is read. The result takes {write} places, so return {write}.",
                note or "What's left behind them doesn't matter.", END)
    c = given[start]
    if kind == 'read':
        k = read - start
        return (f"A new group starts at place {start}: {c}." if k == 1 else f"Place {read - 1} holds another {c}, so read moves on."), note, 0.9 if not note else KEY
    if kind == 'counted':
        k = e['size']
        why = "the array ends here" if read == len(given) else f"the next one is {given[read]}"
        return (f"The group is over, because {why}. It has {k} character{'s' if k > 1 else ''}.",
                note or ("Only now do we write. All the places up to read have been counted, so they may be overwritten." if count == 1 else ''),
                KEY if note or count == 1 else STEP)
    if kind == 'letter':
        same = given[write - 1] == c and write - 1 == start
        return (f"Write the {c} at place {write - 1}." + (" It was there already, so nothing changes." if same else ''),
                note or ("The writing finger is falling behind. It never overtakes the reading one." if write - 1 < start and count == 3 else ''), hold)
    if kind == 'single':
        return f"The {c} is alone, so it gets no number.", note, hold
    digits = str(e['count'])
    at = write - start_of(e, given) - 1
    which = '' if len(digits) == 1 else f", the {ORDER[at]} digit of {digits},"
    return (f"Write {e['chars'][write - 1]}{which} at place {write - 1}.",
            note or ("The short form is never longer than the group, so there's always room." if count == 1 else ''), KEY if note or count == 1 else STEP)


def start_of(e, given):
    """Where the letter of the current group was written."""
    return len(by_new_string(given[:e['start']]))


def build(given, subtitle, notes=None):
    sc = Scene('#443 String Compression: one finger reads, one writes', subtitle, side_width=220, height=500)
    notes, counts = notes or {}, {}
    n = len(given)
    legend = [(style('good')[1], 'result'), (style('window')[1], 'group being counted'), (style('muted')[1], 'free to overwrite')]
    for e in trace(given):
        kind = e['kind']
        counts[kind] = counts.get(kind, 0) + 1
        note = notes.get((kind, counts[kind]), '')
        cells = {i: 'muted' for i in range(e['read'])}
        if e['start'] is not None and kind in ('read', 'counted'):
            cells.update({i: 'window' for i in range(e['start'], e['read'])})
        cells.update({i: 'good' for i in range(e['write'])})
        if kind in ('letter', 'digit'):
            cells[e['write'] - 1] = 'active'
        if kind == 'done':
            cells = {i: 'good' if i < e['write'] else 'muted' for i in range(n)}
        cap, sub, hold = words(e, note, counts[kind], given)
        size = None
        if e['start'] is not None and kind != 'done':
            size = e['read'] - e['start']
        rows = [('letter', given[e['start']] if size else '-', 'window'), ('counted', str(size or '-'), 'window'), ('write', str(e['write']), 'good')]
        sc.frame([ArrayView(e['chars'], cells, {} if kind == 'done' else {'read': e['read'], 'write': e['write']}, title='chars' if n < 10 else None),
                  TextView([''.join(e['chars'][:e['write']]) or '(nothing yet)'], title='The result so far', size=20)],
                 cap, sub, hold, legend=legend, side=MapView(rows, 'This group', headers=('', '')))
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for text, want in SAMPLES:                                   # the first attempt passes all of LeetCode's examples
        assert by_new_string(text) == count_per_letter(text) == want
    assert by_new_string(HARD) == 'a2b10ac2' and count_per_letter(HARD) == 'a3b10c2'
    return (build(HARD, 'Hard example: two a, ten b, one a, two c. Answer: 8, with a2b10ac2 in front.', HARD_NOTES),
            "Count each letter in the whole array, and all of LeetCode's examples pass, because no letter comes back later there. Here, the a does. "
            "You'd write a3b10c2, and return 7. The right result is a2b10ac2, with a length of 8.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: chars = ["a","a","b","b","c","c","c"]')
    finish(sc, 443, "Watch the writing finger. It only moves when a whole group has been counted, so it never touches anything that's still unread.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
