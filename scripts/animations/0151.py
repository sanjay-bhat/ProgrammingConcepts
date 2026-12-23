#!/usr/bin/env python3
"""#151 Reverse Words in a String: pick out the words, flip their order, join with one space.

The notebook's Python solution is a single line, so there's nothing to record
inside it. The trace runs that line first, then replays what split(), [::-1] and
join() do one step at a time, and asserts that the replay gives the same words
and the same answer as the real line.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

TEXT = "a good   example"                                            # LeetCode example 3

# Hard example (interactive page only). Notes are keyed by (kind, position) and replace that
# frame's second caption line (held as a KEY moment).
# Long gaps. Trimming the ends and swapping every double space for a single one, twice, passes all
# three LeetCode samples (the longest gap there is 3), but a gap of 5 or 6 still ends up as 2.
HARD = ("  to     be  or      not ", {
    ('gap', 4): "Swapping double spaces for single ones takes 5 down to 3, and a second go takes 3 down to 2. That's still one too many.",
    ('gap', 11): "Only two here, so one swap would have been enough. The number of goes you need depends on the longest gap.",
    ('gap', 15): "Six becomes 3, then 2. Reading word by word never has to ask how long the gap is.",
    ('done', None): "Swapping double spaces twice leaves two of the three gaps too wide, although it passes every LeetCode sample.",
})

COLORS = ['window', 'gold', 'good', 'land', 'active']
COUNT = {1: 'One', 2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six'}


def trace(s):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    def replay(s, answer):
        """What the line above does, one step at a time."""
        words, i = [], 0                                         # (word, where it starts)
        rec('start', words=[], out=0)
        while i < len(s):
            j = i
            while j < len(s) and (s[j] == ' ') == (s[i] == ' '):
                j += 1
            if s[i] == ' ':
                rec('gap', at=i, end=j, words=words[:], out=0)
            else:
                words.append((s[i:j], i))
                rec('word', at=i, end=j, words=words[:], out=0)
            i = j
        assert [w for w, _ in words] == s.split()
        flipped = words[::-1]
        rec('flip', words=flipped, out=0)
        for k in range(1, len(flipped) + 1):
            rec('join', words=flipped, out=k)
        assert ' '.join(w for w, _ in flipped) == answer
        rec('done', words=flipped, out=len(flipped), answer=answer)

    class Solution:
        # ---- the notebook's solution ----
        def reverseWords(self, s: str) -> str:
            try:
                return ' '.join(s.split()[::-1])
            finally:                                             # recorder only
                replay(s, ' '.join(s.split()[::-1]))

    answer = Solution().reverseWords(s)
    assert events[-1]['answer'] == answer
    return events


def build(s, notes=None):
    sc = Scene('#151 Reverse Words: pick out the words, flip them, join them', f's = "{s.replace(" ", "·")}"   (each dot is a space)')
    legend = [(style('muted')[1], 'space, skipped'), (style('active')[1], 'being read')]
    order = {}                                                   # where a word starts -> its colour
    for e in trace(s):
        if e['kind'] == 'word':
            order[e['at']] = COLORS[len(order) % (len(COLORS) - 1)]
    cell = min(46, 830 // len(s) - 5)
    done = 0
    for e in trace(s):
        k, words = e['kind'], e['words']
        sub, hold, at = '', STEP, e.get('at')
        if k in ('gap', 'word'):
            done = e['end']
        elif k != 'start':
            done = len(s)
        styles = {i: 'muted' for i in range(done) if s[i] == ' '}
        for w, i in words:
            styles.update({p: order[i] for p in range(i, i + len(w))})
        if k == 'gap':
            styles.update({p: 'active' for p in range(at, e['end'])})
        views = [ArrayView([c if c != ' ' else '·' for c in s], styles, window=(at, e['end'] - 1) if k in ('gap', 'word') else None,
                           title='s', indices=False, cell=cell)]
        flipped = k in ('flip', 'join', 'done')
        views.append(ChipsView([(w, order[i]) for w, i in words], 'Words, last one first' if flipped else 'Words, in the order found'))
        if e['out']:
            chars, look = [], {}
            for w, i in words[:e['out']]:
                if chars:
                    chars.append('·')
                look.update({len(chars) + p: order[i] for p in range(len(w))})
                chars += list(w)
            views.append(ArrayView(chars, look, title='answer', indices=False, cell=cell))
        if k == 'start':
            cap = "Read the text from left to right and collect the words."
            sub = "A word is a run of characters with no space in it."
        elif k == 'gap':
            n = e['end'] - at
            many = f"{COUNT.get(n, n)} space{'s' if n > 1 else ''}"
            if at == 0:
                cap = f"{many} before the first word. Skip {'them' if n > 1 else 'it'}."
            elif e['end'] == len(s):
                cap = f"{many} after the last word. Skip {'them' if n > 1 else 'it'}."
            else:
                cap = f"{many}{' in a row' if n > 1 else ''}. Skip {'them all' if n > 1 else 'it'}."
                if n > 1 and notes is None:
                    sub, hold = "However long the gap is, it only separates two words. No empty word goes in the list.", KEY
        elif k == 'word':
            w = words[-1][0]
            cap = f'"{w}" runs up to the {"next space" if e["end"] < len(s) else "end of the text"}. Put it in the list.'
        elif k == 'flip':
            cap = "Turn the list around, so the last word comes first."
            sub = "The words move. The letters inside each word stay in order."
            hold = KEY
        elif k == 'join':
            w = words[e['out'] - 1][0]
            cap = f'Start the answer with "{w}".' if e['out'] == 1 else f'Add one space, then "{w}".'
            hold = 1.1
        else:
            cap = f'The answer is "{e["answer"]}".'
            sub, hold = "One space between words, and none at either end.", END
        if notes and (k, at) in notes:
            sub, hold = notes[(k, at)], (END if k == 'done' else KEY)
        sc.frame(views, cap, sub, hold, counters={'words': len(words)}, legend=legend)
    return sc


def swap_twice(s):
    """First attempt: trim, replace double spaces with single ones twice, then split on single spaces."""
    s = s.strip().replace('  ', ' ').replace('  ', ' ')
    return ' '.join(s.split(' ')[::-1])


def prove():
    """The first attempt passes all three LeetCode samples and goes wrong on the hard example."""
    answer = lambda s: trace(s)[-1]['answer']
    for s, right in (("the sky is blue", "blue is sky the"), ("  hello world  ", "world hello"), (TEXT, "example good a")):
        assert answer(s) == swap_twice(s) == right
    assert answer(HARD[0]) == "not or be to"
    assert swap_twice(HARD[0]) == "not  or be  to"


def hard():
    """A harder input for the interactive page (scripts/motion_build.py)."""
    prove()
    return (build(*HARD),
            "Gaps of five and six spaces. Swapping double spaces for single ones twice passes every LeetCode sample, but "
            "here it leaves two double spaces in the answer.")


def main():
    args = cli()
    sc = build(TEXT)
    finish(sc, 151, "Watch the three spaces in a row: they're skipped together, so no empty word ever gets into the list.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
