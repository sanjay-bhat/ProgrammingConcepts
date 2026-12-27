// Checks the review schedule and the saved copies of assets/progress.js: node scripts/check_progress.cjs
const assert = require('node:assert/strict');
const store = new Map();
globalThis.localStorage = { getItem: k => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
const P = require('../assets/progress.js');

// Still knowing it when it's due moves the next look further away: 7, 21, 60, then 180 days
let day = 100, e = P.next(null, 'got', day);
for (const days of [7, 21, 60, 180, 180]) {
  assert.equal(e.due - day, days);
  day = e.due;
  e = P.next(e, 'got', day);
}
// Marking early keeps the step, and changing your mind on one day counts once
e = P.next(null, 'got', 100);
assert.equal(P.next(e, 'got', 103).due, 110);
const later = P.next(e, 'got', 107);
assert.equal(later.due, 128);
assert.equal(P.next(later, 'got', 107).due, 128);
assert.equal(P.next(P.next(later, 'not', 107), 'got', 107).due, 128);
// Forgetting starts over
assert.equal(P.next(later, 'not', 128).due, 129);
assert.equal(P.next(P.next(later, 'shaky', 128), 'got', 131).due, 138);
// A day starts at the reader's midnight
assert.equal(P.today(new Date(2026, 11, 26, 23, 59)) + 1, P.today(new Date(2026, 11, 27, 0, 1)));
assert.deepEqual([0, 1, 2].map(d => P.when(50 + d, 50)), ['today', 'tomorrow', 'in 2 days']);

// Marks tick the study plans, except "not yet"
P.mark(200, 'got'); P.mark(1, 'not');
assert.deepEqual([...P.done()], [200]);
assert.equal(P.mark(1, null), null);
assert.deepEqual(Object.keys(P.marks()), ['200']);

// A copy comes back whole, adds to what's there, and the newer mark wins
store.set('lc_favs', '[5]'); store.set('lc_playlists', '{"Graphs":[200]}');
const copy = P.backup();
store.clear();
store.set('lc_favs', '[7]'); store.set('lc_playlists', '{"Graphs":[133]}');
store.set('lc_review', JSON.stringify({ 200: { m: 'not', step: 0, at: 1, due: 2, before: null } }));
assert.equal(P.restore(copy), true);
assert.equal(P.marks()[200].m, 'got');
assert.deepEqual(JSON.parse(store.get('lc_favs')), [7, 5]);
assert.deepEqual(JSON.parse(store.get('lc_playlists')), { Graphs: [133, 200] });

// Other files are refused, and nonsense inside a file or in the browser is dropped
for (const bad of ['', 'null', '[]', '{}', '{"app":"other","version":1}']) assert.equal(P.restore(bad), false);
const odd = P.clean(JSON.parse('{"review":{"x":1,"3":{"m":"toString","step":0,"at":1,"due":2},"4":{"m":"got","step":9,"at":1,"due":2}},"done":[1,"2",-3,1],"favs":7,"lists":{"__proto__":[1],"ok":[2,"x"]}}'));
assert.deepEqual(odd, { review: {}, done: [1], favs: [], lists: { ok: [2] } });
store.set('lc_review', '{broken');
assert.deepEqual(P.marks(), {});
console.log('review schedule and saved copies: no faults');
