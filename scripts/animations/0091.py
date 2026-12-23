#!/usr/bin/env python3
"""#91 Decode Ways: each new digit can be read alone (from the count one step
back) or as a pair with the digit before it (from the count two steps back).

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. The input is "11106", the example in
the problem statement, because its zero shows both checks failing in turn.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

S = "11106"   # from the problem statement: "AAJF" (1 1 10 6) and "KJF" (11 10 6)

# Hard examples (interactive page only). Notes are keyed by (kind, i) and
# replace that frame's second caption line (held as a KEY moment).
# 1) Pairs that start with 1 or 2 but aren't letters. "A pair works if it starts
#    with 1 or 2" passes all three samples, then answers 6 here instead of 2.
HARD1 = "12729"
HARD1_NOTES = {
    ('pair', 1): "12 is L. So far 'starts with 1 or 2' looks like a good enough rule.",
    ('pair', 2): "27 starts with 2, but the last letter is Z = 26. The rule has to check the whole number.",
    ('pair', 3): "Same count as before: the 7 and the 2 can only be read one at a time.",
    ('pair', 4): "29 is past Z as well. 'Starts with 1 or 2' would count it, its second wrong pair.",
    ('done', None): "'A pair works if it starts with 1 or 2' answers 6: it counts 27 and 29 as letters.",
}
# 2) A zero nothing can rescue. "A zero must join the digit before it, so take the
#    count two steps back" passes all three samples, then answers 2 here, not 0.
HARD2 = "12301"
HARD2_NOTES = {
    ('single', 3): "A lone 0 is never a letter, so its only hope is the 3 before it.",
    ('pair', 3): "30 is past 26, so the zero can't join the 3 either. There's no way to read '1230': ways[4] = 0.",
    ('single', 4): "The 1 is a fine letter, but it's added to 0 decodings. A dead end stays dead.",
    ('pair', 4): "01 starts with a zero, so it's not a code. Both boxes this one could build on gave nothing.",
    ('done', None): "'A zero always joins the digit before it' answers 2. Joining only works for 10 and 20.",
}


def starts_with_1_or_2(s):
    """First attempt 1: only look at a pair's first digit."""
    if s[0] == '0':
        return 0
    prev2, prev1 = 1, 1
    for i in range(1, len(s)):
        curr = prev1 if s[i] != '0' else 0
        if s[i - 1] in '12':
            curr += prev2
        prev2, prev1 = prev1, curr
    return prev1


def zero_always_joins(s):
    """First attempt 2: treat every 0 as the second half of a pair, unchecked."""
    if s[0] == '0':
        return 0
    prev2, prev1 = 1, 1
    for i in range(1, len(s)):
        if s[i] == '0':
            curr = prev2
        else:
            curr = prev1 + (prev2 if 10 <= int(s[i - 1:i + 1]) <= 26 else 0)
        prev2, prev1 = prev1, curr
    return prev1


def decodings(s):
    """Every decoding, spelled out, to list under the final answer."""
    if not s:
        return [[]]
    out = []
    for k in (1, 2):
        if len(s) >= k and s[0] != '0' and int(s[:k]) <= 26:
            out += [[s[:k]] + rest for rest in decodings(s[k:])]
    return out


def trace(s):
    events = []

    def rec(kind, **kw):
        events.append(dict(kind=kind, **kw))

    class Solution:
        # ---- the notebook's solution, with rec() calls added ----
        def numDecodings(self, s: str) -> int:
            if s[0] == '0':
                return 0
            prev2, prev1 = 1, 1
            rec('base', prev2=prev2, prev1=prev1)
            for i in range(1, len(s)):
                curr = 0
                if s[i] != '0':
                    curr += prev1
                rec('single', i=i, ok=s[i] != '0', add=prev1, curr=curr, prev2=prev2, prev1=prev1)
                two_digit = int(s[i - 1:i + 1])
                if 10 <= two_digit <= 26:
                    curr += prev2
                rec('pair', i=i, ok=10 <= two_digit <= 26, two=s[i - 1:i + 1], add=prev2,
                    curr=curr, prev2=prev2, prev1=prev1)
                prev2, prev1 = prev1, curr
            rec('done', ans=prev1)
            return prev1

    rec('start')
    Solution().numDecodings(s)
    return events


def words(e, S, notes=None):
    cap, sub, hold = _words(e, S)
    if notes is not None:
        key = (e['kind'], e.get('i'))
        if key in notes:
            sub, hold = notes[key], (END if e['kind'] == 'done' else KEY)
    return cap, sub, hold


def _words(e, S):
    k, main = e['kind'], S == "11106"
    if k == 'start':
        return ("ways[k] = how many ways to decode the first k digits.",
                "Fill it left to right; the answer is the last box. The code keeps only the newest two boxes.", STEP)
    if k == 'base':
        return ("Start: ways[0] = 1 (nothing to decode is one way), ways[1] = 1 ('1' is A).",  # every input here starts with 1
                "These two are the only boxes not built from earlier ones. prev2 and prev1 hold them.", KEY)
    if k == 'done':
        reads = [''.join(chr(64 + int(c)) for c in d) + f" ({' '.join(d)})" for d in decodings(S)]
        assert len(reads) == e['ans']
        spelled = ' and '.join(reads) if reads else "no way to split it into letters"
        return (f"numDecodings returns {e['ans']}: {spelled}.",
                "One pass, two numbers remembered at a time: O(n) time, O(1) extra space.", END)
    i, d = e['i'], S[e['i']]
    if k == 'single':
        if e['ok']:
            extra = ("Every way to decode the first {0} digits, plus '{1}' on the end.".format(i, d))
            hold = KEY if i == 1 else STEP
            if i == 4 and main:
                extra = "'6' alone is F, so every decoding of '1110' just gets an F added."
                hold = STEP
            return (f"Read '{d}' alone: it's a letter, so take ways[{i}] = {e['add']}.", extra, hold)
        return (f"Read '{d}' alone: no letter is 0, so this adds nothing.",
                "A zero can only ever be the second half of 10 or 20.", KEY)
    if k == 'pair':
        two = e['two']
        if e['ok']:
            if i == 3 and main:
                return (f"Read '{two}' as a pair: that's J, so take ways[{i - 1}] = {e['add']}. Total {e['curr']}.",
                        "The zero survives only because the 1 before it can join it.", KEY)
            return (f"Read '{two}' as a pair: that's a letter, so add ways[{i - 1}] = {e['add']}. Total {e['curr']}.",
                    f"ways[{i + 1}] = ways[{i}] + ways[{i - 1}]: the last digit alone, or the last two together.",
                    KEY if i == 1 else STEP)
        if two[0] != '0':
            return (f"Read '{two}' as a pair: no letter is above 26, so add nothing. Total {e['curr']}.", "", STEP)
        return (f"Read '{two}' as a pair: a leading zero isn't a letter, so add nothing. Total {e['curr']}.",
                "Checking only '<= 26' would wrongly count 06 here and answer 5.", KEY)


def build(S, notes=None):
    n = len(S)
    sc = Scene('#91 Decode Ways: one digit alone, or two together',
               'Box k = ways to decode the first k digits. Arrows show which earlier boxes a new box adds up.')
    legend = [(ACTIVE, 'digits being read'), (style('good')[1], 'filled'),
              (REJECT, 'not a letter, adds nothing')]
    ways = [None] * (n + 1)
    for e in trace(S):
        k = e['kind']
        styles, links, rings = {}, [], []
        dig = [''] + list(S)
        if k == 'base':
            ways[0], ways[1] = 1, 1
        if k in ('single', 'pair'):
            i = e['i']
            ways[i + 1] = e['curr']
            if k == 'single':
                styles[(0, i + 1)] = 'active'
            else:
                styles[(0, i)] = styles[(0, i + 1)] = 'active'
            # the single-digit arrow stays on screen while the pair is checked
            sok = S[i] != '0'
            links.append(dict(src=(1, i), dst=(1, i + 1), cross=not sok, lift=-30,
                              color=style('good')[1] if k == 'pair' else ACTIVE,
                              label=None if k == 'pair' else (f'+{e["prev1"]}' if sok else None)))
            if k == 'pair':
                links.append(dict(src=(1, i - 1), dst=(1, i + 1), lift=-84, cross=not e['ok'],
                                  label=f'+{e["prev2"]}' if e['ok'] else None))
            rings = [((1, i + 1), ACTIVE)]
        for c in range(n + 1):
            if ways[c] is not None and (1, c) not in [r[0] for r in rings]:
                styles[(1, c)] = 'good'
        if k == 'done':
            styles[(1, n)] = 'good'
            rings = [((1, n), style('good')[1])]
        if k == 'base':
            rings = [((1, 0), ACTIVE), ((1, 1), ACTIVE)]
        vals = [dig, [('' if v is None else v) for v in ways]]
        table = DPTableView(vals, row_labels=['digit', 'ways'],
                            col_labels=[f'k={c}' for c in range(n + 1)],
                            styles=styles, rings=rings, links=links, max_cell=74)
        if k in ('single', 'pair', 'base'):
            p2 = e['prev2'] if k != 'base' else 1
            p1 = e['prev1'] if k != 'base' else 1
            rows = [('prev2', str(p2)), ('prev1', str(p1))]
            if k != 'base':
                rows = [('i', str(e['i'])), ('prev2', f'{p2}  = ways[{e["i"] - 1}]'),
                        ('prev1', f'{p1}  = ways[{e["i"]}]'), ('curr', str(e['curr']), 'active')]
        elif k == 'done':
            rows = [('prev1', f'{e["ans"]}  = ways[{n}]', 'good')]
        else:
            rows = []
        side = MapView(rows, 'Variables', headers=('name', 'value'), empty='(not started)')
        cap, sub, hold = words(e, S, notes)
        sc.frame([TextView([f's = "{S}"'], size=18), table], cap, sub, hold, side=side, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for s, wrong, right, bad in ((HARD1, starts_with_1_or_2, 2, 6), (HARD2, zero_always_joins, 0, 2)):
        assert trace(s)[-1]['ans'] == right and wrong(s) == bad
        assert [wrong(x) for x in ("12", "226", "06")] == [2, 3, 0]     # passes LeetCode's samples
    return [(build(HARD1, HARD1_NOTES),
             "s = \"12729\": 27 and 29 start with a 2 but no letter goes past 26. Checking only the pair's "
             "first digit passes every sample and answers 6 here; the real answer is 2."),
            (build(HARD2, HARD2_NOTES),
             "s = \"12301\": the zero follows a 3, and 30 isn't a letter, so nothing can use it and the answer "
             "is 0. Assuming a zero always joins the digit before it answers 2.")]


def main():
    args = cli()
    sc = build(S)
    finish(sc, 91, "Watch the zero at k=4: read alone it's not a letter, so the only way in is "
                   "as the pair 10, and then 06 is rejected too.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
