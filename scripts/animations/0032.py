#!/usr/bin/env python3
"""#32 Longest Valid Parentheses: measure from the last bracket that has no partner.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ')()())'                                                  # LeetCode example 2
SAMPLES = [('(()', 2), (MAIN, 4), ('', 0)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by (kind of step, index), or by the kind alone, and hold the frame.
# 1) Counting the pairs and doubling the number.
HARD_GAP = '()(()(())'
NOTES_GAP = {
    'start': "There are four matching pairs here. Does that make the answer 8?",
    ('push', 2): "Remember this one. Its partner never comes, so it stays on the stack until the end.",
    ('measure', 4): "Index 2 is still open and in the way. The pair at the very front can't be joined on.",
    ('measure', 8): "Index 2 cuts the string in two: a stretch of 2 before it, a stretch of 6 after it.",
    'done': "Count the pairs and double them, and you'd return 8.",
}
# 2) The table by length, without the stretch that sits just in front.
HARD_JOIN = '())()(())'
NOTES_JOIN = {
    'start': "Watch the last bracket. Its pair is 4 long. Is that all it adds up to?",
    ('wall', 2): "Everything from here on is measured from index 2. Nothing can reach across it.",
    ('measure', 8): "The pair at 5 and 8 is 4 long. But the stretch in front of it, 3 to 4, touches it, so they join.",
    'done': "Forget the stretch in front, and you'd return 4.",
}


def by_trying(s):
    """The slow, certain answer: test every substring."""
    def valid(t):
        depth = 0
        for ch in t:
            depth += 1 if ch == '(' else -1
            if depth < 0:
                return False
        return depth == 0
    return max((b - a for a in range(len(s)) for b in range(a + 2, len(s) + 1, 2) if valid(s[a:b])), default=0)


def count_pairs(s):
    """First attempt 1: match brackets, start again at a ')' without a partner, return twice the pairs."""
    waiting = pairs = best = 0
    for ch in s:
        if ch == '(':
            waiting += 1
        elif waiting:
            waiting -= 1
            pairs += 1
            best = max(best, 2 * pairs)
        else:
            pairs = 0
    return best


def table_without_join(s):
    """First attempt 2: the usual table, but a nested pair forgets the stretch in front of it."""
    dp = [0] * len(s)
    for i in range(1, len(s)):
        if s[i] == ')':
            if s[i - 1] == '(':
                dp[i] = (dp[i - 2] if i >= 2 else 0) + 2
            else:
                j = i - dp[i - 1] - 1
                if j >= 0 and s[j] == '(':
                    dp[i] = dp[i - 1] + 2                        # + dp[j - 1] is missing
    return max(dp, default=0)


def trace(s):
    events = []
    want = by_trying(s)
    st = dict(stack=[], best=0, span=None)

    def rec(kind, **kw):
        events.append(dict(kind=kind, stack=list(st['stack']), best=st['best'], span=st['span'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def longestValidParentheses(self, s):
            stack = [-1]
            max_len = 0
            st['stack'] = stack                                  # display only
            rec('start')
            for i, ch in enumerate(s):
                if ch == '(':
                    stack.append(i)
                    rec('push', i=i)
                else:
                    gone = stack[-1]                             # display only
                    stack.pop()
                    rec('pop', i=i, gone=gone)
                    if not stack:
                        stack.append(i)
                        rec('wall', i=i)
                    else:
                        better = i - stack[-1] > max_len         # display only
                        if better:
                            st['span'] = (stack[-1] + 1, i)
                            st['best'] = i - stack[-1]
                        max_len = max(max_len, i - stack[-1])
                        rec('measure', i=i, gone=gone, top=stack[-1], better=better)
            rec('done')
            return max_len

    assert Solution().longestValidParentheses(s) == want
    return events


def words(e, s, note):
    k = e['kind']
    if k == 'start':
        return ("The stack starts with minus 1: the spot just before the string.",
                note or "Its bottom entry is a wall. No valid stretch can reach across it.", KEY)
    if k == 'done':
        a, b = e['span']
        return (f"The longest valid stretch runs from {a} to {b}, so the answer is {e['best']}.",
                note or "Every index went onto the stack at most once, and came off at most once.", END)
    i = e['i']
    if k == 'push':
        return f"Index {i} is an opening bracket. Put its index on the stack.", note or "It waits there for a partner.", KEY if note else STEP
    if k == 'pop':
        if e['gone'] < 0 or s[e['gone']] == ')':
            return f"Index {i} closes. Take the top off the stack, and that's the wall itself.", "So there was no opening bracket waiting.", STEP
        return f"Index {i} closes. Take the top off the stack: it's the partner, index {e['gone']}.", "Now look at what's left on top.", STEP
    if k == 'wall':
        return (f"The stack is empty, so index {i} has no partner. It becomes the new wall.",
                note or "No valid stretch can contain it. From now on, we measure from here.", KEY)
    top, n = e['top'], i - e['top']
    joined = top + 1 != e['gone']
    extra = f"The new pair starts at {e['gone']}, but the stretch in front of it touches it, so they join." if joined else ''
    where = 'minus 1, the wall' if top < 0 else f'index {top}'
    return (f"What's left on top is {where}. So {i} minus {'minus 1' if top < 0 else top}: a valid stretch of {n}.", note or extra, KEY if note or joined else STEP)


def build(s, subtitle, notes=None):
    sc = Scene('#32 Longest Valid Parentheses: measure from the last loose bracket', subtitle, side_width=270)
    legend = [(ACTIVE, 'looking at'), (style('gold')[1], 'waiting'), (style('good')[1], 'valid stretch'), (REJECT, 'wall')]
    for e in trace(s):
        k, i = e['kind'], e.get('i')
        notes = notes or {}
        note = notes.get((k, i), notes.get(k, ''))
        cells = {}
        for x in e['stack']:
            if x >= 0:
                cells[x] = 'bad' if s[x] == ')' else 'gold'
        window = None
        if k == 'measure':
            window = (e['top'] + 1, i)
        if k == 'done':
            window = e['span']
        if window:
            cells.update({x: 'good' for x in range(window[0], window[1] + 1)})
        elif i is not None and k != 'wall':
            cells[i] = 'active'
        if k == 'pop' and e['gone'] >= 0:
            cells[e['gone']] = 'active' if s[e['gone']] == '(' else 'bad'
        items = [(f'{x}  wall' if n == 0 else f'{x}  waiting', 'bad' if n == 0 else 'gold') for n, x in enumerate(e['stack'])]
        lines = []
        if k == 'measure':
            lines = [(f"{i} - {e['top']} = {i - e['top']}", 'good')]
        cap, sub, hold = words(e, s, note)
        main = [ArrayView(list(s), cells, {'i': i} if i is not None else {}, window=window, title='s')]
        if lines:
            main.append(TextView(lines, title='length of this stretch', size=22))
        sc.frame(main, cap, sub, hold, side=StackView(items, 'Stack', 'indices, newest on top'), legend=legend,
                 counters={'longest': e['best']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_trying(s) == count_pairs(s) == table_without_join(s) == want
    assert by_trying(HARD_GAP) == 6 and count_pairs(HARD_GAP) == 8
    assert by_trying(HARD_JOIN) == 6 and table_without_join(HARD_JOIN) == 4
    return [
        (build(HARD_GAP, f'Hard example: s = "{HARD_GAP}". One bracket is never closed. Answer: 6.', NOTES_GAP),
         "Match the brackets, count the pairs, and double the number. That passes all of LeetCode's examples. Here there are four pairs, so you'd "
         "say 8. But the bracket at index 2 is never closed, and it cuts the string in two. The longest stretch is 6."),
        (build(HARD_JOIN, f'Hard example: s = "{HARD_JOIN}". Two stretches that touch. Answer: 6.', NOTES_JOIN),
         "The solution with a table is popular, and one part of it is easy to forget: when a nested pair closes, the stretch just in front of it "
         "counts too. Leave that out, and all of LeetCode's examples still pass, but here you'd return 4. The stack joins them without a special case."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: s = ")()())"')
    finish(sc, 32, "Watch the bracket at index 4: its own pair is only 2 long, but what's left on the stack says 4.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
