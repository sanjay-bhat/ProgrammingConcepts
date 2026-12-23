#!/usr/bin/env python3
"""#273 Integer to English Words: read three digits at a time, then say which group they were.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

NUM = 1234567                                         # LeetCode example 3
SAMPLES = {123: 'One Hundred Twenty Three', 12345: 'Twelve Thousand Three Hundred Forty Five',
           NUM: 'One Million Two Hundred Thirty Four Thousand Five Hundred Sixty Seven'}

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# Notes are keyed by (kind, value), replace the second caption line and hold the frame.
# 1) Writing the scale word for every group, even an empty one.
HARD_EMPTY = 2000000018
NOTES_EMPTY = {
    ('skip', 1): "Nobody says two billion, no thousand. An empty group must not leave its scale word behind.",
    ('teen', 18): "Not ten eight. Everything below 20 has a word of its own, so look it up whole.",
    'done': "Write the scale word every time and you get Two Billion Million Thousand Eighteen.",
}
# 2) Always writing a space and the rest, even when the rest is nothing.
HARD_SPACES = 700013040
NOTES_SPACES = {
    ('tens', 40): "There's nothing after the 4, so no space either. A space here would end up at the very end of the answer.",
    ('hundreds', 700): "Nothing follows the hundreds, so it ends right there.",
    'done': "Always adding a space gives two spaces before Million and one at the end. It looks right on screen, and it's marked wrong.",
}

ONES = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine',
        'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen',
        'Seventeen', 'Eighteen', 'Nineteen']
TENS = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']
SCALES = ['', 'Thousand', 'Million', 'Billion']


def three(n, sloppy=False):
    """Words for a number below 1000. sloppy=True always adds a space and the rest, even an empty rest."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + (' ' + ONES[n % 10] if sloppy or n % 10 else '')
    return ONES[n // 100] + ' Hundred' + (' ' + three(n % 100, sloppy) if sloppy or n % 100 else '')


def plain_solution(num, every_scale=False, sloppy=False):
    """The notebook's method, to cross-check the traced run, with switches for the two first attempts."""
    if num == 0:
        return 'Zero'
    parts, i = [], 0
    while num:
        chunk = num % 1000
        if chunk or every_scale:
            words = [w for w in (three(chunk, sloppy), SCALES[i]) if w]
            parts += [' '.join(words)] if words else []
        num //= 1000
        i += 1
    return ' '.join(reversed(parts))


def trace(number):
    events, now = [], {'i': 0, 'chunk': None}

    def rec(kind, **kw):
        events.append(dict(kind=kind, parts=list(parts), **now, **kw))

    parts = []

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def numberToWords(self, num: int) -> str:
            nonlocal parts
            if num == 0:
                return 'Zero'
            ones = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine',
                    'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen',
                    'Seventeen', 'Eighteen', 'Nineteen']
            tens_w = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']
            scales = ['', 'Thousand', 'Million', 'Billion']

            def helper(n):
                try:                                                # so each step is tied to its return line
                    if n == 0: return ''
                    if n < 20: return ones[n]
                    if n < 100: return tens_w[n // 10] + (' ' + ones[n % 10] if n % 10 else '')
                    return ones[n // 100] + ' Hundred' + (' ' + helper(n % 100) if n % 100 else '')
                finally:
                    rec('teen' if 9 < n < 20 else 'one' if n < 10 else 'tens' if n < 100 else 'hundreds', n=n)

            parts = []
            rec('start')
            i = 0
            while num:
                chunk = num % 1000
                now.update(i=i, chunk=chunk)                        # display only
                rec('chunk')
                if chunk:
                    s = helper(chunk) + (' ' + scales[i] if scales[i] else '')
                    parts.append(s)
                    rec('part', s=s)
                else:                                               # display only
                    rec('skip')
                num //= 1000
                i += 1
            now.update(chunk=None)                                  # display only
            try:                                                    # so the step is tied to the return line
                return ' '.join(reversed(parts))
            finally:
                rec('done')

    ans = Solution().numberToWords(number)
    assert ans == plain_solution(number)
    return events


def words(e, number, notes):
    k, i, n = e['kind'], e['i'], e.get('n')
    note = (notes or {}).get('done' if k == 'done' else (k, n if n is not None else i))
    if k == 'start':
        return (f"Cut {number:,} into groups of three digits, starting from the right.",
                "We'll read one group at a time, and each group is only a number below 1,000.", STEP)
    if k == 'chunk':
        return (f"The {['last', 'next', 'next', 'next'][i]} three digits make {e['chunk']}.", "", 0.9)
    if k == 'skip':
        return (f"This group is all zeros, so write nothing at all. Not even {SCALES[i]}." if i else "This group is all zeros, so write nothing.",
                note or "", KEY if note else STEP)
    if k == 'one':
        return (f"{n} is just {ONES[n]}.", note or "", KEY if note else 0.9)
    if k == 'teen':
        return (f"{n} has a word of its own: {ONES[n]}.", note or "Everything below 20 is looked up whole.", KEY if note else STEP)
    if k == 'tens':
        a, b = TENS[n // 10], ONES[n % 10]
        return (f"{n} is {a} {b}." if b else f"{n} is just {a}.", note or ("A word for the tens, then a word for the ones." if b else ""), KEY if note else STEP)
    if k == 'hundreds':
        rest = n % 100
        return (f"{n} is {ONES[n // 100]} Hundred, " + (f"followed by the words for {rest}." if rest else "and nothing else."),
                note or "", KEY if note else STEP)
    if k == 'part':
        if not i:
            return ("That's the last group, so nothing goes after it.", "It will be the end of the answer.", STEP)
        return (f"This group counts the {SCALES[i].lower()}s, so put {SCALES[i]} after it.",
                "Inside the group, the words are the same as for any other number below 1,000." if i == 1 and notes is None else "",
                KEY if i == 1 and notes is None else STEP)
    return ("Read the groups from the top down, with one space between them. That's the answer.",
            note or "We built them from right to left, so they have to be turned round.", END)


def build(number, subtitle, notes=None):
    sc = Scene('#273 Integer to English Words: three digits at a time', subtitle, side_width=360)
    digits = str(number)
    size = len(digits)
    group = lambda x: (size - 1 - x) // 3                           # which group digit x belongs to
    cuts = [x for x in range(1, size) if group(x) != group(x - 1)]
    legend = [(ACTIVE, 'being read'), (style('good')[1], 'finished'), (style('window')[1], 'this group')]
    for e in trace(number):
        k, i, n = e['kind'], e['i'], e.get('n')
        st = {}
        for x in range(size):
            g = group(x)
            if k == 'done' or (k != 'start' and g < i) or (k == 'part' and g == i):
                st[x] = 'good' if int(digits[max(0, size - 3 * g - 3):size - 3 * g]) else 'muted'
            elif k != 'start' and g == i:
                st[x] = 'muted' if k == 'skip' else 'window'
        main = [ArrayView(list(digits), styles=st, cell=min(46, 430 // size), indices=False, cuts=cuts)]
        if e['chunk'] is not None:
            three_digits = f"{e['chunk']:03d}"
            cs = {x: 'window' for x in range(3)}
            if k == 'skip':
                cs = {x: 'muted' for x in range(3)}
            elif k == 'part':
                cs = {x: 'good' for x in range(3)}
            elif k == 'hundreds':
                cs[0] = 'active'
            elif k in ('tens', 'teen'):
                cs[1] = cs[2] = 'active'
            elif k == 'one':
                cs[2] = 'active'
            said = '(nothing)' if k == 'skip' else e['s'] if k == 'part' else three(n) if n is not None else '...'
            main.append(ArrayView(list(three_digits), styles=cs, subs={0: 'hundreds', 1: 'tens', 2: 'ones'}, cell=70, indices=False))
            main.append(TextView([(said, 'good' if k == 'part' else None)], title='Words for these digits', size=19))
        elif k == 'done':
            text, lines = ' '.join(reversed(e['parts'])).split(' '), ['']
            for w in text:
                if len(lines[-1]) + len(w) > 40:
                    lines.append('')
                lines[-1] += (' ' if lines[-1] else '') + w
            main.append(TextView([(x, 'good') for x in lines], title='The answer', size=19))
        cap, sub, hold = words(e, number, notes)
        sc.frame(main, cap, sub, hold, side=StackView([(s, 'good') for s in e['parts']], 'Finished groups', note='read from the top down', empty='(none yet)'),
                 counters={'group': f"{SCALES[i] or 'last three'}" if e['chunk'] is not None else '-'}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for num, want in SAMPLES.items():                          # both wrong versions pass all three samples
        assert plain_solution(num) == plain_solution(num, every_scale=True) == plain_solution(num, sloppy=True) == want
    assert plain_solution(HARD_EMPTY) == 'Two Billion Eighteen'
    assert plain_solution(HARD_EMPTY, every_scale=True) == 'Two Billion Million Thousand Eighteen'
    assert plain_solution(HARD_SPACES) == 'Seven Hundred Million Thirteen Thousand Forty'
    assert plain_solution(HARD_SPACES, sloppy=True) == 'Seven Hundred  Million Thirteen Thousand Forty '
    return [
        (build(HARD_EMPTY, f'num = {HARD_EMPTY}. Hard example: two groups are all zeros.', NOTES_EMPTY),
         "Two of the groups are all zeros. Writing the scale word for every group passes all three samples, but here it gives "
         "\"Two Billion Million Thousand Eighteen\". The answer is \"Two Billion Eighteen\"."),
        (build(HARD_SPACES, f'num = {HARD_SPACES}. Hard example: zeros inside the groups.', NOTES_SPACES),
         "The zeros sit inside the groups. Always adding a space and the rest passes all three samples, but here it leaves two "
         "spaces before Million and one at the end. The answer is \"Seven Hundred Million Thirteen Thousand Forty\"."),
    ]


def main():
    args = cli()
    sc = build(NUM, f'num = {NUM}. Write it in English words.')
    finish(sc, 273, "Watch 234 being read exactly like any other 234: the only thing that makes it thousands is one word added at the end.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
