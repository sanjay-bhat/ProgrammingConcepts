#!/usr/bin/env python3
"""Collection-wide health check — the single source of truth for what's left.

Run it instead of keeping a hand-written backlog; a list in a doc goes stale,
this cannot.

    python3 scripts/audit_notebooks.py              # summary
    python3 scripts/audit_notebooks.py --list       # summary + the numbers
    python3 scripts/audit_notebooks.py --list empty_infographic
    python3 scripts/audit_notebooks.py --since origin/main   # fail if a notebook changed since then got worse (CI)

Checks, and why each exists:

  empty_infographic  The `image.png` attachment is present but its payload is
                     an empty string, so the notebook renders a broken image.
                     165 notebooks shipped this way and were reported complete
                     for weeks, because the old check only asked whether the
                     key existed. Never check a key's presence as a proxy for
                     its content.
  no_infographic     No infographic cell at all.
  clipped_infographic  Real content runs into the image's bottom edge — the
                     signature of a render whose window was too short. Chrome
                     truncates silently; #206 lost scenario 5 this way.
                     Verified against all 81 hits: every one ends inside an
                     unclosed white card (71 cut through content, 10 cut only
                     the card's bottom padding), so no false positives.
  cut_right_infographic  Content runs into the image's right edge: the page was
                     wider than the render window. Went unnoticed until an agent
                     saw it by eye on #92 and #99; about 40 more had it.
  fail_box_check     Contains a red failure box AND predates the card() fix
                     (no render_png stamp), so the box carries a green "✔".
                     Stamped images draw ✘ on red and pass: a correct "false"
                     or "-1" answer may use a red box.
  no_examples        No '## Example Scenarios' cell.
  wrong_scenarios    Not exactly 5 '### ' scenario headings.
  scenario_labels    The 5 headings don't follow the slot order (Common Case,
                     Slightly Complex, Edge Case: Time Factor, Edge Case:
                     Space Factor, Almost-Impossible). A relabelled slot
                     usually means the Time/Space worst case was never written.
  no_interview       Missing '## Talking It Through in an Interview'.
  not_callable       A cell LeetCode can't run as pasted: no class / impl around
                     the function, Python that doesn't parse (#179's was commented
                     out with //), or a second copy of something LeetCode supplies
                     (Go package / main, Rust struct Solution, a node type). SQL
                     problems are left out.
  few_code_cells     Fewer than 4 code cells (C#, Python, Go, Rust).
  no_animation       No '## Watch It Run' cell with a non-empty walkthrough.gif.
  animation_too_big  The GIF is over anim_lib.MAX_KB. At 550+ notebooks the
                     per-GIF budget is what keeps the repo cloneable.
  no_motion_page     No walkthroughs/NNNN.html, or the notebook doesn't link
                     it from its "Watch It Run" cell (scripts/motion_build.py
                     --link does both).
  no_hard_example    scripts/animations/NNNN.py has no hard() function, so
                     the interactive page shows only LeetCode's sample.
  aside              Prose contains an unresolved mid-edit aside ("wait,
                     actually..."). ~10 notebooks shipped with these.
"""
import argparse
import ast
import glob
import multiprocessing
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import nbcells  # noqa: E402
import infographic_lib  # noqa: E402
from anim_lib import MAX_KB  # noqa: E402

FAIL_BG = (248, 215, 218)   # .result-fail background, #f8d7da

# "wait" only counts as an aside when used as an interjection — adjacent to a
# dash, ellipsis or question mark. Concurrency notebooks legitimately contain
# "Busy-Wait Spin" and "circular-wait deadlock", which must not trip this.
ASIDE = re.compile(
    r"(?:[—–…?]|\.\.\.|,)\s*wait\b"      # "... wait", "? Wait", "— wait"
    r"|\bwait\s*[—–]"                      # "wait —"
    r"|\bactually[,.]"                      # "Actually, ..."
    r"|\blet me (?:re)?calculate"
    r"|\bno[,:]? (?:wait|that's wrong)",
    re.I)

# Each scenario heading must open with its slot's label (an optional "3." is fine).
SLOT_LABELS = [re.compile(r'(?:\d+[.)]\s*)?' + label, re.I) for label in
               ('Common Case', 'Slightly Complex', 'Edge Case: Time',
                'Edge Case: Space', 'Almost')]

CHECKS = ['empty_infographic', 'no_infographic', 'clipped_infographic', 'cut_right_infographic', 'fail_box_check', 'no_examples', 'wrong_scenarios',
          'scenario_labels', 'no_interview', 'not_callable', 'few_code_cells', 'no_animation',
          'animation_too_big', 'no_motion_page', 'no_hard_example', 'aside']


def has_fail_box(png, min_px=400, tol=4):
    """True if the image contains a red failure-result box."""
    import io
    from PIL import Image, ImageChops
    im = Image.open(io.BytesIO(png)).convert('RGB')
    w, h = im.size
    im = im.resize((max(1, w // 3), max(1, h // 3)), Image.NEAREST)     # every third pixel is plenty
    r, g, b = ImageChops.difference(im, Image.new('RGB', im.size, FAIL_BG)).split()
    furthest = ImageChops.lighter(ImageChops.lighter(r, g), b)
    return sum(furthest.histogram()[:tol + 1]) >= min_px


SQL = {175, 176, 177, 178, 180, 181, 182, 183, 184, 185, 192, 193, 194, 195, 196, 197,
       262, 1076, 1294, 1341}
NO_RUST = {138, 141, 142, 158, 160}      # LeetCode doesn't offer Rust for these; the cell or its note says so
NODE = r'(?:TreeNode|ListNode|Node)\b'


def not_callable(num, cells):
    """True if a C#, Python or Rust cell couldn't be pasted into LeetCode."""
    if num in SQL or len(cells) < 4:
        return False
    try:
        tree = ast.parse(cells[1])
    except SyntaxError:
        return True
    return (not re.search(r'\bclass\s+\w+', cells[0])
            or not any(isinstance(x, ast.ClassDef) for x in tree.body)
            or (num not in NO_RUST and not re.search(r'\bimpl\b', cells[3]))
            or clashes(num, cells))


def clashes(num, cells):
    """True if a cell defines something LeetCode's own template already does."""
    cs, _, go, rust = [re.sub(r'//.*', '', c) for c in cells[:4]]
    return bool(re.search(r'^\s*public class ' + NODE, cs, re.M)
                or re.search(r'^class ' + NODE, cells[1], re.M)
                or re.search(r'^(package |func main\(|type ' + NODE + ')', go, re.M)
                or (num not in NO_RUST
                    and re.search(r'^((pub )?struct (Solution\s*;|' + NODE + r')|(pub )?fn )', rust, re.M)))


def is_blank(png):
    """True for a placeholder image, such as #175's single pixel."""
    import io
    from PIL import Image
    return min(Image.open(io.BytesIO(png)).size) < 100


def inspect(path, root=None):
    """Return the set of failed check names for one notebook. `root` is the repo, if the file is a copy elsewhere."""
    bad = set()
    nb = nbcells.load(path)
    cells = nb['cells']

    ig = nbcells.find_infographic(nb)
    if ig is None:
        bad.add('no_infographic')
    else:
        png = nbcells.get_infographic(nb)
        if png is None or is_blank(png):
            # cell and key exist, payload does not
            bad.add('empty_infographic')
        else:
            if infographic_lib.is_clipped(png):
                bad.add('clipped_infographic')
            if infographic_lib.is_cut_right(png):
                bad.add('cut_right_infographic')
            if has_fail_box(png) and not infographic_lib.has_render_mark(png):
                bad.add('fail_box_check')

    ex = nbcells.find_examples(nb)
    if ex is None:
        bad.add('no_examples')
    else:
        heads = re.findall(r'^### (.*)$', nbcells.text(cells[ex]), re.M)
        if len(heads) != 5:
            bad.add('wrong_scenarios')
        elif not all(r.match(h) for r, h in zip(SLOT_LABELS, heads)):
            bad.add('scenario_labels')

    if nbcells.find_interview(nb) is None:
        bad.add('no_interview')

    if len(nbcells.code_cells(nb)) < 4:
        bad.add('few_code_cells')

    root = root or os.path.dirname(os.path.dirname(os.path.abspath(path)))
    num = int(os.path.basename(path)[:4])
    if not_callable(num, [src for _, src in nbcells.code_cells(nb)]):
        bad.add('not_callable')
    anim_i = nbcells.find_animation(nb)
    if (not os.path.exists(os.path.join(root, 'walkthroughs', f'{num:04d}.html'))
            or anim_i is None or 'Step through it yourself' not in nbcells.text(cells[anim_i])):
        bad.add('no_motion_page')
    script = os.path.join(root, 'scripts', 'animations', f'{num:04d}.py')
    if not (os.path.exists(script) and re.search(r'^def hard\(', open(script).read(), re.M)):
        bad.add('no_hard_example')

    gif = nbcells.get_animation(nb)
    if gif is None:
        bad.add('no_animation')
    elif len(gif) > MAX_KB * 1024:
        bad.add('animation_too_big')

    for c in cells:
        if c.get('cell_type') == 'markdown' and ASIDE.search(nbcells.text(c)):
            bad.add('aside')
            break
    return bad


def inspect_safely(path, root=None):
    """(number, failed checks, error) so one unreadable notebook can't stop the run."""
    num = int(os.path.basename(path)[:4])
    try:
        return num, inspect(path, root), None
    except Exception as e:                          # noqa: BLE001
        return num, set(), str(e)[:50]


def git(*args):
    return subprocess.run(['git', '-C', ROOT, *args], capture_output=True, check=True).stdout


def check_since(ref):
    """Number of notebooks added or changed since `ref` that fail a check they passed before. Old faults don't count."""
    changed = git('diff', '--name-status', '--no-renames', '--diff-filter=AM', ref, '--', 'leetcode/????.ipynb').decode()
    worse = 0
    for line in changed.splitlines():
        status, path = line.split('\t')
        num, bad, error = inspect_safely(os.path.join(ROOT, path))
        before = set()
        if status == 'M' and bad:
            with tempfile.TemporaryDirectory() as folder:
                old = os.path.join(folder, os.path.basename(path))
                with open(old, 'wb') as f:
                    f.write(git('show', f'{ref}:{path}'))
                before = inspect_safely(old, ROOT)[1]
        new = sorted(bad - before) + ([f'unreadable ({error})'] if error else [])
        if new:
            worse += 1
            print(f"{'::error file=' + path + '::' if os.environ.get('GITHUB_ACTIONS') else path + ': '}{', '.join(new)}")
    print(f'{len(changed.splitlines())} notebooks added or changed since {ref}: {worse or "no"} fault(s)')
    return worse


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', nargs='?', const='all', default=None,
                    help='print the failing notebook numbers (optionally for one check)')
    ap.add_argument('--root', default=os.path.join(ROOT, 'leetcode'))
    ap.add_argument('--jobs', type=int, default=4, help='notebooks checked at once (default 4)')
    ap.add_argument('--since', metavar='REF', help='check only the notebooks changed since this commit; exit with 1 if one got worse')
    args = ap.parse_args()
    if args.since:
        sys.exit(1 if check_since(args.since) else 0)

    failures = {k: [] for k in CHECKS}
    total = 0
    paths = sorted(glob.glob(os.path.join(args.root, '????.ipynb')))
    with multiprocessing.Pool(args.jobs) as pool:
        for num, bad, error in pool.imap(inspect_safely, paths, chunksize=8):
            total += 1
            for k in bad:
                failures[k].append(num)
            if error:
                failures.setdefault('unreadable', []).append((num, error))

    print(f'notebooks scanned: {total}\n')
    width = max(len(k) for k in failures)
    for k in failures:
        n = len(failures[k])
        flag = '' if n == 0 else '  <-- backlog'
        print(f'  {k:<{width}}  {n:>4}{flag}')

    clean = total - len({n for v in failures.values() for n in
                         (x[0] if isinstance(x, tuple) else x for x in v)})
    print(f'\nfully clean: {clean} / {total}')

    if args.list:
        for k, v in failures.items():
            if v and (args.list == 'all' or args.list == k):
                print(f'\n{k} ({len(v)}):\n{v}')


if __name__ == '__main__':
    main()
