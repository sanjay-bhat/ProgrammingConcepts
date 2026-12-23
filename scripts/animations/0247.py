#!/usr/bin/env python3
"""#247 Strobogrammatic Number II: start in the middle, and wrap one pair of digits around every shorter piece.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 2                                              # LeetCode example 1
SAMPLES = [(2, ['11', '69', '88', '96']), (1, ['0', '1', '8'])]

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# Notes are keyed by (kind, n, middle piece) or 'done', and hold the frame.
# 1) "Numbers can't start with 0", so the 0 pair is never used, not even inside.
HARD_ZERO = 4
NOTES_ZERO = {
    ('zero', 2, ''): "It isn't a number, but it's a perfectly good inside. Leave it out, and four answers go missing.",
    ('wrap', 4, '00'): "These four are the ones you'd lose. 1001 upside down is 1001.",
    'done': "Never use the zero pair, and you'd return 16. The 0 is only a problem at the front.",
}
# 2) Any of the five digits in the middle of an odd length.
HARD_MIDDLE = 3
NOTES_MIDDLE = {
    ('base', 1, ''): "Not 6, and not 9. Turned over, the middle digit stays where it is, so a 6 would become a 9 in the same place.",
    'done': "Allow a 6 or a 9 in the middle, and you'd return 20. One of them is 161, which reads 191 upside down.",
}


def grow(n, middles='018', zero_inside=True, target=None):
    """The notebook's solution, with the two mistakes as switches."""
    target = n if target is None else target
    if n == 0:
        return ['']
    if n == 1:
        return list('018') if target == 1 else list(middles)
    pairs = [('1', '1'), ('6', '9'), ('8', '8'), ('9', '6')]
    if n != target and zero_inside:
        pairs = [('0', '0')] + pairs
    return [a + s + b for s in grow(n - 2, middles, zero_inside, target) for a, b in pairs]


def really_works(n):
    """The slow, certain answer: turn every number over."""
    flip = dict(zip('01689', '01986'))
    return [str(x) for x in range(10 ** (n - 1) if n > 1 else 0, 10 ** n)
            if set(str(x)) <= set(flip) and ''.join(flip[c] for c in reversed(str(x))) == str(x)]


def trace(length, detail):
    """detail: one step for every pair, where the hard examples take four pairs in one step."""
    events, calls = [], []

    def rec(kind, n, **kw):
        events.append(dict(kind=kind, n=n, calls=list(calls), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    def helper(n, target):
        if calls:
            rec('ask', calls[-1], s='', out=[], new=[])        # the caller is asking for its shorter pieces
        calls.append(n)
        if n == 0:
            rec('base', n, s='', out=[''], new=[''])
            calls.pop()
            return ['']
        if n == 1:
            rec('base', n, s='', out=['0', '1', '8'], new=['0', '1', '8'])
            calls.pop()
            return ['0', '1', '8']

        inner = helper(n - 2, target)
        result = []
        for s in inner:
            had = len(result)                                  # display only
            if n != target:
                result.append('0' + s + '0')
                rec('zero', n, s=s, out=list(result), new=result[had:], inner=inner)
            elif detail:
                rec('nozero', n, s=s, out=list(result), new=[], inner=inner)
            pair = lambda p: detail and rec('pair', n, s=s, out=list(result), new=result[-1:], inner=inner, p=p)
            result.append('1' + s + '1')
            pair(1)
            result.append('6' + s + '9')
            pair(2)
            result.append('8' + s + '8')
            pair(3)
            result.append('9' + s + '6')
            pair(4)
            if detail:
                continue
            rec('wrap', n, s=s, out=list(result), new=result[had:], inner=inner, outside=n == target)
        calls.pop()
        return result

    result = helper(length, length)
    rec('done', length, s='', out=result, new=[])
    assert sorted(result) == really_works(length)
    return events


def words(e, notes, seen):
    k, n, s = e['kind'], e['n'], e['s']
    note = (notes or {}).get('done' if k == 'done' else (k, n, s))
    if k == 'ask':
        shorter = "nothing at all" if n == 2 else f"the pieces with {n - 2} digit{'' if n == 3 else 's'}"
        return f"To get {n} digits, wrap a pair around {shorter}. So get {'that' if n == 2 else 'those'} first.", '', STEP
    if k == 'base':
        if n == 0:
            return "Length 0: one empty string. That's our starting point.", note or "It has to be there, or there'd be nothing to wrap the pairs around.", KEY if note else STEP
        return "Length 1: 0, 1 and 8. These are the possible middles.", note or "Each one is its own flip.", KEY if note else STEP
    if k == 'zero':
        what = "Wrap 0 and 0 around the empty string" if not s else f"Wrap 0 and 0 around {s}"
        return f"{what}. We're still on the inside, so a zero is fine.", note or '', KEY if note else STEP
    if k == 'nozero':
        return ("The zero pair would give 00. This is the outside layer, so leave it out.",
                "A number can't start with 0. Further in, a zero would be fine.", KEY)
    if k == 'pair':
        a, b = PAIRS[e['p']]
        why = {1: "1 is its own flip, so it's the same at both ends.", 2: "Turned over, the 9 becomes a 6 and comes first. It still reads 69.",
               3: "8 is its own flip too.", 4: "The same trick the other way round."}[e['p']]
        return f"Wrap {a} and {b} around it: {e['new'][0]}.", why, KEY if e['p'] == 2 else STEP
    if k == 'wrap':
        around = s or 'the empty string'
        if e['outside']:
            first = 'outside' not in seen
            seen.add('outside')
            why = "This is the outside layer, so there's no zero pair. A number can't start with 0." if first else ''
            return f"Wrap four pairs around {around}: {', '.join(e['new'])}.", note or why, KEY if note or first else STEP
        return f"The other four pairs work anywhere: {', '.join(e['new'][1:])}.", note or '', KEY if note else STEP
    m = len(e['out'])
    return f"That's all {m} of them.", note or "Turn any of them upside down, and it still reads the same.", END


PAIRS = [('0', '0'), ('1', '1'), ('6', '9'), ('8', '8'), ('9', '6')]


FLIP = dict(zip('01689', '01986'))


def build(length, subtitle, notes=None):
    sc = Scene('#247 Strobogrammatic Number II: build from the middle out', subtitle, side_width=250)
    legend = [(ACTIVE, 'the new pair'), (style('gold')[1], 'what it goes around'), (style('good')[1], 'just made')]
    seen = set()
    for e in trace(length, notes is None):
        k, n, s = e['kind'], e['n'], e['s']
        views = []
        around = k in ('zero', 'nozero', 'pair', 'wrap')
        if k == 'ask':
            views.append(ArrayView([None] * n, {0: 'active', n - 1: 'active', **{i: 'gold' for i in range(1, n - 1)}}, title='to fill in', indices=False, cell=54))
        if k == 'base':
            views.append(ArrayView(e['out'], {i: 'gold' for i in range(3)}, title='the middle', indices=False, cell=54))
        if around:
            a, b = PAIRS[0] if k in ('zero', 'nozero') else PAIRS[e.get('p', 2)]
            row = [a] + list(s) + [b]
            st = {0: 'active', len(row) - 1: 'active', **{i: 'gold' for i in range(1, len(row) - 1)}}
            if k == 'nozero':
                st = {0: 'bad', 1: 'bad'}
            views.append(ArrayView(row, st, title='for example' if k == 'wrap' else '   the pair', indices=False, cell=54))
            if k != 'nozero':
                views.append(ArrayView([FLIP[c] for c in reversed(row)], st, title='turned over', indices=False, cell=54))
            if n > 2:
                views.append(ChipsView([(x or 'empty', 'gold' if x == s else 'plain') for x in e['inner']], f"Pieces with {n - 2} digit{'' if n == 3 else 's'}"))
        shown = [(x or 'empty', 'good' if x in e['new'] or k == 'done' else 'plain') for x in e['out']]
        views.append(ChipsView(shown, 'All the answers' if k == 'done' else f"Pieces with {n} digit{'' if n == 1 else 's'}" + (', the length we want' if n == length else ''),
                               empty='(waiting for the shorter ones)', max_rows=4))
        rows = [(f'{a} and {b}', 'inside only' if a == '0' else 'anywhere',
                 ('active' if k == 'zero' else 'bad' if k == 'nozero' else 'muted' if k == 'pair' or k == 'wrap' and e['outside'] else None) if a == '0'
                 else ('active' if k == 'wrap' or PAIRS[e.get('p', 0)] == (a, b) else None)) for a, b in PAIRS]
        cap, sub, hold = words(e, notes, seen)
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'Pairs that flip', headers=('pair', 'where')),
                 counters={'digits': n, 'made': len(e['out'])}, legend=legend if around and k != 'nozero' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for n, want in SAMPLES:                                    # both shortcuts pass both samples
        assert grow(n) == grow(n, zero_inside=False) == grow(n, middles='01689') == want
    assert len(grow(4)) == len(really_works(4)) == 20 and len(grow(4, zero_inside=False)) == 16
    assert len(grow(3)) == 12 and len(grow(3, middles='01689')) == 20 and '161' in grow(3, middles='01689')
    return [
        (build(HARD_ZERO, 'Hard example: n = 4, the shortest length with an inside pair. Answer: 20 numbers.', NOTES_ZERO),
         "The first length with an inside. A number can't start with 0, and leaving the zero pair out completely passes both samples. "
         "Here it returns 16 numbers and misses 1001, 6009, 8008 and 9006. The answer has 20."),
        (build(HARD_MIDDLE, 'Hard example: n = 3, the shortest length with a middle and a pair. Answer: 12 numbers.', NOTES_MIDDLE),
         "The first length with a middle and a pair around it. Letting any of the five digits sit in the middle passes both samples. "
         "Here it returns 20 numbers, and 8 of them, like 161, read differently upside down. The answer has 12."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: every number with 2 digits that reads the same upside down.')
    finish(sc, 247, "Watch the zero pair: it's left out here, because this is the outside layer and a number can't start with 0.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
