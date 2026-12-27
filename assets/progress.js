// What a reader has marked, kept in this browser. problem.js, plan.js and review.js share it; tracker.html reads
// lc_review itself, because it also ships as a single file. Days are whole numbers, counted in the reader's own time zone.
'use strict';

const Progress = (() => {
  const MARKS = { got: 'Got it', shaky: 'Shaky', not: 'Not yet' };
  const GOT_DAYS = [7, 21, 60, 180];   // each time you still know it, the next look is further away
  const KEYS = { review: 'lc_review', done: 'lc_done', favs: 'lc_favs', lists: 'lc_playlists' };

  const today = (now = new Date()) => Math.floor((now.getTime() - now.getTimezoneOffset() * 60000) / 864e5);
  const isNumber = n => Number.isInteger(n) && n > 0 && n < 100000;

  // The entry after marking. `before` is how things stood before today, so changing your mind today doesn't count twice.
  function next(entry, mark, day) {
    const before = !entry ? null : entry.at === day ? entry.before : { m: entry.m, step: entry.step, due: entry.due };
    let step = 0, days = { not: 1, shaky: 3 }[mark];
    if (mark === 'got') {
      if (before?.m === 'got') step = Math.min(before.step + (day >= before.due ? 1 : 0), GOT_DAYS.length - 1);
      days = GOT_DAYS[step];
    }
    return { m: mark, step, at: day, due: day + days, before };
  }

  const validEntry = e => e && typeof e === 'object' && Object.hasOwn(MARKS, e.m) && [e.step, e.at, e.due].every(Number.isInteger)
    && e.step >= 0 && e.step < GOT_DAYS.length;
  const cleanBefore = b => validEntry({ ...b, at: 0 }) ? { m: b.m, step: b.step, due: b.due } : null;
  function cleanReview(raw) {
    const out = {};
    if (raw && typeof raw === 'object') {
      for (const [n, e] of Object.entries(raw)) {
        if (isNumber(+n) && validEntry(e)) out[+n] = { m: e.m, step: e.step, at: e.at, due: e.due, before: cleanBefore(e.before) };
      }
    }
    return out;
  }
  const cleanNumbers = raw => Array.isArray(raw) ? [...new Set(raw.filter(isNumber))] : [];
  function cleanLists(raw) {
    const out = {};
    if (raw && typeof raw === 'object' && !Array.isArray(raw)) {
      for (const [name, list] of Object.entries(raw)) if (name !== '__proto__' && name.length <= 40) out[name] = cleanNumbers(list);
    }
    return out;
  }

  // Two copies made into one: nothing is lost, and the newer mark of a problem wins
  function merge(a, b) {
    const review = { ...a.review };
    for (const [n, e] of Object.entries(b.review)) if (!review[n] || e.at > review[n].at) review[n] = e;
    const lists = { ...a.lists };
    for (const [name, list] of Object.entries(b.lists)) lists[name] = [...new Set([...(Object.hasOwn(lists, name) ? lists[name] : []), ...list])];
    return { review, lists, done: [...new Set([...a.done, ...b.done])], favs: [...new Set([...a.favs, ...b.favs])] };
  }
  const clean = raw => ({ review: cleanReview(raw?.review), done: cleanNumbers(raw?.done), favs: cleanNumbers(raw?.favs), lists: cleanLists(raw?.lists) });

  // ── Reading and saving ──
  function read(key) { try { return JSON.parse(localStorage.getItem(key)); } catch { return null; } }
  function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); return true; } catch { return false; }   // private window, or full
  }
  const marks = () => cleanReview(read(KEYS.review));
  const done = () => new Set(cleanNumbers(read(KEYS.done)));
  function setDone(n, on) {
    const all = done();
    if (on) all.add(n); else all.delete(n);
    return save(KEYS.done, [...all]);
  }
  // Marks a problem, or takes the mark away with null. Returns the new entry, or false if it couldn't be saved.
  function mark(n, m) {
    const all = marks();
    if (m) all[n] = next(all[n], m, today()); else delete all[n];
    if (!save(KEYS.review, all)) return false;
    if (m === 'got' || m === 'shaky') setDone(n, true);   // worked through, so the study plans tick it too
    return all[n] || null;
  }
  const everything = () => clean(Object.fromEntries(Object.entries(KEYS).map(([name, key]) => [name, read(key)])));
  const backup = () => JSON.stringify({ app: 'DS+Algo', version: 1, ...everything() }, null, 1);
  // Adds a saved copy to what is here. Returns false if the file isn't one of ours.
  function restore(text) {
    let file;
    try { file = JSON.parse(text); } catch { return false; }
    if (file?.app !== 'DS+Algo' || file.version !== 1) return false;
    const all = merge(everything(), clean(file));
    return Object.entries(KEYS).every(([name, key]) => save(key, all[name]));
  }

  // "today", "tomorrow", "in 7 days"
  function when(due, day = today()) {
    const days = due - day;
    return days <= 0 ? 'today' : days === 1 ? 'tomorrow' : `in ${days} days`;
  }
  return { MARKS, today, next, clean, merge, marks, mark, done, setDone, backup, restore, when };
})();

if (typeof module !== 'undefined') module.exports = Progress;   // for scripts/check_progress.cjs
