#!/usr/bin/env python3
"""#678 Valid Parenthesis String: how many brackets can be open? Keep the lowest and the highest number.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = '(*))'                                                    # LeetCode example 3
SAMPLES = [('()', True), ('(*)', True), (MAIN, True), ('(', False)]

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# Notes are keyed by (kind of step, position), or by the kind alone, and hold the frame.
# 1) Comparing the numbers of brackets and stars, without looking at the order.
HARD_ORDER = '(*)))*(('
NOTES_ORDER = {
    'start': "Three brackets open, three close, and there are two stars. The numbers look perfect.",
    ('step', 3): "Now even the best choice leaves nothing open. The next closing bracket will have no partner.",
    'fail': "There's still a star and two opening brackets to come. But they're too late for this one. Only counting would say true.",
}
# 2) Letting the low end go below 0.
HARD_EARLY = '(**)((*'
NOTES_EARLY = {
    'start': "Three brackets open, only one closes, and there are three stars. Can they close what's left over?",
    ('cut', 2): "At least one of the two stars has nothing to close here. It can't save itself up for later.",
    ('step', 5): "Two new brackets, and only one star after them. That can't be enough.",
    'done': "Let the low end go below 0, and the early stars would close brackets that come later. You'd say true.",
}


def matches(text):
    """True if a string of plain brackets matches."""
    depth = 0
    for ch in text:
        depth += 1 if ch == '(' else -1
        if depth < 0:
            return False
    return depth == 0


def by_every_choice(s):
    """The slow, certain answer: try every choice for every star."""
    options = [('(', ')', '') if ch == '*' else (ch,) for ch in s]
    return any(matches(''.join(pick)) for pick in itertools.product(*options))


def only_numbers(s):
    """First attempt 1: the stars have to make up for the difference."""
    return abs(s.count('(') - s.count(')')) <= s.count('*')


def below_zero(s):
    """First attempt 2: the same range, but the low end may go below 0."""
    low = high = 0
    for ch in s:
        low += 1 if ch == '(' else -1
        high += -1 if ch == ')' else 1
        if high < 0:
            return False
    return low <= 0


def trace(s):
    events = []
    st = dict(low=0, high=0, i=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, low=st['low'], high=st['high'], i=st['i'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def checkValidString(self, s: str) -> bool:
            low = high = 0
            rec('start')
            for ch in s:
                st['i'] = 0 if st['i'] is None else st['i'] + 1  # display only
                if ch == '(':
                    low, high = low + 1, high + 1
                    st.update(low=low, high=high)                # display only
                    rec('step')
                elif ch == ')':
                    low, high = low - 1, high - 1
                    st.update(low=low, high=high)                # display only
                    rec('step')
                else:
                    low, high = low - 1, high + 1
                    st.update(low=low, high=high)                # display only
                    rec('step')

                if high < 0:
                    try:                                         # so the last step is tied to the return line
                        return False
                    finally:
                        rec('fail')
                cut = low < 0                                    # display only
                low = max(low, 0)
                st['low'] = low                                  # display only
                if cut:                                          # display only
                    rec('cut')
            try:                                                 # so the last step is tied to the return line
                return low == 0
            finally:
                rec('done')

    assert Solution().checkValidString(s) == by_every_choice(s)
    return events


def span(low, high):
    if low == high:
        return f'exactly {low}'
    return f'{low} or {high}' if high == low + 1 else f'anything from {low} to {high}'


def words(e, s, note, seen):
    kind, low, high = e['kind'], e['low'], e['high']
    if kind == 'start':
        return ("How many brackets are open? At the beginning, none.",
                note or "We don't decide what a star is. We keep the lowest and the highest number that are possible.", KEY)
    if kind == 'done':
        if low == 0:
            return ("The string is over, and 0 is one of the possible numbers. The answer is true.",
                    note or "So there's a way to choose the stars that leaves nothing open.", END)
        return (f"The string is over, and at least {low} bracket{'s are' if low > 1 else ' is'} still open. The answer is false.", note, END)
    if kind == 'fail':
        return ("Even the highest number is below 0. This bracket has no partner, whatever the stars are. The answer is false.", note, END)
    if kind == 'cut':
        return ("Below 0 isn't possible. A closing bracket without a partner is wrong for good. So cut the range off at 0.",
                note or f"What's left is {span(low, high)}.", KEY if note or 'cut' not in seen else STEP + .3)
    ch = s[e['i']]
    if ch == '*':
        return ("A star. It can close one, open one, or be nothing. So the range gets wider on both sides.",
                note or (f"Now it's {span(low, high)}." if low >= 0 else ''), KEY if note or 'star' not in seen else STEP)
    if ch == '(':
        return f"An opening bracket: one more is open in any case. Now it's {span(low, high)}.", note, KEY if note else STEP
    if low < 0:
        return "A closing bracket. Both ends go down by one.", note, KEY if note else STEP
    return f"A closing bracket: one less is open in any case. Now it's {span(low, high)}.", note, KEY if note else STEP


def build(s, subtitle, notes=None):
    events = trace(s)
    sc = Scene('#678 Valid Parenthesis String: how many can be open?', subtitle, height=500)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'this character'), (style('window')[1], 'possible'), (style('bad')[1], 'not possible'), (style('good')[1], 'nothing open')]
    top = max(e['high'] for e in events)
    scale = list(range(-1, top + 1))
    for e in events:
        kind, i, low, high = e['kind'], e['i'], e['low'], e['high']
        note = notes.get(kind) or notes.get((kind, i), '')
        text = {j: 'muted' for j in range(i or 0)}
        if kind == 'done':
            text = {j: 'plain' for j in range(len(s))}
        elif i is not None:
            text[i] = 'bad' if kind == 'fail' else 'active'
        cells = {}
        for k, v in enumerate(scale):
            cells[k] = 'muted' if not low <= v <= high else 'bad' if v < 0 else 'window'
        if kind == 'done' and low == 0:
            cells[1] = 'good'
        cap, sub, hold = words(e, s, note, seen)
        seen.add('star' if kind == 'step' and s[i] == '*' else kind)
        marks = {'low': max(low, -1) + 1}
        marks['high'] = max(high, -1) + 1
        sc.frame([ArrayView(list(s), text, title='s   '),
                  ArrayView(scale, cells, pointers=marks, title='open', indices=False)],
                 cap, sub, hold, legend=legend, counters={'open': f'{low} to {high}' if low != high else low})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_every_choice(s) == only_numbers(s) == below_zero(s) == want
    assert not by_every_choice(HARD_ORDER) and only_numbers(HARD_ORDER)
    assert not by_every_choice(HARD_EARLY) and below_zero(HARD_EARLY)
    return [
        (build(HARD_ORDER, f'Hard example: s = "{HARD_ORDER}". The numbers fit, the order does not. Answer: false.', NOTES_ORDER),
         "Compare the number of opening and closing brackets, and let the stars make up for the difference. That passes all of LeetCode's examples. Here, "
         "the numbers fit, but one closing bracket comes too early. You'd return true. The right answer is false."),
        (build(HARD_EARLY, f'Hard example: s = "{HARD_EARLY}". Two stars come too early. Answer: false.', NOTES_EARLY),
         "Keep the range, but let its low end go below 0, and check at the end if it's 0 or less. That also passes all of LeetCode's examples. Here, the early "
         "stars would close brackets that come after them, and you'd return true. The right answer is false."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'LeetCode example 3: s = "{MAIN}"')
    finish(sc, 678, "Watch the range of possible numbers. The star makes it wider, and whatever falls below 0 is cut off.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
