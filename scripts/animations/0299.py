#!/usr/bin/env python3
"""#299 Bulls and Cows: take the bulls out, then count what's left on both sides.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ('1123', '0111')                                          # LeetCode example 2, the one with a repeated digit
SAMPLES = [(MAIN, '1A1B'), (('1807', '7810'), '1A3B')]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, place or digit), or by the kind alone, and hold the frame.
# 1) Handing out cows from left to right: a cow takes the partner of a bull that comes later.
HARD_LATER = ('5021471', '1124071')
NOTES_LATER = {
    'start': "The guess has three 1s, and the secret has only two. And one of them is a bull at the very end.",
    ('differ', 1): "Two 1s are waiting for a partner now. If they got one at once, both 1s of the secret would be gone.",
    ('bull', 6): "This 1 belongs to the bull. So only one 1 of the secret is left for the other two.",
    ('digit', 1): "Two in the guess, but only one in the secret. One of the 1s gets nothing.",
    'done': "Hand out the cows on the way, and the first two 1s both become cows. You'd get 3A4B.",
}
# 2) Counting each digit only once.
HARD_TWICE = ('1122334', '2211433')
NOTES_TWICE = {
    'start': "Every digit that isn't a bull has a partner somewhere. How many cows is that?",
    ('digit', 1): "Two pairs of 1s are two cows, not one.",
    ('digit', 3): "The other 3 is a bull. It isn't in these lists, so it can't be counted twice.",
    'done': "Only ask which digits are left on both sides, and you'd get 4 cows: one each for the 1, the 2, the 3 and the 4.",
}


def cross_out(secret, guess):
    """The slow, certain answer: bulls first, then a free partner for each other digit."""
    used = [s == g for s, g in zip(secret, guess)]
    bulls, cows = sum(used), 0
    for s, g in zip(secret, guess):
        free = [j for j, x in enumerate(secret) if x == g and not used[j]]
        if s != g and free:
            used[free[0]] = True
            cows += 1
    return f'{bulls}A{cows}B'


def on_the_way(secret, guess):
    """First attempt 1: from left to right, take a partner for each digit as soon as we see it."""
    have, bulls, cows = {c: secret.count(c) for c in secret}, 0, 0
    for s, g in zip(secret, guess):
        if s == g:
            bulls += 1
            have[g] -= 1
        elif have.get(g, 0) > 0:
            cows += 1
            have[g] -= 1
    return f'{bulls}A{cows}B'


def as_sets(secret, guess):
    """First attempt 2: which digits are left on both sides, without asking how often."""
    left = [(s, g) for s, g in zip(secret, guess) if s != g]
    return f'{len(secret) - len(left)}A{len({s for s, _ in left} & {g for _, g in left})}B'


def trace(secret_guess):
    events = []
    st = dict(bulls=0, cows=0, place=None, digit=None, secret=[0] * 10, guess=[0] * 10)

    def rec(kind, **kw):
        st.update(kw)
        events.append(dict(st, kind=kind, secret=st['secret'][:], guess=st['guess'][:]))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def getHint(self, secret, guess):
            bulls = 0
            left_secret = [0] * 10
            left_guess = [0] * 10
            st.update(secret=left_secret, guess=left_guess)      # display only
            rec('start')

            i = -1                                               # display only
            for s, g in zip(secret, guess):
                i += 1                                           # display only
                if s == g:
                    bulls += 1
                    rec('bull', place=i, bulls=bulls)
                else:
                    left_secret[int(s)] += 1
                    left_guess[int(g)] += 1
                    rec('differ', place=i)

            cows = 0
            rec('rest', place=None)
            for digit in range(10):
                cows += min(left_secret[digit], left_guess[digit])
                if left_secret[digit] or left_guess[digit]:      # display only: skip the digits that nobody has left
                    rec('digit', digit=digit, cows=cows)

            try:                                                 # so the last step is tied to the return line
                return f"{bulls}A{cows}B"
            finally:
                rec('done', digit=None)

    assert Solution().getHint(*secret_guess) == cross_out(*secret_guess)
    return events


def times(n):
    return ('no', 'one', 'two', 'three', 'four')[n]


def words(e, secret, guess, note, seen):
    k, i, d = e['kind'], e['place'], e['digit']
    hold = KEY if note else STEP
    if k == 'start':
        return "Compare the two numbers, place by place.", note or "Below, we'll count the digits that are left over, on each side.", KEY
    if k == 'bull':
        return (f"There's a {secret[i]} on both sides. That's a bull.",
                note or ("It goes into neither list, so no cow can use this digit again." if k not in seen else ''), KEY if note or k not in seen else STEP)
    if k == 'differ':
        return (f"The secret has a {secret[i]}, and the guess has a {guess[i]}. Count both as left over.",
                note or ("We don't look for a partner yet." if k not in seen else ''), hold)
    if k == 'rest':
        return "The bulls are gone. The other digits are all in a wrong place.", "So the places don't matter any more, only how many there are.", KEY
    if k == 'digit':
        a, b = e['secret'][d], e['guess'][d]
        if min(a, b) == 0:
            return f"Only the {'secret' if a else 'guess'} has a {d} left. Without a partner, that's no cow.", note, STEP if note or 'none' not in seen else 0.9
        m = min(a, b)
        end = f"The smaller one is {m}, so that's {times(m)} cow{'s' * (m > 1)}." if a != b else f"That makes {times(m)} cow{'s' * (m > 1)}."
        return (f"For the {d}, the secret has {times(a)} left, and the guess has {times(b)}. {end}",
                note or ("Each cow needs one digit from each side." if 'pair' not in seen else ''), KEY if note or 'pair' not in seen else STEP)
    return f"{e['bulls']} bull{'s' * (e['bulls'] != 1)} and {e['cows']} cow{'s' * (e['cows'] != 1)}. The hint is {e['bulls']}A{e['cows']}B.", note or "We went through the numbers only once.", END


def build(pair, subtitle, notes=None):
    secret, guess = pair
    sc = Scene('#299 Bulls and Cows: count what\'s left over', subtitle, width=860, height=600)
    notes, seen = notes or {}, set()
    legend = [(ACTIVE, 'we are here'), (style('good')[1], 'bull'), (style('gold')[1], 'left over')]
    for e in trace(pair):
        k, i, d = e['kind'], e['place'], e['digit']
        cap, sub, hold = words(e, secret, guess, notes.get((k, d if k == 'digit' else i), notes.get(k, '')), seen)
        seen.add(k)
        if k == 'digit':
            seen.add('pair' if min(e['secret'][d], e['guess'][d]) else 'none')
        done = 0 if k == 'start' else len(secret) if i is None else i + 1

        def looks(mine):
            out = {j: 'good' if secret[j] == guess[j] else 'gold' for j in range(done)}
            if i is not None and k == 'differ':
                out[i] = 'active'
            if d is not None:
                out = {j: 'active' if s == 'gold' and mine[j] == str(d) else s if s == 'good' else 'muted' for j, s in out.items()}
            return out
        cells = {(r, c): 'gold' for r, row in enumerate((e['secret'], e['guess'])) for c, v in enumerate(row) if v}
        touched = [(0, int(secret[i])), (1, int(guess[i]))] if k == 'differ' else [(0, d), (1, d)] if d is not None else []
        cells |= {t: 'active' for t in touched}
        sc.frame([ArrayView(list(secret), looks(secret), title='secret', indices=False, cell=50),
                  ArrayView(list(guess), looks(guess), title='guess ', indices=False, cell=50),
                  TableView([e['secret'], e['guess']], row_labels=['secret', 'guess'], col_labels=list(range(10)), styles=cells, title='Left over, for each digit')],
                 cap, sub, hold, legend=legend, counters={'bulls': e['bulls'], 'cows': e['cows']})
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for pair, want in SAMPLES:
        assert cross_out(*pair) == on_the_way(*pair) == as_sets(*pair) == want
    assert cross_out(*HARD_LATER) == '3A3B' and on_the_way(*HARD_LATER) == '3A4B'
    assert cross_out(*HARD_TWICE) == '1A6B' and as_sets(*HARD_TWICE) == '1A4B'
    return [
        (build(HARD_LATER, 'Hard example: secret = "5021471", guess = "1124071". A bull at the very end. Answer: 3A3B.', NOTES_LATER),
         "Go from left to right, and give each digit a partner as soon as you see it. That passes both of LeetCode's examples. "
         "But here, the first two 1s take both 1s of the secret, and the bull at the end needs one of them. You'd get 3A4B. The answer is 3A3B."),
        (build(HARD_TWICE, 'Hard example: secret = "1122334", guess = "2211433". Almost every digit twice. Answer: 1A6B.', NOTES_TWICE),
         "Look which digits are left over on both sides, and count them. In LeetCode's two examples, each digit makes one cow at most, so that passes. "
         "But here, the 1 and the 2 make two cows each. You'd get 1A4B. The answer is 1A6B."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 2: secret = "1123", guess = "0111"')
    finish(sc, 299, "Watch the digit 1 at the end. Two are left in the guess, but only one in the secret, so that's one cow.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
