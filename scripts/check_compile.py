#!/usr/bin/env python3
"""Compile the C# and Go cell of every notebook (nothing is run).

    python3 scripts/check_compile.py            # both languages, all notebooks
    python3 scripts/check_compile.py go 1 200   # one language, just these

Needs `dotnet` and `go`. GitHub's runners have both, so CI runs this on every
pull request. For Rust see check_rust.py.

A cell is what you'd paste into LeetCode, so it only gets what LeetCode adds by
itself: the usual imports, and TreeNode, ListNode and the like when the cell
doesn't define its own. A missing class or a `package` line is an error here.
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nbcells  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# SQL and shell problems. LeetCode takes no C# or Go for them, so these cells are small programs of
# their own: the C# is a script (.NET Interactive runs it) and the Go has its own package line.
SCRIPTS = {175, 176, 177, 178, 180, 181, 182, 183, 184, 185, 192, 193, 194, 195, 196, 197, 262}
PROGRAMS = SCRIPTS | {1076, 1294}   # Go only: their C# is an ordinary class

CS_USINGS = ['System', 'System.Collections', 'System.Collections.Concurrent', 'System.Collections.Generic', 'System.IO',
             'System.Linq', 'System.Numerics', 'System.Text', 'System.Text.RegularExpressions', 'System.Threading',
             'System.Threading.Tasks']
CS_STUBS = {
    'TreeNode': 'public class TreeNode { public int val; public TreeNode left, right; '
                'public TreeNode(int val = 0, TreeNode left = null, TreeNode right = null) { this.val = val; this.left = left; this.right = right; } }',
    'ListNode': 'public class ListNode { public int val; public ListNode next; '
                'public ListNode(int val = 0, ListNode next = null) { this.val = val; this.next = next; } }',
    'Node': 'public class Node { public int val; public Node left, right, next, prev, child, random, parent; public IList<Node> neighbors, children; '
            'public Node() { } public Node(int v) { val = v; } public Node(int v, List<Node> list) { val = v; neighbors = children = list; } '
            'public Node(int v, Node n) { val = v; next = n; } public Node(int v, Node l, Node r) { val = v; left = l; right = r; } }',
    # #427 and #558 have a Node of their own: a quad tree, with yes or no as its value
    'topLeft': 'public class Node { public bool val, isLeaf; public Node topLeft, topRight, bottomLeft, bottomRight; public Node() { } '
               'public Node(bool v, bool leaf) { val = v; isLeaf = leaf; } public Node(bool v, bool leaf, Node a, Node b, Node c, Node d) '
               '{ val = v; isLeaf = leaf; topLeft = a; topRight = b; bottomLeft = c; bottomRight = d; } }',
    'NodeCopy': 'public class NodeCopy { public int val; public NodeCopy left, right, random; '
                'public NodeCopy(int val = 0, NodeCopy left = null, NodeCopy right = null, NodeCopy random = null) { this.val = val; } }',
    'NestedInteger': 'public class NestedInteger { public NestedInteger() { } public NestedInteger(int value) { } public bool IsInteger() => true; '
                     'public int GetInteger() => 0; public void SetInteger(int value) { } public void Add(NestedInteger ni) { } '
                     'public IList<NestedInteger> GetList() => null; }',
    'SolBase': 'public class SolBase { public int Rand7() => 1; }',
    'Robot': 'public class Robot { public bool Move() => true; public void TurnLeft() { } public void TurnRight() { } public void Clean() { } }',
    'Employee': 'public class Employee { public int id, importance; public IList<int> subordinates; }',
    'Interval': 'public class Interval { public int start, end; public Interval() { } public Interval(int s, int e) { start = s; end = e; } }',
    'Master': 'public class Master { public int Guess(string word) => 0; }',
    'CustomFunction': 'public class CustomFunction { public int f(int x, int y) => 0; }',
    'ImmutableListNode': 'public class ImmutableListNode { public void PrintValue() { } public ImmutableListNode GetNext() => null; }',
    'Sea': 'public class Sea { public bool HasShips(int[] topRight, int[] bottomLeft) => true; }',
    'BinaryMatrix': 'public class BinaryMatrix { public int Get(int row, int col) => 0; public IList<int> Dimensions() => null; }',
    'VersionControl': 'public class VersionControl { public bool IsBadVersion(int version) => true; }',
    'GuessGame': 'public class GuessGame { public int guess(int num) => 0; }',
    'ArrayReader': 'public class ArrayReader { public int Get(int index) => 0; }',
    'MountainArray': 'public class MountainArray { public int Get(int index) => 0; public int Length() => 0; }',
    'Reader4': 'public class Reader4 { public int Read4(char[] buf4) => 0; }',
    'Relation': 'public class Relation { public bool Knows(int a, int b) => true; }',
    'HtmlParser': 'public class HtmlParser { public List<string> GetUrls(string url) => null; }',
}
GO_PACKAGES = {'sort': 'sort', 'math': 'math', 'fmt': 'fmt', 'strings': 'strings', 'strconv': 'strconv', 'bits': 'math/bits',
               'heap': 'container/heap', 'list': 'container/list', 'slices': 'slices', 'maps': 'maps', 'bufio': 'bufio', 'os': 'os',
               'sync': 'sync', 'rand': 'math/rand', 'unicode': 'unicode', 'bytes': 'bytes', 'regexp': 'regexp', 'time': 'time'}
GO_STUBS = {
    'TreeNode': 'type TreeNode struct { Val int; Left, Right *TreeNode }',
    'ListNode': 'type ListNode struct { Val int; Next *ListNode }',
    'Node': 'type Node struct { Val int; Left, Right, Next, Prev, Child, Random, Parent *Node; Neighbors, Children []*Node }',
    'TopLeft': 'type Node struct { Val, IsLeaf bool; TopLeft, TopRight, BottomLeft, BottomRight *Node }',   # #427 and #558
    'NodeCopy': 'type NodeCopy struct { Val int; Left, Right, Random *NodeCopy }',
    'Iterator': 'type Iterator struct{}\nfunc (*Iterator) hasNext() bool { return true }\nfunc (*Iterator) next() int { return 0 }',
    'NestedInteger': 'type NestedInteger struct{}\nfunc (NestedInteger) IsInteger() bool { return true }\nfunc (NestedInteger) GetInteger() int { return 0 }\n'
                     'func (*NestedInteger) SetInteger(value int) {}\nfunc (*NestedInteger) Add(elem NestedInteger) {}\n'
                     'func (NestedInteger) GetList() []*NestedInteger { return nil }',
    'Robot': 'type Robot struct{}\nfunc (*Robot) Move() bool { return true }\nfunc (*Robot) TurnLeft() {}\nfunc (*Robot) TurnRight() {}\nfunc (*Robot) Clean() {}',
    'Employee': 'type Employee struct { Id, Importance int; Subordinates []int }',
    'Interval': 'type Interval struct { Start, End int }',
    'Master': 'type Master struct{}\nfunc (*Master) Guess(word string) int { return 0 }',
    'ImmutableListNode': 'type ImmutableListNode struct{}\nfunc (*ImmutableListNode) getNext() ImmutableListNode { return ImmutableListNode{} }\n'
                         'func (*ImmutableListNode) printValue() {}',
    'Sea': 'type Sea struct{}\nfunc (Sea) hasShips(topRight, bottomLeft []int) bool { return true }',
    'BinaryMatrix': 'type BinaryMatrix struct { Get func(int, int) int; Dimensions func() []int }',
    'rand7': 'func rand7() int { return 1 }',
    'ArrayReader': 'type ArrayReader struct{}\nfunc (*ArrayReader) get(index int) int { return 0 }',
    'MountainArray': 'type MountainArray struct{}\nfunc (*MountainArray) get(index int) int { return 0 }\nfunc (*MountainArray) length() int { return 0 }',
    'HtmlParser': 'type HtmlParser struct{}\nfunc (HtmlParser) GetUrls(url string) []string { return nil }',
    'isBadVersion': 'func isBadVersion(version int) bool { return true }',
    'guess': 'func guess(num int) int { return 0 }',
}


def bare(src):
    """The code without comments and strings, for looking up names."""
    return re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"', ' ', src, flags=re.S)


# What LeetCode defines itself: a second definition compiles here, but not there
GIVEN = {'csharp': re.compile(r'^public class (TreeNode|ListNode|Node)\b', re.M),
         'go': re.compile(r'^(?:type (TreeNode|ListNode|Node) |func (main)\(\))', re.M)}


def repeats(language, cells):
    """{number: [message]} for cells that define something LeetCode's template already has."""
    out = {}
    for num, src in cells.items():
        names = [next(filter(None, m.groups())) for m in GIVEN[language].finditer(bare(src))]
        if names and num not in PROGRAMS:
            out[num] = [f'defines {", ".join(names)}, which LeetCode already defines']
    return out


def csharp_file(num, src):
    code = bare(src)
    stubs = [s for name, s in CS_STUBS.items() if not (name == 'Node' and 'topLeft' in code)
             and re.search(rf'\b{name}\b', code) and not re.search(rf'\b(class|struct|record)\s+{name}\b', code)]
    if num in SCRIPTS:
        return None
    return f'namespace P{num:04d} {{\n#line 1 "{num:04d}.cs"\n{src}\n' + '\n'.join(stubs) + '\n}\n'


def go_file(num, src):
    code = bare(src)
    imported = set(re.findall(r'"([\w/]+)"', ' '.join(re.findall(r'^import\s*(\([^)]*\)|\S*\s*"[^"]+")', src, re.M))))
    imports = [path for name, path in GO_PACKAGES.items()
               if re.search(rf'(?<![\w.]){name}\.[A-Z]', code) and path not in imported
               and not re.search(rf'\b{name}\b\s*(?:,\s*\w+\s*)*:?=[^=]|\bvar {name}\b|[(,]\s*{name}\s+[\[*\w]', code)]
    stubs = [s for name, s in GO_STUBS.items() if not (name == 'Node' and 'TopLeft' in code)
             and re.search(rf'\b{name}\b', code) and not re.search(rf'\b(type|func)\s+{name}\b|\b{name}\b\s*:?=', code)]
    return f'package p{num:04d}\n' + ''.join(f'import "{p}"\n' for p in imports) + f'//line {num:04d}.go:1\n{src}\n' + '\n'.join(stubs) + '\n'


def compile_csharp(cells):
    """{number: errors}. The compiler skips type checks while any file has a syntax error, so go on without the broken ones."""
    failed = {}
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'all.csproj'), 'w') as f:
            f.write('<Project Sdk="Microsoft.NET.Sdk"><PropertyGroup><TargetFramework>net8.0</TargetFramework><OutputType>Library</OutputType>'
                    '<Nullable>disable</Nullable><AllowUnsafeBlocks>true</AllowUnsafeBlocks><TreatWarningsAsErrors>false</TreatWarningsAsErrors>'
                    '<WarningLevel>0</WarningLevel><NoWarn>$(NoWarn);CS8632</NoWarn></PropertyGroup></Project>')
        with open(os.path.join(tmp, 'Usings.cs'), 'w') as f:
            f.writelines(f'global using {u};\n' for u in CS_USINGS)
        for num, src in cells.items():
            text = csharp_file(num, src)
            if text is None:
                continue
            with open(os.path.join(tmp, f'{num:04d}.cs'), 'w') as f:
                f.write(text)
        while True:
            r = subprocess.run(['dotnet', 'build', '--nologo', '-v', 'q', '-clp:NoSummary'], cwd=tmp, capture_output=True, text=True)
            found = {}
            for num, line, msg in re.findall(r'(\d{4})\.cs\((\d+),\d+\): error (CS\d+: [^\[\n]*)', r.stdout):
                found.setdefault(int(num), []).append(f'line {line}: {msg.strip()}')
            if not found:
                if r.returncode:
                    sys.exit('dotnet failed without naming a notebook:\n' + r.stdout[-3000:] + r.stderr[-1000:])
                return failed
            for num, errors in found.items():
                failed[num] = list(dict.fromkeys(errors))
                os.remove(os.path.join(tmp, f'{num:04d}.cs'))


def compile_go(cells):
    failed = {}
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'go.mod'), 'w') as f:
            f.write('module notebooks\n\ngo 1.21\n')
        for num, src in cells.items():
            if re.search(r'^\s*package\s', bare(src), re.M):
                if num not in PROGRAMS:
                    failed[num] = ['has a package line, which LeetCode rejects']
                src = re.sub(r'^\s*package\s.*$', '', src, count=1, flags=re.M)
            os.mkdir(os.path.join(tmp, f'p{num:04d}'))
            with open(os.path.join(tmp, f'p{num:04d}', 'cell.go'), 'w') as f:
                f.write(go_file(num, src))
        r = subprocess.run(['go', 'build', '-gcflags=-e', './...'], cwd=tmp, capture_output=True, text=True)
        found = re.findall(r'(\d{4})\.go:(\d+)(?::\d+)?: (.*)', r.stderr) + \
            [(n, 'near the end', msg) for n, msg in re.findall(r'p(\d{4})/cell\.go:\d+(?::\d+)?: (.*)', r.stderr)]
        if r.returncode and not found:
            sys.exit('go failed without naming a notebook:\n' + r.stderr[-3000:])
        for num, line, msg in found:
            failed.setdefault(int(num), []).append(f'line {line}: {msg}')
    return failed


def main():
    args = sys.argv[1:]
    only = {int(a) for a in args if a.isdigit()}
    languages = [a for a in args if not a.isdigit()] or ['csharp', 'go']
    bad = 0
    for language in languages:
        index, build = {'csharp': (0, compile_csharp), 'go': (2, compile_go)}[language]
        cells = {}
        for path in sorted(glob.glob(os.path.join(ROOT, 'leetcode', '????.ipynb'))):
            num = int(os.path.basename(path)[:4])
            if not only or num in only:
                cells[num] = nbcells.code_cells(nbcells.load(path))[index][1]
        failed = {**build(cells), **repeats(language, cells)}
        for num, errors in sorted(failed.items()):
            print(f'#{num} {language}: ' + ' | '.join(errors[:4]))
        skipped = len([n for n in cells if n in SCRIPTS]) if language == 'csharp' else 0
        print(f'{language}: {len(cells) - len(failed)} of {len(cells)} fine' + (f' ({skipped} SQL and shell scripts not compiled)' if skipped else ''))
        bad += len(failed)
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
