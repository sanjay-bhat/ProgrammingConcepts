#!/usr/bin/env python3
"""#186 Reverse Words in a String II: reverse the whole list, then each word.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. A second list travels along with the
letters so each word keeps its colour.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

TEXT = "the sky is blue"                              # LeetCode's example
SAMPLES = [(TEXT, "blue is sky the"), ("a", "a")]

# Hard example (interactive page only). Testing for "not a letter" instead of a space passes both samples,
# but words may contain digits: 12b is never turned back.
# Notes are keyed by (kind, position) or a kind; they replace the second caption line and hold the frame.
HARD = "gate 12b opens at 9"
HARD_NOTES = {
    'whole': "The 12b reads b21 now. It needs turning round like every other word.",
    ('end', 1): "This word is a single digit. It's still a word, and the thing that ends it is the space.",
    ('end', 14): "Look for \"not a letter\", and the word would seem to end at the 2, after a single b.",
    ('word', 14): "b21 is 12b again. Digits belong to the word: only a space ends it.",
    ('end', 19): "No space here. Without the extra step past the end, the last word would stay backwards.",
    'done': "Test for \"not a letter\" instead of a space, and you'd get \"9 at opens b21 gate\".",
}

COLORS = ['window', 'gold', 'good', 'land', 'region4']


def plain_solution(text):
    """The notebook's solution, to cross-check the traced run."""
    s = list(text)

    def reverse(left, right):
        while left < right:
            s[left], s[right] = s[right], s[left]
            left += 1
            right -= 1
    reverse(0, len(s) - 1)
    start = 0
    for i in range(len(s) + 1):
        if i == len(s) or s[i] == ' ':
            reverse(start, i - 1)
            start = i + 1
    return ''.join(s)


def not_a_letter(text):
    """First attempt: a word ends at anything that isn't a letter."""
    s, start = list(text)[::-1], 0
    for i in range(len(s) + 1):
        if i == len(s) or not s[i].isalpha():
            s[start:i] = s[start:i][::-1]
            start = i + 1
    return ''.join(s)


def trace(text):
    s = list(text)
    tag, w = [], 0                                    # which word each letter belongs to (display only)
    for ch in s:
        tag.append(None if ch == ' ' else w)
        w += ch == ' '
    events, st = [], {'phase': 'whole', 'fixed': 0, 'swaps': 0}

    def rec(kind, **kw):
        events.append(dict(kind=kind, s=s[:], tag=tag[:], phase=st['phase'], fixed=st['fixed'], swaps=st['swaps'], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def reverseWords(self, s: list[str]) -> None:
            def reverse(left: int, right: int) -> None:
                while left < right:
                    s[left], s[right] = s[right], s[left]
                    tag[left], tag[right] = tag[right], tag[left]      # display only
                    st['swaps'] += 1                                   # display only
                    rec('swap', left=left, right=right)
                    left += 1
                    right -= 1

            rec('start')
            reverse(0, len(s) - 1)
            rec('whole')
            st['phase'] = 'word'
            start = 0
            for i in range(len(s) + 1):
                if i == len(s) or s[i] == ' ':
                    rec('end', at=i, start=start)
                    before = st['swaps']                               # display only
                    reverse(start, i - 1)
                    st['fixed'] = i                                    # display only
                    rec('word', at=i, start=start, moved=st['swaps'] - before)
                    start = i + 1
            rec('done')

    Solution().reverseWords(s)
    assert ''.join(s) == plain_solution(text) == ' '.join(text.split()[::-1])
    return events


def words(e, notes):
    k = e['kind']
    n = len(e['s'])
    note = (notes or {}).get(k) or (notes or {}).get((k, e.get('at')), '')
    own = notes is None
    if k == 'start':
        return ("Put the words in the opposite order, inside this same list. No second list allowed.",
                "The words have different lengths, so they can't simply swap places.", STEP)
    if k == 'swap':
        a, b = (repr(e['s'][p]) if e['s'][p] != ' ' else 'the space' for p in (e['left'], e['right']))
        return (f"Swap positions {e['left']} and {e['right']}, then move inwards.", '', QUICK * 1.4)
    if k == 'whole':
        return ("The whole list is reversed. The words are in the right order now.",
                note or "But each one is spelled backwards. So the second pass turns every word round again.", KEY)
    if k == 'end':
        word = ''.join(e['s'][e['start']:e['at']])
        if e['at'] == n:
            return (f'Position {n} is past the end, so the last word is complete: "{word}".',
                    note or "There's no space after the last word. That's why the loop goes one step further.", KEY)
        return (f'There\'s a space at position {e["at"]}, so a word has just ended: "{word}".', note, KEY if note else STEP * 0.9)
    if k == 'word':
        word = ''.join(e['s'][e['start']:e['at']])
        if not e['moved']:
            return (f'One character is the same in both directions: "{word}" stays.', note, KEY if note else STEP * 0.8)
        return (f'Turn it round: "{word}".', note, KEY if note else STEP * 0.8)
    return (f'Finished: "{"".join(e["s"])}".', note or f"{e['swaps']} swaps for {n} characters, and no second list.", END)


def build(text, subtitle, notes=None):
    sc = Scene('#186 Reverse Words II: turn it all round, then each word', subtitle)
    legend = [(ACTIVE, 'being swapped'), (style('muted')[1], 'space')]
    n = len(text)
    cell = min(52, 850 // n - 5)
    for e in trace(text):
        k = e['kind']
        look = {i: 'muted' if t is None else COLORS[t % len(COLORS)] for i, t in enumerate(e['tag'])}
        pointers, window = {}, None
        if k == 'swap':
            look[e['left']] = look[e['right']] = 'active'
            pointers = {'left': e['left'], 'right': e['right']}
        elif k in ('end', 'word'):
            window = (e['start'], e['at'] - 1)
            if e['at'] < n and k == 'end':
                pointers = {'i': e['at']}
        out = [ch if ch != ' ' else '·' for ch in e['s']]
        reads = ''.join(e['s'])
        views = [TextView([('pass 1: the whole list' if e['phase'] == 'whole' else 'pass 2: one word at a time') if k not in ('start', 'done') else
                           'the text' if k == 'start' else 'the result'], size=18),
                 ArrayView(out, look, pointers=pointers, window=window, cell=cell),
                 TextView([f'before:  {text}', (f'now:     {reads}', 'active' if k not in ('done',) else 'good')], size=20)]
        cap, sub, hold = words(e, notes)
        sc.frame(views, cap, sub, hold, counters={'swaps': e['swaps']}, legend=legend)
    return sc


def hard():
    """Harder input for the interactive page (scripts/motion_build.py)."""
    for text, want in SAMPLES:                                 # the first attempt passes both samples
        assert plain_solution(text) == not_a_letter(text) == want
    assert plain_solution(HARD) == '9 at opens 12b gate' and not_a_letter(HARD) == '9 at opens b21 gate'
    return (build(HARD, 'Hard example: "gate 12b opens at 9". Words can contain digits. Answer "9 at opens 12b gate".', HARD_NOTES),
            "Words can contain digits. Say that a word ends at anything that isn't a letter, and LeetCode's examples pass, but "
            "here 12b stays backwards as b21.")


def main():
    args = cli()
    sc = build(TEXT, 's = the characters of "the sky is blue" (each dot is a space)')
    finish(sc, 186, "Watch the moment the whole list has been reversed: the words are already in the right order, just spelled backwards.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
