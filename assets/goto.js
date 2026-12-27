// problem.html?n=200 was the address of every problem. Now each has its own page, and old links lead there.
'use strict';
(async () => {
  const query = new URLSearchParams(location.search);
  const say = (title, text) => { document.getElementById('title').textContent = title; document.getElementById('status').textContent = text; };
  try {
    const answer = await fetch('problems.json');
    if (!answer.ok) throw new Error(answer.status);
    const p = (await answer.json()).find(f => f.n === Number(query.get('n')));
    if (!p) return say('No solution here yet', query.get('n') ? "This problem isn't solved in this collection yet." : 'Pick a problem from the list.');
    const plan = ['4', '8'].includes(query.get('plan')) ? `?plan=${query.get('plan')}` : '';
    location.replace(`problems/${p.u.split('/').at(-2)}.html${plan}${location.hash}`);
  } catch (error) {
    console.error(error);
    say('This problem could not be opened', 'Check your connection and reload the page.');
  }
})();
