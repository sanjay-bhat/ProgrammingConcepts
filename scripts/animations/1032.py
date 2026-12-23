#!/usr/bin/env python3
"""#1032 Stream of Characters: read backwards from the newest letter, down a trie of reversed words.

The trace comes from running the notebook's Python class with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = (['cd', 'f', 'kl'], 'abcdefghijkl')                       # LeetCode example 1
NOTES_MAIN = {
    ('fail', 1): "No word ends in a, so the older letters can't help. One look at the root is enough.",
    ('fail', 11): "There is a k in the trie, but it's under l. Only the letters right under the root can end a word.",
}

# Hard examples (interactive page only). Both first attempts pass LeetCode's example.
# Notes are keyed by (step, query number) or 'start' / 'done', and hold the frame.
# 1) One position in a forward trie, and back to the root when it gets stuck.
HARD_RESTART = (['aab', 'bb'], 'aaabb')
NOTES_RESTART = {
    'start': "Someone who reads forwards has to guess where a word begins. This word starts with the same letter twice.",
    ('fail', 3): "Three times a. Reading forwards, you'd be stuck here: aab needs a b now. Start over, and you forget the second a.",
    ('found', 4): "The word began at the second letter. An attempt that started over at the third one has lost it.",
    'done': "Follow one attempt forwards and start over when it breaks, and you'd miss the word aab.",
}
# 2) Walking as far as possible, and checking for the end of a word only there.
HARD_LAST = (['d', 'abcd', 'bc'], 'bcda')
NOTES_LAST = {
    'start': "The word d is the end of the word abcd. So the path of abcd runs right through the green node of d.",
    ('found', 3): "The path goes on to c, b and a, but there's no need to follow it. One word is enough.",
    'done': "Walk as far as you can and check only there, and the third answer would be false.",
}


def by_comparing(words, letters):
    """The slow, certain answer: compare the end of the stream with every word."""
    return [any(letters[:i + 1].endswith(w) for w in words) for i in range(len(letters))]


def starting_over(words, letters):
    """First attempt 1: a forward trie and a single position, back to the root when it gets stuck."""
    root, out = {}, []
    for w in words:
        node = root
        for ch in w:
            node = node.setdefault(ch, {})
        node['#'] = True
    node = root
    for ch in letters:
        if ch not in node:
            node = root
        node = node.get(ch, root)
        out.append('#' in node)
    return out


def checking_last(words, letters):
    """First attempt 2: the reversed trie, but the mark is only checked where the walk ends."""
    root, out = {}, []
    for w in words:
        node = root
        for ch in reversed(w):
            node = node.setdefault(ch, {})
        node['#'] = True
    for i in range(len(letters)):
        node = root
        for ch in reversed(letters[:i + 1]):
            if ch not in node:
                break
            node = node[ch]
        out.append('#' in node)
    return out


def trace(words, letters):
    events, answers = [], []
    st = {'path': '', 'trie': None, 'read': 0, 'letters': ''}

    def rec(kind, **kw):
        nodes, ends = {}, set()

        def walk(node, spelled):                                 # recorder only: a node's id is its path
            nodes[spelled] = [ch for ch in node if ch != '#']
            if '#' in node:
                ends.add(spelled)
            for ch in nodes[spelled]:
                walk(node[ch], spelled + ch)
        walk(st['trie'].root, '')
        events.append(dict(kind=kind, nodes=nodes, ends=ends, path=st['path'], letters=st['letters'],
                           answers=answers[:], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class StreamChecker:
        def __init__(self, words):
            st['trie'] = self
            self.root = {}
            rec('empty')
            for word in words:
                node = self.root
                for ch in reversed(word):
                    node = node.setdefault(ch, {})
                node['#'] = True
                st['path'] = word[::-1]
                rec('word', word=word)

            self.stream = []
            st['path'] = ''
            rec('start')

        def query(self, letter):
            self.stream.append(letter)
            st['path'], st['letters'] = '', ''.join(self.stream)
            node = self.root
            for ch in reversed(self.stream):
                if ch not in node:
                    answers.append(False)
                    rec('fail', ch=ch)
                    return False
                node = node[ch]
                st['path'] += ch
                if '#' in node:
                    answers.append(True)
                    rec('found')
                    return True
                rec('step', ch=ch)
            answers.append(False)
            rec('short')
            return False

    checker = StreamChecker(words)
    assert [checker.query(c) for c in letters] == by_comparing(words, letters)
    st['path'] = ''
    rec('done')
    return events


def words_for(e, note):
    k, path = e['kind'], e['path']
    new = e['letters'][-1:]
    if k == 'empty':
        return "Before the first letter comes in, store the words in a tree, letter by letter.", "The root stands for: nothing read yet.", 1.4
    if k == 'word':
        w = e['word']
        if len(w) == 1:
            return f"The word {w} is a single letter. Its node is green, because the word is complete there.", '', 1.4
        return f"Add {w} back to front: {', '.join(path)}. The green node says that the word is complete.", '', 1.6
    if k == 'start':
        return ("Now the letters come in. A word must end at the newest one, so every query starts there and reads backwards.",
                note or "Spelled backwards, all words begin at the root.", KEY)
    if k == 'fail':
        if not path:
            return f"{new} comes in. There's no branch for it at the root, so no word ends in {new}: false.", note, KEY if note else 0.8
        return f"The letter before that is {e['ch']}, and there's no branch for it here: false.", note, KEY if note else 1.3
    if k == 'step':
        if len(path) == 1:
            return f"{new} comes in, and the root has a branch for it. Go down, and look at the letter before it.", note, KEY if note else 1.3
        return f"The letter before that is {e['ch']}, and there's a branch for it too. Go on.", note, KEY if note else 1.1
    if k == 'found':
        cap = (f"{new} comes in, and its node under the root is green. The word {path} is complete: true." if len(path) == 1 else
               f"The letter before that is {path[-1]}, and its node is green. Read forwards, that's {path[::-1]}: true.")
        return cap, note, KEY
    if k == 'short':
        return "There are no older letters left, and no word is complete: false.", note, KEY if note else 1.3
    yes = [str(i + 1) for i, a in enumerate(e['answers']) if a]
    return (f"{len(e['answers'])} queries, and {len(yes)} of them are true: numbers {', '.join(yes[:-1])} and {yes[-1]}.",
            note or "No query ever read more letters than the longest word has.", END)


def layout(nodes):
    """A tidy tree: depth from top to bottom, parents centred above their children."""
    leaves, x = [], {}

    def walk(p):
        if not nodes[p]:
            x[p] = len(leaves)
            leaves.append(p)
            return
        for ch in nodes[p]:
            walk(p + ch)
        x[p] = sum(x[p + ch] for ch in nodes[p]) / len(nodes[p])
    walk('')
    span, deep = max(1, len(leaves) - 1), max(len(p) for p in nodes)
    return {p: (0.5 if len(leaves) == 1 else 0.15 + 0.7 * x[p] / span, len(p) / deep) for p in nodes}


def build(data, subtitle, notes=None):
    words, letters = data
    sc = Scene('#1032 Stream of Characters: read backwards from the newest letter', subtitle, side_width=230)
    legend = [(style('good')[1], 'a word is complete here'), (ACTIVE, 'letters read by this query')]
    events, notes = trace(words, letters), notes or {}
    pos = layout(events[-1]['nodes'])
    for e in events:
        k, path, nodes = e['kind'], e['path'], e['nodes']
        note = notes.get(k if k in ('start', 'done') else (k, len(e['letters'])), '')
        walking = k in ('step', 'found', 'fail', 'short', 'word')
        styles = {p: 'good' if p in e['ends'] else 'plain' for p in nodes}
        on = [path[:i] for i in range(1, len(path) + 1)] if walking else []
        styles.update({p: 'active' for p in on if p not in e['ends']})
        rings = [(path, ACTIVE)] if k in ('step', 'found', 'fail', 'short') else []
        tree = GraphView({p: pos[p] for p in nodes}, [(p, p + ch) for p in nodes for ch in nodes[p]], styles=styles,
                         edge_styles={(path[:i], path[:i + 1]): 'active' for i in range(len(path))} if walking else {},
                         rings=rings, text={p: p[-1:] or 'root' for p in nodes})
        got = e['letters']
        cells = {}
        if k in ('step', 'found', 'fail', 'short'):
            cells = {len(got) - 1 - i: 'good' if k == 'found' else 'active' for i in range(len(path))}
            if k == 'fail':
                cells[len(got) - 1 - len(path)] = 'bad'
        if k == 'done':
            cells = {i: 'good' if a else 'plain' for i, a in enumerate(e['answers'])}
        stream = ArrayView(list(got) + [''] * (len(letters) - len(got)), title='stream', cell=42, styles=cells, indices=False)
        rows = [(f'{i + 1}. {got[i]}', 'true' if a else 'false', 'good' if a else None) for i, a in enumerate(e['answers'])][-4:]
        cap, sub, hold = words_for(e, note)
        sc.frame([stream, tree], cap, sub, hold, side=MapView(rows, 'Last answers', headers=('query', 'answer'), empty='(no queries yet)'),
                 counters={'queries': len(e['answers'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    assert starting_over(*MAIN) == checking_last(*MAIN) == by_comparing(*MAIN)      # both pass LeetCode's example
    assert by_comparing(*HARD_RESTART) == [False, False, False, True, True]
    assert starting_over(*HARD_RESTART) == [False, False, False, False, True]
    assert by_comparing(*HARD_LAST) == [False, True, True, False]
    assert checking_last(*HARD_LAST) == [False, True, False, False]
    return [
        (build(HARD_RESTART, 'Hard example: words aab and bb, letters a, a, a, b, b. True for both b.', NOTES_RESTART),
         "Read forwards, follow one word, and start over when it breaks. That passes LeetCode's example. Here, the third a breaks the first attempt, and "
         "the one that began at the second a is forgotten. You'd say false at the first b. The answer is true, because of aab."),
        (build(HARD_LAST, 'Hard example: words d, abcd and bc, letters b, c, d, a. True at c and at d.', NOTES_LAST),
         "Walk down the trie as far as the letters go, and check only at the end whether a word is complete. That passes LeetCode's example too. Here, the walk "
         "passes the word d and runs out of letters inside abcd. You'd say false at d, and the answer is true."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'words = ["cd", "f", "kl"], queries: a, b, c, d, e, f, g, h, i, j, k, l', NOTES_MAIN)
    finish(sc, 1032, "Watch where each query starts: always at the newest letter, and always at the root. Most of them are over after one look.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
