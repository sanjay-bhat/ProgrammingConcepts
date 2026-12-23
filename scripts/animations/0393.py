#!/usr/bin/env python3
"""#393 UTF-8 Validation: the first bits of a byte say how many more to wait for.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = [197, 130, 1]                                            # LeetCode example 1
SAMPLES = [(MAIN, True), ([235, 140, 4], False)]
PATTERNS = [('0', 'on its own'), ('110', '1 more'), ('1110', '2 more'), ('11110', '3 more'), ('10', 'follows')]
MASKS = {'0': 0x80, '110': 0xE0, '1110': 0xF0, '11110': 0xF8, '10': 0xC0}

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's examples.
# Notes are keyed by (position, step) or 'done' and hold the frame.
# 1) `return True` after the loop: the last character is cut off.
HARD_CUT = [65, 195, 169, 240, 159, 152]
NOTES_CUT = {
    (3, 'head'): "Three more have to follow, and there are only two bytes left in the list.",
    (5, 'follow'): "Every single byte was fine, and the list is over. But is the character complete?",
    'done': "A version that ends with return True has seen no mistake, and says true.",
}
# 2) Counting the ones at the front: a lone 10 counts as one byte.
HARD_STRAY = [72, 195, 169, 169, 33]
NOTES_STRAY = {
    (2, 'follow'): "This is the second byte of the character, so nothing is missing now.",
    (3, 'byte'): "It's the same number as before, 169. Then it was right. What about now?",
    (3, 'bad'): "Count only the ones at the front, and 10 looks like a character with one byte. You'd say true.",
}


def by_text(data):
    """The slow, certain answer: compare the bits as text, character by character."""
    i = 0
    while i < len(data):
        s = format(data[i], '08b')
        n = next((k for k, p in ((1, '0'), (2, '110'), (3, '1110'), (4, '11110')) if s.startswith(p)), 0)
        if not n or i + n > len(data) or any(not format(b, '08b').startswith('10') for b in data[i + 1:i + n]):
            return False
        i += n
    return True


def no_last_check(data):
    """First attempt 1: every byte was fine, so return True."""
    need = 0
    for b in data:
        s = format(b, '08b')
        if need:
            if not s.startswith('10'):
                return False
            need -= 1
        else:
            need = next((k for k, p in enumerate(('0', '110', '1110', '11110')) if s.startswith(p)), None)
            if need is None:
                return False
    return True


def count_ones(data):
    """First attempt 2: the number of ones at the front is the number of bytes."""
    need = 0
    for b in data:
        s = format(b, '08b')
        if need:
            if not s.startswith('10'):
                return False
            need -= 1
        else:
            need = max(len(s) - len(s.lstrip('1')) - 1, 0)
    return need == 0


def trace(data):
    events = []
    st = {'i': None}

    def rec(kind, need, **kw):
        events.append(dict(kind=kind, need=need, **st, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def validUtf8(self, data):
            continuations_needed = 0
            rec('start', 0)
            for b in data:
                st['i'] = 0 if st['i'] is None else st['i'] + 1
                rec('byte', continuations_needed)
                if continuations_needed > 0:
                    if b & 0xC0 != 0x80:
                        rec('bad', continuations_needed, pat='10')
                        return False
                    continuations_needed -= 1
                    rec('follow', continuations_needed, pat='10')
                else:
                    try:                                # so a step can be tied to the else line
                        if   b & 0x80 == 0:    continuations_needed = 0
                        elif b & 0xE0 == 0xC0: continuations_needed = 1
                        elif b & 0xF0 == 0xE0: continuations_needed = 2
                        elif b & 0xF8 == 0xF0: continuations_needed = 3
                        else: return False
                    finally:
                        if b & 0xC0 == 0x80 or b >= 0xF8:
                            rec('bad', continuations_needed, pat=None)
                    rec('head', continuations_needed, pat=PATTERNS[continuations_needed][0])
            st['i'] = None
            rec('done', continuations_needed)
            return continuations_needed == 0

    assert Solution().validUtf8(data) == by_text(data)
    return events


def more(n):
    return {0: 'nothing', 1: 'one more byte', 2: 'two more bytes', 3: 'three more bytes'}[n]


def words(e, data, note, seen):
    k, n = e['kind'], e['need']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return "Read the bytes one by one. Nothing is missing yet.", "Only the first bits matter. They say what kind of byte it is.", 2.0
    if k == 'done':
        if n:
            return f"The list is over, but the character still needs {more(n)}. False.", note, END
        return "The list is over and nothing is missing. True.", note or "One look at each byte, and one small number to remember.", END
    b = data[e['i']]
    s = format(b, '08b')
    if k == 'byte':
        if n:
            return f"The next byte is {b}. We're waiting for {more(n)}.", note or "So it has to start with 1 0.", KEY if note else 1.4
        return f"The next byte is {b}. Nothing is missing, so a new character starts here.", note or ("How many bytes does it have? The first bits say it." if first else ''), KEY if note or first else 1.2
    if k == 'follow':
        return (f"{b} starts with 1 0, so it belongs here.", note or (f"Still missing: {more(n)}." if n else "The character is complete."), KEY if note else 1.7)
    if k == 'head':
        if n == 0:
            return f"{b} starts with 0. It's a character of its own.", note or "Nothing to wait for.", KEY if note else 1.5
        return (f"{b} starts with {' '.join(e['pat'])}, so {more(n)} must follow.",
                note or "The zero after the ones is part of the pattern. That's why the mask keeps it too.", KEY)
    if e['pat']:
        return f"{b} doesn't start with 1 0, but we're still waiting for {more(n)}. False.", note, END
    if s.startswith('10'):
        return f"{b} starts with 1 0, but nobody is waiting for it. False.", note, END
    return f"{b} starts with too many ones. No character starts like that. False.", note, END


def build(data, subtitle, notes=None):
    sc = Scene('#393 UTF-8 Validation: how many bytes are still missing?', subtitle, side_width=290)
    legend = [(style('active')[1], 'bits the mask keeps'), (style('good')[1], 'fits'), (style('bad')[1], "doesn't fit")]
    seen, state = set(), {}
    for e in trace(data):
        k, i = e['kind'], e['i']
        note = (notes or {}).get('done' if k == 'done' else (i, k), '')
        if k in ('head', 'follow'):
            state[i] = 'good'
        elif k == 'bad':
            state[i] = 'bad'
        st = dict(state)
        if k == 'byte':
            st[i] = 'active'
        main = [ArrayView(data, styles=st, pointers={'b': i}, title='data', cell=58)]
        if i is None:
            whole = {(r, c): state[r] for r in state for c in range(8)}     # the start and the end show every byte in bits
            main.append(DPTableView([list(format(b, '08b')) for b in data], row_labels=data, styles=whole, max_cell=40, gap=5))
        else:
            b = data[i]
            pat = e.get('pat')
            mask = MASKS[pat] if pat else 0xC0 if e['need'] or format(b, '08b').startswith('10') else 0xF8
            bits = lambda v: list(format(v, '08b'))
            keep = [c for c in range(8) if mask >> (7 - c) & 1]
            if k == 'byte':
                main.append(DPTableView([bits(b)], row_labels=['b'], max_cell=46, gap=5, title=f'{b} in bits'))
            else:
                want = bits(int((pat or '11110').ljust(8, '0'), 2))
                cs = {(0, c): 'active' for c in keep}
                for c in keep:
                    cs[(2, c)] = 'good' if k != 'bad' else 'bad'
                    cs[(3, c)] = 'good' if k != 'bad' else 'plain'
                for c in range(8):
                    cs[(1, c)] = 'plain' if c in keep else 'muted'
                    if c not in keep:
                        cs[(2, c)] = cs[(3, c)] = 'muted'
                rows = [bits(b), bits(mask), bits(b & mask), want]
                labels = ['b', '& mask', 'result', 'wanted']
                if k == 'bad' and not pat:                       # no pattern fits, so there's nothing to compare with
                    rows, labels = rows[:3], labels[:3]
                main.append(DPTableView(rows, row_labels=labels, styles=cs, max_cell=44, gap=5))
        table = [(p.ljust(8, 'x'), t, ('bad' if k == 'bad' else 'good') if p == e.get('pat') else 'plain') for p, t in PATTERNS]
        cap, sub, hold = words(e, data, note, seen)
        sc.frame(main, cap, sub, hold, side=MapView(table, 'What a byte can be', headers=('starts with', 'means')),
                 counters={'still missing': e['need']}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for d, want in SAMPLES:                                     # both first attempts pass LeetCode's examples
        assert no_last_check(d) == count_ones(d) == by_text(d) == want
    assert by_text(HARD_CUT) is False and no_last_check(HARD_CUT) is True
    assert by_text(HARD_STRAY) is False and count_ones(HARD_STRAY) is True
    return [
        (build(HARD_CUT, f'Hard example: data = {HARD_CUT}. The last character is cut off, so the answer is false.', NOTES_CUT),
         "Every byte here is fine, one by one. But the last character needs four bytes and only three are there. If your code ends with "
         "return True, it says true. The answer is false, and only the check at the end finds that out."),
        (build(HARD_STRAY, f'Hard example: data = {HARD_STRAY}. One byte too many in the middle, so the answer is false.', NOTES_STRAY),
         "169 comes twice in a row. The first one belongs to the character before it, and nobody is waiting for the second. If you only count "
         "the ones at the front, it looks like a character with one byte, and you'd say true. The answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'data = {MAIN}')
    finish(sc, 393, "Watch the counter at the top right: 197 starts with 110, so it goes up to 1, and only a byte that starts with 10 may bring it down.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
