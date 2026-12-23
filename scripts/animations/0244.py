#!/usr/bin/env python3
"""#244 Shortest Word Distance II: note every word's positions once, then walk two position lists together.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (['practice', 'makes', 'perfect', 'coding', 'makes'], [('coding', 'practice'), ('makes', 'coding')])   # LeetCode's example
MAIN_ANSWERS = [3, 1]

# Hard examples (interactive page only), each breaking a first attempt that passes LeetCode's sample.
# Notes are keyed by (kind, position in list 1, position in list 2) or 'done', and hold the frame.
# 1) indices[word] = i keeps only the last position of each word.
HARD_LAST = (['red', 'sun', 'blue', 'red', 'sky', 'sun', 'sky', 'blue'], [('red', 'blue')])
NOTES_LAST = {
    ('step', 3, 2): "This is the closest pair. The blue here isn't the last blue in the list, so we had to remember it.",
    'done': "Keep only the last position of each word, and you'd have 3 and 7. You'd answer 4.",
}
# 2) Stopping as soon as the gap grows.
HARD_GROW = (['sun', 'red', 'sky', 'blue', 'sun', 'sky', 'red', 'blue', 'sun'], [('red', 'blue')])
NOTES_GROW = {
    ('step', 6, 3): "The gap has grown from 2 to 3. It's tempting to stop here, but both lists still have places to go.",
    ('step', 6, 7): "And now it's 1. The gap can get worse before it gets better.",
    'done': "Stop as soon as the gap grows, and you'd answer 2.",
}


def last_only(words, queries):
    """First attempt 1: one position per word, so each copy replaces the one before."""
    at = {}
    for i, w in enumerate(words):
        at[w] = i
    return [abs(at[a] - at[b]) for a, b in queries]


def stop_when_it_grows(words, queries):
    """First attempt 2: gives up the first time the gap is bigger than the best one."""
    out = []
    for a, b in queries:
        la, lb = ([i for i, w in enumerate(words) if w == x] for x in (a, b))
        i = j = 0
        best = float('inf')
        while i < len(la) and j < len(lb):
            gap = abs(la[i] - lb[j])
            if gap > best:
                break
            best = gap
            if la[i] < lb[j]:
                i += 1
            else:
                j += 1
        out.append(best)
    return out


def every_pair(words, queries):
    """The slow, certain answer."""
    return [min(abs(i - j) for i, x in enumerate(words) for j, y in enumerate(words) if x == a and y == b) for a, b in queries]


def trace(wordsDict, queries):
    events = []

    def rec(kind, obj, **kw):
        events.append(dict(kind=kind, map={k: list(v) for k, v in obj.indices.items()}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class WordDistance:
        def __init__(self, wordsDict: list[str]):
            self.indices = defaultdict(list)
            for i, word in enumerate(wordsDict):
                self.indices[word].append(i)
                rec('note', self, at=i, word=word)

        def shortest(self, word1: str, word2: str) -> int:
            list1, list2 = self.indices[word1], self.indices[word2]
            q = dict(q=(word1, word2), l1=list1, l2=list2)     # display only
            rec('ask', self, i=0, j=0, best=None, **q)
            i = j = 0
            min_dist = float('inf')

            while i < len(list1) and j < len(list2):
                was = min_dist                                 # display only
                min_dist = min(min_dist, abs(list1[i] - list2[j]))
                rec('step', self, i=i, j=j, best=min_dist, better=min_dist < was, **q)
                if list1[i] < list2[j]:
                    i += 1
                else:
                    j += 1
            rec('answer', self, i=i, j=j, best=min_dist, **q)
            return min_dist

    obj = WordDistance(wordsDict)
    got = [obj.shortest(a, b) for a, b in queries]
    assert got == every_pair(wordsDict, queries)
    return events


def words(e, last, notes, seen):
    k = e['kind']
    if k == 'note':
        n, many = e['at'], len(e['map'][e['word']])
        if n == 0:
            return (f"First, read the words once. {e['word']} is at position 0. Write that down.",
                    "We only do this once, however many questions come later.", KEY)
        first = many == 2 and 'again' not in seen
        if first:
            seen.add('again')
            return (f"{e['word']} again, at position {n}. Add it to the list, next to {e['map'][e['word']][0]}.",
                    "Keep both. We can't know yet which one a question will need.", KEY)
        return f"{e['word']} is at position {n}.", '', 0.7
    a, b = e['q']
    if k == 'ask':
        return f"How close do {a} and {b} get? Fetch their two lists.", "Put one finger at the start of each list.", STEP
    p, q = (e['l1'] + [None])[e['i']], (e['l2'] + [None])[e['j']]
    if k == 'step':
        note = (notes or {}).get(('step', p, q))
        gap = abs(p - q)
        small, big, sw = (p, q, a) if p < q else (q, p, b)
        first = 'move' not in seen
        seen.add('move')
        why = f"Then move on from the {small}, the smaller one. The next stop on the other list would only be further from it." if first else f"{small} is the smaller one, so move that finger, on {sw}."
        beat = "the best so far" if e['better'] else f"no better than {e['best']}"
        return f"Positions {p} and {q} are {gap} apart, {beat}.", note or why, KEY if note or first else STEP
    ran = a if e['i'] == len(e['l1']) else b
    return (f"We've run out of positions for {ran}, so stop. The answer is {e['best']}.",
            (notes or {}).get('done') or ("We never looked at any other word." if last else f"Whatever's left for {b if ran == a else a} is further away."),
            END if last else STEP)


def build(wordsDict, queries, subtitle, notes=None):
    sc = Scene('#244 Shortest Word Distance II: note the positions once', subtitle, side_width=270)
    evs = trace(wordsDict, queries)
    legend = [(style('window')[1], 'first word'), (style('gold')[1], 'second word'), (ACTIVE, 'being compared')]
    seen = set()
    for n, e in enumerate(evs):
        k = e['kind']
        st, ptr = {}, {}
        if k == 'note':
            st = {i: 'plain' if i <= e['at'] else 'muted' for i in range(len(wordsDict))}
            st[e['at']] = 'active'
            views = [ArrayView(wordsDict, st, cell=min(80, 540 // len(wordsDict)))]
            rows = [(w, str(v), 'active' if w == e['word'] else None) for w, v in e['map'].items()]
        else:
            a, b = e['q']
            st = {i: 'window' if w == a else 'gold' if w == b else 'muted' for i, w in enumerate(wordsDict)}
            now = k == 'step'
            s1 = {t: 'muted' if t < e['i'] else 'window' for t in range(len(e['l1']))}
            s2 = {t: 'muted' if t < e['j'] else 'gold' for t in range(len(e['l2']))}
            if now:
                st[e['l1'][e['i']]] = st[e['l2'][e['j']]] = 'active'
                s1[e['i']] = s2[e['j']] = 'active'
            views = [ArrayView(wordsDict, st, cell=min(80, 540 // len(wordsDict))),
                     ArrayView(e['l1'], s1, pointers={'i': e['i']} if k != 'answer' else {}, title=a.rjust(max(len(a), len(b))), indices=False, cell=46),
                     ArrayView(e['l2'], s2, pointers={'j': e['j']} if k != 'answer' else {}, title=b.rjust(max(len(a), len(b))), indices=False, cell=46)]
            rows = [(w, str(v), 'window' if w == a else 'gold' if w == b else None) for w, v in e['map'].items()]
        cap, sub, hold = words(e, n == len(evs) - 1, notes, seen)
        best = e.get('best')
        sc.frame(views, cap, sub, hold, side=MapView(rows, 'indices', headers=('word', 'positions')),
                 counters={'best': '?' if best is None else best} if k != 'note' else None, legend=legend if k != 'note' else None)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert every_pair(*MAIN) == last_only(*MAIN) == stop_when_it_grows(*MAIN) == MAIN_ANSWERS      # both shortcuts pass the sample
    assert every_pair(*HARD_LAST) == [1] and last_only(*HARD_LAST) == [4]
    assert every_pair(*HARD_GROW) == [1] and stop_when_it_grows(*HARD_GROW) == [2]
    return [
        (build(*HARD_LAST, 'Hard example: the closest blue is not the last blue. Answer 1.', NOTES_LAST),
         "The closest copy isn't the last one. Storing a single position for each word passes LeetCode's sample, because the later "
         "copy of makes happens to be the closer one. Here it answers 4. The right answer is 1."),
        (build(*HARD_GROW, 'Hard example: the gap grows before it shrinks. Answer 1.', NOTES_GROW),
         "The gap goes 2, then 3, then 1. Stopping as soon as it grows passes LeetCode's sample, where it never does. "
         "Here it answers 2. The right answer is 1."),
    ]


def main():
    args = cli()
    sc = build(*MAIN, 'The words are read once. Then two questions: coding and practice, makes and coding.')
    finish(sc, 244, "Watch which finger moves: always the one on the smaller position, because everything still to come on the other "
                    "list is further from it.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
