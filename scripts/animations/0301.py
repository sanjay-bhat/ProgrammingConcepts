#!/usr/bin/env python3
"""#301 Remove Invalid Parentheses: where the count falls below 0, one bracket has to go.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import itertools
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = '()())()'                                       # LeetCode example 1
SAMPLES = [(MAIN, ['(())()', '()()()']), ('(a)())()', ['(a())()', '(a)()()']), (')(', [''])]
# Notes are keyed by (kind of step, text), or by the kind alone, and hold the frame.
NOTES_MAIN = {
    ('surplus', '()())()'): "We can take the one at 1 or at 3. The one at 4 stands right behind another one, so it would give the same text as 3.",
    ('flip', '(())()'): "A bracket that's never closed can't be seen from the left. From the right, it can.",
}

# Hard examples (interactive page only). Both first attempts pass all of LeetCode's examples.
# 1) Cut any closing bracket so far, also to the left of the last cut.
HARD_ORDER = '()a)b)'
NOTES_ORDER = {
    ('surplus', '()ab)'): "It's one too many again. The last cut was at 3, so we only look from 3 on. The bracket at 1 stays.",
    ('surplus', '(a)b)'): "Here the last cut was at 1, so the brackets at 2 and at 4 can both go.",
    'done': "If you also cut to the left of the last cut, the text (ab) comes out twice: once for each order.",
}
# 2) Delete the opening bracket that has no partner, without looking for other choices.
HARD_OPENING = '(a(b)'
NOTES_OPENING = {
    ('flip', '(a(b)'): "From the left, everything looks fine. But the bracket at 0 is never closed.",
    ('surplus', ')b(a('): "The one at 0 in the original text seems to be the wrong one. But the other one can go as well.",
    'done': "If you only delete the bracket without a partner, you find a(b) and miss (ab).",
}


def is_valid(text):
    count = 0
    for c in text:
        count += (c == '(') - (c == ')')
        if count < 0:
            return False
    return count == 0


def by_every_choice(s):
    """The slow, certain answer: remove 0 brackets in every way, then 1, then 2, and so on."""
    places = [i for i, c in enumerate(s) if c in '()']
    for r in range(len(places) + 1):
        texts = {''.join(c for i, c in enumerate(s) if i not in out) for out in itertools.combinations(places, r)}
        good = sorted(t for t in texts if is_valid(t))
        if good:
            return good


def cuts_anywhere(s):
    """First attempt 1: the same as the solution, but the cuts may go back to the left."""
    answers = []

    def fix(text, scan, opening, closing):
        balance = 0
        for i in range(scan, len(text)):
            balance += (text[i] == opening) - (text[i] == closing)
            if balance < 0:
                for j in range(i + 1):
                    if text[j] == closing and (j == 0 or text[j - 1] != closing):
                        fix(text[:j] + text[j + 1:], i, opening, closing)
                return
        if opening == '(':
            fix(text[::-1], 0, ')', '(')
        else:
            answers.append(text[::-1])
    fix(s, 0, '(', ')')
    return answers


def deletes_the_lonely_one(s):
    """First attempt 2: all the choices for a closing bracket, but each opening one without a partner is simply deleted."""
    answers = []

    def fix(text, scan, cut):
        balance = 0
        for i in range(scan, len(text)):
            balance += (text[i] == '(') - (text[i] == ')')
            if balance < 0:
                for j in range(cut, i + 1):
                    if text[j] == ')' and (j == 0 or text[j - 1] != ')'):
                        fix(text[:j] + text[j + 1:], i, j)
                return
        waiting = []
        for i, c in enumerate(text):
            if c == '(':
                waiting.append(i)
            elif c == ')':
                waiting.pop()
        answers.append(''.join(c for i, c in enumerate(text) if i not in waiting))
    fix(s, 0, 0)
    return answers


def trace(s):
    events, calls = [], []

    def rec(kind, **kw):
        events.append(dict(kind=kind, calls=[dict(c, counts=dict(c['counts'])) for c in calls], answers=list(answers), **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def removeInvalidParentheses(self, s: str) -> list[str]:
            nonlocal answers
            answers = []

            def fix(text, scan, cut, opening, closing):
                me = dict(text=text, scan=scan, cut=cut, opening=opening, counts={}, i=None)    # display only
                calls.append(me)                                                                # display only
                balance = 0
                for i in range(scan, len(text)):
                    me['i'] = i                                                                 # display only
                    if text[i] == opening:
                        balance += 1
                    elif text[i] == closing:
                        balance -= 1
                    me['counts'][i] = balance                                                   # display only
                    if balance >= 0:                                                            # display only
                        rec('read')
                    if balance < 0:
                        picks = [j for j in range(cut, i + 1) if text[j] == closing and (j == 0 or text[j - 1] != closing)]   # display only
                        rec('surplus', picks=picks)
                        for j in range(cut, i + 1):
                            if text[j] == closing and (j == 0 or text[j - 1] != closing):
                                rec('cut', j=j, picks=picks)
                                fix(text[:j] + text[j + 1:], i, j, opening, closing)
                        calls.pop()                                                             # display only
                        return
                me['i'] = None                                                                  # display only
                flipped = text[::-1]
                if opening == "(":
                    rec('flip', flipped=flipped)
                    fix(flipped, 0, 0, ")", "(")
                else:
                    answers.append(flipped)
                    rec('answer', flipped=flipped)
                calls.pop()                                                                     # display only

            rec('start', text=s)
            fix(s, 0, 0, "(", ")")
            rec('done', text=s)
            return answers

    answers = []
    got = Solution().removeInvalidParentheses(s)
    assert sorted(got) == by_every_choice(s) and len(set(got)) == len(got)
    return events


def show(text):
    return text or '(empty)'


def both(places):
    return ' or '.join(filter(None, [', '.join(map(str, places[:-1])), str(places[-1])]))


def words(e, note):
    kind, me = e['kind'], e['calls'][-1] if e['calls'] else None
    if kind == 'start':
        return "Read the text from the left, and count how many brackets are open.", note or "An opening bracket adds one, a closing one takes one away. Below 0, something is wrong.", KEY
    if kind == 'done':
        n = len(e['answers'])
        return (f"Every choice has been tried. There {'is 1 answer' if n == 1 else f'are {n} answers'}.",
                note or "We only cut where something was really wrong. So every path ended in an answer.", END)
    text, back = me['text'], me['opening'] == ')'
    if kind == 'flip':
        return "That's the end. No closing bracket is left over, so this side is fine. Now turn the text around.", note, KEY if note else STEP + .4
    if kind == 'answer':
        return f"That's the end again. Turned back, the text is {show(e['flipped'])}. That's an answer.", note, STEP + .9
    i = me['i']
    c, count = text[i], me['counts'][i]
    if kind == 'read':
        if c not in '()':
            return f"The letter {c}. The count stays at {count}.", note, KEY if note else QUICK
        if back:
            what = 'Read backwards, a closing bracket opens.' if c == ')' else 'And an opening bracket closes.'
        else:
            what = 'An opening bracket.' if c == '(' else 'A closing bracket.'
        return f"{what} The count is {count}.", note, KEY if note else QUICK + .2
    which = 'opening' if back else 'closing'
    if kind == 'surplus':
        picks = e['picks']
        return (f"The count falls to minus 1. Up to here, there's one {which} bracket too many, and it has to go.",
                note or (f"Any of them would do: the one at {both(picks)}." if len(picks) > 1 else f"There's only one choice, the one at {picks[0]}."), KEY)
    first = e['j'] == e['picks'][0]
    return (f"{'Remove' if first else 'Now go back, and remove'} the one at {e['j']}{'' if first else ' instead'}. Then read on from the same place.",
            note, KEY if note else STEP + .3)


def build(s, subtitle, notes=None):
    sc = Scene('#301 Remove Invalid Parentheses: cut and read on', subtitle, height=600)
    notes = notes or {}
    legend = [(style('active')[1], 'we read here'), (style('gold')[1], 'one of these goes'), (style('bad')[1], 'removed')]
    for e in trace(s):
        kind = e['kind']
        me = e['calls'][-1] if e['calls'] else dict(text=s, counts={}, i=None, opening='(', scan=0)
        text = me['text']
        note = notes.get(kind) or notes.get((kind, text), '')
        styles = {k: 'muted' for k in range(me['scan'])}
        for k in me['counts']:
            styles[k] = 'window'
        if me['i'] is not None:
            styles[me['i']] = 'active'
        for k in e.get('picks', ()):
            styles[k] = 'gold'
        if 'j' in e:
            styles[e['j']] = 'bad'
        title = '←text' if me['opening'] == ')' else 'text:'          # as wide as 'count', so the rows line up
        cell = 56
        views = []
        if kind == 'done':
            views.append(ArrayView(list(s), {}, title='text:', cell=cell))
        elif text:
            views.append(ArrayView(list(text), styles, title=title, cell=cell))
            views.append(ArrayView([me['counts'].get(k) for k in range(len(text))],
                                   {k: 'bad' if v < 0 else 'good' for k, v in me['counts'].items()} | {k: 'muted' for k in range(len(text)) if k not in me['counts']},
                                   title='count', indices=False, cell=cell))
        else:
            views.append(TextView(['Nothing is left. The empty text is valid.']))
        views.append(ChipsView([(show(a), 'good') for a in e['answers']], 'Answers', empty='(none yet)'))
        cap, sub, hold = words(e, note)
        calls = [(show(c['text']), 'region4' if c['opening'] == ')' else 'region1') for c in e['calls']]
        sc.frame(views, cap, sub, hold, legend=legend, side=StackView(calls, 'Open calls', note='the text of each call'),
                 counters={'answers': len(e['answers'])})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, want in SAMPLES:                                      # both first attempts pass LeetCode's examples
        assert by_every_choice(s) == sorted(cuts_anywhere(s)) == sorted(deletes_the_lonely_one(s)) == want
    assert by_every_choice(HARD_ORDER) == ['()ab', '(a)b', '(ab)'] and sorted(cuts_anywhere(HARD_ORDER)) == ['()ab', '(a)b', '(ab)', '(ab)']
    assert by_every_choice(HARD_OPENING) == ['(ab)', 'a(b)'] and deletes_the_lonely_one(HARD_OPENING) == ['a(b)']
    return [
        (build(HARD_ORDER, 'Hard example: s = "()a)b)". Two brackets have to go. Answer: 3 different texts.', NOTES_ORDER),
         "Remove any closing bracket so far, also to the left of the last one you removed. That passes all of LeetCode's examples, because only one closing "
         "bracket has to go there. Here it's two, and you'd remove the same two in both orders. (ab) would be in your list twice."),
        (build(HARD_OPENING, 'Hard example: s = "(a(b)". The surplus bracket is an opening one. Answer: ["(ab)","a(b)"].', NOTES_OPENING),
         "Try all the choices for a closing bracket, but simply delete each opening one that has no partner. That passes all of LeetCode's examples. Here, "
         "you'd only find a(b). The other opening bracket can go as well, and that gives (ab)."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: s = "()())()"', NOTES_MAIN)
    finish(sc, 301, "Watch the count fall to -1: that's the only place where we cut, and one of the closing brackets up to there has to go.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
