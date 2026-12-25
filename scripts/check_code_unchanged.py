#!/usr/bin/env python3
"""Fail if a notebook's code cells changed in anything but comments/whitespace.

    python3 scripts/check_code_unchanged.py <worktree> <NNNN> <base-ref>

Compares each code cell with the same notebook at <base-ref> after removing
comments (// and /* */ in C#/Go/Rust; # comments and docstrings in Python)
and the whitespace that has no meaning: strings, character literals and
Python's indentation still count. Only Python runs on this machine, so this is the guard
that commenting C#, Go and Rust didn't change them. A deliberate bug fix
fails it, correctly: say so in the commit message.
"""
import ast
import json
import re
import subprocess
import sys


def strip_python(src):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return src
    for node in ast.walk(tree):                             # docstrings count as comments
        body = getattr(node, 'body', None)
        if isinstance(body, list):
            node.body = [x for x in body if not (isinstance(x, ast.Expr) and isinstance(x.value, ast.Constant)
                                                 and isinstance(x.value.value, str))]
    return ast.dump(tree)


# A string, a character (not a Rust lifetime such as 'a), a comment, or whitespace
TOKEN = re.compile(r'''"(?:\\.|[^"\\])*"|`[^`]*`|'(?:\\[^\n]+?|[^'\\\n])'|(//[^\n]*|/\*.*?\*/)|(\s+)''', re.S)


def strip_clike(src):
    return TOKEN.sub(lambda m: '' if m[1] or m[2] else m[0], src)


def norm(src, idx):
    return strip_python(src) if idx == 1 else strip_clike(src)


def cells(nb):
    return [''.join(c['source']) if isinstance(c['source'], list) else c['source']
            for c in nb['cells'] if c['cell_type'] == 'code']


def main():
    wt, num, base = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    path = f'leetcode/{num:04d}.ipynb'
    old = json.loads(subprocess.run(['git', '-C', wt, 'show', f'{base}:{path}'],
                                    capture_output=True, text=True, check=True).stdout)
    with open(f'{wt}/{path}') as f:
        new = json.load(f)
    a, b = cells(old), cells(new)
    if len(a) != len(b):
        sys.exit(f'#{num}: code cell count changed {len(a)} -> {len(b)}')
    bad = [i for i, (x, y) in enumerate(zip(a, b)) if norm(x, i) != norm(y, i)]
    if bad:
        sys.exit(f'#{num}: non-comment changes in code cell(s) {bad} (0=C#,1=Python,2=Go,3=Rust)')
    print(f'#{num}: code unchanged apart from comments')


if __name__ == '__main__':
    main()
