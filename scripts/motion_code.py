#!/usr/bin/env python3
"""Work out which line of the notebook's solution each walkthrough step shows.

The animation scripts run an instrumented copy of the notebook's Python and
call a nested `rec(...)` after the interesting lines. While that runs, a
tracer remembers the last line executed that also appears in the notebook's
solution, and ties it to the event `rec` just appended. When the scene loop
later draws a frame from that event, the frame gets the line.

Nothing in the scripts has to change, and nothing is guessed: a step whose
line can't be matched simply has no highlight. It relies on the algorithm
lines being copied verbatim, which CLAUDE.md asks for anyway.
"""
import ast
import difflib
import functools
import io
import re
import sys
import tokenize

RECORDERS = {'rec', 'ret'}
EVENT_NAMES = ('e', 'ev', 'x', 'event')


def code_lines(src):
    """[(line number, text)] without comments, docstrings or blank lines."""
    drop, cut = set(), {}
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT:
            cut[tok.start[0]] = tok.start[1]
    for node in ast.walk(ast.parse(src)):
        body = getattr(node, 'body', None)
        if (isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)) and body
                and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)):
            drop.update(range(body[0].lineno, body[0].end_lineno + 1))
    out = []
    for i, line in enumerate(src.splitlines(), 1):
        text = line[:cut[i]] if i in cut else line
        if i not in drop and text.strip():
            out.append((i, text.rstrip()))
    return out


def _norm(text):
    t = text.strip().replace("'", '"').replace('self.', '')
    t = re.sub(r'\w+\["(\w+)"\]', r'\1', t)      # st["count"] += 1 is the notebook's count += 1
    return re.sub(r'\s+', '', t)


class LineTracker:
    """Use as a context manager around the script's main() / hard()."""

    def __init__(self, script_path, script_src, notebook_src):
        self.path = script_path
        try:
            self.shown = code_lines(notebook_src)
        except (SyntaxError, tokenize.TokenError):
            self.shown = []
        self.code = [t for _, t in self.shown]
        self.line_of = {}            # script line -> index into self.code
        self.traced = []             # (first, last) line ranges worth tracing
        self.recording = []          # names of the script's functions that record steps
        self._align(script_src)
        self.state, self.tags, self.keep = {}, {}, []

    def _align(self, src):
        lines = dict(code_lines(src))
        want = [_norm(t) for t in self.code]
        for fn in ast.parse(src).body:
            if not isinstance(fn, ast.FunctionDef):
                continue
            calls = {n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
            if not calls & RECORDERS:
                continue
            nums = [i for i in range(fn.lineno, fn.end_lineno + 1) if i in lines]
            have = [_norm(lines[i]) for i in nums]
            sm = difflib.SequenceMatcher(None, have, want, autojunk=False)
            for a, b, size in sm.get_matching_blocks():
                for k in range(size):
                    self.line_of[nums[a + k]] = b + k
            for i, h in zip(nums, have):          # a unique line that alignment skipped
                if i not in self.line_of and want.count(h) == 1:
                    self.line_of[i] = want.index(h)
            self._fill_gaps(nums, lines)
            self.traced.append((fn.lineno, fn.end_lineno))
            self.recording.append(fn.name)

    def _fill_gaps(self, nums, lines):
        """Match lines the script had to rewrite.

        To record a return value, a script splits `return 1 + max(f(l), f(r))`
        into several lines. None of them equals the notebook's line, so the
        highlight would stay on the previous match and mislead. Such a line
        sits between two matched ones: if notebook lines are missing from that
        same gap, it belongs to the one it shares the most names with.
        """
        names = lambda t: set(re.findall(r'[A-Za-z_]\w*', t)) - {'return', 'if', 'self', 'in', 'for', 'rec'}
        used = set(self.line_of.values())
        for pos, i in enumerate(nums):
            if i in self.line_of or re.match(r'\s*(rec|ret)\(', lines[i]):
                continue
            before = [self.line_of[j] for j in nums[:pos] if j in self.line_of]
            after = [self.line_of[j] for j in nums[pos + 1:] if j in self.line_of]
            lo, hi = (before[-1] if before else -1), (after[0] if after else len(self.code))
            best = max(((len(names(lines[i]) & names(self.code[k])), -k) for k in range(lo + 1, hi)
                        if k not in used), default=(0, 0))
            if best[0] >= 2:
                self.line_of[i] = -best[1]

    def closing_line(self, line):
        """The last step of a run shows the final `return`, not the loop it left."""
        methods = [t for t in self.code if re.match(r' {4}def (?!__)', t)]
        if len(methods) > 1 or not self.code or not re.match(r'\s*return\b', self.code[-1]):
            return line                               # a class to design has no single ending
        indent = lambda k: len(self.code[k]) - len(self.code[k].lstrip())
        end = len(self.code) - 1
        if line is None or re.match(r'\s*(for|while)\b', self.code[line]) or (
                indent(line) == indent(end) and not re.match(r'\s*(if|return)\b', self.code[line])):
            return end
        return line

    def watch(self, mod):
        """Re-arm the tracer whenever `mod` starts recording a run.

        Python drops a tracer that hits the recursion limit, and a hard example
        may run a wrong version that recurses for ever to prove it fails.
        """
        def armed(fn):
            @functools.wraps(fn)
            def call(*args, **kw):
                sys.settrace(self._call)
                return fn(*args, **kw)
            return call
        for name in self.recording:
            setattr(mod, name, armed(getattr(mod, name)))

    # -------------------------------------------------------------- tracing
    def __enter__(self):
        self._old = sys.gettrace()
        if self.line_of:
            sys.settrace(self._call)
        return self

    def __exit__(self, *exc):
        sys.settrace(self._old)

    def _call(self, frame, event, arg):
        co = frame.f_code
        if co.co_filename != self.path:
            return None
        if co.co_name in RECORDERS:
            line, f = None, frame.f_back
            while f is not None and f.f_code.co_filename == self.path:
                if id(f) in self.state:
                    line = self.state[id(f)]
                    break
                f = f.f_back
            return self._recorder(line)
        if any(a <= co.co_firstlineno <= b for a, b in self.traced):
            return self._line
        return None

    def _line(self, frame, event, arg):
        if event == 'line':
            k = self.line_of.get(frame.f_lineno)
            if k is not None and not re.match(r'\s*(class|def)\b', self.code[k]):
                self.state[id(frame)] = k
        elif event == 'return':
            self.state.pop(id(frame), None)
        return self._line

    def _recorder(self, line):
        def tr(frame, event, arg):
            if event == 'return':
                for v in frame.f_locals.values():
                    if isinstance(v, list) and v and isinstance(v[-1], dict) and id(v[-1]) not in self.tags:
                        self.tags[id(v[-1])] = line
                        self.keep.append(v[-1])       # keeps the id from being reused
            return tr
        return tr

    # -------------------------------------------------------------- lookup
    def line_for(self, frame):
        """The code line for the step being drawn by the caller `frame`."""
        for _ in range(4):
            if frame is None or frame.f_code.co_filename != self.path:
                break
            loc = frame.f_locals
            for name in EVENT_NAMES:
                if id(loc.get(name)) in self.tags:
                    return self.tags[id(loc[name])]
            for v in loc.values():
                if isinstance(v, dict) and id(v) in self.tags:
                    return self.tags[id(v)]
            frame = frame.f_back
        return None
