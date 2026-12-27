#!/usr/bin/env python3
"""#642 Design Search Autocomplete System: a trie in which each node knows its top three.

The trace comes from running the notebook's Python classes with a recorder added; the
algorithm lines are unchanged. The trie and the lists on the picture are read from the live nodes.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (["i love you", "island", "iroman", "i love leetcode"], [5, 3, 2, 2], "i a#")       # LeetCode's only example
MAIN_ANSWER = [["i love you", "island", "i love leetcode"], ["i love you", "i love leetcode"], [], []]

# Hard examples (interactive page only). All the first attempts pass LeetCode's example.
# Notes are keyed by (number of the character, kind of step), and they hold the frame.
# 1) Storing the sentence at the '#', but not raising a count that's there already.
HARD_CLIMB = (['ab', 'abc'], [2, 1], 'abc#abc#a')
NOTES_CLIMB = {
    (4, 'count'): "The sentence isn't new, but its count still has to go up. Leave that out, and abc never gets to the top.",
    (4, 'top'): "It's a tie now, 2 and 2. The shorter one comes first in ASCII order, so nothing changes yet.",
    (8, 'top'): "3 beats 2, so abc moves to the front of this list.",
    (9, 'step'): "In the first round, this list began with ab.",
}
# 2) After a dead end, looking for the next letter from the root again.
HARD_DEAD = (['a b', 'ab', 'ba'], [1, 1, 1], 'axb#ax')
NOTES_DEAD = {
    (1, 'step'): "Both were typed once, so it's a tie. A space comes before the b.",
    (3, 'lost'): "Go back to the root for the b, and you'd suggest ba. But the user typed axb.",
    (4, 'count'): "The letters were remembered after the dead end as well. So we can store the whole sentence now.",
    (6, 'step'): "The first time, this was a dead end. Now there's a sentence that begins with ax.",
}


def check_all(sentences, times, text, no_raise=False, restart=False):
    """The slow, certain answer: look at every sentence for each letter.
    The switches turn it into the first attempts."""
    bag, out, cur, look = {}, [], '', ''
    for s, n in zip(sentences, times):
        bag[s] = bag.get(s, 0) + n
    for c in text:
        if c == '#':
            bag[cur] = bag.get(cur, 0) + (0 if no_raise and cur in bag else 1)
            cur = look = ''
            out.append([])
            continue
        cur += c
        look += c
        if restart and not any(s.startswith(look) for s in bag):
            got, look = [], ''                                      # the slip: the next letter starts at the root
        else:
            got = sorted((s for s in bag if s.startswith(look)), key=lambda s: (-bag[s], s))[:3]
        out.append(got)
    return out


def trace(sentences, times, text):
    events = []
    st = dict(char=0, sys=None, path='', ready=False)

    def everything():
        """{prefix: [(sentence, count), ...]} for all nodes"""
        found, line = {}, [('', st['sys'].root)]
        while line:
            path, node = line.pop(0)
            found[path] = [(s, st['sys'].count[s]) for s in node.top]
            line += [(path + c, x) for c, x in node.next.items()]
        return found

    def rec(kind, at, **kw):
        if st['ready']:                                             # the sentences from the start are stored before the first step
            events.append(dict(kind=kind, at=at, trie=everything(), char=st['char'], typed=''.join(st['sys'].typed),
                               count=dict(st['sys'].count), **kw))

    # ---- the notebook's classes, with rec() calls added ----
    class TrieNode:

        def __init__(self):
            self.next = {}
            self.top = []

    class AutocompleteSystem:

        def __init__(self, sentences: list[str], times: list[int]):
            st['sys'] = self                                        # display only
            self.root = TrieNode()
            self.count = {}
            for sentence, n in zip(sentences, times):
                self._add(sentence, n)
            self.typed = []
            self.here = self.root
            st['ready'] = True                                      # display only
            rec('start', '')

        def input(self, c: str) -> list[str]:
            if c == '#':
                self._add(''.join(self.typed), 1)
                self.typed = []
                self.here = self.root
                rec('reset', '')
                return []
            self.typed.append(c)
            alive = self.here is not None                           # display only
            if self.here is not None:
                self.here = self.here.next.get(c)
            try:                                                    # so the step is tied to the return line
                return list(self.here.top) if self.here is not None else []
            finally:
                now = ''.join(self.typed)
                rec('step' if self.here else 'end' if alive else 'lost', now if self.here else None,
                    got=list(self.here.top) if self.here else [])

        def _add(self, sentence, times):
            new = sentence not in self.count                        # display only
            self.count[sentence] = self.count.get(sentence, 0) + times
            rec('count', '', sentence=sentence, new=new)
            node = self.root
            at = ''                                                 # display only
            for letter in sentence:
                fresh = letter not in node.next                     # display only
                if letter not in node.next:
                    node.next[letter] = TrieNode()
                node = node.next[letter]
                at += letter                                        # display only
                before = list(node.top)                             # display only
                if sentence not in node.top:
                    node.top.append(sentence)
                node.top.sort(key=lambda s: (-self.count[s], s))
                rec('top', at, sentence=sentence, before=before, after=node.top[:3], fresh=fresh)
                del node.top[3:]

    system, out = AutocompleteSystem(sentences, times), []
    for st['char'], c in enumerate(text, 1):
        out.append(system.input(c))
    assert out == check_all(sentences, times, text)
    return events, out


def vis(s):
    return s.replace(' ', '␣')


def say(s):
    """for captions: quotation marks if there's a space in it"""
    return f'"{s}"' if ' ' in s else s


def words(e, text, note, seen):
    k, at = e['kind'], e['at']
    c = text[e['char'] - 1] if e['char'] else ''
    new = k not in seen
    typed = say(e['typed'])
    if k == 'start':
        return "The stored sentences are in the trie already, one node per letter.", "Each node remembers its three best sentences." + (" The picture stops after three letters." if any(len(s) > 3 for s in e['count']) else ""), KEY
    key = 'a space' if c == ' ' else c
    if k == 'step':
        sub = note or ("One step down, and the answer is ready. We don't have to look at anything below." if new else "")
        n = len(e['got'])
        return f"The user types {key}. We go one step down, and return the list of that node.", sub or f"{n} sentence{'s' if n > 1 else ''} begin{'' if n > 1 else 's'} with {typed}.", KEY
    if k == 'end':
        return f"The user types {key}. There's no step for it from here, so we return an empty list.", note or f"No stored sentence begins with {typed}. We still remember what was typed.", KEY
    if k == 'lost':
        return f"The user types {key}. We're off the trie already, so the list is empty again.", note or "That stays like this until the # comes.", KEY
    if k == 'count':
        return f"The # ends the sentence. The count of {say(e['sentence'])} is {e['count'][e['sentence']]} now.", note or ("It's a new sentence." if e['new'] else "It was stored already."), KEY
    if k == 'reset':
        return "The sentence is stored. We forget the letters and go back to the root.", note or "The next letter begins a new sentence.", KEY
    s, last = say(e['sentence']), at[-1] if at[-1] != ' ' else 'the space'
    if e['fresh']:
        return f"There's no node for {last} here, so we make one, and {s} is in its list.", note, STEP
    if s and e['sentence'] not in e['after']:
        return f"The list at {last} has three better ones, so {s} doesn't get in.", note, KEY
    if e['sentence'] not in e['before']:
        return f"There's still room in the list at {last}, so {s} comes in.", note, KEY
    if e['before'] == e['after']:
        return f"We check the list at {last}. The order stays the same.", note, KEY if note else STEP
    return f"We check the list at {last}, and {s} moves up.", note, KEY


def build(case, subtitle, notes=None, deep=3):
    sentences, times, text = case
    events, out = trace(*case)
    notes, seen = notes or {}, set()
    last = [p for p in events[-1]['trie'] if len(p) <= deep]        # the final trie fixes the places of all nodes
    kids = {p: sorted(q for q in last if q and q[:-1] == p) for p in last}
    line, rows = {}, 0

    def place(p):
        nonlocal rows
        if not kids[p]:
            line[p] = rows
            rows += 1
        for q in kids[p]:
            place(q)
        if kids[p]:
            line[p] = (line[kids[p][0]] + line[kids[p][-1]]) / 2
    place('')
    pos = {p: (len(p) / max(max(map(len, last)), 3), (line[p] + 0.5) / rows) for p in last}
    tall = max(130, 76 * rows)
    sc = Scene('#642 Design Search Autocomplete System: top three per node', subtitle, height=max(560, tall + 420))
    legend = [(ACTIVE, 'where we are'), (style('window')[1], 'other nodes')]
    for i, e in enumerate(events):
        k, at, trie = e['kind'], e['at'], e['trie']
        cap, sub, hold = words(e, text, notes.get((e['char'], k), '') if k != 'top' or at == 'a' else '', seen)
        seen.add(k)
        shown = [p for p in trie if len(p) <= deep]
        looks = {p: 'window' for p in shown}
        way = {}
        if at is not None:
            looks[at[:deep]] = 'active'
            way = {(at[:j], at[:j + 1]): 'active' for j in range(min(len(at), deep))}
        done = i + 1 == len(events) or events[i + 1]['char'] != e['char']
        log = []
        for j in range(e['char']):
            now = j == e['char'] - 1
            got = '' if now and not done else ' → [' + ', '.join(map(vis, out[j])) + ']'
            log.append((f"{vis(text[j])}{got}", 'active' if now else 'plain'))
        if at is None:
            side = MapView([], 'No node: no match', ('sentence', 'count'), empty='(empty list)')
        elif at == '':
            side = MapView([(vis(s), n, 'active' if s == e.get('sentence') else 'plain') for s, n in e['count'].items()], 'All sentences', ('sentence', 'count'))
        else:
            side = MapView([(vis(s), n, 'active' if s == e.get('sentence') else 'good' if k == 'step' else 'plain') for s, n in trie[at][:3]],
                           f'Top three at {say(at)}', ('sentence', 'count'))
        sc.frame([GraphView({p: pos[p] for p in shown}, [(p[:-1], p) for p in shown if p], directed=True, styles=looks, edge_styles=way, height=tall,
                            text={p: vis(p[-1]) if p else 'root' for p in shown}),
                  ChipsView(log[-6:], 'Last inputs' if len(log) > 6 else 'Inputs', empty='(none yet)', size=14)],
                 cap, sub, END if i == len(events) - 1 else hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    slips = (dict(no_raise=True), dict(restart=True))
    assert trace(*MAIN)[1] == MAIN_ANSWER and all(check_all(*MAIN, **s) == MAIN_ANSWER for s in slips)     # both pass LeetCode's example
    assert trace(*HARD_CLIMB)[1][-1] == ['abc', 'ab'] and check_all(*HARD_CLIMB, no_raise=True)[-1] == ['ab', 'abc']
    assert trace(*HARD_DEAD)[1] == [['a b', 'ab'], [], [], [], ['a b', 'ab', 'axb'], ['axb']] and check_all(*HARD_DEAD, restart=True)[2] == ['ba']
    return [
        (build(HARD_CLIMB, 'Hard example: a sentence is typed again and climbs', NOTES_CLIMB),
         "LeetCode's example ends with the first #, so nobody checks what that # has changed. Here, abc is typed twice. "
         "If its count doesn't go up, ab stays in front for good."),
        (build(HARD_DEAD, 'Hard example: a dead end, and then more letters', NOTES_DEAD),
         "Nothing begins with ax, but the user goes on typing. If you go back to the root for the b, you suggest ba, which is wrong. The letters still have to be remembered, "
         "because axb is stored at the #."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Four sentences are stored. The user types i, a space, a and #')
    finish(sc, 642, "Each letter is one step down in the trie, and the list on the right is the answer. The picture shows the first three letters of each sentence.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
