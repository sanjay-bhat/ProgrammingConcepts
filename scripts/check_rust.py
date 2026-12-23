#!/usr/bin/env python3
"""Compile the Rust cell of every rewritten notebook (type-check only).

    python3.14 scripts/check_rust.py           # all rewritten notebooks, ~40 s
    python3.14 scripts/check_rust.py 102 103   # just these

LeetCode supplies TreeNode, ListNode and Node, so stand-ins are added when the
cell doesn't define its own. Each cell is checked under editions 2021 and 2024,
because some borrows only compile under one of them: #102, #103 and #107
shipped broken under 2021, and #141 under both, until this existed.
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
LINK = 'Option<Rc<RefCell<%s>>>'
STUBS = {
    'TreeNode': '''#[derive(Debug, PartialEq, Eq)]
pub struct TreeNode { pub val: i32, pub left: L, pub right: L }
impl TreeNode { pub fn new(val: i32) -> Self { TreeNode { val, left: None, right: None } } }
'''.replace('L,', LINK % 'TreeNode' + ',').replace('L }', LINK % 'TreeNode' + ' }'),
    'ListNode': '''#[derive(PartialEq, Eq, Clone, Debug)]
pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }
impl ListNode { fn new(val: i32) -> Self { ListNode { next: None, val } } }
''',
    # #116 and #117 use left/right/next, #133 uses neighbors
    'Node': '''pub struct Node { pub val: i32, pub left: L, pub right: L, pub next: L, pub neighbors: Vec<L> }
impl Node { pub fn new(val: i32) -> Self {
    Node { val, left: None, right: None, next: None, neighbors: vec![] } } }
'''.replace('L,', LINK % 'Node' + ',').replace('<L>', '<' + LINK % 'Node' + '>'),
}


def program(src):
    """The cell plus whatever LeetCode's own template would have supplied."""
    code = re.sub(r'//.*', '', src)
    uses = ''.join(f'use std::{mod}::{name};\n' for mod, name in (('rc', 'Rc'), ('cell', 'RefCell'))
                   if not re.search(r'use std::[^;]*\b' + name + r'\b', code))
    stubs = ''.join(s for name, s in STUBS.items() if not re.search(rf'struct {name}\b', code))
    if not re.search(r'struct Solution\b', code):
        stubs += 'struct Solution;\n'
    return f'#![allow(warnings)]\n{uses}{src}\n{stubs}fn main() {{}}\n'


def main():
    only = {int(x) for x in sys.argv[1:]}
    ok, failed = 0, []
    with tempfile.TemporaryDirectory() as tmp:
        for path in sorted(glob.glob(os.path.join(ROOT, 'leetcode', '????.ipynb'))):
            num = int(os.path.basename(path)[:4])
            if only and num not in only:
                continue
            nb = nbcells.load(path)
            if not only and nbcells.find_interview(nb) is None:
                continue
            rs = os.path.join(tmp, f'n{num}.rs')
            with open(rs, 'w') as f:
                f.write(program(nbcells.code_cells(nb)[3][1]))
            errors = {}
            for edition in ('2021', '2024'):
                r = subprocess.run(['rustc', '--edition', edition, '--emit=metadata', '-o',
                                    os.path.join(tmp, 'out.rmeta'), rs], capture_output=True, text=True)
                if r.returncode:
                    errors[edition] = re.findall(r'^error.*$', r.stderr, re.M)[:2]
            if errors:
                failed.append(num)
                print(f'#{num}: {errors}')
            else:
                ok += 1
    print(f'{ok} compile under both editions; failing: {failed or "none"}')
    return bool(failed)


if __name__ == '__main__':
    sys.exit(main())
