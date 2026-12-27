# Adding notebooks

What a notebook must contain is in [CLAUDE.md](CLAUDE.md). This is the order of work.

1. **Pick the problems.** Medium and Hard only; no Easy, no SQL. The unsolved ones are the rows
   with `s:false` in `tracker.html`.
2. **Work on a branch,** in its own worktree if two people or agents work at once (two at most).
   Never push to `main`; every change goes through a pull request.
3. **Write each notebook** as `leetcode/NNNN.ipynb`, then its animation script
   `scripts/animations/NNNN.py` with a `hard()` example, and build the page:
   `python3 scripts/motion_build.py NNNN --link`.
4. **Mark it solved** in `tracker.html` (`s:true`, with the time and space of the ★ approach) and
   describe the approach in `scripts/approaches.json`. Then run `python3 scripts/build_lists.py`,
   which rewrites all the lists.
5. **Check it:** `python3 scripts/audit_notebooks.py --list`, `python3 scripts/check_rust.py NNNN`,
   `python3 scripts/check_site.py --offline` and `python3 scripts/build_pages.py`.
6. **Open one pull request.** GitHub compiles the C#, Go and Rust of every notebook and checks the
   lists, pages and links.

Two branches that both add notebooks conflict only in `tracker.html`, `scripts/approaches.json` and
the generated lists. Resolve the first two, run `build_lists.py`, and commit what it writes.

Commits use the GitHub no-reply address; GitHub rejects a push that would publish a private one.
Force-pushing needs the owner's explicit yes, naming the branch.
