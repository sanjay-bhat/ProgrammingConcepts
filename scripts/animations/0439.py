#!/usr/bin/env python3
"""#439 Ternary Expression Parser: step into the first choice, or count your way past it.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The second row shows the counter at each skipped character.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'
MAIN = 'F?T?1:2:T?4:5'                                           # LeetCode's F?1:T?4:5, with a question inside the first choice
SAMPLES = [('T?2:3', '2'), ('F?1:T?4:5', '4'), ('T?T?F:5:3', 'F')]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, position), or by the kind alone.
# 1) Jumping to the first colon when a condition is false.
HARD_DEEP = 'F?T?F?1:2:3:T?4:5'
NOTES_DEEP = {
    'start': "There are two more questions inside the first choice. So the first two colons aren't ours.",
    ('close', 7): "If you jump to the first colon, you land on the 2 and call it the result.",
    ('close', 9): "The second colon isn't ours either. It closes the question that starts with the T.",
    ('done', 14): "Jumping to the first colon gives 2. The right result is 4.",
}
# 2) Replacing little expressions from left to right.
HARD_LEFT = 'T?F?7:T:T?1:2'
NOTES_LEFT = {
    'start': "Now a T will be a condition at first, and later it'll be the result.",
    ('ours', 5): "Next, we land on a T again. It looks like a condition, but look at what comes behind it.",
    ('done', 6): "Work out little pieces from the left, and this T gets joined to the rest of the text. That gives 1.",
}


def from_the_right(s):
    """The slow, certain answer: the last ? has no other question inside it, so work that one out."""
    while len(s) > 1:
        q = s.rindex('?')
        s = s[:q - 1] + (s[q + 1] if s[q - 1] == 'T' else s[q + 3]) + s[q + 4:]
    return s


def first_colon(s):
    """First attempt 1: if a condition is false, go on behind the first colon."""
    i = 0
    while i + 1 < len(s) and s[i + 1] == '?':
        i = i + 2 if s[i] == 'T' else s.index(':', i) + 1
    return s[i]


def from_the_left(s):
    """First attempt 2: replace the first little expression without anything inside it."""
    while len(s) > 1:
        s = re.sub(r'([TF])\?([^?:]):([^?:])', lambda m: m[2] if m[1] == 'T' else m[3], s, count=1)
    return s


def trace(expression):
    events, counts, path = [], {}, []

    def rec(kind, i, still_open=None):
        events.append(dict(kind=kind, i=i, open=still_open, counts=dict(counts), path=list(path)))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def parseTernary(self, expression: str) -> str:
            i = 0
            rec('start', i)
            while i + 1 < len(expression) and expression[i + 1] == '?':
                is_true = expression[i] == 'T'
                path.extend([i, i + 1])                          # display only
                rec('true' if is_true else 'false', i)
                i += 2
                if is_true:                                      # display only
                    rec('inside', i)

                if not is_true:
                    still_open = 1
                    rec('mine', i, still_open)
                    while still_open > 0:
                        kind = 'pass'                            # display only
                        if expression[i] == '?':
                            still_open += 1
                            kind = 'more'                        # display only
                        elif expression[i] == ':':
                            still_open -= 1
                            kind = 'close' if still_open else 'ours'
                        counts[i] = still_open                   # display only
                        rec(kind, i, still_open)
                        i += 1
            try:                                                 # so the last step is tied to the return line
                return expression[i]
            finally:
                rec('done', i)

    assert Solution().parseTernary(expression) == from_the_right(expression)
    return events


def words(e, s, note):
    k, i, n = e['kind'], e['i'], e['open']
    c = s[i]
    hold = KEY if note else STEP
    if k == 'start':
        return "Read from the left, and follow only the path that counts.", note or "A letter with a question mark right behind it is a condition.", KEY
    if k == 'true':
        return "Behind this T comes a question mark, so it's a condition. And it's true.", note, hold
    if k == 'false':
        return "Behind this F comes a question mark, so it's a condition. And it's false.", note or "We need the second choice. But where does the first one end?", KEY
    if k == 'inside':
        return "True, so step over the question mark, into the first choice.", note, hold
    if k == 'mine':
        return "One question is open: our own. Now go past the first choice, and count.", note or "Each question mark adds one, and each colon takes one away.", KEY
    if k == 'more':
        return f"Another question mark. Now {n} questions are open.", note, hold
    if k == 'close':
        return f"A colon, but it closes an inner question. There {'is' if n == 1 else 'are'} still {n} open.", note, KEY
    if k == 'ours':
        return "This colon brings the count down to 0, so it's ours.", note or "The second choice starts right behind it.", KEY
    if k == 'pass':
        return f"The {c} doesn't change the count.", note, KEY if note else 0.8
    last = i == len(s) - 1
    behind = "Nothing comes behind" if last else "There's no question mark behind"
    return f"{behind} the {c}, so it isn't a condition. It's the result.", note or ("" if last else "The rest of the text doesn't matter."), END


def build(s, subtitle, notes=None):
    sc = Scene('#439 Ternary Expression Parser: step inside, or skip', subtitle, height=440)
    legend = [(ACTIVE, 'we are here'), (style('window')[1], 'condition on our path'), (style('muted')[1], 'skipped'), (style('good')[1], 'our colon, and the result')]
    notes = notes or {}
    n = len(s)
    for e in trace(s):
        k, i = e['kind'], e['i']
        cap, sub, hold = words(e, s, notes.get((k, i), notes.get(k, '')))
        looks = {}
        for c, v in e['counts'].items():
            looks[0, c] = looks[1, c] = 'muted' if v else 'good'
        for c in e['path']:
            looks[0, c] = 'window'
        looks[0, i] = 'good' if k in ('done', 'ours') else 'active'
        if k in ('more', 'close', 'pass'):
            looks[1, i] = 'active'
        for c in range(n):
            looks.setdefault((1, c), 'plain' if c in e['counts'] else 'muted')
        sc.frame(DPTableView([list(s), [e['counts'].get(c, '') for c in range(n)]], row_labels=['text', 'open'], col_labels=[str(c) for c in range(n)],
                             styles=looks, rings=[((0, i), ACTIVE)], max_cell=56, gap=6),
                 cap, sub, hold, legend=legend, counters={'position': i, 'open': '-' if e['open'] is None else e['open']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert from_the_right(s) == first_colon(s) == from_the_left(s) == want
    assert from_the_right(HARD_DEEP) == '4' and first_colon(HARD_DEEP) == '2'
    assert from_the_right(HARD_LEFT) == 'T' and from_the_left(HARD_LEFT) == '1'
    return [
        (build(HARD_DEEP, f'Hard example: "{HARD_DEEP}". The first choice has two more questions inside. Answer: 4.', NOTES_DEEP),
         "If a condition is false, it's tempting to go on behind the first colon. That's right in all of LeetCode's examples. Here, the first two colons belong "
         "to inner questions, and you'd get 2. The answer is 4."),
        (build(HARD_LEFT, f'Hard example: "{HARD_LEFT}". One T is a condition, another one is the result. Answer: T.', NOTES_LEFT),
         "Another first attempt works out the little expressions from left to right. All of LeetCode's examples come out right. But the text groups from the right, "
         "and here you'd get 1. The answer is T."),
    ]


def main():
    args = cli()
    sc = build(MAIN, f'"{MAIN}" means: if false, then T?1:2, otherwise T?4:5.')
    finish(sc, 439, "Watch the first colon. It isn't ours, because the count is still 1. Only the colon that brings it down to 0 ends the first choice.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
