#!/usr/bin/env python3
"""#1233 Remove Sub-Folders from the Filesystem: sort, then compare with the last folder kept.

The trace comes from running the notebook's Python solution with a recorder added; the
algorithm lines are unchanged.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

MAIN = ['/a', '/a/b', '/c/d', '/c/d/e', '/c/f']                  # LeetCode's first example
SAMPLES = [MAIN, ['/a', '/a/b/c', '/a/b/d'], ['/a/b/c', '/a/b/ca', '/a/b/d']]

# Hard examples (interactive page only). Both first attempts pass all three of LeetCode's examples.
# Notes are keyed by the kind of step or by (path, kind), and hold the frame.
# 1) No sorting.
HARD_ORDER = ['/c/d/e', '/a/b', '/c/d', '/a', '/ab', '/c/da']
NOTES_ORDER = {
    'start': "This list isn't sorted. Each parent comes after its child, so without sorting, you'd never notice a single one.",
    ('/ab', 'keep'): "It starts with /a, but the next character is a b, not a slash. It's a neighbor, not a subfolder.",
    ('/c/da', 'keep'): 'The same trap one level deeper: d and da are two different names.',
    'done': 'Without sorting, all six would stay.',
}
# 2) "Contains" instead of "starts with".
HARD_INSIDE = ['/b/c', '/a/b', '/c/b/d', '/b', '/ca/b']
NOTES_INSIDE = {
    'start': 'All five paths have a folder with the name b somewhere. But only one of them is /b itself, right at the top.',
    ('/c/b/d', 'keep'): "The piece /b/ does appear in it, but in the middle. That's a different b, the one inside /c.",
    'done': 'If you ask whether the path contains /b/, you lose /c/b/d.',
}


def by_pairs(folder):
    """The slow, certain answer: compare every folder with every other one."""
    return sorted(f for f in folder if not any(f.startswith(other + '/') for other in folder))


def without_sorting(folder):
    result, prev = [], ''
    for f in folder:
        if not prev or not f.startswith(prev + '/'):
            result.append(f)
            prev = f
    return sorted(result)


def anywhere(folder):
    result, prev = [], ''
    for f in sorted(folder):
        if not prev or prev + '/' not in f:
            result.append(f)
            prev = f
    return result


def trace(paths):
    events = []
    folder, result, prev = paths[:], [], ''

    def rec(kind, **kw):
        events.append(dict(kind=kind, folder=folder[:], result=result[:], prev=prev, **kw))

    rec('start', f=None)

    # ---- the notebook's solution, with rec() calls added ----
    class Solution:
        def removeSubfolders(self, folder):
            nonlocal result, prev                                # display only
            folder.sort()
            rec('sort', f=None)
            result = []
            prev = ""
            for f in folder:
                rec('look', f=f)
                if not prev or not f.startswith(prev + "/"):
                    old = prev                                   # display only
                    result.append(f)
                    prev = f
                    rec('keep', f=f, old=old)
                else:                                            # display only
                    rec('skip', f=f, old=prev)
            try:                                                 # so the step is tied to the return line
                return result
            finally:
                rec('done', f=None)

    assert Solution().removeSubfolders(folder) == by_pairs(paths)
    return events


def words(e, paths, note, seen):
    k, f = e['kind'], e['f']
    first = k not in seen
    seen.add(k)
    if k == 'start':
        return 'Which of these folders lie inside another one from the list? Those have to go.', note, KEY if note else 2.4
    if k == 'sort':
        same = paths == e['folder']
        return ('Sort the list. ' + ('It was sorted already, but that was only luck.' if same else 'Now the paths are in the order of a dictionary.'),
                'Everything inside a folder now comes right behind it, because the slash comes before all the letters.', KEY)
    if k == 'look':
        if not e['prev']:
            return f'{f} comes first. Nothing before it could contain it.', '', STEP
        return f"Next, {f}. Does it start with {e['prev']} and a slash?", '', STEP
    if k == 'keep':
        if not e['old']:
            return f'Keep {f}, and remember it.', note or 'Everything that follows gets compared with it.', STEP
        block, _ = 'block' not in seen, seen.add('block')
        return (f'No. Keep {f}. From now on, we compare with this one.',
                note or (f"Nothing inside {e['old']} can come any more. That block is over." if block else ''),
                KEY if note or len(e['result']) == 2 else 1.8)
    if k == 'skip':
        return (f"Yes, so it lies inside {e['old']}. Skip it.",
                note or (f"We still remember {e['old']}. The next one may be inside it as well." if first else ''), KEY if note or first else 1.8)
    return f"Done. {len(e['result'])} of {len(paths)} folders stay.", note or 'After sorting, a single comparison per folder was enough.', END


def build(paths, subtitle, notes=None):
    notes = notes or {}
    sc = Scene('#1233 Remove Sub-Folders: sort, then compare with one', subtitle, side_width=230)
    legend = [(ACTIVE, 'this path'), (style('good')[1], 'kept, or the same'), (style('bad')[1], 'skipped, or different')]
    seen, dropped = set(), set()
    for e in trace(paths):
        k, f = e['kind'], e['f']
        cap, sub, hold = words(e, paths, notes.get((f, k), notes.get(k, '')), seen)
        if k == 'skip':
            dropped.add(f)
        chips = [(p, 'good' if p in e['result'] else 'bad' if p in dropped else 'active' if p == f else 'plain') for p in e['folder']]
        main = [TextView([], title='the list' + ('' if k == 'start' else ', sorted')), ChipsView(chips, size=17)]
        against = e['prev'] if k == 'look' else e.get('old', '')
        if f and against:
            want = against + '/'
            hit = next((i for i, c in enumerate(want) if i >= len(f) or f[i] != c), len(want))
            shown = k != 'look'                                  # the question first, the comparison with the answer
            up = {i: 'good' if i < hit else 'bad' if i == hit else 'muted' for i in range(len(want))} if shown else {}
            low = {i: 'good' if i < hit else 'bad' if i == hit < len(want) else 'muted' for i in range(len(f))} if shown else {i: 'active' for i in range(len(f))}
            main += [TextView([], title='the last one we kept, and a slash'), ArrayView(list(want), up, cell=46, indices=False),
                     TextView([], title='this path'), ArrayView(list(f), low, cell=46, indices=False)]
        elif f:
            main += [TextView([], title='this path'), ArrayView(list(f), {i: 'active' if k == 'look' else 'good' for i in range(len(f))}, cell=46, indices=False)]
        rows = [(p, '← compare' if p == e['prev'] and k != 'done' else '', 'good') for p in e['result']]
        sc.frame(main, cap, sub, hold, side=MapView(rows, 'Kept', headers=('folder', ''), empty='(none yet)'), legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    for paths in SAMPLES:                                        # both first attempts pass LeetCode's examples
        assert without_sorting(paths) == anywhere(paths) == by_pairs(paths)
    assert by_pairs(HARD_ORDER) == ['/a', '/ab', '/c/d', '/c/da'] and len(without_sorting(HARD_ORDER)) == 6
    assert by_pairs(HARD_INSIDE) == ['/a/b', '/b', '/c/b/d', '/ca/b'] and anywhere(HARD_INSIDE) == ['/a/b', '/b', '/ca/b']
    return [
        (build(HARD_ORDER, 'Hard example: six folders, not sorted. 4 of them stay.', NOTES_ORDER),
         "Leave out the sorting, and go through the list as it comes. All three of LeetCode's examples still pass, because their lists are sorted already. "
         "Here each parent comes after its child, so you'd keep all six folders. The right answer is /a, /ab, /c/d and /c/da."),
        (build(HARD_INSIDE, 'Hard example: the name b shows up at different places. 4 of 5 folders stay.', NOTES_INSIDE),
         "Ask whether the path contains the last folder and a slash, not whether it starts with them. In many languages, that's the first thing that comes to mind, "
         "and it passes all three examples. Here you'd throw out /c/b/d because of /b, although the two have nothing to do with each other."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'folder = ["/a", "/a/b", "/c/d", "/c/d/e", "/c/f"]')
    finish(sc, 1233, "Watch the two rows of characters. If the whole upper row turns green, the path lies inside the last folder we kept.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
