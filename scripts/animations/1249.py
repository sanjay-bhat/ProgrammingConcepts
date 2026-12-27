#!/usr/bin/env python3
"""#1249 Minimum Remove to Make Valid Parentheses: remember where the open brackets are.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = 'lee(t(c)o)de)'                                           # LeetCode example 1
SAMPLES = [MAIN, 'a)b(c)d', '))((']

# The hard example (interactive page only). Counting the surplus and dropping the first open
# brackets passes all of LeetCode's examples. Notes are keyed by (kind of step, place), or by
# the kind alone, and hold the frame.
HARD = '(a))((b)c'
HARD_NOTES = {
    'start': "There are three open brackets and three closing ones. So everything's fine? No, the order counts.",
    ('extra', 3): "It comes when nothing is open. The brackets further on can't help it, because they open too late.",
    ('pair', 7): "It closes the newer one of the two. The one at place 4 goes on waiting.",
    ('left', 4): "Not the one at place 0, although it's the first in the string. That one has a partner.",
    'done': "If you only knew that one open bracket is too many, and dropped the first, you'd get a)((b)c. That isn't valid.",
}


def valid(s):
    s = ''.join(c for c in s if c in '()')
    while '()' in s:
        s = s.replace('()', '')
    return s == ''


def repairs(s):
    """The slow, certain answer: all the shortest repairs."""
    at = [i for i, c in enumerate(s) if c in '()']
    for k in range(len(at) + 1):
        found = {''.join(c for i, c in enumerate(s) if i not in out) for out in itertools.combinations(at, k)}
        found = {t for t in found if valid(t)}
        if found:
            return found


def drop_first(s):
    """First attempt: drop closing ones that come too early, count what's left open, drop that many from the front."""
    out, depth = [], 0
    for c in s:
        if c == ')' and depth == 0:
            continue
        depth += (c == '(') - (c == ')')
        out.append(c)
    return ''.join(out).replace('(', '', depth) if depth else ''.join(out)


def trace(s):
    events = []
    st = dict(i=None, chars=list(s), open_at=[], pairs=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, i=st['i'], chars=list(st['chars']), open_at=list(st['open_at']), pairs=list(st['pairs']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def minRemoveToMakeValid(self, s: str) -> str:
            chars = list(s)
            open_at = []
            st.update(chars=chars, open_at=open_at)              # display only
            rec('start')

            for i, ch in enumerate(s):
                st['i'] = i                                      # display only
                if ch == '(':
                    open_at.append(i)
                    rec('open')
                elif ch == ')':
                    if open_at:
                        st['pairs'].append((open_at[-1], i))     # display only
                        open_at.pop()
                        rec('pair')
                    else:
                        chars[i] = '*'
                        rec('extra')
                elif i == 0 or s[i - 1] in '()':                 # display only: one step for a run of letters
                    end = i                                      # display only
                    while end + 1 < len(s) and s[end + 1] not in '()':           # display only
                        end += 1                                 # display only
                    rec('letters', end=end)

            st['i'] = None                                       # display only
            rec('end')
            for i in open_at:
                chars[i] = '*'
                st['i'] = i                                      # display only
                rec('left')

            st['i'] = None                                       # display only
            try:                                                 # so the last step is tied to the return line
                return ''.join(chars).replace('*', '')
            finally:
                rec('done')

    assert Solution().minRemoveToMakeValid(s) in repairs(s)
    return events


def words(e, s, note, seen):
    kind, i, waiting = e['kind'], e['i'], e['open_at']
    if kind == 'start':
        return ("Which brackets have no partner? We go from left to right, and remember where the open ones are.",
                note or "A closing bracket always belongs to the newest one that's still open.", KEY)
    if kind == 'letters':
        text = s[i:e['end'] + 1]
        return f"{'Just a letter' if len(text) == 1 else 'Just letters'}, {text}. Letters always stay.", note, KEY if note else 0.9
    if kind == 'open':
        return (f"Place {i} opens a bracket. Put its position on the stack.",
                note or ("We don't know yet if anybody will close it." if 'open' not in seen else ''), KEY if note else STEP)
    if kind == 'pair':
        return (f"Place {i} closes the newest open one, at place {e['pairs'][-1][0]}. They're a pair, so both stay.",
                note or (f"The one at place {waiting[-1]} is still waiting." if waiting else ''), KEY if note or 'pair' not in seen else STEP)
    if kind == 'extra':
        return (f"Place {i} closes a bracket, but the stack is empty. So it has no partner, and gets a mark.",
                note or "We only mark it for now. Deleting it here would shift the positions of everything behind it.", KEY)
    if kind == 'end':
        if waiting:
            return (f"The string is over, but the stack isn't empty. {'One open bracket was' if len(waiting) == 1 else f'{len(waiting)} open brackets were'} never closed.", note, KEY)
        return ("The string is over, and the stack is empty. Every open bracket has been closed.", note, KEY)
    if kind == 'left':
        return f"The bracket at place {i} has no partner, so it gets a mark, too.", note, KEY
    out = ''.join(e['chars']).replace('*', '')
    marks = e['chars'].count('*')
    return (f"Take out the {'marked bracket' if marks == 1 else f'{marks} marked brackets'}. The answer is {out}.",
            note or "Each character was visited once, and nothing had to be moved.", END)


def build(s, subtitle, notes=None):
    sc = Scene('#1249 Minimum Remove: which bracket has no partner?', subtitle, side_width=210, height=490)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'now'), (style('gold')[1], 'open, waiting'), (style('good')[1], 'pair'), (style('bad')[1], 'marked')]
    for e in trace(s):
        kind, i = e['kind'], e['i']
        note = notes.get(kind) or notes.get((kind, i), '')
        cells = {}
        for a, b in e['pairs']:
            cells[a] = cells[b] = 'good'
        cells.update({j: 'gold' for j in e['open_at']})
        cells.update({j: 'bad' for j, c in enumerate(e['chars']) if c == '*'})
        if kind == 'letters':
            cells.update({j: 'active' for j in range(i, e['end'] + 1)})
        if kind == 'open':
            cells[i] = 'active'
        cap, sub, hold = words(e, s, note, seen)
        seen.add(kind)
        kept = ''.join(e['chars']).replace('*', '')
        views = [ArrayView(e['chars'], cells, {'now': i} if i is not None else {}, cell=None if len(s) > 10 else 56)]
        if kind == 'done':
            views.append(TextView([kept], title='The answer', size=20))
        else:
            views.append(TextView([''.join(e['chars'])], title='The string with its marks', size=20))
        items = [(f'place {j}', 'gold') for j in e['open_at']] if kind != 'done' else []
        sc.frame(views, cap, sub, hold, legend=legend, side=StackView(items, 'Open brackets', empty='(none open)'))
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for s in SAMPLES:                                            # the first attempt passes all of LeetCode's examples
        assert drop_first(s) in repairs(s)
    assert repairs(HARD) == {'(a)(b)c'}
    assert drop_first(HARD) == 'a)((b)c' and not valid(drop_first(HARD))
    return (build(HARD, 'Hard example: s = "(a))((b)c". Three of each kind, and still wrong. Answer: "(a)(b)c".', HARD_NOTES),
            "Count how many open brackets are too many, and drop that many from the front. That passes all of LeetCode's examples. Here, it takes the first "
            "bracket, which has a partner, and you'd return a)((b)c, which isn't valid. The right answer is (a)(b)c.")


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "lee(t(c)o)de)"')
    finish(sc, 1249, "Watch the last bracket. It wants to close something, but the stack is empty, so it's the one that has to go.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
