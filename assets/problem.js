// Makes the page of one problem easier to use. The text is already there (scripts/build_pages.py); this adds the tabs,
// the choice of language, the formulas, the reader's marks and the study plan.
'use strict';
const $ = id => document.getElementById(id);
const n = Number($('problem').dataset.n);
const plan = { 4: '4', 8: '8' }[new URLSearchParams(location.search).get('plan')];
const store = {
  get(key) { try { return localStorage.getItem(key); } catch { return null; } },
  set(key, value) { try { localStorage.setItem(key, value); } catch { /* private window: just not remembered */ } },
};
const make = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};
const get = async file => {
  const answer = await fetch(`../${file}`);
  if (!answer.ok) throw new Error(`${file}: ${answer.status}`);
  return answer.json();
};
const pageOf = p => `${p.u.split('/').at(-2)}.html`;

// ── Tabs: #code opens the part with the id part-code. The ids differ, so the browser doesn't scroll past the header ──
const nameOf = tab => tab.getAttribute('aria-controls').slice('part-'.length);
const tabs = [...document.querySelectorAll('[role="tab"]')];
function show(id) {
  const tab = tabs.find(t => nameOf(t) === id && !t.hidden) || tabs[0];
  for (const t of tabs) {
    const panel = $(t.getAttribute('aria-controls'));
    t.setAttribute('aria-selected', t === tab);
    t.tabIndex = t === tab ? 0 : -1;
    if (panel) panel.hidden = t !== tab;
  }
  history.replaceState(null, '', location.pathname + location.search + (tab === tabs[0] ? '' : `#${nameOf(tab)}`));
}
for (const t of tabs) {
  const panel = $(t.getAttribute('aria-controls'));
  t.hidden = !panel;
  panel?.setAttribute('role', 'tabpanel');
  t.onclick = () => show(nameOf(t));
}
$('tabs').onkeydown = e => {
  const open = tabs.filter(t => !t.hidden), i = open.indexOf(document.activeElement);
  const to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: open.length - 1 }[e.key];
  if (to === undefined || i < 0) return;
  e.preventDefault();
  const tab = open[(to + open.length) % open.length];
  show(nameOf(tab));
  tab.focus();
};
addEventListener('hashchange', () => show(location.hash.slice(1)));
show(location.hash.slice(1));
$('tabs').hidden = false;

// ── Hints: one after the other, or all at once if the reader wants that everywhere ──
{
  const hints = [...document.querySelectorAll('.hint')];
  const toCode = make('button', { className: 'more', type: 'button', textContent: 'See the code' });
  const all = make('button', { className: 'quiet', type: 'button' });
  const label = () => { all.textContent = hints.every(h => h.open) ? 'Close the hints again' : 'Skip the hints, here and on other problems'; };
  toCode.onclick = () => { show('code'); scrollTo(0, 0); $('tab-code').focus(); };
  all.onclick = () => {
    const open = !hints.every(h => h.open);
    store.set('lc_hints', open ? 'all' : 'steps');
    hints.forEach(h => { h.open = open; });
  };
  if (store.get('lc_hints') === 'all') hints.forEach(h => { h.open = true; });
  hints.forEach(h => { h.ontoggle = label; });
  label();
  $('part-understand').append(all, make('div', { className: 'done' }, make('p', { textContent: 'Try writing it yourself first. Then compare.' }), toCode));
}

// ── One language at a time ──
{
  const parts = [...document.querySelectorAll('.lang')];
  const bar = make('div', { className: 'langs' }), copy = make('button', { className: 'copy', type: 'button', textContent: 'Copy' });
  bar.setAttribute('role', 'group');
  bar.setAttribute('aria-label', 'Language');
  const buttons = parts.map(part => {
    const b = make('button', { type: 'button', textContent: part.querySelector('h3').textContent });
    part.querySelector('h3').hidden = true;
    b.onclick = () => { store.set('lc_lang', part.dataset.lang); pick(part); };
    return b;
  });
  let current;
  function pick(part) {
    current = part;
    parts.forEach((p, i) => { p.hidden = p !== part; buttons[i].setAttribute('aria-pressed', p === part); });
  }
  copy.onclick = async () => {
    try { await navigator.clipboard.writeText(current.querySelector('pre:last-child').textContent); copy.textContent = 'Copied'; } catch { copy.textContent = 'Select it and copy'; }
    setTimeout(() => { copy.textContent = 'Copy'; }, 1800);
  };
  bar.append(...buttons, copy);
  parts[0].before(bar);
  pick(parts.find(p => p.dataset.lang === store.get('lc_lang')) || parts[0]);
}

// ── Back to where the reader came from: following the link would reset the list's search and scroll position ──
if (plan) {
  $('back').href = `../plan.html?weeks=${plan}`;
  $('back').textContent = `← The ${plan}-week plan`;
} else $('back').onclick = e => {
  const home = new URL('../', location.href);
  const from = document.referrer && new URL(document.referrer);
  if (from && from.origin === home.origin && [home.pathname, `${home.pathname}tracker.html`].includes(from.pathname) && history.length > 1) {
    e.preventDefault();
    history.back();
  }
};

// ── How it went, and when to look again. The marks are listed on review.html ──
const about = get('problems.json');
about.catch(console.error);
{
  const buttons = Object.entries(Progress.MARKS).map(([id, label]) => {
    const b = make('button', { type: 'button', className: id, textContent: label });
    b.onclick = () => {
      const entry = Progress.mark(n, Progress.marks()[n]?.m === id ? null : id);   // pressing it again takes the mark away
      draw(entry === false ? 'This browser blocks saving, so your mark was not kept.' : '');
    };
    b.dataset.id = id;
    return b;
  });
  let facts = [];
  function draw(problem) {
    const marks = Progress.marks(), mine = marks[n], day = Progress.today();
    buttons.forEach(b => b.setAttribute('aria-pressed', mine?.m === b.dataset.id));
    const due = Object.keys(marks).filter(k => +k !== n && marks[k].due <= day).sort((a, b) => marks[a].due - marks[b].due);
    const next = facts.find(f => f.n === +due[0]);
    const note = problem || (!mine ? 'Mark it, and this site reminds you when to try it again.'
      : mine.due <= day ? 'You planned to try this one again today. Read only the question, solve it, then mark how it went.'
      : `Try it again ${Progress.when(mine.due)}.`);
    $('mark-note').replaceChildren(note, ' ', next ? make('a', { href: pageOf(next), textContent: `Next to review: ${next.t}` }) : make('a', { href: '../review.html', textContent: 'See everything you marked' }));
  }
  $('marks').append(...buttons);
  draw();
  about.then(rows => { facts = rows; draw(); }, () => {});
  addEventListener('pageshow', () => draw());
  addEventListener('storage', () => draw());
  $('review').hidden = false;
}

// ── Reached from a study plan: tick this problem off and go to the next one ──
async function drawPlan() {
  const [plans, facts] = await Promise.all([get('plans.json'), about]);
  const all = plans[plan].flatMap(w => w.p), at = all.indexOf(n);
  if (at < 0) return;
  document.querySelectorAll('.further').forEach(s => { s.hidden = true; });   // the plan has its own next problem
  const next = facts.find(f => f.n === all[at + 1]);
  const button = make('button', { className: 'step', type: 'button', textContent: next ? `Done. Next: ${next.t}` : 'Done. Back to the plan' });
  button.onclick = () => {
    Progress.setDone(n, true);
    location.href = next ? `${pageOf(next)}?plan=${plan}` : `../plan.html?weeks=${plan}`;
  };
  $('plan').append(make('p', { className: 'note', textContent: `Problem ${at + 1} of ${all.length} in the ${plan}-week plan.` }), button);
  $('plan').hidden = false;
}
if (plan) drawPlan().catch(console.error);

// Last, so a formula that can't be drawn stops nothing else. Prism colours the code by itself
for (const m of document.querySelectorAll('.math')) katex.render(m.textContent, m, { throwOnError: false });
