#!/usr/bin/env python3
"""#522 Longest Uncommon Subsequence II: longest words first, and is this one hidden in any other?

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
from collections import Counter
from itertools import combinations
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['aba', 'cdc', 'eae']                                     # LeetCode example 1
SAMPLES = [(MAIN, 3), (['aaa', 'aaa', 'aa'], -1)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place of the word, place of the other word), or by the kind alone, and hold the frame.
# 1) Looking for the word in one piece, without gaps.
HARD_GAPS = ['planet', 'planet', 'plant', 'tan']
NOTES_GAPS = {
    'start': "The word planet is there twice. And plant is very close to it.",
    ('in', 2, 0): "There's a gap: we skipped the e. In one piece, plant isn't in planet, but as a subsequence it is.",
    ('out', 3, 0): "The only t comes last. After it, there's no a and no n.",
    'done': "Look for the word in one piece, and plant would seem uncommon. You'd return 5.",
}
# 2) Counting letters, without looking at their order.
HARD_ORDER = ['flower', 'flower', 'wolf', 'low']
NOTES_ORDER = {
    'start': "All the letters of wolf are in flower, too. So is it hidden in there?",
    ('out', 2, 0): "We've passed the o and the f on the way to the w. Going back isn't allowed.",
    'done': "Only count the letters, and wolf would be out, because flower has them all. You'd return -1.",
}


def by_pieces(strs):
    """The slow, certain answer: build every subsequence, and count in how many words it turns up."""
    count = Counter(p for w in strs for p in {''.join(c) for k in range(1, len(w) + 1) for c in combinations(w, k)})
    return max((len(p) for p, c in count.items() if c == 1), default=-1)


def first_attempt(strs, fits):
    """The right idea with a wrong test for 'is this word in the other one?'."""
    return max((len(w) for a, w in enumerate(strs) if not any(a != b and fits(w, v) for b, v in enumerate(strs))), default=-1)


def one_piece(small, big):
    return small in big


def same_letters(small, big):
    return not Counter(small) - Counter(big)


def trace(strs):
    events = []
    st = dict(words=[], a=None, b=None, state={})

    def rec(kind, **kw):
        events.append(dict(kind=kind, words=list(st['words']), a=st['a'], b=st['b'], state=dict(st['state']), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def findLUSlength(self, strs: list[str]) -> int:
            def inside(small, big):
                i = 0
                hits = {}                                        # display only: place in big -> place in small
                for k, letter in enumerate(big):                 # k: display only
                    if i < len(small) and small[i] == letter:
                        i += 1
                        hits[k] = i - 1                          # display only
                        rec('hit', k=k, i=i, hits=dict(hits))
                    else:                                        # display only
                        rec('skip', k=k, i=i, hits=dict(hits))
                try:                                             # so the step is tied to the return line
                    return i == len(small)
                finally:
                    rec('in' if i == len(small) else 'out', k=len(big), i=i, hits=dict(hits))

            words = sorted(strs, key=len, reverse=True)
            st['words'] = words                                  # display only
            rec('start')
            for a in range(len(words)):
                uncommon = True
                st.update(a=a, b=None)                           # display only
                rec('word')
                for b in range(len(words)):
                    st['b'] = b if a != b else None              # display only
                    if a != b and inside(words[a], words[b]):
                        uncommon = False
                        break
                st['b'] = None                                   # display only
                st['state'][a] = 'answer' if uncommon else 'hidden'      # display only
                if uncommon:
                    try:                                         # so the last step is tied to the return line
                        return len(words[a])
                    finally:
                        rec('done')
            try:                                                 # so the last step is tied to the return line
                return -1
            finally:
                rec('none')

    assert Solution().findLUSlength(strs) == by_pieces(strs)
    return events


def words(e, notes, seen):
    k, ws, a, b = e['kind'], e['words'], e['a'], e['b']
    note = notes.get((k, a, b), notes.get((k, a), notes.get(k, '')))
    if k == 'start':
        return "We only check whole words, the longest ones first.", note or "If a piece belongs to only one word, the whole word does too. And it's longer.", KEY
    if k == 'word':
        w = ws[a]
        if ws[:a].count(w):
            return f"Next is the second {w}. Is it hidden in one of the other words?", note, STEP
        return f"{'First' if a == 0 else 'Next'} is {w}. Is it hidden in one of the other words?", note, STEP
    if k in ('hit', 'skip', 'in', 'out'):
        small, big = ws[a], ws[b]
        if k == 'hit':
            i, c = e['i'], big[e['k']]
            left = f"Next, we need {small[i]}." if i < len(small) else "That was the last one we needed."
            return f"We need {c}, and here it is. {left}", '', KEY if 'hit' not in seen else QUICK * 1.6
        if k == 'skip':
            if e['i'] == len(small):
                return f"We've found all of {small}, so the {big[e['k']]} doesn't matter.", '', QUICK * 1.6
            return f"We need {small[e['i']]}, but here's {big[e['k']]}. So we skip it.", "Skipping is fine. That's like crossing out the letter." if 'skip' not in seen else '', STEP if 'skip' not in seen else QUICK * 1.6
        if k == 'in':
            if small == big:
                return f"This is a second copy of {small}, so all the letters are there. This one is out.", note or "Everything it can produce comes from both copies.", KEY
            return f"Every letter of {small} is in {big}, in the right order. So {small} is out.", note, KEY
        got = e['i']
        return f"That's the end of {big}, and we're still missing {small[got]}. So {small} isn't hidden here.", note, KEY if note or 'out' not in seen else STEP
    if k == 'done':
        return f"The word {ws[a]} isn't hidden in any other word. The answer is its length, {len(ws[a])}.", note or "All the words after it are shorter or equally long, so we can stop.", END
    return "Every word is hidden in another one, so the answer is -1.", note, END


def build(strs, subtitle, notes=None):
    sc = Scene('#522 Longest Uncommon Subsequence II: is this word hidden?', subtitle, width=900, height=430 + 25 * len(strs) if strs is MAIN else 540, side_width=270)
    legend = [(style('good')[1], 'found'), (ACTIVE, 'looking here'), (style('muted')[1], 'crossed out')]
    seen = set()
    for e in trace(strs):
        k, ws, a, b = e['kind'], e['words'], e['a'], e['b']
        cap, sub, hold = words(e, notes or {}, seen)
        seen.add(k)
        rows = []
        for i, w in enumerate(ws):
            s = e['state'].get(i)
            text, look = {'answer': ('the answer', 'good'), 'hidden': ('hidden', 'muted')}.get(s, ('', None))
            if i == a and not s:
                text, look = 'is it hidden?', 'active'
            if i == b:
                text, look = 'in this one?', 'window'
            rows.append((w, text, look))
        if a is None or k == 'none':
            main = [ArrayView(list(w), {i: 'muted' for i in range(len(w))} if k == 'none' else {}, indices=False, cell=34) for w in ws]
        else:
            small = ws[a]
            hits = e.get('hits', {})
            here = {'need': e['i']} if k in ('hit', 'skip') and e['i'] < len(small) else {}
            looks = {i: 'good' for i in hits.values()}
            if k == 'done':
                looks = {i: 'good' for i in range(len(small))}
            if k == 'out':
                looks[e['i']] = 'bad'
            main = [ArrayView(list(small), looks, here, title='word', indices=False, cell=50)]
            if b is not None:
                big = ws[b]
                at = e['k']
                other = {i: 'good' if i in hits else 'muted' for i in range(min(at + 1, len(big)))}
                if k == 'hit':
                    other[at] = 'active'
                main.append(ArrayView(list(big), other, {'here': at} if k in ('hit', 'skip') else {}, title='in  ', indices=False, cell=50))
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Longest first', headers=('word', '')), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for strs, want in SAMPLES:                                   # both first attempts pass LeetCode's examples
        assert by_pieces(strs) == first_attempt(strs, one_piece) == first_attempt(strs, same_letters) == want
    assert (by_pieces(HARD_GAPS), first_attempt(HARD_GAPS, one_piece)) == (3, 5)
    assert (by_pieces(HARD_ORDER), first_attempt(HARD_ORDER, same_letters)) == (4, -1)
    return [
        (build(HARD_GAPS, 'Hard example: "planet" twice, "plant" and "tan". Answer: 3.', NOTES_GAPS),
         "Check with a normal text search whether a word is in another one. That passes both of LeetCode's examples. "
         "But a subsequence may have gaps. Here, plant is hidden in planet, and you'd return 5."),
        (build(HARD_ORDER, 'Hard example: "flower" twice, "wolf" and "low". Answer: 4.', NOTES_ORDER),
         "Count the letters, and see if the other word has enough of each. That passes both of LeetCode's examples too. "
         "But the order counts as well. Here, flower has all the letters of wolf, and you'd return -1."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: strs = ["aba","cdc","eae"]')
    finish(sc, 522, "Watch the word eae. It has the a that we need, but no b after it, so aba isn't hidden in there.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
