#!/usr/bin/env python3
"""#537 Complex Number Multiplication: split at the plus, then multiply everything with everything.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('1+-1i', '1+-1i')                                       # LeetCode example 2
SAMPLES = [('1+1i', '1+1i', '0+2i'), (*MAIN, '0+-2i')]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by the kind of step and hold the frame.
# 1) Read fixed positions: the first character is the real part, and the imaginary part starts at the third.
HARD_DIGITS = ('12+3i', '3+-20i')
NOTES_DIGITS = {
    'parts1': "Read by fixed positions, the first part would be 1, and the second one +3. Nothing would crash.",
    'parts2': "The minus stays with the 20, because we cut only at the plus.",
    'done': "With fixed positions, the 12 would be read as a 1, and you'd get 63+-11i.",
}
# 2) Pair the wrong parts for the imaginary part: a * b + c * d.
HARD_PAIRS = ('-7+2i', '4+-5i')
NOTES_PAIRS = {
    'parts1': "This time, the first number starts with a minus. It simply belongs to the 7.",
    'ad': "One part from each number. Two parts of the same number never get multiplied.",
    'done': "Multiply the two parts of the same number, and the imaginary part would be -34. In LeetCode's examples, that mix-up can't be seen.",
}


def by_language(num1, num2):
    """An independent answer: Python's own complex numbers. They don't accept two signs in a row."""
    z = complex(num1.replace('+-', '-').replace('i', 'j')) * complex(num2.replace('+-', '-').replace('i', 'j'))
    return f'{round(z.real)}+{round(z.imag)}i'


def fixed_positions(num1, num2):
    """First attempt 1: one character for the real part, and the rest from the third character on."""
    a, b, c, d = int(num1[0]), int(num1[2:-1]), int(num2[0]), int(num2[2:-1])
    return f'{a * c - b * d}+{a * d + b * c}i'


def wrong_pairs(num1, num2):
    """First attempt 2: the imaginary part from a * b and c * d."""
    a, b, c, d = (int(x) for num in (num1, num2) for x in num[:-1].split('+'))
    return f'{a * c - b * d}+{a * b + c * d}i'


def trace(num1, num2):
    events = []
    st = {}

    def rec(kind, **kw):
        st.update(kw)
        events.append(dict(kind=kind, **st))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def complexNumberMultiply(self, num1: str, num2: str) -> str:
            def parts(num):
                real, imaginary = num[:-1].split('+')
                return int(real), int(imaginary)

            rec('start')
            a, b = parts(num1)
            rec('parts1', a=a, b=b)
            c, d = parts(num2)
            rec('parts2', c=c, d=d)
            real = a * c - b * d
            rec('ac')
            rec('bd')
            rec('real', real=real)
            imaginary = a * d + b * c
            rec('ad')
            rec('bc')
            rec('imaginary', imaginary=imaginary)
            try:                                                     # so the last step is tied to the return line
                return f'{real}+{imaginary}i'
            finally:
                rec('done', out=f'{real}+{imaginary}i')

    assert Solution().complexNumberMultiply(num1, num2) == by_language(num1, num2) == events[-1]['out']
    return events


def w(x):
    return f'({x})' if x < 0 else str(x)


def words(e, num1, num2, notes):
    k = e['kind']
    note = notes.get(k)
    if k == 'start':
        return "Two complex numbers as text. Each one has a real part, and an imaginary part that ends with an i.", "First, we have to find out where one part ends and the other one starts.", STEP
    if k in ('parts1', 'parts2'):
        num, x, y = (num1, e['a'], e['b']) if k == 'parts1' else (num2, e['c'], e['d'])
        return (f"Cut off the i, and split {num[:-1]} at the plus. The parts are {x} and {y}.", note or ("The first one is the real part, and the second one the imaginary part." if k == 'parts1' else ''),
                KEY if note else STEP)
    if k == 'done':
        return f"Put the two parts together again. The result is {e['out']}.", note or "The plus is always written, even if a minus follows. And a 0 is written too.", END
    a, b, c, d = (e[x] for x in 'abcd')
    if k == 'ac':
        return f"The two real parts: {w(a)} times {w(c)} is {a * c}. There's no i, so it's real.", note or '', KEY if note else STEP
    if k == 'bd':
        return (f"The two imaginary parts: {w(b)} times {w(d)} is {b * d}, and i times i is -1. So it counts as {-b * d}.", note or
                "Two quarter turns make a half turn, and that changes the sign. It's a real number again.", KEY)
    if k == 'real':
        return f"The real part of the result is {a * c} minus {w(b * d)}, and that's {e['real']}.", note or '', STEP
    if k == 'ad':
        return f"Now crosswise: {w(a)} times {w(d)} is {a * d}. It has one i, so it's imaginary.", note or '', KEY if note else STEP
    if k == 'bc':
        return f"And {w(b)} times {w(c)} is {b * c}. It has one i as well.", note or '', KEY if note else STEP
    return f"The imaginary part of the result is {a * d} plus {w(b * c)}, and that's {e['imaginary']}.", note or '', STEP


ORDER = ['start', 'parts1', 'parts2', 'ac', 'bd', 'real', 'ad', 'bc', 'imaginary', 'done']


def build(num1, num2, subtitle, notes):
    sc = Scene('#537 Complex Numbers: everything times everything', subtitle, width=900, height=600, side_width=250)
    legend = [(style('window')[1], 'real part'), (style('gold')[1], 'imaginary part'), (ACTIVE, 'this step')]
    for e in trace(num1, num2):
        k = e['kind']
        at = ORDER.index(k)

        def text(num, known, now):
            p = num.index('+')
            return {i: 'muted' if known and i in (p, len(num) - 1) else 'plain' if not known else 'window' if i < p else 'gold' for i in range(len(num))}
        a, b, c, d = (e.get(x) for x in 'abcd')
        cells = [[None] * 2 for _ in range(2)]
        looks = {(r, q): 'muted' for r in range(2) for q in range(2)}
        if at >= 3:
            cells[0][0], looks[0, 0] = a * c, 'window'
        if at >= 4:
            cells[1][1], looks[1, 1] = -b * d, 'window'
        if at >= 6:
            cells[0][1], looks[0, 1] = f'{a * d}i', 'gold'
        if at >= 7:
            cells[1][0], looks[1, 0] = f'{b * c}i', 'gold'
        rings = [(p, ACTIVE) for p in {'ac': [(0, 0)], 'bd': [(1, 1)], 'real': [(0, 0), (1, 1)], 'ad': [(0, 1)], 'bc': [(1, 0)], 'imaginary': [(0, 1), (1, 0)]}.get(k, [])]
        rows = [[str(a) if at >= 1 else '?', f'{b}i' if at >= 1 else '?'], [str(c) if at >= 2 else '?', f'{d}i' if at >= 2 else '?']]
        table = DPTableView(cells, row_labels=rows[0], col_labels=rows[1], styles=looks, rings=rings, max_cell=74)
        side = []
        if at >= 5:
            side.append(('real', e['real'], 'window'))
        if at >= 8:
            side.append(('imaginary', e['imaginary'], 'gold'))
        if k == 'done':
            side.append(('text', e['out'], 'good'))
        cap, sub, hold = words(e, num1, num2, notes)
        sc.frame([ArrayView(list(num1), styles=text(num1, at >= 1, k == 'parts1'), title='num1', indices=False, cell=42),
                  ArrayView(list(num2), styles=text(num2, at >= 2, k == 'parts2'), title='num2', indices=False, cell=42), table],
                 cap, sub, hold, legend=legend, side=MapView(side, 'The result', headers=('part', 'value'), empty='(nothing yet)'))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for num1, num2, want in SAMPLES:
        assert by_language(num1, num2) == fixed_positions(num1, num2) == wrong_pairs(num1, num2) == want
    assert by_language(*HARD_DIGITS) == '96+-231i' and fixed_positions(*HARD_DIGITS) == '63+-11i'
    assert by_language(*HARD_PAIRS) == '-18+43i' and wrong_pairs(*HARD_PAIRS) == '-18+-34i'
    return [
        (build(*HARD_DIGITS, 'Hard example: 12+3i times 3+-20i. Answer: 96+-231i.', NOTES_DIGITS),
         "Take the first character as the real part, and everything from the third one on as the imaginary part. That passes both of LeetCode's examples, because "
         "their numbers have one digit. Here, the 12 has two, and without any error you'd get 63+-11i. The right answer is 96+-231i."),
        (build(*HARD_PAIRS, 'Hard example: -7+2i times 4+-5i. Answer: -18+43i.', NOTES_PAIRS),
         "Multiply the two parts of the same number for the imaginary part. That passes both of LeetCode's examples, because there, both numbers are the same. "
         "Here, you'd get -18+-34i. The right answer is -18+43i."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'LeetCode example 2: num1 = "1+-1i", num2 = "1+-1i".', {})
    finish(sc, 537, "Watch the two imaginary parts. Their product comes with i twice, so it changes its sign and joins the real part.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
