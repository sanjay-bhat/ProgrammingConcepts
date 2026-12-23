#!/usr/bin/env python3
"""#127 Word Ladder: breadth-first search in rounds; a word leaves the set when it's queued.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

BEGIN, END_WORD = 'hit', 'cog'
WORDS = ['hot', 'dot', 'dog', 'lot', 'log', 'cog']        # LeetCode example 1
POS = {'hit': (0.0, 0.5), 'hot': (0.2, 0.5), 'dot': (0.45, 0.05), 'lot': (0.45, 0.95),
       'dog': (0.75, 0.05), 'log': (0.75, 0.95), 'cog': (1.0, 0.5)}

# Hard examples (interactive page only). Notes are keyed by (kind, word, new word) or
# (kind, word), or 'start' / 'found' / 'none', and replace that frame's second caption
# line, or both lines if it's a pair (held as a KEY moment).
# 1) LeetCode's list with dog and log taken out: cog is allowed but nothing reaches it, and
#    hot, dot and lot form a triangle. Never removing words passes both samples and then
#    goes round that triangle forever. Answer: 0.
HARD1 = ('hit', 'cog', ['hot', 'dot', 'lot', 'cog'],
         {'hit': (0.0, 0.5), 'hot': (0.3, 0.5), 'dot': (0.62, 0.05), 'lot': (0.62, 0.95), 'cog': (1.0, 0.5)})
HARD1_NOTES = {
    'start': ("Put the list in a set. cog is in it, but no other word in the list is one letter away from it.",
              "The search has to notice when it has run out of words, and stop."),
    ('used', 'dot', 'hot'): "This is where the circle is broken. If hot were still in the set, hot and dot would queue each other forever.",
    ('used', 'dot', 'lot'): "lot is waiting in the queue already. Without the removal it would go in a second time.",
    ('used', 'lot', 'hot'): "Every word one letter from lot has been used, so lot adds nothing to the queue.",
    'none': ("The queue is empty and cog was never built. Answer: 0.",
             "Each word went in once, so the search had to end. Without the removals it never would."),
}
# 2) The p that begins pit is already right for pan, but the only ladders give it up and
#    take it back. Never moving further from endWord passes both samples and says 0 here;
#    going deep first finds an 8-word ladder. Answer: 5.
HARD2 = ('pit', 'pan', ['bit', 'fit', 'bat', 'fat', 'ban', 'fan', 'pan'],
         {'pit': (0.0, 0.5), 'bit': (0.22, 0.05), 'fit': (0.22, 0.95), 'bat': (0.5, 0.05), 'fat': (0.5, 0.95),
          'ban': (0.78, 0.05), 'fan': (0.78, 0.95), 'pan': (1.0, 0.5)})
HARD2_NOTES = {
    'start': ("Put the list in a set and queue (pit, 1). pit and pan differ in only two letters.",
              "But pat and pin aren't in the list, so the short way is blocked."),
    ('queue', 'pit', 'bit'): "This throws away a p that was already right. Refuse to move further from pan and the search ends here with 0.",
    ('used', 'bit', 'fit'): "Going deep first, fit would still be free here, and the ladder would wander across and back.",
    ('queue', 'bat', 'ban'): "ban is reached in round 4. No ladder can reach it with fewer words.",
    'found': "The ladder is pit, bit, bat, ban, pan. Going deep first builds one with 8 words.",
}


def trace(beginWord, endWord, wordList):
    events = []
    rounds = {beginWord: 1}

    def rec(kind, word_set, queue, **kw):
        events.append(dict(kind=kind, left=set(word_set), queue=list(queue), rounds=dict(rounds), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    word_set = set(wordList)
    if endWord not in word_set:
        return 0
    queue = deque([(beginWord, 1)])
    rec('start', word_set, queue)
    while queue:
        word, dist = queue.popleft()
        rec('pop', word_set, queue, word=word, dist=dist)
        for i in range(len(word)):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                nw = word[:i] + c + word[i+1:]
                if nw == endWord:
                    rounds[nw] = dist + 1
                    rec('found', word_set, queue, word=word, nw=nw, dist=dist)
                    return events
                if nw in word_set:
                    word_set.discard(nw)
                    queue.append((nw, dist + 1))
                    rounds[nw] = dist + 1
                    rec('queue', word_set, queue, word=word, nw=nw, dist=dist)
                elif nw in wordList and nw != word:
                    rec('used', word_set, queue, word=word, nw=nw, dist=dist)
    rec('none', word_set, queue)
    return events


def words(e, seen, BEGIN, notes=None):
    k = e['kind']
    cap, sub, hold = _words(e, seen, BEGIN)
    if notes is None:
        return cap, sub, hold
    if k == 'pop' and e['word'] == BEGIN:
        sub = "Only the ones still in the set are allowed."
    if k == 'used':
        sub, hold = "", QUICK * 2
    note = notes.get((k, e.get('word'), e.get('nw')), notes.get(k))
    if note:
        cap, sub = note if isinstance(note, tuple) else (cap, note)
        hold = END if k in ('found', 'none') else KEY
    return cap, sub, hold


def _words(e, seen, BEGIN):
    k = e['kind']
    if k == 'start':
        return ("Put the list in a set. cog is in it, so a ladder might exist. Queue (hit, 1).",
                "The number is how many words the ladder has so far, counting hit.", STEP)
    if k == 'pop':
        if e['word'] == BEGIN:
            return (f"Pop {BEGIN} (1 word). Try every letter in every position: 26 × 3 = 78 new words.",
                    "Only the ones still in the set are allowed.", KEY)
        return (f"Pop {e['word']} ({e['dist']} words). Try its 78 one-letter changes.", "", STEP)
    if k == 'queue':
        first = not seen.get('queue')
        seen['queue'] = True
        return (f"{e['nw']} is in the set: remove it NOW and queue ({e['nw']}, {e['dist'] + 1}).",
                "Removing it as it's queued means nothing can queue it a second time." if first else "", KEY if first else STEP)
    if k == 'used':
        if e['rounds'][e['nw']] == e['dist'] and not seen.get('same'):
            seen['same'] = True
            return (f"{e['word']} → {e['nw']}: already out of the set, so it's skipped.",
                    f"{e['nw']} is in {e['word']}'s own round: hot queued it already. Without the removal it'd go in twice.", KEY)
        return (f"{e['word']} → {e['nw']}: already out of the set, so it's skipped.", "", QUICK * 2)
    if k == 'none':
        return ("The queue is empty. Answer: 0.", "", END)
    return (f"{e['word']} → {e['nw']}: that's endWord! Answer: {e['dist']} + 1 = {e['dist'] + 1} words.",
            "Rounds go in order, so no shorter ladder can exist: hit → hot → dot → dog → cog.", END)


def build(BEGIN, END_WORD, WORDS, POS, notes=None):
    events = trace(BEGIN, END_WORD, WORDS)
    sc = Scene('#127 Word Ladder: breadth-first search in rounds',
               f'beginWord = "{BEGIN}", endWord = "{END_WORD}", wordList = [' + ','.join(f'"{w}"' for w in WORDS) + ']')
    allw = [BEGIN] + WORDS
    edges = [(a, b) for i, a in enumerate(allw) for b in allw[i + 1:] if sum(x != y for x, y in zip(a, b)) == 1]
    legend = [(ACTIVE, 'word being expanded'), (CURSOR, 'new word built'), ('#9aa3b2', 'lines: one letter apart')]
    seen = {}
    for e in events:
        k = e['kind']
        styles = {w: f'region{r - 1}' for w, r in e['rounds'].items()}
        rings = []
        if k not in ('start', 'none'):
            styles[e['word']] = 'active'
        estyles = {}
        if 'nw' in e:
            rings.append((e['nw'], CURSOR))
            estyles[(e['word'], e['nw'])] = 'bad' if k == 'used' else 'active'
            if k == 'found':
                styles[e['nw']] = 'good'
        labels = {w: f'round {r}' for w, r in e['rounds'].items()}
        graph = GraphView(POS, edges, styles=styles, edge_styles=estyles, labels=labels, rings=rings, height=260)
        q = QueueView([(f'{w} · {d}', f'region{d - 1}') for w, d in e['queue']], 'Queue (word · words so far)')
        rows = []
        for w in WORDS:
            if w in e['left']:
                rows.append((w, 'in the set'))
            else:
                rows.append((w, f'removed, round {e["rounds"][w]}', 'muted'))
        cap, sub, hold = words(e, seen, BEGIN, notes)
        sc.frame([graph, q], cap, sub, hold, side=MapView(rows, 'Word set', headers=('word', 'status')),
                 counters={'round': e.get('dist', 1) + (1 if k == 'found' else 0)}, legend=legend)
    return sc


def ladder(begin, end, word_list, remove=True, never_away=False, cap=2000):
    """The notebook's search with a common slip switched on. Returns 'cap' if it's still going."""
    left, queue, pops = set(word_list), deque([(begin, 1)]), 0
    wrong = lambda w: sum(a != b for a, b in zip(w, end))
    if end not in left:
        return 0
    while queue:
        pops += 1
        if pops > cap:
            return 'cap'
        word, dist = queue.popleft()
        for i in range(len(word)):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                nw = word[:i] + c + word[i+1:]
                if never_away and wrong(nw) > wrong(word):
                    continue
                if nw == end:
                    return dist + 1
                if nw in left and nw != word:
                    if remove:
                        left.discard(nw)
                    queue.append((nw, dist + 1))
    return 0


def deep_first(word, end, left):
    """Depth-first: the length of the first ladder it happens to find."""
    if word == end:
        return 1
    left.discard(word)
    for i in range(len(word)):
        for c in 'abcdefghijklmnopqrstuvwxyz':
            nw = word[:i] + c + word[i+1:]
            if nw in left:
                found = deep_first(nw, end, left)
                if found:
                    return found + 1
    return 0


def prove():
    """The slips pass LeetCode's samples and get the hard examples wrong."""
    for word_list, ans in ((WORDS, 5), (WORDS[:-1], 0)):
        assert ladder(BEGIN, END_WORD, word_list) == ans
        assert ladder(BEGIN, END_WORD, word_list, remove=False) == ans
        assert ladder(BEGIN, END_WORD, word_list, never_away=True) == ans
    assert trace(*HARD1[:3])[-1]['kind'] == 'none' and ladder(*HARD1[:3], remove=False) == 'cap'
    end = trace(*HARD2[:3])[-1]
    assert end['kind'] == 'found' and end['dist'] + 1 == 5
    assert ladder(*HARD2[:3], never_away=True) == 0
    assert deep_first(HARD2[0], HARD2[1], set(HARD2[2])) == 8


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1, HARD1_NOTES),
             "cog is in the list but nothing reaches it, and hot, dot and lot are all one letter apart. Forget to "
             "remove words from the set and the search circles that triangle forever; the answer is 0."),
            (build(*HARD2, HARD2_NOTES),
             "The only ladders change a letter that was already right and change it back later. Refusing "
             "to step further from pan says 0, and going deep first finds 8 words. The answer is 5.")]


def main():
    args = cli()
    sc = build(BEGIN, END_WORD, WORDS, POS)
    finish(sc, 127, "Watch dot try to build lot: lot already left the set when hot queued it, so it's skipped, "
                    "and every word is visited exactly once, in the round it was first reached.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
