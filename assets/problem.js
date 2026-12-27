// The page of one problem: problem.html?n=200. It reads the problem's notebook and shows it in four parts.
// The first half has no page in it, so scripts/check_reader.mjs can run it on every notebook.
'use strict';

const LANGS = { 'C#': 'csharp', Python: 'python', Go: 'go', Rust: 'rust' };

const cellText = cell => Array.isArray(cell?.source) ? cell.source.join('') : String(cell?.source ?? '');

// [{title, body}] for every heading of this level. The text above the first one has the title ''.
function sections(md, level) {
  const mark = '#'.repeat(level) + ' ';
  const out = [{ title: '', body: '' }];
  let fenced = false;
  for (const line of md.split('\n')) {
    if (/^\s*```/.test(line)) fenced = !fenced;
    if (!fenced && line.startsWith(mark)) out.push({ title: line.slice(mark.length).trim(), body: '' });
    else out[out.length - 1].body += line + '\n';
  }
  return out.filter(s => s.title || s.body.trim());
}

// Finds every part by its heading, never by position: some notebooks have no newbie or interview section.
function readNotebook(cells) {
  const nb = { overview: cellText(cells[0]), newbie: '', interview: '', examples: '', code: {}, picture: null };
  let lang = null, lead = '';
  for (const cell of cells) {
    const src = cellText(cell);
    if (cell.cell_type === 'code') {
      if (lang) nb.code[lang] = { lead, src: src.trimEnd() };
      lang = null;
      continue;
    }
    const heading = src.match(/^### (C#|Python|Go|Rust)\s*$/m);
    lang = heading ? LANGS[heading[1]] : null;
    lead = heading ? src.slice(heading.index + heading[0].length).trim() : '';
    if (src.startsWith("## Explain Like I'm a Newbie")) nb.newbie = src;
    if (src.startsWith('## Talking It Through')) nb.interview = src;
    if (/^## Example/.test(src)) nb.examples = src;
    for (const files of Object.values(cell.attachments || {})) {
      const type = ['image/png', 'image/jpeg'].find(t => files[t]?.length);
      if (type && !nb.picture) nb.picture = `data:${type};base64,${files[type]}`;
    }
  }
  return nb;
}

// The question, then the hints in the order to reveal them. A hint's label must not give its content away.
function ladder(nb) {
  if (nb.newbie) {
    const parts = sections(nb.newbie.replace(/^## .*\n/, ''), 3);
    const isQuestion = s => /^What the question/.test(s.title) || !s.title;
    const steps = [];
    for (const s of parts.filter(s => !isQuestion(s))) {
      const label = /^Primer/.test(s.title) ? "a building block you'll need"
        : /\bidea\b/i.test(s.title) ? 'the key idea'
        : /\bcode\b/i.test(s.title) ? 'what that means in code'
        : /mistakes|worth knowing|good to know/i.test(s.title) ? 'mistakes to avoid, and things worth knowing'
        : 'the next step';
      const last = steps[steps.length - 1];
      if (last?.label === label) last.parts.push(s);
      else steps.push({ label, parts: [s] });
    }
    return { question: parts.filter(isQuestion), steps };
  }
  const chapters = sections(nb.overview.replace(/^# .*\n/, ''), 2);
  const question = chapters.filter(s => /^The problem/.test(s.title));
  const methods = chapters.filter(s => /^(Understanding|Methodology|Synchronization)/i.test(s.title));
  const steps = methods.flatMap(m => sections(m.body, 3)).filter(s => s.body.replace(/^\s*---\s*$/gm, '').trim())
    .map((s, i, all) => ({ label: all.length > 1 ? `approach ${i + 1} of ${all.length}` : 'the approach', parts: [s] }));
  return { question, steps };
}

// ── The page ──
function start() {
  const $ = id => document.getElementById(id);
  const n = Number(new URLSearchParams(location.search).get('n'));
  const file = String(n).padStart(4, '0');
  const RAW = 'https://raw.githubusercontent.com/sanjay-bhat/ProgrammingConcepts/main/leetcode/';
  const store = {
    get(key) { try { return localStorage.getItem(key); } catch { return null; } },
    set(key, value) { try { localStorage.setItem(key, value); } catch { /* private window: just not remembered */ } },
  };
  const make = (tag, props = {}, ...children) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...children);
    return node;
  };

  const escape = s => s.replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
  marked.use({ extensions: [{
    name: 'math', level: 'inline',
    start: src => src.indexOf('$'),
    tokenizer(src) {
      const m = /^\$\$([^$]+)\$\$|^\$(?!\s)((?:\\.|\n(?!\n)|[^$\\\n])+?)(?<!\s)\$(?!\d)/.exec(src);
      if (m) return { type: 'math', raw: m[0], text: m[1] ?? m[2] };
    },
    renderer: token => `<span class="math">${escape(token.text)}</span>`,
  }] });

  // Markdown to nodes: cleaned first, so nothing in a notebook can run a script; then the math is drawn
  function md(text, tag = 'div') {
    const node = make(tag);
    node.append(DOMPurify.sanitize(tag === 'div' ? marked.parse(text) : marked.parseInline(text), { RETURN_DOM_FRAGMENT: true }));
    for (const m of node.querySelectorAll('.math')) katex.render(m.textContent, m, { throwOnError: false });
    for (const box of node.querySelectorAll('pre, table')) box.tabIndex = 0;   // so the keyboard can scroll them
    return node;
  }

  function drawUnderstand(nb) {
    const { question, steps } = ladder(nb);
    const panel = $('understand');
    panel.replaceChildren(make('h2', { textContent: 'What the question is asking' }));
    if (question.length) question.forEach(s => panel.append(md(s.body)));
    else panel.append(make('p', { className: 'note', textContent: 'This older problem has no plain-language version yet. Read the question on LeetCode, then take the approaches one at a time.' }));

    let shown = 0;
    const more = make('div');
    const next = make('button', { className: 'hint', type: 'button' });
    const all = make('button', { className: 'quiet', type: 'button', textContent: 'Skip the hints, here and on other problems' });
    const end = make('div', { className: 'done', hidden: true });
    const toCode = make('button', { className: 'hint', type: 'button', textContent: 'See the code' });
    const again = make('button', { className: 'quiet', type: 'button', textContent: 'Hide the hints again' });
    end.append(make('p', { textContent: 'Try writing it yourself first. Then compare.' }), toCode, again);

    function reveal() {
      const step = steps[shown++];
      const heads = step.parts.map(s => {
        const head = md(s.title || 'The approach', 'h2');
        more.append(head, md(s.body));
        return head;
      });
      heads[0].tabIndex = -1;
      update();
      return heads[0];
    }
    function update() {
      const left = shown < steps.length;
      next.hidden = !left;
      all.hidden = !left;
      end.hidden = left;
      if (left) next.replaceChildren(`Hint ${shown + 1} of ${steps.length}`, make('span', { textContent: steps[shown].label }));
    }
    function revealAll() { while (shown < steps.length) reveal(); }
    next.onclick = () => reveal().focus();
    all.onclick = () => {
      store.set('lc_hints', 'all');
      const first = reveal();
      revealAll();
      first.focus();
    };
    again.onclick = () => {
      store.set('lc_hints', 'steps');
      more.replaceChildren();
      shown = 0;
      update();
      next.focus();
    };
    toCode.onclick = () => { show('code'); scrollTo(0, 0); $('tab-code').focus(); };
    panel.append(more, next, all, end);
    update();
    if (store.get('lc_hints') === 'all') revealAll();
  }

  function drawCode(nb) {
    const panel = $('code');
    const names = Object.entries(LANGS).filter(([, id]) => nb.code[id]);
    const bar = make('div', { className: 'langs' });
    bar.setAttribute('role', 'group');
    bar.setAttribute('aria-label', 'Language');
    const lead = make('div'), pre = make('pre'), copy = make('button', { className: 'copy', type: 'button', textContent: 'Copy' });
    pre.tabIndex = 0;
    let current = null;
    const buttons = names.map(([name, id]) => {
      const b = make('button', { type: 'button', textContent: name });
      b.onclick = () => { store.set('lc_lang', id); pick(id); };
      b.dataset.id = id;
      return b;
    });
    function pick(id) {
      current = nb.code[id];
      buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.id === id));
      lead.replaceChildren(md(current.lead));
      const code = make('code');
      code.innerHTML = Prism.languages[id] ? Prism.highlight(current.src, Prism.languages[id], id) : escape(current.src);
      pre.replaceChildren(code);
      copy.textContent = 'Copy';
    }
    copy.onclick = async () => {
      try { await navigator.clipboard.writeText(current.src); copy.textContent = 'Copied'; } catch { copy.textContent = 'Select it and copy'; }
      setTimeout(() => { copy.textContent = 'Copy'; }, 1800);
    };
    bar.append(...buttons, copy);
    panel.append(make('h2', { textContent: 'The code' }), bar, lead, pre);
    const wanted = store.get('lc_lang');
    pick(nb.code[wanted] ? wanted : names[0][1]);
    // The notebook's first cell without its title and LeetCode address. There the code comes after it, here before.
    panel.append(md(nb.overview.replace(/^# .*\n/, '').replace(/ \(the one coded below\)/g, '').replace(/^\s*https:\/\/leetcode\.com\S*\s*/, '')));
  }

  function drawRest(nb) {
    $('interview').replaceChildren(make('h2', { textContent: 'Talking it through in an interview' }), md(nb.interview.replace(/^## .*\n/, '')));
    $('tab-interview').hidden = !nb.interview;
    $('examples').replaceChildren(make('h2', { textContent: 'Examples' }), md(nb.examples.replace(/^## .*\n/, '')));
    if (nb.picture) $('examples').append(make('img', { className: 'picture', src: nb.picture, alt: 'The same examples as a picture' }));
  }

  // ── Tabs ──
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  function show(id) {
    const tab = tabs.find(t => t.getAttribute('aria-controls') === id && !t.hidden) || tabs[0];
    for (const t of tabs) {
      t.setAttribute('aria-selected', t === tab);
      t.tabIndex = t === tab ? 0 : -1;
      $(t.getAttribute('aria-controls')).hidden = t !== tab;
    }
    history.replaceState(null, '', location.search + (tab === tabs[0] ? '' : `#${tab.getAttribute('aria-controls')}`));
  }
  tabs.forEach(t => { t.onclick = () => show(t.getAttribute('aria-controls')); });
  $('tabs').onkeydown = e => {
    const open = tabs.filter(t => !t.hidden), i = open.indexOf(document.activeElement);
    const to = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: open.length - 1 }[e.key];
    if (to === undefined || i < 0) return;
    e.preventDefault();
    const tab = open[(to + open.length) % open.length];
    show(tab.getAttribute('aria-controls'));
    tab.focus();
  };
  addEventListener('hashchange', () => { if (!$('tabs').hidden) show(location.hash.slice(1)); });

  // Going back keeps the list's search, filters and scroll position; following the link would reset them
  const plan = { 4: '4', 8: '8' }[new URLSearchParams(location.search).get('plan')];
  if (plan) {
    $('back').href = `plan.html?weeks=${plan}`;
    $('back').textContent = `← The ${plan}-week plan`;
  } else $('back').onclick = e => {
    const home = new URL('./', location.href);
    const from = document.referrer && new URL(document.referrer);
    if (from && from.origin === home.origin && [home.pathname, `${home.pathname}tracker.html`].includes(from.pathname) && history.length > 1) {
      e.preventDefault();
      history.back();
    }
  };

  // How it went, and when to look again. The marks are listed on review.html.
  function drawReview(facts) {
    const buttons = Object.entries(Progress.MARKS).map(([id, label]) => {
      const b = make('button', { type: 'button', className: id, textContent: label });
      b.onclick = () => {
        const entry = Progress.mark(n, Progress.marks()[n]?.m === id ? null : id);   // pressing it again takes the mark away
        draw(entry === false ? 'This browser blocks saving, so your mark was not kept.' : '');
      };
      b.dataset.id = id;
      return b;
    });
    function draw(problem) {
      const marks = Progress.marks(), mine = marks[n], day = Progress.today();
      buttons.forEach(b => b.setAttribute('aria-pressed', mine?.m === b.dataset.id));
      const due = Object.keys(marks).filter(k => +k !== n && marks[k].due <= day).sort((a, b) => marks[a].due - marks[b].due);
      const next = facts.find(f => f.n === +due[0]);
      const note = problem || (!mine ? 'Mark it, and this site reminds you when to try it again.'
        : mine.due <= day ? 'You planned to try this one again today. Read only the question, solve it, then mark how it went.'
        : `Try it again ${Progress.when(mine.due)}.`);
      $('mark-note').replaceChildren(note, ' ', next ? make('a', { href: `problem.html?n=${next.n}`, textContent: `Next to review: ${next.t}` }) : make('a', { href: 'review.html', textContent: 'See everything you marked' }));
    }
    $('marks').append(...buttons);
    draw();
    addEventListener('pageshow', () => draw());
    addEventListener('storage', () => draw());
    $('review').hidden = false;
  }

  // The guide to this problem's pattern, and the problems before and after it there
  async function drawNext(get, facts, p) {
    const guides = await get('patterns.json');
    const to = (k, text) => make('a', { href: `problem.html?n=${k}`, textContent: text || facts.find(f => f.n === k).t });
    const guide = g => make('a', { href: `patterns/${g.id}.html`, textContent: g.t });
    const mine = guides.filter(g => g.p.includes(n)).slice(0, 2);
    for (const g of mine) {
      const at = g.p.indexOf(n), line = make('p', {}, 'The pattern here: ', guide(g), '.');
      if (!plan) {   // a study plan has its own next problem
        if (at + 1 < g.p.length) line.append(' One step further: ', to(g.p[at + 1]), '.');
        if (at > 0) line.append(' If this was too hard, try ', to(g.p[at - 1]), ' first.');
      }
      $('next').append(line);
    }
    const near = mine.length ? null : guides.find(g => g.c === p.c);
    if (near) $('next').append(make('p', {}, 'Read the guide to this pattern: ', guide(near), '.'));
    $('next').hidden = !mine.length && !near;
  }

  // Reached from a study plan: tick this problem off and go to the next one
  async function drawPlan(get, facts) {
    const all = (await get('plans.json'))[plan].flatMap(w => w.p);
    const at = all.indexOf(n);
    if (at < 0) return;
    const next = facts.find(f => f.n === all[at + 1]);
    const button = make('button', { className: 'step', type: 'button', textContent: next ? `Done. Next: ${next.t}` : 'Done. Back to the plan' });
    button.onclick = () => {
      Progress.setDone(n, true);
      location.href = next ? `problem.html?n=${next.n}&plan=${plan}` : `plan.html?weeks=${plan}`;
    };
    $('plan').append(make('p', { className: 'note', textContent: `Problem ${at + 1} of ${all.length} in the ${plan}-week plan.` }), button);
    $('plan').hidden = false;
  }

  async function load() {
    const get = async url => {
      const answer = await fetch(url);
      if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
      return answer.json();
    };
    const facts = await get('problems.json');
    const p = facts.find(row => row.n === n);
    if (!p) {
      $('title').textContent = 'No solution here yet';
      $('status').textContent = n ? `Problem ${n} isn't solved in this collection yet.` : 'Pick a problem from the list.';
      return;
    }
    document.title = `${p.t} (#${n}), explained`;
    $('title').textContent = p.t;
    $('facts').append(make('span', { textContent: `#${n}` }), make('span', { className: p.d, textContent: p.d[0].toUpperCase() + p.d.slice(1) }), make('span', { textContent: p.c }));
    $('lc').href = p.u;
    $('gh').href = `https://github.com/sanjay-bhat/ProgrammingConcepts/blob/main/leetcode/${file}.ipynb`;
    $('lc').hidden = $('gh').hidden = false;
    drawReview(facts);
    drawNext(get, facts, p).catch(console.error);
    if (plan) drawPlan(get, facts).catch(console.error);   // the explanation matters more, so don't wait
    if (p.w) { $('walk').href = `walkthroughs/${file}.html`; $('walk').hidden = false; }

    const nb = readNotebook((await get(`${RAW}${file}.ipynb`)).cells);
    drawUnderstand(nb);
    drawCode(nb);
    drawRest(nb);
    $('status').hidden = true;
    $('tabs').hidden = false;
    show(location.hash.slice(1));
  }
  load().catch(error => {
    console.error(error);
    if ($('title').textContent === 'Loading…') $('title').textContent = 'This problem could not be loaded';
    $('status').textContent = 'The explanation could not be loaded. Check your connection and reload the page.';
  });
}

if (typeof document !== 'undefined') start();
