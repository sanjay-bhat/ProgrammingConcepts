#!/usr/bin/env python3
"""#294 Flip Game II: give each group of '+' a number, and let equal numbers cancel out.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
from functools import lru_cache
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = "++++"                                                    # LeetCode example 1
SAMPLES = [(MAIN, True), ("+", False)]

# Hard examples (interactive page only). Both first attempts pass LeetCode's two examples.
# Notes are keyed by (kind of step, length of the group), or by the kind alone, and hold the frame.
# 1) Whoever can move wins.
HARD_FIVE = "+++++"
NOTES_FIVE = {
    ('value', 4): "Four in a row would be a win. One more plus sign changes that.",
    ('value', 5): "There are four flips here, and a 0 isn't among them. So we can never hand over a lost game.",
    'done': "We can move, and it doesn't help. After any flip, one move is left, and the other player makes it.",
}
# 2) Whoever has one winning group wins.
HARD_THREE = "++++++-++++-+++"
NOTES_THREE = {
    'groups': "Each of them would be a win if it were alone. That's not enough to say who wins all three together.",
    ('value', 6): "Now we have a number for all three lengths.",
    'done': "Whatever we do, the other player can make everything cancel out again.",
}


@lru_cache(None)
def by_playing(s):
    """The certain answer for the check: try every flip, and let the other player do the same."""
    return any(s[i:i + 2] == '++' and not by_playing(s[:i] + '--' + s[i + 2:]) for i in range(len(s) - 1))


def can_move(s):
    """First attempt 1: if there's a move, the starter wins."""
    return '++' in s


def one_good_group(s):
    """First attempt 2: solve each group alone, and win if one of them is a win."""
    return any(by_playing(g) for g in s.split('-'))


def trace(currentState):
    events = []
    st = dict(groups=[], value=[], reach=set(), k=None, left=None, total=None, seen=0)

    def rec(kind):
        events.append(dict(kind=kind, k=st['k'], left=st['left'], total=st['total'], seen=st['seen'],
                           groups=list(st['groups']), value=list(st['value']), reach=sorted(st['reach'])))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def canWin(self, currentState: str) -> bool:
            groups = [len(g) for g in currentState.split('-')]
            st['groups'] = groups                                # display only
            rec('groups')

            value = [0] * (max(groups) + 1)
            st['value'] = value                                  # display only
            rec('start')
            for k in range(2, len(value)):
                reach = set()
                st.update(k=k, reach=reach)                      # display only
                for left in range(k - 1):
                    reach.add(value[left] ^ value[k - 2 - left])
                    st['left'] = left                            # display only
                    rec('split')
                while value[k] in reach:
                    value[k] += 1
                rec('value')

            total = 0
            st.update(k=None, total=0)                           # display only
            for g in groups:
                total ^= value[g]
                st.update(total=total, seen=st['seen'] + 1)      # display only
                if len(groups) > 1:                              # display only
                    rec('total')
            try:                                                 # so the last step is tied to the return line
                return total != 0
            finally:
                rec('done')

    assert Solution().canWin(currentState) == by_playing(currentState)
    return events


def words(e, note, first):
    kind, k, left, value, groups = e['kind'], e['k'], e['left'], e['value'], e['groups']
    hold = KEY if note else STEP
    if kind == 'groups':
        if len(groups) == 1:
            return f"There's one group, with {groups[0]} plus signs. A flip will split it into smaller ones.", note or "We give each length a number that says what it's worth.", KEY
        return f"There are {len(groups)} groups, with {', '.join(map(str, groups[:-1]))} and {groups[-1]} plus signs. They don't affect each other.", note, KEY
    if kind == 'start':
        return "With 0 or 1 plus signs, nobody can move. Whoever's turn it is loses, and that's a 0.", note or "Now we work our way up, one length at a time.", KEY
    if kind == 'split':
        a, b = left, k - 2 - left
        x, y, z = value[a], value[b], value[a] ^ value[b]
        if x == y:
            how = "They're the same, so they cancel out" if x else "Both are worth 0, so we reach a 0"
        else:
            how = f"They're worth {x} and {y}. Together" if x and y else f"Together, they're worth {max(x, y)}"
        end = '' if x and y and x != y else '.'
        if x and y and x != y:
            how += f" that's {z}."
        return f"Flip {left + 1} for {k} plus signs leaves {a} and {b}. {how}{end}", note or ("That's what the other player would have to start from." if first else "Two equal parts always cancel out." if a == b else ''), KEY if note or first or a == b else STEP
    if kind == 'value':
        r = e['reach']
        reached = ' and '.join(map(str, r)) if len(r) < 3 else ', '.join(map(str, r[:-1])) + f' and {r[-1]}'
        return f"From {k} plus signs, we reach {reached}. The smallest number that's missing is {value[k]}.", note or f"So {k} plus signs are worth {value[k]}.{' That is a lost game for whoever has to move.' if not value[k] else ''}", KEY
    if kind == 'total':
        g = groups[e['seen'] - 1]
        if e['seen'] == 1:
            return f"The first group has {g} plus signs, and that's worth {value[g]}.", note or "We write the numbers in twos and ones. Two equal digits in a column cancel out.", KEY
        return f"The next group has {g} plus signs, worth {value[g]}. After canceling, {e['total']} is left.", note, hold
    if e['total']:
        return f"The group is worth {e['total']}. That isn't 0, so the player who starts can win.", note or "The winning flip is the one that reaches 0. Here, that's the one in the middle.", END
    return "Nothing is left, so it's a 0. The player who starts can't win.", note, END


def build(state, subtitle, notes=None):
    sc = Scene('#294 Flip Game II: one number per group', subtitle, height=620)
    notes, seen = notes or {}, set()
    legend = [(style('bad')[1], 'the two that are flipped'), (ACTIVE, 'the parts that are left'), (style('good')[1], 'worth something'), (style('gold')[1], 'being worked out')]
    owner, g = [], 0                                             # which group each character belongs to
    for c in state:
        owner.append(g if c == '+' else None)
        g += c == '-'
    for e in trace(state):
        kind, k, left, value, total = e['kind'], e['k'], e['left'], e['value'], e['total']
        note = notes.get((kind, k)) or notes.get(kind, '')
        cap, sub, hold = words(e, note, kind not in seen)
        seen.add(kind)
        shown = {i: 'muted' if o is None else f'region{o + 1}' if total is None or o < e['seen'] else 'plain' for i, o in enumerate(owner)}
        views = [ArrayView([c.replace('-', '−') for c in state], shown, title='string', indices=False, cell=42)]
        if kind != 'groups':
            known = len(value) if total is not None else 2 if k is None else k + (kind == 'value')
            look = {i: ('good' if value[i] else 'bad') if i < known else 'plain' for i in range(len(value))}
            if kind == 'split':
                look[k] = 'gold'
                look[left] = look[k - 2 - left] = 'active'
            views.append(ArrayView([value[i] if i < known else '?' if i == k else '' for i in range(len(value))], look, title='worth ', cell=50))
        if kind in ('split', 'value'):
            if kind == 'split':
                row = ['+'] * left + ['−', '−'] + ['+'] * (k - 2 - left)
                views.append(ArrayView(row, {i: 'window' if i < left or i > left + 1 else 'bad' for i in range(k)}, title=f'flip {left + 1}', indices=False, cell=42))
            views.append(ChipsView([(str(x), 'window') for x in e['reach']], f'numbers we reach from {k}'))
        if total is not None:
            rows = [(f"{n} in a row = {value[n]} = {value[n] >> 1 & 1} twos, {value[n] & 1} ones", None) for n in e['groups'][:e['seen']]]
            views.append(TextView([r[0].replace('1 twos', '1 two').replace('1 ones', '1 one').replace('0 two,', '0 twos,') for r in rows] + [f'left over  = {total}'], 'Cancel equal ones'))
        sc.frame(views, cap, sub, hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for state, want in SAMPLES:                                  # both first attempts pass LeetCode's examples
        assert by_playing(state) == can_move(state) == one_good_group(state) == want
    assert by_playing(HARD_FIVE) is False and can_move(HARD_FIVE) is True
    assert by_playing(HARD_THREE) is False and one_good_group(HARD_THREE) is True
    return [
        (build(HARD_FIVE, 'Hard example: currentState = "+++++". Answer: false.', NOTES_FIVE),
         "Return true if there's any ++ to flip. That passes both of LeetCode's examples. Here, there are four flips to choose from, "
         "and each one leaves the other player exactly one move. After that, you're stuck."),
        (build(HARD_THREE, 'Hard example: currentState = "++++++-++++-+++". Answer: false.', NOTES_THREE),
         "Look at each group alone, and return true if one of them is a win. That passes both of LeetCode's examples, because they have one group only. "
         "Here, all three groups are wins, and together they're a loss."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'LeetCode example 1: currentState = "++++"')
    finish(sc, 294, "Watch the flip in the middle of four plus signs. It leaves two equal parts, and they cancel out. That's the winning move.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
