#!/usr/bin/env python3
"""Compile the Rust cell of every notebook (type-check only). C# and Go: check_compile.py.

    python3.14 scripts/check_rust.py           # all notebooks, ~20 s
    python3.14 scripts/check_rust.py 102 103   # just these

LeetCode supplies TreeNode, ListNode, a few helper functions and the rand crate, so stand-ins
are added when the cell doesn't define its own. Each cell is checked under editions 2021 and 2024,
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
    # #157
    'read4': 'fn read4(_buf4: &mut [char]) -> i32 { 0 }\n',
    # #278
    'isBadVersion': 'impl Solution { fn isBadVersion(&self, _version: i32) -> bool { true } }\n',
    # #374
    'guess': 'unsafe fn guess(_num: i32) -> i32 { 0 }\n',
    # the rand crate, as far as #380, #519 and #528 use it
    'rand': '''mod rand {
    pub struct ThreadRng;
    pub fn thread_rng() -> ThreadRng { ThreadRng }
    pub trait Rng { fn gen_range<R: std::ops::RangeBounds<T>, T: Default>(&mut self, _range: R) -> T { T::default() } }
    impl Rng for ThreadRng {}
}
''',
    'NestedInteger': '''#[derive(Debug, PartialEq, Eq)]
pub enum NestedInteger { Int(i32), List(Vec<NestedInteger>) }
''',
    'rand7': 'fn rand7() -> i32 { 1 }\n',
    'CustomFunction': 'pub struct CustomFunction;\nimpl CustomFunction { pub fn f(&self, _x: i32, _y: i32) -> i32 { 0 } }\n',
    'Master': 'pub struct Master;\nimpl Master { pub fn guess(&self, _word: String) -> i32 { 0 } }\n',
    'Sea': 'pub struct Sea;\nimpl Sea { pub fn hasShips(&self, _topRight: Vec<i32>, _bottomLeft: Vec<i32>) -> bool { true } }\n',
    'BinaryMatrix': 'pub struct BinaryMatrix;\nimpl BinaryMatrix { pub fn get(&self, _row: i32, _col: i32) -> i32 { 0 } pub fn dimensions(&self) -> Vec<i32> { vec![] } }\n',
    # #1095
    'MountainArray': '''pub struct MountainArray { pub values: Vec<i32> }
impl MountainArray { pub fn get(&self, index: i32) -> i32 { self.values[index as usize] } pub fn length(&self) -> i32 { self.values.len() as i32 } }
''',
}


def commented(src):
    """{type: definition} from comment blocks like "// pub struct Node { ... // }" and the "// impl Node" after it.
    LeetCode has no Rust template for some problems, so there the cell's own comment says what it assumes."""
    out, name = {}, None
    for line in src.split('\n'):
        m = re.match(r'\s*// ?(.*)', line)
        if not m:
            name = None
            continue
        start = re.match(r'(?:pub )?(?:struct|enum|impl) (\w+)', m[1])
        if start:
            name, depth = start[1], 0
        if name:
            out[name] = out.get(name, '') + m[1] + '\n'
            depth += m[1].count('{') - m[1].count('}')
            if depth <= 0:
                name = None
    return out


def program(src):
    """The cell plus whatever LeetCode's own template would have supplied."""
    code = re.sub(r'/\*.*?\*/|//[^\n]*', '', src, flags=re.S)
    own = {name: text for name, text in commented(src).items() if name not in ('Solution', 'TreeNode', 'ListNode', 'NestedInteger')
           and re.search(rf'\b{name}\b', code) and not re.search(rf'\b(struct|enum) {name}\b', code)}
    uses = ''.join(f'use std::{mod}::{name};\n' for mod, name in (('rc', 'Rc'), ('rc', 'Weak'), ('cell', 'RefCell'))
                   if not re.search(r'use std::[^;]*\b' + name + r'\b', code))
    stubs = ''.join(s for name, s in STUBS.items()
                    if name not in own and re.search(rf'\b{name}\b', code) and not re.search(rf'\b(struct|fn) {name}\b', code))
    stubs += ''.join(own.values())
    if not re.search(r'struct Solution\b', code):
        stubs += 'struct Solution;\n'
    main_fn = '' if re.search(r'\bfn main\b', code) else 'fn main() {}\n'
    return f'#![allow(warnings)]\n{uses}{src}\n{stubs}{main_fn}'


def check(path):
    """(number, errors by edition)"""
    num = int(os.path.basename(path)[:4])
    nb = nbcells.load(path)
    errors = {}
    with tempfile.TemporaryDirectory() as tmp:
        rs = os.path.join(tmp, f'n{num}.rs')
        with open(rs, 'w') as f:
            f.write(program(nbcells.code_cells(nb)[3][1]))
        if re.search(r'^\s*(pub )?struct Solution\s*;', nbcells.code_cells(nb)[3][1], re.M):
            errors['LeetCode'] = ['defines Solution, which LeetCode already defines']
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
        results = pool.map(check, paths, chunksize=4)
    failed = [num for num, errors in results if errors]
    for num, errors in results:
        if errors:
            print(f'#{num}: {errors}')
    print(f'{len(results) - len(failed)} compile under both editions; failing: {failed or "none"}')
    return bool(failed)


if __name__ == '__main__':
    sys.exit(main())
