#!/usr/bin/env python3
"""#269 Alien Dictionary: neighboring words give the rules, then take letters nobody has to come before.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from collections import defaultdict, deque
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

WORDS = ["wrt", "wrf", "er", "ett", "rftt"]           # LeetCode example 1
SAMPLES = [(WORDS, "wertf"), (["z", "x"], "zx"), (["z", "x", "z"], "")]

# Hard examples (interactive page only), each breaking a first attempt that passes all three samples.
# 1) Reading a rule from every position where the two words differ.
HARD_LATER = ["ee", "eb", "ea", "ed", "aed", "dda"]
NOTES_LATER = {
    ('rule', 3, 0): "The second letters differ too, d and e. That means nothing. Use it, and you'd have d before e, a contradiction.",
    ('known', 4, 0): "We had this rule already. Count it twice, and d would wait for a second a that never comes.",
    'done': "Read a rule from every difference, and you'd find a circle that isn't there, and return an empty string.",
}
# 2) Forgetting that a shorter word must come before a longer one that starts with it.
HARD_PREFIX = ["da", "db", "dbc", "ab", "abd", "ab"]
NOTES_PREFIX = {
    ('short', 1): "This is the right way round. In any dictionary, car comes before cart.",
    'prefix': "The rules we've found don't clash at all, so a solution without this check would happily return an order.",
}


def plain_solution(words):
    """The notebook's solution, to cross-check the traced run."""
    adj = defaultdict(set)
    in_deg = {c: 0 for w in words for c in w}
    for i in range(len(words) - 1):
        w1, w2 = words[i], words[i + 1]
        if len(w1) > len(w2) and w1.startswith(w2):
            return ""
        for a, b in zip(w1, w2):
            if a != b:
                if b not in adj[a]:
                    adj[a].add(b)
                    in_deg[b] += 1
                break
    queue = deque(c for c in in_deg if in_deg[c] == 0)
    result = []
    while queue:
        c = queue.popleft()
        result.append(c)
        for nei in adj[c]:
            in_deg[nei] -= 1
            if in_deg[nei] == 0:
                queue.append(nei)
    return "".join(result) if len(result) == len(in_deg) else ""


def first_attempt(words, every_difference=False, prefix_check=True):
    """The same method with one thing wrong: rules from every difference, or no prefix check."""
    after, waits = defaultdict(set), {c: 0 for w in words for c in w}
    for w1, w2 in zip(words, words[1:]):
        if prefix_check and len(w1) > len(w2) and w1.startswith(w2):
            return ""
        for a, b in zip(w1, w2):
            if a != b:
                if b not in after[a]:
                    after[a].add(b)
                    waits[b] += 1
                if not every_difference:
                    break
    ready, out = [c for c in waits if waits[c] == 0], ""
    while ready:
        c = ready.pop(0)
        out += c
        for x in after[c]:
            waits[x] -= 1
            if waits[x] == 0:
                ready.append(x)
    return out if len(out) == len(waits) else ""


class InOrder(dict):
    """A set that keeps insertion order, so the GIF and the page always play the same steps."""

    def __init__(self, items=()):
        super().__init__((x, None) for x in items)

    def add(self, x):
        self[x] = None


def trace(words_in):
    events = []
    set = InOrder                                     # noqa: A001  display only, see InOrder

    def rec(kind, **kw):
        events.append(dict(kind=kind, edges=[(a, b) for a in adj for b in adj[a]], waits=dict(in_deg),
                           queue=list(queue), result=list(result), **kw))

    adj, in_deg, queue, result = {}, {}, [], []

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def alienOrder(self, words: list[str]) -> str:
            nonlocal adj, in_deg, queue, result
            adj = defaultdict(set)
            in_deg = {c: 0 for w in words for c in w}
            rec('start', pair=None)

            for i in range(len(words) - 1):
                w1, w2 = words[i], words[i + 1]
                at = -1                                             # display only
                if len(w1) > len(w2) and w1.startswith(w2):
                    rec('prefix', pair=i, pos=None)
                    return ""
                for a, b in zip(w1, w2):
                    at += 1                                         # display only
                    if a == b:                                      # display only
                        rec('same', pair=i, pos=at, a=a, b=b)
                    if a != b:
                        if b not in adj[a]:
                            adj[a].add(b)
                            in_deg[b] += 1
                            rec('rule', pair=i, pos=at, a=a, b=b)
                        else:                                       # display only
                            rec('known', pair=i, pos=at, a=a, b=b)
                        break
                if words[i + 1].startswith(words[i]):               # display only
                    rec('short', pair=i, pos=None)

            queue = deque(c for c in in_deg if in_deg[c] == 0)
            rec('ready', pair=None)
            result = []
            while queue:
                c = queue.popleft()
                result.append(c)
                rec('take', pair=None, c=c)
                for nei in adj[c]:
                    in_deg[nei] -= 1
                    if in_deg[nei] == 0:
                        queue.append(nei)
                        rec('free', pair=None, c=c, nei=nei)
                    else:                                           # display only
                        rec('less', pair=None, c=c, nei=nei)
            try:                                                    # so the step is tied to the return line
                return "".join(result) if len(result) == len(in_deg) else ""
            finally:
                rec('done', pair=None)

    assert Solution().alienOrder(words_in) == plain_solution(words_in)
    return events


def listed(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def say(e, words, notes, first):
    k, i = e['kind'], e['pair']
    note = (notes or {}).get(k) or (notes or {}).get((k, i, e.get('pos'))) or (notes or {}).get((k, i))
    if k == 'start':
        return (f"There are {len(e['waits'])} different letters: {listed(e['waits'])}. So far none of them has to wait for another.",
                "Compare each word with the next one to find out which letter comes first.", STEP)
    if k == 'same':
        return (f"{words[i]} and {words[i + 1]} both have {e['a']} in place {e['pos'] + 1}. That tells us nothing, so look further along.", "", 0.9)
    if k == 'rule':
        return (f"{words[i]} comes before {words[i + 1]}, and here {e['a']} meets {e['b']}. So {e['a']} comes before {e['b']}.",
                note or ("Stop there. The first difference decides the order, and the letters after it say nothing." if first else ""),
                KEY if note or first else STEP)
    if k == 'known':
        return (f"{words[i]} and {words[i + 1]} say that {e['a']} comes before {e['b']}. We knew that.", note or "Don't count it twice.", KEY if note else STEP)
    if k == 'short':
        return (f"{words[i + 1]} starts with all of {words[i]}, and the shorter one comes first. That's allowed, but it gives no rule.",
                note or "", KEY if note else STEP)
    if k == 'prefix':
        return (f"{words[i]} comes before {words[i + 1]}, but {words[i + 1]} is just its beginning. No alphabet allows that, so return an empty string.",
                note or "", END)
    if k == 'ready':
        q = e['queue']
        if not q:
            return ("Every letter is waiting for another one, so there's nowhere to start.", "", KEY)
        return (f"No more words. {listed(q)} {'waits' if len(q) == 1 else 'wait'} for nobody, so {'it goes' if len(q) == 1 else 'they go'} in the queue.",
                "If nothing has to come before a letter, it can safely go first.", KEY)
    if k == 'take':
        return (f"Take {e['c']} from the queue and write it down.", "Every letter that was waiting for it now waits for one letter fewer.", STEP if len(e['result']) < 2 else 1.0)
    if k == 'free':
        return (f"{e['nei']} was only waiting for {e['c']}. Now it's free, so it joins the queue.", "", STEP)
    if k == 'less':
        n = e['waits'][e['nei']]
        return (f"{e['nei']} is still waiting for {n} more letter{'s' if n != 1 else ''}, so it stays where it is.", "", STEP)
    if len(e['result']) == len(e['waits']):
        return (f"All {len(e['waits'])} letters are written down. The alien alphabet is {''.join(e['result'])}.", note or "", END)
    return ("Some letters never became free. They wait for each other in a circle, so return an empty string.", note or "", END)


class Row(View):
    """Two views side by side."""

    def __init__(self, left, right, split=0.5):
        self.left, self.right, self.split = left, right, split

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        mid = x0 + (x1 - x0) * self.split
        self.left.draw(p, (x0, y0, mid - 12, y1))
        self.right.draw(p, (mid + 12, y0, x1, y1))
        self.used = max(self.left.used, self.right.used)


class Column(View):
    """Views stacked top to bottom."""

    def __init__(self, items, gap=20):
        self.items, self.gap = items, gap

    def draw(self, p, box):
        x0, y0, x1, y1 = box
        y = y0
        for v in self.items:
            v.draw(p, (x0, y, x1, y1))
            y += v.used + self.gap
        self.used = y - y0 - self.gap


def build(words, subtitle, notes=None):
    sc = Scene('#269 Alien Dictionary: find the rules, then free the letters', subtitle, side_width=230)
    legend = [(ACTIVE, 'this step'), (style('window')[1], 'free, in the queue'), (style('good')[1], 'written down')]
    ruled = False
    letters = list(dict.fromkeys(c for w in words for c in w))
    for e in trace(words):
        k, i = e['kind'], e['pair']
        first = k == 'rule' and not ruled
        ruled = ruled or k == 'rule'
        chips = [(w, 'active' if i is not None and x in (i, i + 1) else 'plain' if i is None or x > i else 'muted') for x, w in enumerate(words)]
        left = [ChipsView(chips, 'The words, in order', size=15)] if i is not None or k == 'start' else []    # not needed once the rules are known
        if i is not None:
            for w in (words[i], words[i + 1]):
                st = {}
                for x in range(len(w)):
                    pos = e['pos']
                    if k in ('prefix', 'short'):
                        st[x] = 'muted' if x < min(len(words[i]), len(words[i + 1])) else ('bad' if k == 'prefix' else 'good')
                    else:
                        st[x] = 'muted' if x < pos else 'plain' if x > pos else ('plain' if k == 'same' else 'active')
                left.append(ArrayView(list(w), styles=st, cell=36, indices=False))
        elif k != 'start':
            left.append(QueueView([(c, 'window') for c in e['queue']], 'Queue'))
            left.append(ArrayView([e['result'][x] if x < len(e['result']) else None for x in range(len(e['waits']))],
                                  styles={x: 'good' for x in range(len(e['result']))}, cell=min(44, 250 // len(e['waits'])), indices=False))
        st = {c: 'good' for c in e['result']}
        st.update({c: 'window' for c in e['queue']})
        if k == 'done' and len(e['result']) < len(e['waits']):
            st.update({c: 'bad' for c in e['waits'] if c not in e['result']})
        es, rings = {}, []
        for x in e['result']:
            for y in e['edges']:
                if y[0] == x:
                    es[y] = 'good'
        if k in ('rule', 'known'):
            es[(e['a'], e['b'])] = 'active'
            rings = [(e['a'], ACTIVE), (e['b'], ACTIVE)]
        elif k == 'take':
            rings = [(e['c'], ACTIVE)]
        elif k in ('free', 'less'):
            es[(e['c'], e['nei'])] = 'active'
            rings = [(e['nei'], ACTIVE)]
        graph = GraphView(letters, e['edges'], directed=True, styles=st, edge_styles=es, rings=rings, height=360, split=True)
        rows = []
        for c in letters:
            n = e['waits'][c]
            rows.append((c, 'written' if c in e['result'] else f"{n} letter{'s' if n != 1 else ''}",
                         'good' if c in e['result'] else 'window' if c in e['queue'] else 'active' if e.get('nei') == c or (k == 'rule' and e['b'] == c) else None))
        cap, sub, hold = say(e, words, notes, first)
        sc.frame([Row(Column(left), graph, 0.46)], cap, sub, hold,
                 side=MapView(rows, 'Waiting for', headers=('letter', 'how many')),
                 counters={'rules': len(e['edges'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for words, want in SAMPLES:                                # both wrong versions pass all three samples
        assert plain_solution(words) == first_attempt(words, every_difference=True) == first_attempt(words, prefix_check=False) == want
    assert plain_solution(HARD_LATER) == "ebad" and first_attempt(HARD_LATER, every_difference=True) == ""
    wrong = first_attempt(HARD_PREFIX, prefix_check=False)
    assert plain_solution(HARD_PREFIX) == "" and sorted(wrong) == list("abcd")
    return [
        (build(HARD_LATER, 'Hard example: only the first difference counts. Answer "ebad".', NOTES_LATER),
         "Some of these words differ in two places. Reading a rule from every difference passes all three samples, but here it "
         "finds a contradiction and returns an empty string. The answer is \"ebad\"."),
        (build(HARD_PREFIX, 'Hard example: a longer word listed before its own beginning. Answer "".', NOTES_PREFIX),
         "The letters never contradict each other, but the last two words are the wrong way round. Without a check for that, all "
         f"three samples pass, and here you'd return \"{wrong}\". The answer is an empty string."),
    ]


def main():
    args = cli()
    sc = build(WORDS, 'words = ["wrt", "wrf", "er", "ett", "rftt"], sorted by an alphabet we have to work out.')
    finish(sc, 269, "Watch the first two words: they only differ in the last letter, and that one difference gives the first rule, t before f.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
