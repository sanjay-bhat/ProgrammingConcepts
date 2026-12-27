// The reader's own marks: what to try again today, what comes later, and a copy to take along. See progress.js.
'use strict';
const $ = id => document.getElementById(id);
const make = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};
let about = new Map();

function draw() {
  const day = Progress.today();
  const mine = Object.entries(Progress.marks()).map(([n, e]) => ({ n: +n, ...e })).filter(e => about.has(e.n)).sort((a, b) => a.due - b.due || a.n - b.n);
  const due = mine.filter(e => e.due <= day), later = mine.filter(e => e.due > day);
  const row = e => {
    const f = about.get(e.n);
    return make('li', {},
      make('span', { className: 'n', textContent: e.n }),
      make('a', { className: 't', href: `problems/${f.u.split('/').at(-2)}.html`, textContent: f.t }),
      make('span', { className: `d ${f.d}`, textContent: f.d[0].toUpperCase() + f.d.slice(1) }),
      make('span', { className: `m ${e.m}`, textContent: Progress.MARKS[e.m] }),
      make('span', { className: 'w', textContent: e.due > day ? Progress.when(e.due, day) : e.due === day ? 'today' : `${day - e.due} ${day - e.due === 1 ? 'day' : 'days'} late` }));
  };
  $('due').replaceChildren(...due.map(row));
  $('due').hidden = !due.length;
  $('due-count').textContent = due.length || '';
  $('due-text').textContent = due.length ? 'Read only the question, solve it, then mark how it went.'
    : mine.length ? `Nothing today. The next one is due ${Progress.when(later[0].due, day)}.`
    : 'You have not marked anything yet. Open a problem, work through it, and press one of the buttons at the bottom of its page.';
  $('later').replaceChildren(...later.map(row));
  $('later-part').hidden = !later.length;
  $('later-count').textContent = later.length || '';
}

$('save').onclick = () => {
  const url = URL.createObjectURL(new Blob([Progress.backup()], { type: 'application/json' }));
  const now = new Date(), two = x => String(x).padStart(2, '0');
  make('a', { href: url, download: `ds-algo-progress-${now.getFullYear()}-${two(now.getMonth() + 1)}-${two(now.getDate())}.json` }).click();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
  $('copy-note').textContent = 'Saved to your downloads.';
};
$('load').onchange = async () => {
  const file = $('load').files[0];
  if (!file) return;
  const ok = file.size < 2e6 && Progress.restore(await file.text());
  $('load').value = '';
  $('copy-note').textContent = ok ? 'Loaded. It was added to what you already had here.' : 'That file could not be loaded. Choose a copy that was saved from this page.';
  draw();
};

fetch('problems.json').then(answer => {
  if (!answer.ok) throw new Error(`problems.json: ${answer.status}`);
  return answer.json();
}).then(facts => {
  about = new Map(facts.map(f => [f.n, f]));
  draw();
  addEventListener('pageshow', draw);
  addEventListener('storage', draw);
}).catch(error => {
  console.error(error);
  $('due-text').textContent = 'Your marks could not be shown. Check your connection and reload the page.';
});
