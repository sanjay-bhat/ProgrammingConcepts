#!/usr/bin/env python3
"""#126 Word Ladder II: search in rounds, remember every parent, then walk back.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Python's sets have no fixed order, so
the trace uses a set that is always read alphabetically: every run then draws
the same pictures.
"""
import os
import sys
from collections import defaultdict, deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLE = ('hit', 'cog', ['hot', 'dot', 'dog', 'lot', 'log', 'cog'],          # LeetCode example 1
          {'hit': (0.0, 0.5), 'hot': (0.25, 0.5), 'dot': (0.5, 0.0), 'lot': (0.5, 1.0),
           'dog': (0.75, 0.0), 'log': (0.75, 1.0), 'cog': (1.0, 0.5)})

# Hard examples (interactive page only), each breaking a first attempt that passes both samples.
# 1) tex can be reached from ted and from rex in the same round. #127's habit of removing a word the
#    moment it's found gives tex one parent only: 2 ladders. The answer is 3.
HARD_PARENTS = ('red', 'tax', ['ted', 'tex', 'red', 'tax', 'tad', 'den', 'rex', 'pee'],
                {'red': (0.0, 0.45), 'ted': (0.33, 0.0), 'rex': (0.33, 0.9), 'tad': (0.66, 0.0), 'tex': (0.66, 0.9),
                 'tax': (1.0, 0.45), 'den': (0.12, 1.0), 'pee': (0.9, 1.0)})
# 2) dog is in the list but nothing reaches it. 'while not found' never ends. The answer is [].
HARD_EMPTY = ('cat', 'dog', ['cot', 'bat', 'bad', 'bag', 'dog'],
              {'cat': (0.0, 0.5), 'cot': (0.28, 1.0), 'bat': (0.28, 0.0), 'bad': (0.6, 0.0), 'bag': (0.6, 1.0),
               'dog': (1.0, 0.5)})

SHADES = [0, 1, 2, 4, 5, 6]      # region colours for the rounds, leaving out gold (kept for the walk back)

# Notes replace the second caption line and hold the frame as a key moment.
NOTES_PARENTS = {
    ('gone', 'rex', 'red'): "red is in the word list too. It left with its own round, so no ladder can come back to the start.",
    ('link', 'ted', 'tex'): "If tex had left the set as soon as rex found it, ted would have looked for it in vain, and this link would be lost.",
    ('found', 'tad', 'tax'): "tex is in this round too, and it hasn't had its turn yet.",
    ('ladder', 'third'): "This one runs through tex's second parent. Give tex only one parent, and this ladder is the one you lose.",
    'done': "Two of them share red and ted, and two share tex and tax. Removing words too early finds only two of the three.",
}
NOTES_EMPTY = {
    'start': "The first check lets us through. But being in the list doesn't mean that it can be reached.",
    ('round', 3): "Every word we can reach is used up, except these two.",
    'none': "The loop stops because the round is empty. A loop that waits only for dog to turn up would run forever.",
}


class Ordered(set):
    """A set that is always read in alphabetical order, so every run looks the same."""

    def __iter__(self):
        return iter(sorted(set.__iter__(self)))


def neighbours(word):
    for i in range(len(word)):
        for c in 'abcdefghijklmnopqrstuvwxyz':
            if c != word[i]:
                yield word[:i] + c + word[i + 1:]


def remove_when_found(begin, end, word_list):
    """First attempt: #127's search carrying the ladder, removing a word as soon as it's found."""
    left, queue, out = set(word_list), deque([[begin]]), []
    if end not in left:
        return []
    while queue:
        path = queue.popleft()
        if out and len(path) >= len(out[0]):
            break
        for nw in neighbours(path[-1]):
            if nw == end:
                out.append(path + [nw])
            elif nw in left:
                left.discard(nw)
                queue.append(path + [nw])
    return out


def rounds_until_found(begin, end, word_list, limit=1000):
    """First attempt: loop until the end word turns up. Returns 'stuck' if it never does."""
    left, level = set(word_list), {begin}
    if end not in left:
        return 0
    for k in range(limit):
        if end in level:
            return k + 1
        left -= level
        level = {nw for w in level for nw in neighbours(w) if nw in left}
    return 'stuck'


def trace(beginWord, endWord, wordList):
    events, rounds, stack, done = [], {beginWord: 0}, [], []
    st = {'round': 0}
    set = Ordered                                             # noqa: F841  (display only: a fixed order)

    def rec(kind, **kw):
        events.append(dict(kind=kind, round=st['round'], left=sorted(word_set), now=sorted(curr_level),
                           next=sorted(next_level), parents={w: sorted(p) for w, p in parents.items()},
                           rounds=dict(rounds), stack=list(stack), ladders=[list(x) for x in done], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    next_level = []
    word_set = set(wordList)
    if endWord not in word_set:
        return []
    parents = defaultdict(set)
    curr_level = {beginWord}
    found = False
    rec('start')
    while curr_level and not found:
        word_set -= curr_level
        st['round'] += 1
        next_level = []                                       # display only: nothing found yet
        rec('round')
        next_level = set()
        for word in curr_level:
            for i in range(len(word)):
                for c in 'abcdefghijklmnopqrstuvwxyz':
                    nw = word[:i] + c + word[i+1:]
                    if nw in word_set:
                        next_level.add(nw)
                        again = nw in rounds                  # display only
                        rounds[nw] = st['round']
                        parents[nw].add(word)
                        rec('link', word=word, nw=nw, again=again)
                        if nw == endWord:
                            first = not found                 # display only
                            found = True
                            if first:
                                rec('found', word=word, nw=nw)
                    elif nw in wordList and nw != word:
                        rec('gone', word=word, nw=nw)
        curr_level = next_level
    if not found:
        rec('none')
        return events, []
    next_level = []
    result = []
    rec('turn')
    def dfs(word, path):
        stack.append(word)
        if word == beginWord:
            result.append(path[::-1])
            done.append(path[::-1])
            rec('ladder', word=word)
            stack.pop()
            return
        rec('back', word=word)
        for p in parents[word]:
            dfs(p, path + [p])
        stack.pop()
    dfs(endWord, [endWord])
    rec('done')
    return events, result


def listed(ws):
    ws = list(ws)
    return ws[0] if len(ws) == 1 else ', '.join(ws[:-1]) + ' and ' + ws[-1]


def words(e, begin, end, notes, seen):
    cap, sub, hold = _words(e, begin, end, seen, bool(notes))
    k = e['kind']
    for key in ((k, e.get('word'), e.get('nw')), (k, 'third' if len(e['ladders']) == 3 else ''), (k, e['round']), k):
        if notes and key in notes:
            return cap, notes[key], END if k in ('done', 'none') else KEY
    return cap, sub, hold


def _words(e, begin, end, seen, hard):
    k = e['kind']
    if k == 'start':
        return (f"{end} is in the list, so there may be a ladder. Spread out from {begin}, one round at a time.",
                "Each new word will remember which words led to it. Those are its parents.", KEY)
    if k == 'round':
        now = listed(e['now'])
        cap = f"Round {e['round'] - 1}: take {now} out of the set, then spread from {'it' if len(e['now']) == 1 else 'them'}."
        if len(e['now']) > 1 and not seen.get('whole'):
            seen['whole'] = True
            return cap, "The whole round leaves together, before anyone spreads. Not earlier, and not one at a time.", KEY
        return cap, '', STEP
    w, nw = e.get('word'), e.get('nw')
    if k == 'link':
        ps = e['parents'][nw]
        if e['again']:
            return (f"{w} leads to {nw} as well. {nw} now has two parents: {listed(ps)}.",
                    f"{nw} was still in the set, because this round isn't over. Two parents means two ways to get here.", KEY)
        return (f"{w} leads to {nw}. Write it down: {nw}'s parent is {w}.", '', STEP)
    if k == 'gone':
        side = e['rounds'].get(nw) == e['rounds'].get(w)
        if side and not seen.get('side'):
            seen['side'] = True
            return (f"{w} and {nw} are one letter apart, but {nw} has already left the set.",
                    "They're in the same round. A step sideways would only make a ladder longer.", STEP if hard else KEY)
        return (f"{w} could turn into {nw}, but {nw} has already been used. Skip it.", '', QUICK * 2)
    if k == 'found':
        return (f"That's the word we wanted. Raise the flag, but don't stop in the middle of the round.",
                "Another word in this round may lead here too, and that would be another ladder.", KEY)
    if k == 'turn':
        return (f"The search is over. Now walk back from {end}, following the parents.",
                "Going backwards, every step is on a real ladder. Going forwards, we'd wander into dead ends.", KEY)
    if k == 'back':
        ps = e['parents'][w]
        if len(ps) > 1:
            return (f"{w} has {len(ps)} parents, {listed(ps)}, so the walk splits here. Try each in turn.", '', STEP)
        return (f"{w} has one parent, {ps[0]}. Step back to it.", '', QUICK * 2.4)
    if k == 'ladder':
        return (f"Back at {begin}. Read the path in reverse: {', '.join(e['ladders'][-1])}.",
                "That's one ladder. Step back to the last split and try the other parent." if len(e['ladders']) == 1 else '', STEP)
    if k == 'none':
        return (f"The new round is empty, and {end} never turned up. The answer is an empty list.", '', END)
    return (f"All the routes back are done: {len(e['ladders'])} ladders.",
            "Words were searched once each. The rest of the work was writing out the answer.", END)


def build(begin, end, word_list, pos, subtitle, notes=None):
    events, result = trace(begin, end, word_list)
    sc = Scene('#126 Word Ladder II: rounds forward, parents back', subtitle, side_width=250)
    legend = [(ACTIVE, 'spreading from this word'), (style('good')[1], 'parent link'), (style('gold')[1], 'walking back')]
    allw = [begin] + [w for w in word_list if w != begin]
    edges = [(a, b) for i, a in enumerate(allw) for b in allw[i + 1:] if sum(x != y for x, y in zip(a, b)) == 1]
    seen = {}
    for e in events:
        k = e['kind']
        shade = {w: f'region{SHADES[r % len(SHADES)]}' for w, r in e['rounds'].items()}
        styles = dict(shade)
        labels = {w: f'round {r}' for w, r in e['rounds'].items()}
        estyles = {(p, w): 'good' for w, ps in e['parents'].items() for p in ps}
        rings = []
        if k in ('link', 'gone', 'found'):
            styles[e['word']] = 'active'
            estyles[(e['word'], e['nw'])] = 'bad' if k == 'gone' else 'active'
            rings = [(e['nw'], REJECT if k == 'gone' else CURSOR)]
        # edges are undirected here, so set both spellings
        estyles.update({(b, a): s for (a, b), s in list(estyles.items())})
        path = []
        if k in ('back', 'ladder'):
            path = e['stack']
        if k == 'done':
            for lad in e['ladders']:
                estyles.update({(a, b): 'gold' for a, b in zip(lad, lad[1:])})
                estyles.update({(b, a): 'gold' for a, b in zip(lad, lad[1:])})
        for a, b in zip(path, path[1:]):
            estyles[(a, b)] = estyles[(b, a)] = 'gold'
        for w in path:
            styles[w] = 'gold'
        if path:
            rings = [(path[-1], ACTIVE)]
        graph = GraphView(pos, edges, styles=styles, edge_styles=estyles, labels=labels, rings=rings, height=215)
        if k in ('turn', 'back', 'ladder', 'done'):
            low = [ChipsView([(w, 'gold') for w in path], 'Path, walking back', empty='(not walking)'),
                   ChipsView([(' '.join(x), 'good') for x in e['ladders']], 'Ladders found', size=13)]
        else:
            low = [ChipsView([(w, 'active' if w == e.get('word') else shade[w]) for w in e['now']],
                             'This round', empty='(empty)'),
                   ChipsView([(w, shade[w]) for w in e['next']], 'Next round', empty='(nothing yet)')]
        rows = []
        for w, ps in e['parents'].items():
            hot = (k in ('link', 'found') and w == e['nw']) or (k == 'back' and w == e['word'])
            rows.append((w, ', '.join(ps), ('gold' if k == 'back' else 'good') if hot else None))
        cap, sub, hold = words(e, begin, end, notes, seen)
        sc.frame([graph] + low, cap, sub, hold,
                 side=MapView(rows, 'Parents', headers=('word', 'came from'), empty='(none yet)'),
                 counters={'ladders': len(e['ladders'])}, legend=legend)
    return sc


def answer(b, e, wl):
    return sorted(trace(b, e, wl)[1])


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    b, e, wl, _ = SAMPLE
    assert answer(b, e, wl) == sorted(remove_when_found(b, e, wl)) and len(answer(b, e, wl)) == 2
    assert rounds_until_found(b, e, wl) == 5
    assert remove_when_found(b, e, wl[:-1]) == [] and rounds_until_found(b, e, wl[:-1]) == 0      # sample 2
    b, e, wl, _ = HARD_PARENTS
    assert answer(b, e, wl) == [['red', 'rex', 'tex', 'tax'], ['red', 'ted', 'tad', 'tax'], ['red', 'ted', 'tex', 'tax']]
    assert len(remove_when_found(b, e, wl)) == 2
    b, e, wl, _ = HARD_EMPTY
    assert answer(b, e, wl) == [] and rounds_until_found(b, e, wl) == 'stuck'
    return [
        (build(*HARD_PARENTS, 'Hard example: red to tax, where one word can be reached two ways. Answer: 3 ladders.', NOTES_PARENTS),
         "Both ted and rex lead to tex in the same round. Remove a word as soon as it's found, as in problem 127, and "
         "LeetCode's samples still pass, but tex keeps only one parent and one of the three ladders is lost."),
        (build(*HARD_EMPTY, 'Hard example: cat to dog. The target is in the list, but nothing leads to it. Answer: an empty list.', NOTES_EMPTY),
         "dog is allowed, but no word can turn into it. A loop that runs until the target is found passes both samples and "
         "never finishes here. The search has to stop when a round comes up empty."),
    ]


def main():
    args = cli()
    b, e, wl, pos = SAMPLE
    assert len(answer(b, e, wl)) == 2
    sc = build(b, e, wl, pos, f'{b} to {e}, one letter at a time. Lines join words that are one letter apart.')
    finish(sc, 126, "Watch cog get its second parent: log reaches it after dog already has, and because the round isn't "
                    "over yet, both links are kept. Two parents, two ladders.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
