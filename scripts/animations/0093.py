#!/usr/bin/env python3
"""#93 Restore IP Addresses: cut one part at a time, and give up on a cut that can't lead anywhere.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Every part that gets tried is a
frame, including the ones the four checks turn away.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

S = "25525511135"          # LeetCode example 1

# Hard examples (interactive page only). Notes are keyed by event number and
# replace that frame's second caption line (held as a KEY moment).
# 1) "Reject a part like 01" isn't the whole zero rule: 00 and 000 are out too.
#    Testing `starts with 0 and is more than 0` passes all three samples, then
#    returns 4 addresses here instead of 1.
HARD1 = "10000"
HARD1_NOTES = {
    0: "Four zeros. A lone 0 is a fine part, but 00 isn't, and that's the rule most first attempts get half right.",
    5: "00 is the number 0, so 'reject 01, 02...' lets it through and adds 1.0.0.00, which isn't an address.",
    7: "Same trap one part earlier: accepting 00 here would add 1.0.00.0.",
    9: "And once more: accepting 00 here would add 1.00.0.0.",
    15: "That's the only one: the spare digit has to go with the 1, because no zero can take it.",
    -1: "Allowing 00 returns 4: 10.0.0.0, plus 1.00.0.0, 1.0.00.0 and 1.0.0.00.",
}
# 2) A three-digit part has to be checked as a number. "It starts with 1 or 2"
#    passes all three samples, then accepts 292 here and returns two addresses.
HARD2 = "8292122216"
HARD2_NOTES = {
    0: "Ten digits, so at least two parts must have three digits. Watch which three-digit parts are allowed.",
    4: "292 starts with a 2, like 255 does. Checking only the first digit would accept 8.292.122.216.",
    -1: "Checking 'starts with 1 or 2' returns 8.292.122.216 as well. Compare the number with 255.",
}


def parts_ok(seg, zero_rule, big_rule):
    return not (len(seg) > 1 and zero_rule(seg)) and not big_rule(seg)


def first_attempt(s, zero_rule, big_rule):
    """Every way to place three dots, checked with the given (wrong) rules."""
    out = []
    for a in range(1, 4):
        for b in range(1, 4):
            for c in range(1, 4):
                parts = [s[:a], s[a:a + b], s[a + b:a + b + c], s[a + b + c:]]
                if 1 <= len(parts[3]) <= 3 and all(p and parts_ok(p, zero_rule, big_rule) for p in parts):
                    out.append('.'.join(parts))
    return out


def allows_00(s):
    """First attempt 1: a leading zero is only rejected when the part is above 0."""
    return first_attempt(s, lambda p: p[0] == '0' and int(p) > 0, lambda p: int(p) > 255)


def starts_with_1_or_2(s):
    """First attempt 2: a three-digit part is fine if it starts with 1 or 2."""
    return first_attempt(s, lambda p: p[0] == '0', lambda p: len(p) == 3 and p[0] not in '12')


def trace(s):
    events, calls = [], []

    def rec(kind, start, parts, result, **kw):
        events.append(dict(kind=kind, start=start, parts=list(parts), result=list(result),
                           calls=[(a, list(b)) for a, b in calls], **kw))

    # ---- the notebook's solution, with rec() calls added ----
    def restoreIpAddresses(s):
        result = []
        rec('start', 0, [], result)

        def backtrack(start, parts):
            calls.append((start, list(parts)))
            if len(parts) == 4 and start == len(s):
                result.append('.'.join(parts))
                rec('record', start, parts, result)
                calls.pop()
                return
            if len(parts) == 4 or start == len(s):
                calls.pop()
                return

            for length in range(1, 4):
                if start + length > len(s):
                    break
                seg = s[start:start + length]
                if len(seg) > 1 and seg[0] == '0':
                    rec('zero', start, parts, result, seg=seg)
                    break
                if int(seg) > 255:
                    rec('big', start, parts, result, seg=seg)
                    break
                remaining = len(s) - (start + length)
                seg_left = 3 - len(parts)
                if remaining < seg_left or remaining > seg_left * 3:
                    rec('few' if remaining < seg_left else 'many', start, parts, result, seg=seg,
                        remaining=remaining, seg_left=seg_left)
                    continue

                parts.append(seg)
                rec('place', start, parts, result, seg=seg, remaining=remaining, seg_left=seg_left)
                backtrack(start + length, parts)
                parts.pop()
                rec('undo', start, parts, result, seg=seg)
            calls.pop()

        backtrack(0, [])
        rec('done', len(s), [], result)
        return result

    restoreIpAddresses(s)
    return events


def n_of(k, word):
    return f"{k} {word}{'' if k == 1 else 's'}"


def words(e, s, first):
    k, seg = e['kind'], e.get('seg')
    new = first.get(k) == id(e)
    if k == 'start':
        return (f"Cut {len(s)} digits into 4 parts. Each part is 0 to 255, with no extra zero in front.",
                "Choose one part at a time, from the left. Each part is 1, 2 or 3 digits long.", KEY)
    if k == 'many':
        room = e['seg_left'] * 3
        if not room:
            return (f"Try {seg} as the 4th part: {n_of(e['remaining'], 'digit')} would be left over.",
                    "The 4th part has to use up every digit.", QUICK * 2.2)
        return (f"Try {seg}: that leaves {n_of(e['remaining'], 'digit')} for {n_of(e['seg_left'], 'part')}. Too many.",
                f"{n_of(e['seg_left'], 'part').capitalize()} can hold {room} digits at most. "
                "A longer part here may still work, so keep going." if new else
                f"The rest can hold {room} at most.",
                KEY if new else QUICK * 2.2)
    if k == 'few':
        return (f"Try {seg}: that leaves {n_of(e['remaining'], 'digit')} for {n_of(e['seg_left'], 'part')}. Not enough.",
                "Every part needs at least one digit.", QUICK * 2.2)
    if k == 'big':
        return (f"Try {seg}: over 255, so it can't be a part.",
                "No need to go deeper: nothing we cut later could repair this one." if new else "", KEY if new else STEP)
    if k == 'zero':
        return (f"Try {seg}: a part can't start with 0 unless it's just 0.",
                "Longer parts from here start with the same 0, so stop trying lengths." if new else "", KEY if new else STEP)
    if k == 'place':
        left = e['seg_left']
        return (f"{seg} fits. Put a dot after it: {n_of(e['remaining'], 'digit')} left for {n_of(left, 'part')}."
                if left else f"{seg} fits, and it uses up every digit. That's the 4th part.", "", STEP)
    if k == 'record':
        return (f"4 parts and no digits left over: {'.'.join(e['parts'])} is an address. Save it.",
                "Then back up and look for others.", KEY if new else STEP)
    if k == 'undo':
        more = len(seg) < 3 and e['start'] + len(seg) < len(s)
        return (f"Take {seg} back" + (" and try a longer part from the same spot." if more else
                                      ". There's no longer part to try here, so this call is finished."),
                "Undoing the choice is what lets one list of parts serve the whole search." if new else "",
                KEY if new else QUICK * 1.8)
    got = len(e['result'])
    return (f"Every cut has been tried or ruled out: {got} address{'es' if got != 1 else ''}.",
            "At most 27 ways to place 3 dots, so this is a tiny search whatever the digits are.", END)


def build(s, notes=None):
    events = trace(s)
    first = {}
    for e in events:
        first.setdefault(e['kind'], id(e))
    sc = Scene('#93 Restore IP Addresses: one part at a time', f's = "{s}". Orange bars are the dots placed so far.')
    legend = [(ACTIVE, 'part being tried'), (style('good')[1], 'part placed'), (style('bad')[1], 'ruled out')]
    for idx, e in enumerate(events):
        k, styles, cuts, at = e['kind'], {}, [], 0
        for j, part in enumerate(e['parts']):
            for c in range(at, at + len(part)):
                styles[c] = 'good'
            at += len(part)
            if j < 3:
                cuts.append(at)
        if k in ('many', 'few', 'zero', 'big'):
            for c in range(e['start'], e['start'] + len(e['seg'])):
                styles[c] = 'bad'
        if k == 'place':
            for c in range(e['start'], e['start'] + len(e['seg'])):
                styles[c] = 'active'
        if k == 'undo':
            for c in range(e['start'], e['start'] + len(e['seg'])):
                styles[c] = 'muted'
        ptr = {'start': e['start']} if k not in ('start', 'done', 'record') else {}
        row = ArrayView(list(s), styles, pointers=ptr, title='s', cell=min(40, 470 // len(s)), cuts=cuts)
        slots = [(p, 'good') for p in e['parts']] + [('?', 'muted')] * (4 - len(e['parts']))
        parts = ChipsView(slots, 'Parts so far (4 needed)', size=18)
        got = [(r, 'good' if k in ('record', 'done') and r == e['result'][-1] or k == 'done' else None) for r in e['result']]
        found = ChipsView(got, 'Addresses found')
        stack = [f"backtrack({a}, [{', '.join(b)}])" for a, b in e['calls']]
        cap, sub, hold = words(e, s, first)
        if notes is not None:
            key = -1 if k == 'done' else idx
            if key in notes:
                sub, hold = notes[key], (END if k == 'done' else KEY)
            elif hold == KEY:
                hold = STEP                             # pause only where a note says why
        sc.frame([row, parts, found], cap, sub, hold,
                 side=StackView(stack, 'Call stack', base='restoreIpAddresses', empty='(not started)' if k == 'start' else '(finished)'),
                 counters={'found': len(e['result'])}, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    samples = ("25525511135", "0000", "101023")
    for s, wrong, right, bad in (
            (HARD1, allows_00, ['10.0.0.0'], ['1.0.0.00', '1.0.00.0', '1.00.0.0', '10.0.0.0']),
            (HARD2, starts_with_1_or_2, ['82.92.122.216'], ['8.292.122.216', '82.92.122.216'])):
        assert trace(s)[-1]['result'] == right and wrong(s) == bad
        assert all(wrong(x) == trace(x)[-1]['result'] for x in samples)      # LeetCode's samples all pass
    return [(build(HARD1, HARD1_NOTES),
             "s = \"10000\". The part 00 is the number 0, so a check that only rejects 01, 02 and so on lets it "
             "in: every sample passes, and this input returns 4 addresses instead of 1."),
            (build(HARD2, HARD2_NOTES),
             "s = \"8292122216\". 292 starts with a 2 but it's over 255. Judging a three-digit part by its first "
             "digit passes every sample and adds a fake address here.")]


def main():
    args = cli()
    sc = build(S)
    finish(sc, 93, "Watch the very first try, 2: it's a perfectly good number, but it leaves 10 digits for three "
                   "parts that can hold 9 at most, so the search never goes down that path.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
