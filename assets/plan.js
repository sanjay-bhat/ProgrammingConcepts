// The study plans. plans.json says which problems belong to which week, problems.json what each one is.
const $ = id => document.getElementById(id);
const chosen = new URLSearchParams(location.search).get('weeks') === '8' ? '8' : '4';

const make = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};
const get = async url => {
  const answer = await fetch(url);
  if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
  return answer.json();
};

$(chosen === '8' ? 'eight' : 'four').setAttribute('aria-current', 'page');

async function load() {
  const [plans, facts] = await Promise.all([get('plans.json'), get('problems.json')]);
  const weeks = plans[chosen], all = weeks.flatMap(w => w.p);
  const about = new Map(facts.map(f => [f.n, f]));
  const page = n => `problems/${about.get(n).u.split('/').at(-2)}.html?plan=${chosen}`;
  const counts = [];

  function count() {
    const done = Progress.done();
    weeks.forEach((w, i) => { counts[i].textContent = `${w.p.filter(n => done.has(n)).length} of ${w.p.length}`; });
    const next = all.find(n => !done.has(n));
    $('count').textContent = `${all.filter(n => done.has(n)).length} of ${all.length} done`;
    $('next').hidden = !next;
    if (next) {
      $('next').href = page(next);
      $('next').textContent = `${next === all[0] ? 'Start with' : 'Next:'} ${about.get(next).t}`;
    }
  }

  const done = Progress.done();
  $('weeks').replaceChildren(...weeks.map((w, i) => {
    counts[i] = make('span', { className: 'count' });
    const rows = w.p.map(n => {
      const f = about.get(n);
      const tick = make('input', { type: 'checkbox', checked: done.has(n), ariaLabel: `Done: ${f.t}` });
      tick.dataset.n = n;
      tick.onchange = () => {
        Progress.setDone(n, tick.checked);
        count();
      };
      return make('li', {},
        make('label', {}, tick),
        make('span', { className: 'n', textContent: n }),
        make('a', { className: 't', href: page(n), textContent: f.t }),
        make('span', { className: `d ${f.d}`, textContent: f.d[0].toUpperCase() + f.d.slice(1) }),
        f.w ? make('a', { className: 'w', href: `walkthroughs/${String(n).padStart(4, '0')}.html`, textContent: 'Step through', ariaLabel: `Step through ${f.t}` }) : make('span', { className: 'w' }));
    });
    return make('section', {},
      make('div', { className: 'top' }, make('h2', { textContent: `Week ${i + 1}: ${w.t}` }), counts[i]),
      make('p', { textContent: w.why }),
      make('ol', {}, ...rows));
  }));
  count();

  // Ticks made on a problem page or in another tab
  const refresh = () => {
    const now = Progress.done();
    for (const tick of document.querySelectorAll('#weeks input')) tick.checked = now.has(+tick.dataset.n);
    count();
  };
  addEventListener('pageshow', refresh);
  addEventListener('storage', refresh);
}
load().catch(error => {
  console.error(error);
  $('count').textContent = 'The plan could not be loaded. Check your connection and reload the page.';
});
