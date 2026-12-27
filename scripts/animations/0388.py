#!/usr/bin/env python3
"""#388 Longest Absolute File Path: one number per open folder, on a stack.

The trace comes from running the notebook's Python solution with a recorder
added; the algorithm lines are unchanged. Every box in the picture is one
character of the input, so a tab and a line break take one box each.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

SAMPLES = [("dir\n\tsubdir1\n\tsubdir2\n\t\tfile.ext", 20),
           ("dir\n\tsubdir1\n\t\tfile1.ext\n\t\tsubsubdir1\n\tsubdir2\n\t\tsubsubdir2\n\t\t\tfile2.ext", 32), ("a", 0)]
MAIN = SAMPLES[1][0]                                  # LeetCode example 2: a file far down, and two folders closed at once

# Hard examples (interactive page only). The first attempts pass all three of LeetCode's examples.
# Notes are keyed by (line, kind of step); they replace the second caption line and hold the frame.
# 1) Taking the file that sits deepest.
HARD_DEEP = "a\n\tb\n\t\tc\n\t\t\td.e\n\tphoto album\n\t\tbeach.jpeg\nreadme first.txt"
NOTES_DEEP = {
    (3, 'file'): "This is the deepest file of all, three folders down. Remember its 9.",
    (4, 'depth'): "From three tabs to one. Two folders have to go, so this has to be a loop and not a single step.",
    (5, 'file'): "Only two folders deep, but the names are long. If you only looked at the depth, you'd answer 9.",
    (6, 'depth'): "No tab at all, so this file isn't in any folder. All of them have to go.",
}
# 2) Stripping the spaces from a name, or taking four spaces for a tab.
HARD_SPACES = "my docs\n\t  draft.txt\narchive\n    notes 2016.txt"
NOTES_SPACES = {
    (1, 'depth'): "The two spaces after the tab belong to the name. Strip them, and the path is 2 characters too short.",
    (1, 'file'): "Without the two spaces, you'd get 17.",
    (3, 'depth'): "It looks as if it were inside archive. But those are spaces, and only tabs count.",
    (3, 'file'): "Take the four spaces for a tab, and you'd get archive, a slash and the name. That's 22, and it's wrong.",
}


def deepest_file(text):
    """First attempt 1: the path of the file with the most tabs, the longest if there are several."""
    folders, best = {}, (-1, 0)
    for line in text.split('\n'):
        name = line.lstrip('\t')
        depth = len(line) - len(name)
        folders[depth] = name
        if '.' in name:
            best = max(best, (depth, len('/'.join(folders[d] for d in range(depth + 1)))))
    return best[1]


def with_reading(text, change):
    """First attempts 2 and 3: the right algorithm on lines that were read wrongly."""
    folders, best = {}, 0
    for line in map(change, text.split('\n')):
        name = line.lstrip('\t')
        folders[len(line) - len(name)] = name
        if '.' in name:
            best = max(best, len('/'.join(folders[d] for d in range(len(line) - len(name) + 1))))
    return best


def strip_spaces(line):
    return '\t' * line.count('\t') + line.strip()


def spaces_are_tabs(line):
    return line.replace('    ', '\t')


def trace(text):
    events = []
    st = dict(row=None, name='', depth=None, length=None, best=0, folders=[], before=[0], gone='')

    def rec(kind):
        events.append(dict(kind=kind, **{**st, 'folders': list(st['folders']), 'before': list(st['before'])}))

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def lengthLongestPath(self, input: str) -> int:
            best = 0
            before = [0]
            st.update(before=before, best=best)                          # display only
            rec('start')
            for row, line in enumerate(input.split("\n")):
                name = line.lstrip("\t")
                depth = len(line) - len(name)
                st.update(row=row, name=name, depth=depth, length=None)  # display only
                rec('depth')
                while len(before) > depth + 1:
                    before.pop()
                    st['gone'] = st['folders'].pop()                     # display only
                    rec('pop')
                length = before[-1] + len(name)
                st['length'] = length                                    # display only
                if "." in name:
                    st['old'] = best                                     # display only
                    best = max(best, length)
                    st['best'] = best                                    # display only
                    rec('file')
                else:
                    before.append(length + 1)
                    st['folders'].append(name)                           # display only
                    rec('push')
            st['row'] = None                                             # display only
            rec('done')
            return best

    got = Solution().lengthLongestPath(text)
    assert got == with_reading(text, lambda line: line)
    return events


def tabs(k):
    return ['no tab', 'one tab', 'two tabs', 'three tabs', 'four tabs'][k]


def words(e, note, seen):
    k, name = e['kind'], e['name'].strip()
    hold = KEY if note else STEP
    if k == 'start':
        return ("Each box with something in it is one character. A tab is one box, and so is a line break.",
                note or "The tabs say how deep a name sits. Names with a dot are files, and the others are folders.", KEY)
    if k == 'depth':
        d, extra = e['depth'], len(e['before']) - e['depth'] - 1
        if e['row'] == 0:
            return f"{name} has {tabs(d)}, so it's at the top level.", note or "The stack has only the 0, because nothing comes before a name up here.", hold
        if extra:
            where = ('at the top level', 'inside one folder', 'inside two folders')[d]
            return (f"{name} has {tabs(d)}, so it's {where}. But the stack has {len(e['folders'])} open.",
                    note or "Too many. The folders that we've left have to go.", KEY)
        return f"{name} has {tabs(d)}, and the stack has as many open folders. Nothing to close.", note, hold
    if k == 'pop':
        left = len(e['before']) - e['depth'] - 1
        text = f"Close {e['gone']}: its number comes off the stack."
        return text, "Still one too many, so we go on." if left == 1 else "Still too many, so we go on." if left else "Now the number on top is the right one.", STEP
    front, own = e['before'][-1], len(e['name'])
    if k == 'push':
        front = e['before'][-2]
        text = f"{front} characters before it, plus {own} for the name, plus 1 for the slash. We put {e['before'][-1]} on the stack."
        return text, note or ("It's a folder, so it can't be the answer itself." if 'push' not in seen else ''), hold
    if k == 'file':
        sums = f"A file! {front} characters before it, plus {own} for the name. That's {e['length']}."
        if e['best'] > e['old']:
            return sums, note or ("The first file, so it's the best so far." if not e['old'] else f"That's more than {e['old']}, so it's the best so far."), KEY
        return sums, note or f"The best stays {e['best']}.", hold
    return (f"No more lines. The longest path to a file has {e['best']} characters.",
            "We read each line once, and each folder went on the stack once. That's O(n) time.", END)


def cells(lines, now):
    """One row for each line, one box for each character. The boxes after the end of a line stay empty."""
    wide = max(len(line) for line in lines) + 1
    out = []
    for r, line in enumerate(lines):
        row = []
        for ch in line + ('\n' if r < len(lines) - 1 else ''):
            on = r == now
            if ch == '\t':
                row.append({'style': 'active' if on else 'gold', 'label': '\\t'})
            elif ch == '\n':
                row.append({'style': 'region2', 'label': '\\n'})
            else:
                row.append({'style': 'window' if on else 'plain', 'label': '·' if ch == ' ' else ch})
        out.append(row + [{'style': 'muted'}] * (wide - len(row)))
    return out


def build(text, subtitle, notes=None):
    sc = Scene('#388 Longest Absolute File Path: count what comes before', subtitle, side_width=250)
    lines, seen = text.split('\n'), set()
    for e in trace(text):
        note = (notes or {}).get((e['row'], e['kind']))
        cap, sub, hold = words(e, note, seen)
        seen.add(e['kind'])
        stack = ['0  top level'] + [f'{n}  {f}/' for n, f in zip(e['before'][1:], e['folders'])]
        sc.frame(GridView(cells(lines, e['row']), bridges=False, indices=False), cap, sub, hold,
                 side=StackView(stack, 'before', note='characters before a name'),
                 counters={'best': e['best']},
                 legend=[(style('gold')[1], 'tab'), (style('region2')[1], 'line break'), (style('window')[1], 'the name we look at')])
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    def last(text):
        return trace(text)[-1]['best']
    for text, want in SAMPLES:                       # the first attempts pass all the samples
        assert last(text) == deepest_file(text) == with_reading(text, strip_spaces) == with_reading(text, spaces_are_tabs) == want
    assert last(HARD_DEEP) == 24 and deepest_file(HARD_DEEP) == 9
    assert last(HARD_SPACES) == 19 and with_reading(HARD_SPACES, strip_spaces) == 17 and with_reading(HARD_SPACES, spaces_are_tabs) == 22
    return [
        (build(HARD_DEEP, "Hard example: the deepest file has a short path. Answer 24. A small dot (·) is a space.", NOTES_DEEP),
         "The file that sits deepest has a path of only 9 characters. Go by the depth, and you pass all three of LeetCode's "
         "examples, but here you'd say 9. The answer is 24."),
        (build(HARD_SPACES, "Hard example: two names start with spaces, shown as small dots (·). Answer 19.", NOTES_SPACES),
         "Names may start with spaces, and spaces aren't tabs. Strip them, and you'd say 17. Take four of them for a tab, and "
         "you'd say 22. LeetCode's examples have no spaces at all. The answer is 19."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Each row is one line of the input. The \\t is a tab and the \\n is a line break, and each of them is a single character.')
    finish(sc, 388, "Watch the line with subdir2: it has only one tab, so two folders come off the stack before its length is worked out.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
