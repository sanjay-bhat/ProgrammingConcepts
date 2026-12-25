#!/usr/bin/env python3
"""#1307 Verbal Arithmetic Puzzle: a weight for each letter, the heaviest first, and stop when 0 is out of reach.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. Digits that fail for the same reason share one step.
"""
import os
import sys
from itertools import permutations
from typing import List
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (["SEND", "MORE"], "MONEY")                               # LeetCode example 1
SAMPLES = [(MAIN, True), ((["SIX", "SEVEN", "SEVEN"], "TWENTY"), True), ((["LEET", "CODE"], "POINT"), False)]

# Hard examples (interactive page only). The first attempts below pass all three of LeetCode's examples.
# Notes are keyed by (kind, letter, digit) or by 'start' / 'true' / 'false', and hold the frame.
# 1) Not allowing a 0 for a word with a single letter.
HARD_ONE_LETTER = (["UP", "A", "O"], "TOE")
NOTES_ONE_LETTER = {
    'start': "The word O has only one letter. Can it be 0? Yes: 0 is a normal number, and it has no leading zero.",
    ('put', 'O', 0): "O is the first letter of a word, but the only one as well. So 0 is allowed, and nothing else works here.",
    'true': "94 plus 8 plus 0 is 102. If you don't allow a 0 for any first letter, you'd say false.",
}
# 2) Forgetting the rule about leading zeros.
HARD_LEADING = (["ALL", "OF"], "GOOD")
NOTES_LEADING = {
    'start': "Three digits plus two digits must give four digits. That's a tight fit.",
    ('put', 'G', 1): "G can't be 0, because GOOD has four letters. That's the rule that decides everything here.",
    'false': "If you forget the rule, G becomes 0: 199 plus 24 is 0223. You'd say true, but 0223 isn't a proper number.",
}


def by_all_mappings(words, result, no_zero=None):
    """The slow, certain answer: every way to give the letters different digits."""
    letters = sorted(set(''.join(words) + result))
    no_zero = {w[0] for w in words + [result] if len(w) > 1} if no_zero is None else no_zero
    for digits in permutations(range(10), len(letters)):
        d = dict(zip(letters, digits))
        if any(d[c] == 0 for c in no_zero):
            continue
        number = lambda w: int(''.join(str(d[c]) for c in w))
        if sum(map(number, words)) == number(result):
            return True
    return False


def with_no_zero(words, result, no_zero):
    """The notebook's search with another idea of which letters can't be 0. Returns the digits, or None."""
    weight = {}
    for sign, w in [(1, w) for w in words] + [(-1, result)]:
        for i, c in enumerate(w):
            weight[c] = weight.get(c, 0) + sign * 10 ** (len(w) - 1 - i)
    letters, got = sorted(weight, key=lambda c: -abs(weight[c])), {}

    def go(pos, total):
        if pos == len(letters):
            return total == 0
        rest = [9 * weight[c] for c in letters[pos:]]
        if total + sum(x for x in rest if x < 0) > 0 or total + sum(x for x in rest if x > 0) < 0:
            return False
        for d in range(10):
            if d not in got.values() and not (d == 0 and letters[pos] in no_zero):
                got[letters[pos]] = d
                if go(pos + 1, total + d * weight[letters[pos]]):
                    return True
                del got[letters[pos]]
        return False
    return got if go(0, 0) else None


def every_first(words, result):
    """First attempt 1: no first letter can be 0, not even in a word with a single letter."""
    return with_no_zero(words, result, {w[0] for w in words + [result]})


def no_rule(words, result):
    """First attempt 2: any letter can be 0."""
    return with_no_zero(words, result, set())


def trace(words, result):
    events = []

    def rec(kind, c=None, d=None, pos=0, total=0):
        events.append(dict(kind=kind, c=c, d=d, pos=pos, total=total, digits=dict(got), **st))
    st, got = {}, {}

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def isSolvable(self, words: List[str], result: str) -> bool:
            weight = {}
            for w in words:
                for i, c in enumerate(w):
                    weight[c] = weight.get(c, 0) + 10 ** (len(w) - 1 - i)
            for i, c in enumerate(result):
                weight[c] = weight.get(c, 0) - 10 ** (len(result) - 1 - i)

            no_zero = {w[0] for w in words + [result] if len(w) > 1}

            letters = sorted(weight, key=lambda c: -abs(weight[c]))
            n = len(letters)
            lowest = [0] * (n + 1)
            highest = [0] * (n + 1)
            for i in range(n - 1, -1, -1):
                most = 9 * weight[letters[i]]
                lowest[i] = lowest[i + 1] + min(most, 0)
                highest[i] = highest[i + 1] + max(most, 0)

            used = [False] * 10
            st.update(weight=weight, letters=letters, lowest=lowest, highest=highest, no_zero=no_zero)  # display only
            rec('start')

            def backtrack(pos, total):
                if pos == n:
                    try:                                         # so the step is tied to the return line
                        return total == 0
                    finally:
                        rec('true', pos=pos, total=total)
                c = letters[pos]
                for d in range(10):
                    if used[d] or (d == 0 and c in no_zero):
                        continue
                    new_total = total + d * weight[c]
                    if new_total + lowest[pos + 1] > 0 or new_total + highest[pos + 1] < 0:
                        rec('left' if new_total > 0 else 'right', c, d, pos, total)
                        continue
                    used[d] = True
                    got[c] = d                                   # display only
                    rec('put', c, d, pos + 1, new_total)
                    if backtrack(pos + 1, new_total):
                        return True
                    del got[c]                                   # display only
                    used[d] = False
                    rec('undo', c, d, pos, total)
                return False

            try:                                                 # so the step is tied to the return line
                return backtrack(0, 0)
            finally:
                if events[-1]['kind'] != 'true':
                    rec('false')

    assert Solution().isSolvable(words, result) == by_all_mappings(words, result)
    return shorten(events)


def shorten(events):
    """Digits of the same letter that fail for the same reason become one step, and so do steps back in a row."""
    out = []
    for e in events:
        last = out[-1] if out else None
        if e['kind'] in ('left', 'right'):
            if last and last['kind'] == e['kind'] and last['c'] == e['c']:
                last['ds'].append(e['d'])
                continue
            e['ds'] = [e['d']]
        if e['kind'] == 'undo':
            if last['kind'] == 'undo' and e['pos'] < last['pos']:
                last['back'].append((e['c'], e['d']))
                last.update(pos=e['pos'], total=e['total'], digits=e['digits'])
                continue
            e['back'] = [(e['c'], e['d'])]
            e['why'] = None
            if last['kind'] in ('left', 'right'):                # a dead end: join it with the step back
                e['why'] = out.pop()
                if out and out[-1]['kind'] in ('left', 'right') and out[-1]['c'] == e['why']['c']:
                    out.pop()
                e['tried'] = any(x['kind'] == 'put' and x['c'] == e['why']['c'] and x['pos'] == e['why']['pos'] + 1
                                 for x in out[max([i for i, x in enumerate(out) if x['kind'] == 'put' and x['pos'] <= e['why']['pos']], default=0):])
        out.append(e)
    return out


def listed(parts, last):
    return parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + f' {last} ' + parts[-1]


def some(ds):
    """[2,3,5,6,7] -> '2, 3 or 5 to 7'."""
    parts, i = [], 0
    while i < len(ds):
        j = i
        while j + 1 < len(ds) and ds[j + 1] == ds[j] + 1:
            j += 1
        parts += [f'{ds[i]} to {ds[j]}'] if j - i > 1 else [str(d) for d in ds[i:j + 1]]
        i = j + 1
    return listed(parts, 'or')


def as_sum(words, result, digits):
    num = lambda w: ''.join(str(digits[c]) for c in w)
    return ' plus '.join(num(w) for w in words) + ' is ' + num(result)


def words_for(e, words, result, notes, seen):
    k, c, d = e['kind'], e['c'], e['d']
    note = (notes or {}).get(k if c is None else (k, c, d), '')
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return ("Each letter gets a weight: what it adds to the left side, minus what it adds to the right side.",
                note or f"The weights times the digits must add up to 0. Start with the heaviest letter, {e['letters'][0]}.", KEY)
    if k == 'put':
        return (f"{c} is {d}. {d} times {e['weight'][c]:,} makes the sum {e['total']:,}.".replace('-', '−'),
                note or ("Can the rest still bring it back to 0? The range says yes, so go on." if first else ''), KEY if note or first else 1.3)
    if k in ('left', 'right'):
        other = {'left': 'right', 'right': 'left'}[k]
        return (f"{c} can't be {some(e['ds'])}: the {k} side would be too big.",
                note or (f"Even if all the other letters help the {other} side as much as they can. So don't try them at all." if first else ''), KEY if first else 1.4)
    if k == 'undo':
        back = listed([f'{a} = {b}' for a, b in e['back']], 'and')
        if e['why']:
            head = f"{'No other digit' if e['tried'] else 'No digit'} fits for {e['why']['c']}. So take back {back}."
        else:
            head = f"That was a dead end. So take back {back}."
        return head, note or ("Then try the next digit there. That's backtracking." if first else ''), KEY if first else 1.5
    if k == 'true':
        return f"All letters have a digit, and the sum is 0. The answer is true.", note or as_sum(words, result, e['digits']) + '.', END
    return "Every digit for the first letter has failed. The answer is false.", note, END


def build(case, subtitle, notes=None):
    words, result = case
    sc = Scene('#1307 Verbal Arithmetic Puzzle: weights and a range', subtitle, side_width=230)
    legend = [(ACTIVE, 'this letter'), (style('good')[1], 'has a digit'), (REJECT, 'taken back')]
    wide = max(map(len, words + [result]))
    seen = set()
    for e in trace(words, result):
        k, digits, pos = e['kind'], e['digits'], e['pos']
        kind_of = {c: 'good' for c in digits}
        if k in ('put', 'left', 'right'):
            kind_of[e['c']] = 'active'
        if k == 'undo':
            kind_of.update({c: 'bad' for c, _ in e['back']})
        rows, styles = [], {}
        for r, w in enumerate(words + [result]):
            pad = wide - len(w)
            rows.append([None] * pad + [str(digits.get(c, c)) for c in w])
            for i in range(wide):
                styles[r, i] = 'muted' if i < pad else kind_of.get(w[i - pad], 'plain')
        eq = DPTableView(rows, row_labels=[''] + ['+'] * (len(words) - 1) + ['='], styles=styles, max_cell=46, font=20)
        num = lambda x: f'{x:,}'.replace('-', '−')
        lines, at, now = ['Sum so far:', '  ' + num(e['total'])], pos, e['total']
        if k in ('left', 'right'):                               # show the digit that comes closest
            best = min(e['ds'], key=lambda d: abs(e['total'] + d * e['weight'][e['c']] + (e['highest'] if k == 'right' else e['lowest'])[pos + 1]))
            at, now = pos + 1, e['total'] + best * e['weight'][e['c']]
            lines = [f"If {e['c']} were {best}:", '  ' + num(now)]
        low, high = now + e['lowest'][at], now + e['highest'][at]
        text = TextView(lines + ['It can end between', (f'  {num(low)} and {num(high)}', 'good' if low <= 0 <= high else 'bad'), 'and has to end at', '  0'], size=15)
        L = e['letters']
        table = DPTableView([[num(e['weight'][c]) for c in L], [digits.get(c) for c in L]], row_labels=['weight', 'digit'], col_labels=L,
                            styles={(j, i): kind_of.get(c, 'plain') for i, c in enumerate(L) for j in (0, 1)}, max_cell=58, font=16)
        cap, sub, hold = words_for(e, words, result, notes, seen)
        sc.frame([eq, table], cap, sub, hold, side=text, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for case, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert bool(every_first(*case)) == bool(no_rule(*case)) == want
    assert by_all_mappings(*HARD_ONE_LETTER) is True and every_first(*HARD_ONE_LETTER) is None
    assert by_all_mappings(*HARD_LEADING) is False and as_sum(*HARD_LEADING, no_rule(*HARD_LEADING)) == '199 plus 24 is 0223'
    return [
        (build(HARD_ONE_LETTER, 'Hard example: words = ["UP","A","O"], result = "TOE". Answer: true.', NOTES_ONE_LETTER),
         "\"No first letter can be 0\" sounds like the rule, and it passes all three of LeetCode's examples. But the rule only says that a number can't start with a 0 in front of "
         "other digits. A word with a single letter can be 0, and here, O has to be. With the stricter rule, you'd return false."),
        (build(HARD_LEADING, 'Hard example: words = ["ALL","OF"], result = "GOOD". Answer: false.', NOTES_LEADING),
         "Forget about leading zeros altogether, and all three examples still pass. Here, you'd find 199 + 24 = 0223 and return true. But GOOD would then start with a 0, "
         "and that isn't allowed. The right answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: words = ["SEND","MORE"], result = "MONEY"')
    finish(sc, 1307, "Watch the range of possible results. As soon as 0 is no longer in it, a digit is ruled out without trying the rest.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
