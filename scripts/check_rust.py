#!/usr/bin/env python3
"""Compile the Rust cell of every rewritten notebook (type-check only).

    python3.14 scripts/check_rust.py           # all rewritten notebooks, ~15 s
    python3.14 scripts/check_rust.py 102 103   # just these

LeetCode supplies TreeNode, ListNode, Node, ArrayReader and MountainArray, so stand-ins are
added when the cell doesn't define its own. Each cell is checked under editions 2021 and 2024,
because some borrows only compile under one of them: #102, #103 and #107
shipped broken under 2021, and #141 under both, until this existed.
"""
import glob
import multiprocessing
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
    'Node': '''pub struct Node { pub val: i32, pub left: L, pub right: L, pub next: L, pub neighbors: Vec<L>, pub children: Vec<L> }
impl Node { pub fn new(val: i32) -> Self {
    Node { val, left: None, right: None, next: None, neighbors: vec![], children: vec![] } } }
'''.replace('L,', LINK % 'Node' + ',').replace('<L>', '<' + LINK % 'Node' + '>'),
    # #702
    'ArrayReader': '''pub struct ArrayReader { pub secret: Vec<i32> }
impl ArrayReader { pub fn get(&self, index: i32) -> i32 { self.secret.get(index as usize).copied().unwrap_or(i32::MAX) } }
''',
    # #1095
    'MountainArray': '''pub struct MountainArray { pub values: Vec<i32> }
impl MountainArray { pub fn get(&self, index: i32) -> i32 { self.values[index as usize] } pub fn length(&self) -> i32 { self.values.len() as i32 } }
''',
}


def program(src):
    """The cell plus whatever LeetCode's own template would have supplied."""
    code = re.sub(r'/\*.*?\*/|//[^\n]*', '', src, flags=re.S)
    uses = ''.join(f'use std::{mod}::{name};\n' for mod, name in (('rc', 'Rc'), ('cell', 'RefCell'))
                   if not re.search(r'use std::[^;]*\b' + name + r'\b', code))
    stubs = ''.join(s for name, s in STUBS.items() if not re.search(rf'struct {name}\b', code))
    if not re.search(r'struct Solution\b', code):
        stubs += 'struct Solution;\n'
    return f'#![allow(warnings)]\n{uses}{src}\n{stubs}fn main() {{}}\n'


def check(path, skip_raw):
    """(number, errors by edition), or None for one that isn't rewritten yet and wasn't asked for."""
    num = int(os.path.basename(path)[:4])
    nb = nbcells.load(path)
    if skip_raw and nbcells.find_interview(nb) is None:
        return None
    errors = {}
    with tempfile.TemporaryDirectory() as tmp:
        rs = os.path.join(tmp, f'n{num}.rs')
        with open(rs, 'w') as f:
            f.write(program(nbcells.code_cells(nb)[3][1]))
        for edition in ('2021', '2024'):
            r = subprocess.run(['rustc', '--edition', edition, '--emit=metadata', '-o',
                                os.path.join(tmp, 'out.rmeta'), rs], capture_output=True, text=True)
            if r.returncode:
                errors[edition] = re.findall(r'^error.*$', r.stderr, re.M)[:2]
    return num, errors


def main():
    only = {int(x) for x in sys.argv[1:]}
    paths = [p for p in sorted(glob.glob(os.path.join(ROOT, 'leetcode', '????.ipynb')))
             if not only or int(os.path.basename(p)[:4]) in only]
    with multiprocessing.Pool(min(4, len(paths) or 1)) as pool:
        results = [r for r in pool.starmap(check, [(p, not only) for p in paths], chunksize=4) if r]
    failed = [num for num, errors in results if errors]
    for num, errors in results:
        if errors:
            print(f'#{num}: {errors}')
    print(f'{len(results) - len(failed)} compile under both editions; failing: {failed or "none"}')
    return bool(failed)


if __name__ == '__main__':
    sys.exit(main())
