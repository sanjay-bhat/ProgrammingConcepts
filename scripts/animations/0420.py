#!/usr/bin/env python3
"""#420 Strong Password Checker: deletions go where they save the most, and a replacement does two jobs.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged. The password at the end is built from the trace, and the
script checks that it's strong. The two hard examples also run the wrong first attempts.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN_TAB = 'Main example'                                        # LeetCode's examples are too short to delete anything
MAIN = 'aaaabbbccccc12345678901'
SAMPLES = [('a', 5), ('aA1', 3), ('1337C0d3', 0)]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the kind of step, or by ('delete', number), and hold the frame.
# 1) Add up the missing kinds and the replacements.
HARD_SUM = 'aaa...bbb'
NOTES_SUM = {
    'start': "The length is fine. But there are five faults: three groups, and two kinds that are missing.",
    'kinds': "Dots are allowed, but they're neither letters nor digits. So they don't help here.",
    'groups': "Three dots in a row are a fault as well, just like three letters.",
    'done': "Add up the two numbers, 2 and 3, and you'd return 5. But two of the three replacements do two jobs.",
}
# 2) Always delete from the longest group.
HARD_LONGEST = 'aaaaaaaBBBcccccccc12345'
NOTES_LONGEST = {
    'start': "Again, 3 characters have to go. This time, the longest group is a trap.",
    ('delete', 1): "In the c's, the longest group, one deletion would save nothing: 7 divided by 3 is still 2.",
    ('delete', 3): "The a's had 7 and needed two replacements. With 5, they need only one.",
    'done': "Always delete from the longest group, and all three groups still need just as much as before. You'd return 8.",
}
KINDS = ('lowercase letter', 'uppercase letter', 'digit')


def kind(c):
    return 0 if 'a' <= c <= 'z' else 1 if 'A' <= c <= 'Z' else 2 if '0' <= c <= '9' else None


def runs(text):
    """[(first place, length)] of all groups with three or more equal characters."""
    out, i = [], 0
    while i < len(text):
        j = i
        while j < len(text) and text[j] == text[i]:
            j += 1
        if j - i >= 3:
            out.append((i, j - i))
        i = j
    return out


def strong(text):
    return 6 <= len(text) <= 20 and {kind(c) for c in text} >= {0, 1, 2} and not runs(text)


def add_up(p):
    """First attempt 1: every fault costs a step of its own."""
    missing = 3 - len({kind(c) for c in p} - {None})
    if len(p) < 6:
        return max(missing, 6 - len(p))
    return trace(p)[-1]['delete'] + missing + trace(p)[-1]['replace']


def longest_first(p):
    """First attempt 2: always delete from the longest group."""
    missing = 3 - len({kind(c) for c in p} - {None})
    if len(p) < 6:
        return max(missing, 6 - len(p))
    lengths = [n for _, n in runs(p)]
    for _ in range(len(p) - 20):
        if lengths:
            lengths[lengths.index(max(lengths))] -= 1
    return max(0, len(p) - 20) + max(missing, sum(n // 3 for n in lengths))


def trace(password):
    events = []
    st = dict(text=password, groups=[], missing=[], delete=0, replace=0, changed=[])

    def rec(kind, **kw):
        events.append(dict(kind=kind, **{**st, 'groups': [tuple(g) for g in st['groups']]}, **kw))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def strongPasswordChecker(self, password: str) -> int:
            n = len(password)
            rec('start')
            missing = 3
            if any('a' <= c <= 'z' for c in password):
                missing -= 1
            if any('A' <= c <= 'Z' for c in password):
                missing -= 1
            if any('0' <= c <= '9' for c in password):
                missing -= 1
            st['missing'] = [k for k in range(3) if all(kind(c) != k for c in password)]     # display only
            assert len(st['missing']) == missing                 # display only
            rec('kinds')

            if n < 6:
                return max(missing, 6 - n)

            groups = []
            start = 0
            for i in range(1, n + 1):
                if i == n or password[i] != password[start]:
                    if i - start >= 3:
                        groups.append(i - start)
                        st['groups'].append([start, i - start])  # display only
                    start = i
            rec('groups')

            delete = max(0, n - 20)
            if delete:                                           # display only
                rec('long')
            for _ in range(delete):
                best = -1
                for i in range(len(groups)):
                    if groups[i] >= 3 and (best < 0 or groups[i] % 3 < groups[best] % 3):
                        best = i
                if best < 0:
                    break
                groups[best] -= 1
                at, size = st['groups'][best]                    # display only
                st['text'] = st['text'][:at] + st['text'][at + 1:]       # display only
                st['groups'][best][1] = groups[best]             # display only
                for g in st['groups'][best + 1:]:                # display only
                    g[0] -= 1                                    # display only
                st['delete'] += 1                                # display only
                rec('delete', group=best, before=size)

            replace = sum(length // 3 for length in groups)
            st['replace'] = replace                              # display only
            rec('replace')
            try:                                                 # so the last step is tied to the return line
                return delete + max(missing, replace)
            finally:
                new, put = list(st['text']), [('xX7')[k] for k in st['missing']] + list('YZWVUTSRQ')
                for at, size in st['groups']:                    # display only: a password that needs exactly these steps
                    for j in range(at + 2, at + size, 3):
                        new[j] = put.pop(0)
                        st['changed'] = st['changed'] + [j]
                st['text'] = ''.join(new)
                rec('done', steps=delete + max(missing, replace))

    out = Solution().strongPasswordChecker(password)
    last = events[-1]
    if last['kind'] == 'done':
        assert strong(last['text']) and last['delete'] + len(last['changed']) == out == last['steps']
    return events


def listed(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def named(c):
    return 'dots' if c == '.' else f"{c}'s"


def words(e, password, notes):
    k = e['kind']
    note = notes.get((k, e['delete']) if k == 'delete' else k, '')
    n, text, groups = len(password), e['text'], e['groups']
    kinds = listed([('an ' if j == 1 else 'a ') + KINDS[j] for j in e['missing']]) if e['missing'] else ''
    if k == 'start':
        return (f"This password has {n} characters. How many steps does it take to make it strong?", note or
                "6 to 20 characters, all three kinds, and never the same character three times in a row.", KEY)
    if k == 'kinds' and not kinds:
        return "What's missing? Nothing. There are lowercase letters, uppercase letters and digits.", note, STEP
    if k == 'kinds':
        return f"What's missing? There isn't {kinds.replace(' and ', ' or ')} in it.", note or "That's one step, unless another step can do it along the way.", KEY
    if k == 'groups':
        need = [size // 3 for _, size in groups]
        return (f"There are {len(groups)} groups with three or more equal characters. They'd need {' + '.join(map(str, need))} = {sum(need)} replacements.", note or
                "A group needs one replacement for each three characters it has.", KEY)
    if k == 'long':
        return (f"The password may only have 20 characters. So {n - 20} have to go, whatever else we do.",
                note or "A deletion can't add anything. But if we choose well, it saves a replacement.", KEY)
    if k == 'delete':
        at, size = groups[e['group']]
        c, b = named(text[at]), e['before']
        if size // 3 < b // 3:
            what = f"{b} become {size}, and they're harmless now." if size < 3 else f"{b} become {size}, and that saves a replacement."
        else:
            what = f"{b} become {size}. It saves nothing yet, but the next one will." if b % 3 == 1 else f"{b} become {size}. That saves nothing yet."
        return f"Delete number {e['delete']} goes to the {c}. {what}", note, KEY
    if k == 'replace' and not e['delete']:
        return (f"The groups need {e['replace']} replacements, and {len(e['missing'])} kinds are missing.", note or
                "A replacement may put in any character. So it can break a group with a kind that's missing.", KEY)
    if k == 'replace':
        open_ = [f"the {named(text[at])} still need {size // 3} replacement{'s' * (size // 3 > 1)}" for at, size in groups if size >= 3]
        s = listed(open_)
        return (f"{s[0].upper()}{s[1:]}. And {len(e['missing'])} kind{'s are' if len(e['missing']) > 1 else ' is'} missing." if e['missing'] else f"{s[0].upper()}{s[1:]}, and no kind is missing.",
                note or ("A replacement may put in any character. So it can be the one that's missing." if e['missing'] else ''), KEY)
    both = max(len(e['missing']), e['replace'])
    total = f"{e['delete']} deletions and {both} replacement{'s' * (both > 1)}, so {e['steps']} steps." if e['delete'] else f"The larger number counts, so {e['steps']} steps."
    return f"{total} {text} is strong.", note or "The new character breaks the group, and it's the uppercase letter we needed.", END


def build(password, subtitle, notes=None):
    sc = Scene('#420 Strong Password Checker: one step, two jobs', subtitle, width=900, height=500)
    legend = [(style('gold')[1], 'in a group'), (ACTIVE, 'group with the deletion'), (style('good')[1], 'fine now')]
    for e in trace(password):
        k, text = e['kind'], e['text']
        looks = {}
        for g, (at, size) in enumerate(e['groups']):
            if k == 'done':
                continue
            for j in range(at, at + size):
                looks[j] = 'active' if e.get('group') == g else 'gold' if size >= 3 else 'good'
        if k == 'done':
            looks = {j: 'good' for j in e['changed']}
        chips = []
        for g, (at, size) in enumerate(e['groups']):
            c = password[[s for s, _ in runs(password)][g]]
            if k == 'done' or size < 3:
                chips.append((f'{c} × {size}: fine', 'good'))
            elif e['delete']:
                cost = size % 3 + 1
                chips.append((f"{c} × {size}: {cost} deletion{'s' * (cost > 1)} save{'s' * (cost == 1)} 1", 'active' if e.get('group') == g else 'gold'))
            else:
                chips.append((f'{c} × {size}', 'gold'))
        miss = [(KINDS[j], 'good' if k == 'done' else 'bad') for j in e['missing']]
        cap, sub, hold = words(e, password, notes or {})
        main = [ArrayView(list(text), looks, title=None, indices=False, cell=min(44, 780 // len(password) - 5)),
                ChipsView(chips, title='Groups', empty='(not counted yet)' if k in ('start', 'kinds') else '(none)'),
                ChipsView(miss, title='Missing kinds', empty='(not checked yet)' if k == 'start' else '(none)')]
        sc.frame(main, cap, sub, hold, legend=legend, counters={'length': len(text)} | ({'deleted': e['delete']} if e['delete'] else {}) | ({'steps': e['steps']} if k == 'done' else {}))
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for p, want in SAMPLES:
        assert longest_first(p) == add_up(p) == want
    assert trace(HARD_SUM)[-1]['steps'] == 3 and add_up(HARD_SUM) == 5
    assert trace(HARD_LONGEST)[-1]['steps'] == 6 and longest_first(HARD_LONGEST) == 8
    return [
        (build(HARD_SUM, 'Hard example: password = "aaa...bbb". Answer: 3.', NOTES_SUM),
         "Count the missing kinds, count the replacements for the groups, and add them up. LeetCode's three examples have no groups at all, so that passes. "
         "Here, you'd get 2 + 3 = 5. But a replacement can break a group and bring in a missing kind, so 3 steps are enough."),
        (build(HARD_LONGEST, 'Hard example: password = "aaaaaaaBBBcccccccc12345". Answer: 6.', NOTES_LONGEST),
         "If the password is too long, always delete from the longest group. LeetCode's three examples are all short, so that passes. "
         "Here, all three deletions would save nothing, and you'd return 8. The right answer is 6."),
    ]


def main():
    args = cli()
    assert trace(MAIN)[-1]['steps'] == 4 and longest_first(MAIN) == 6
    sc = build(MAIN, 'password = "aaaabbbccccc12345678901", 23 characters')
    finish(sc, 420, "Watch where the three deletions go. They don't go to the longest group, but to the ones where they save a replacement soonest.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
