#!/usr/bin/env python3
"""#588 Design In-Memory File System: a tree in which every step down has a name.

The trace comes from running the notebook's Python classes with a recorder added; the
algorithm lines are unchanged. The tree on the picture is read from the live entries.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from anim_lib import *  # noqa: E402,F403

FULL = {'ls': 'ls', 'mkdir': 'mkdir', 'add': 'addContentToFile', 'read': 'readContentFromFile'}


def calls(text):
    """'add /a hello, ls /' -> [('addContentToFile', '/a', 'hello'), ('ls', '/')]"""
    return [(FULL[w[0]], *w[1:]) for w in (c.split() for c in text.split(','))]


MAIN = calls('ls /, mkdir /a/b/c, add /a/b/c/d hello, ls /, read /a/b/c/d')       # LeetCode's only example
MAIN_ANSWER = [[], None, None, ['a'], 'hello']

# Hard examples (interactive page only). All the first attempts pass LeetCode's example.
# Notes are keyed by (number of the call, kind of step), or by (kind, name), and hold the frame.
# 1) Listing the names in the order they came in.
HARD_ORDER = calls('mkdir /m, mkdir /z/k, mkdir /z/b, add /c hi, ls /, ls /z')
NOTES_ORDER = {
    (3, 'go'): "The z exists already, so we don't make a second one. We go in.",
    (4, 'write'): "Files and directories are in the same map. Only the text makes the difference.",
    (5, 'ls'): "The names came in as m, z, c. Return them like that, and the answer is wrong.",
    (6, 'ls'): "Here, the k was first. Sorted, the b comes first.",
}
# 2) Replacing the text of a file, and listing a file as if it were a directory.
HARD_FILE = calls('mkdir /a/b, add /a/b/x good, add /a/b/x night, read /a/b/x, ls /a/b/x, ls /a/b')
NOTES_FILE = {
    (3, 'write'): "The file has a text already. If you just store the new one, the word good is lost.",
    (5, 'name'): "There's nothing inside a file. If you only list what's inside, you'd return an empty list here.",
    (6, 'ls'): "The same answer as before, but this time it's what's in the directory b.",
}


def by_paths(todo, keep_order=False, replace=False, list_inside=False):
    """The slow, certain answer: one flat list of full paths, searched for every ls.
    The switches turn it into the first attempts."""
    where, texts, out = ['/'], {}, []
    for name, path, *rest in todo:
        parts = [p for p in path.split('/') if p]
        got = None
        if name in ('mkdir', 'addContentToFile'):
            for i in range(1, len(parts) + 1):
                p = '/' + '/'.join(parts[:i])
                if p not in where:
                    where.append(p)
            if rest:
                texts[path] = ('' if replace else texts.get(path, '')) + rest[0]
        elif name == 'readContentFromFile':
            got = texts[path]
        elif path in texts and not list_inside:
            got = [parts[-1]]
        else:
            up = path.rstrip('/') + '/'
            got = [p[len(up):] for p in where if p != '/' and p.startswith(up) and '/' not in p[len(up):]]
            got = got if keep_order else sorted(got)
        out.append(got)
    return out


def trace(todo):
    events = []
    st = dict(call=0, root=None, path='')

    def everything():
        """{full path: text or None}, parents first"""
        found, line = {}, [('/', st['root'])]
        while line:
            path, entry = line.pop(0)
            found[path] = entry.text
            line += [(path.rstrip('/') + '/' + n, x) for n, x in entry.inside.items()]
        return found

    def rec(kind, at, **kw):
        events.append(dict(kind=kind, at=at, tree=everything(), call=st['call'], **kw))

    # ---- the notebook's classes, with rec() calls added ----
    class Entry:

        def __init__(self):
            self.inside = {}
            self.text = None

    class FileSystem:

        def __init__(self):
            self.root = Entry()
            st['root'] = self.root                                  # display only
            rec('start', '/')

        def ls(self, path: str) -> list[str]:
            entry = self._walk(path)
            if entry.text is not None:
                rec('name', path, got=[path.split('/')[-1]])
                return [path.split("/")[-1]]
            try:                                                    # so the step is tied to the return line
                return sorted(entry.inside)
            finally:
                rec('ls', path, got=sorted(entry.inside))

        def mkdir(self, path: str) -> None:
            self._walk(path)
            rec('made', path)

        def addContentToFile(self, filePath: str, content: str) -> None:
            entry = self._walk(filePath)
            before = entry.text                                     # display only
            entry.text = (entry.text or "") + content
            rec('write', filePath, before=before, new=content)

        def readContentFromFile(self, filePath: str) -> str:
            try:                                                    # so the step is tied to the return line
                return self._walk(filePath).text
            finally:
                rec('read', filePath, got=everything()[filePath])

        def _walk(self, path):
            entry = self.root
            at = ''                                                 # display only
            for name in path.split("/"):
                if name == "":
                    continue
                up, at = at or '/', at + '/' + name                 # display only
                if name not in entry.inside:
                    entry.inside[name] = Entry()
                    rec('make', at, name=name, up=up)
                    entry = entry.inside[name]
                    continue                                        # display only: one step for a new entry
                entry = entry.inside[name]
                rec('go', at, name=name, up=up)
            return entry

    fs, out = FileSystem(), []
    for st['call'], (name, *args) in enumerate(todo, 1):
        out.append(getattr(fs, name)(*args))
    assert out == by_paths(todo)
    return events, out


def show(x):
    return '[' + ', '.join(x) + ']' if isinstance(x, list) else f'"{x}"'


def words(e, todo, note, seen, first):
    k, at = e['kind'], e['at']
    new = k not in seen
    if k == 'start':
        return ("At the start, there's only the root. Its path is a single slash.",
                "Every entry has a map from names to the entries inside it. A file has a text as well.", KEY)
    name, path = todo[e['call'] - 1][:2]
    lead = f"{name}({path}): " if first else ''
    where = 'the root' if e.get('up') == '/' else e.get('up', '').split('/')[-1]
    if k == 'go':
        return f"{lead}{'we go' if lead else 'We go'} from {where} into {e['name']}.", note, KEY if note else 1.0
    if k == 'make':
        cap = f"{lead}{'there' if lead else 'There'}'s no {e['name']} in {where} yet, so we make one, and go in."
        return cap, note or ("Every directory that's missing on the way is made like that." if new and name == 'mkdir' else ""), KEY if note or new else STEP
    if k == 'made':
        return "That's all the names in the path. So mkdir is done.", note or ("It's nothing but the walk." if new else ""), KEY if note or new else STEP
    leaf = at.split('/')[-1]
    if k == 'write':
        if e['before'] is None:
            return f"{leaf} gets the text \"{e['new']}\". Now it's a file.", note, KEY
        return f"{leaf} has a text already, so \"{e['new']}\" goes to the end of it.", note, KEY
    if k == 'read':
        return f"We've arrived at {leaf}, and we return its text, {show(e['got'])}.", note or ("Reading is the same walk, with one more step at the end." if new else ""), KEY
    if k == 'name':
        return f"{leaf} has a text, so it's a file. ls returns only its own name, {show(e['got'])}.", note, KEY
    what = "the root" if at == '/' else leaf
    if not e['got']:
        return f"{lead}there's nothing in {what}, so we return an empty list.", note or "There are no names in this path, so we stay at the root.", KEY
    sub = note or "Only what's directly inside counts, and not what's further down."
    return f"{lead}{'we' if lead else 'We'} return the names in {what}, in sorted order: {show(e['got'])}.", sub, KEY


def build(todo, subtitle, notes=None):
    events, out = trace(todo)
    notes, seen = notes or {}, set()
    last = events[-1]['tree']                                       # the final tree fixes the places of all entries
    kids = {p: sorted(q for q in last if q != '/' and (q.rsplit('/', 1)[0] or '/') == p) for p in last}
    deep = max(p.count('/') for p in last if p != '/')
    line, rows = {}, 0

    def place(p):
        nonlocal rows
        if not kids[p]:
            line[p] = rows
            rows += 1
        for q in kids[p]:
            place(q)
        if kids[p]:
            line[p] = (line[kids[p][0]] + line[kids[p][-1]]) / 2
    place('/')
    depth = lambda p: 0 if p == '/' else p.count('/')
    pos = {p: (depth(p) / max(deep, 4), (line[p] + 0.5) / rows) for p in last}
    tall = max(120, 84 * rows)
    sc = Scene('#588 Design In-Memory File System: a tree of names', subtitle, height=tall + 430)
    legend = [(style('window')[1], 'directory'), (style('gold')[1], 'file'), (ACTIVE, 'where we are')]
    before = 0
    for i, e in enumerate(events):
        k, at, tree = e['kind'], e['at'], e['tree']
        cap, sub, hold = words(e, todo, notes.get((e['call'], k), ''), seen, e['call'] != before)
        before = e['call']
        seen.add(k)
        looks = {p: 'window' if t is None else 'gold' for p, t in tree.items()}
        looks[at] = 'active'
        links = [(q.rsplit('/', 1)[0] or '/', q) for q in tree if q != '/']
        way, p = {}, at
        while p != '/':                                             # the path that we've followed so far
            up = p.rsplit('/', 1)[0] or '/'
            way[(up, p)] = 'active'
            p = up
        tags = {p: f'"{t}"' for p, t in tree.items() if t is not None}
        done = i + 1 == len(events) or events[i + 1]['call'] != e['call']
        log = []
        for j in range(e['call']):
            name, *args = todo[j]
            now = j == e['call'] - 1
            got = '' if out[j] is None or (now and not done) else f' → {show(out[j])}'
            log.append((f"{name}({', '.join(args)}){got}", 'active' if now else 'plain'))
        sc.frame([GraphView({p: pos[p] for p in tree}, links, directed=True, styles=looks, edge_styles=way, labels=tags, height=tall,
                            text={p: p.split('/')[-1] or '/' for p in tree}),
                  ChipsView(log, 'Calls', empty='(none yet)', size=14)],
                 cap, sub, END if i == len(events) - 1 else hold, legend=legend)
    return sc


def hard():
    """Harder inputs for the interactive page (scripts/motion_build.py)."""
    slips = (dict(keep_order=True), dict(replace=True), dict(list_inside=True))
    assert trace(MAIN)[1] == MAIN_ANSWER and all(by_paths(MAIN, **s) == MAIN_ANSWER for s in slips)    # they all pass LeetCode's example
    assert trace(HARD_ORDER)[1][-2:] == [['c', 'm', 'z'], ['b', 'k']] and by_paths(HARD_ORDER, keep_order=True)[-2:] == [['m', 'z', 'c'], ['k', 'b']]
    assert trace(HARD_FILE)[1][-3:] == ['goodnight', ['x'], ['x']]
    assert by_paths(HARD_FILE, replace=True)[3] == 'night' and by_paths(HARD_FILE, list_inside=True)[4] == []
    return [
        (build(HARD_ORDER, 'Hard example: the names come in out of order', NOTES_ORDER),
         "LeetCode's example never lists more than one name, so it doesn't notice if you forget to sort. Here, the names come in as m, z, c, "
         "and ls has to return c, m, z."),
        (build(HARD_FILE, 'Hard example: a text in two parts, and ls on a file', NOTES_FILE),
         "Two more things that LeetCode's example doesn't test. If the second text replaces the first one, you read night instead of goodnight. "
         "And if you list a file like a directory, you get an empty list instead of its name."),
    ]


def main():
    args = cli()
    sc = build(MAIN, 'Make three directories and a file, then list the root and read the file')
    finish(sc, 588, "Watch the walk. All four operations start at the root and follow the names in the path, one by one.",
           embed=not args.no_embed, preview_dir=args.preview, preview=args.frames)


if __name__ == '__main__':
    main()
