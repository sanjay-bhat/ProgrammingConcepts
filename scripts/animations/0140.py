#!/usr/bin/env python3
"""#140 Word Break II: dfs(start) returns every sentence for the rest of the
text, and each start is worked out once and remembered.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

TEXT, WORDS = "catsanddog", ["cat", "cats", "and", "sand", "dog"]      # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by (kind, start) or
# (kind, start, word) and replace that frame's second caption line (held as a KEY moment).
# 1) Three words fit at the front. Trying only the shortest and the longest passes all three
#    LeetCode samples (none offers more than two words at one spot) and misses "carpet snow".
HARD1 = ("carpetsnow", ["car", "pet", "pets", "carpet", "carpets", "snow", "now"], {
    ('call', 0): "Three words fit at the front: car, carpet and carpets. Each one leads somewhere different.",
    ('word', 0, 'carpet'): "This is neither the shortest nor the longest word here. Code that only tries those two never gets this far.",
    ('reuse', 6, 'carpet'): "The answer for snow was already worked out after car pet, so this costs nothing.",
    ('reuse', 7, 'carpets'): "Same again: now was worked out after car pets.",
    ('done', 0): "Trying only the shortest and longest word at each spot would have missed carpet snow.",
})
# 2) No answer at all. A memo that treats an empty list as "not worked out yet" passes every
#    sample, but works out the same dead ends again: 52 calls here instead of 7.
HARD2 = ("aaaaaab", ["a", "aa", "aaa"], {
    ('call', 0): "Every path through the a's looks fine until the very last letter, and no word contains a b.",
    ('ret', 6): "An empty list is a real answer: it says there's no way through from here. It has to be remembered too.",
    ('reuse', 6, 'aa'): "The stored answer is an empty list. Code that takes empty to mean not done yet would work it out again.",
    ('ret', 3): "Without remembering dead ends, this one start would be worked out again for every path that reaches it.",
    ('done', 0): "It took 7 calls. Forgetting the dead ends takes 52, and over 500 thousand for a text of 20 letters.",
})


def trace(s, wordDict):
    events, stack, memo = [], [], {}

    def rec(kind, **kw):
        events.append(dict(kind=kind, stack=[tuple(f) for f in stack], memo=dict(memo), **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def wordBreak(self, s: str, wordDict: list[str]) -> list[str]:
            word_set = set(wordDict)

            @lru_cache(maxsize=None)
            def dfs(start: int) -> list[str]:
                stack.append([start, None])                       # recorder only
                rec('call', start=start, result=[])
                if start == len(s):
                    memo[start] = [""]
                    rec('end', start=start, result=[""])
                    stack.pop()
                    return [""]
                result = []
                for end in range(start + 1, len(s) + 1):
                    word = s[start:end]
                    if word in word_set:
                        stack[-1][1] = word                       # recorder only
                        known = end in memo
                        rec('word', start=start, word=word, result=result[:])
                        for rest in dfs(end):
                            if known:
                                rec('reuse', start=end, word=word, result=result[:])
                                known = False
                            result.append(word if rest == "" else word + " " + rest)
                            rec('join', start=start, word=word, result=result[:])
                        if known:
                            rec('reuse', start=end, word=word, result=result[:])
                        stack[-1][1] = None
                try:
                    return result
                finally:                                          # recorder only
                    memo[start] = result[:]
                    rec('ret', start=start, result=result[:])
                    stack.pop()

            try:
                return dfs(0)
            finally:                                              # recorder only
                rec('done', start=0, result=memo[0])

    Solution().wordBreak(s, wordDict)
    return events


def shown(sentences):
    if not sentences:
        return 'none'
    if sentences == [""]:
        return '"" (add nothing)'
    text = ', '.join(sentences)
    return text if len(text) <= 20 else f'{len(sentences)} sentences'


def build(s, words, notes=None):
    n = len(s)
    sc = Scene('#140 Word Break II: remember the sentences for each start',
               f's = "{s}", words = {", ".join(words)}', side_width=350)
    legend = [(ACTIVE, 'word being tried'), (style('window')[1], 'words chosen so far'),
              (style('good')[1], 'finished sentences')]
    calls = 0
    for e in trace(s, words):
        k, start = e['kind'], e['start']
        rest = s[start:]
        styles, cuts = {}, []
        for f_start, f_word in e['stack']:                         # words chosen by the calls waiting
            if f_word:
                for i in range(f_start, f_start + len(f_word)):
                    styles[i] = 'window'
        if k in ('word', 'join', 'reuse'):
            at = e['stack'][-1][0]
            for i in range(at, at + len(e['word'])):
                styles[i] = 'active' if k != 'join' else 'good'
        sub, hold = '', STEP
        n_res = len(e['result'])
        if k == 'call':
            calls += 1
            if start == n:
                continue
            cap = f'Find every sentence for "{rest}". It hasn\'t been worked out yet.' if start else \
                  f'Find every sentence for "{s}". Try each word that fits at the front.'
            if start == 0:
                sub, hold = "The plan: take a word off the front, then ask the same question about what's left.", KEY
        elif k == 'end':
            cap = "Nothing is left. There's one way to finish: add nothing."
            sub = 'So this returns a list with one empty sentence. An empty list would mean "no way to finish".'
            hold = KEY if notes is None else STEP
        elif k == 'word':
            left = s[start + len(e['word']):]
            cap = f'"{e["word"]}" is a word. Next question: what are the sentences for ' + \
                  (f'"{left}"?' if left else 'the empty rest?')
        elif k == 'reuse':
            cap = (f'The sentences for "{rest}" are already known: {shown(e["memo"][start])}.' if rest else
                   "Nothing is left again. That answer is already known: add nothing.")
            sub = "A different route led to the same place, so the stored answer is used and nothing is worked out again."
            hold = KEY if notes is None else STEP
            if notes is not None:
                sub = ''
        elif k == 'join':
            cap = f'Put "{e["word"]}" in front: "{e["result"][-1]}".'
            hold = 1.1
        elif k == 'ret':
            if e['result']:
                cap = f'Every end has been tried from here. Remember {"this list" if n_res > 1 else "this"} for "{rest}".'
            else:
                cap = f'No sentence can be made from "{rest}". Remember that too.'
        else:
            cap = (f'Return {n_res} sentences: {", ".join(e["result"])}.' if e['result']
                   else 'Return an empty list: no split works.')
            sub = 'Each start was worked out once. "dog" was needed twice and solved once.'
            hold = END
        if notes:
            note = notes.get((k, start, e.get('word'))) or notes.get((k, start))
            if note:
                sub, hold = note, (END if k == 'done' else KEY)
        if k == 'ret' and e['start'] == 0:
            continue                                               # the final frame says the same thing
        head = f'Sentences found so far for "{s[e["stack"][-1][0]:] if e["stack"] else s}"'
        if k == 'end':
            head = 'Sentences for the empty rest'
        waiting = [f'"{s[a:]}"' + (f': trying {w}' if w else '') for a, w in e['stack'] if a < n]
        views = [ArrayView(list(s), styles=styles, cell=None if n > 7 else 50),
                 ChipsView([x or '(empty sentence)' for x in e['result']] and
                           [(x or '(empty sentence)', 'good') for x in e['result']],
                           title=head, max_rows=2),
                 ChipsView([(w, 'active' if i == len(waiting) - 1 else None) for i, w in enumerate(waiting)],
                           title='Questions still open, first asked on the left', max_rows=2, empty='(all answered)')]
        memo = [(f'"{s[a:]}"' if a < n else 'empty rest', shown(v), 'active' if k == 'reuse' and a == start else None)
                for a, v in e['memo'].items()]
        sc.frame(views, cap, sub, hold,
                 side=MapView(memo, 'Remembered answers', headers=('rest of the text', 'sentences'),
                              empty='(nothing yet)'),
                 legend=legend)
    return sc


def shortest_and_longest(s, words):
    """First attempt: at each spot, try only the shortest and the longest word that fits."""
    def go(i):
        if i == len(s):
            return ['']
        fits = sorted((w for w in words if s.startswith(w, i)), key=len)
        return [w if rest == '' else w + ' ' + rest
                for w in dict.fromkeys(fits[:1] + fits[-1:]) for rest in go(i + len(w))]
    return go(0)


def forgets_dead_ends(s, words):
    """First attempt: a memo tested with `if memo.get(start)`, so an empty list looks undone.
    Returns (answer, number of times the function body ran)."""
    memo, runs = {}, [0]

    def go(i):
        if memo.get(i):
            return memo[i]
        runs[0] += 1
        if i == len(s):
            memo[i] = ['']
            return memo[i]
        memo[i] = [w if rest == '' else w + ' ' + rest
                   for e in range(i + 1, len(s) + 1) for w in [s[i:e]] if w in words for rest in go(e)]
        return memo[i]
    return go(0), runs[0]


def prove():
    """The first attempts pass LeetCode's samples and go wrong on the hard examples."""
    answer = lambda s, w: trace(s, w)[-1]['result']
    runs = lambda s, w: sum(e['kind'] == 'call' for e in trace(s, w))
    for s, w, want in ((TEXT, WORDS, 2), ("pineapplepenapple", ["apple", "pen", "applepen", "pine", "pineapple"], 3),
                       ("catsandog", ["cats", "dog", "sand", "and", "cat"], 0)):
        assert answer(s, w) == shortest_and_longest(s, w) == forgets_dead_ends(s, w)[0] and len(answer(s, w)) == want
    s, w, _ = HARD1
    assert answer(s, w) == ['car pet snow', 'car pets now', 'carpet snow', 'carpets now']
    assert shortest_and_longest(s, w) == ['car pet snow', 'car pets now', 'carpets now']
    s, w, _ = HARD2
    assert answer(s, w) == [] and runs(s, w) == 7 and forgets_dead_ends(s, w) == ([], 52)


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    prove()
    return [(build(*HARD1),
             "car, carpet and carpets all fit at the front. Trying only the shortest and the longest word passes every "
             "LeetCode sample and finds 3 sentences here. There are 4: it misses carpet snow."),
            (build(*HARD2),
             "Six a's and a b, so there's no answer. A memo that treats a stored empty list as \"not done yet\" passes "
             "every LeetCode sample, but does the dead ends over again: 52 calls here instead of 7.")]


def main():
    args = cli()
    sc = build(TEXT, WORDS)
    finish(sc, 140, "Watch \"dog\": cat sand and cats and both lead to it, and the second time its answer is "
                    "already written down.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
