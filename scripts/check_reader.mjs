// Can problem.html show every notebook? It finds the parts by their headings, so a notebook with an
// unexpected heading would lose a part without anyone noticing.
//
//     node scripts/check_reader.mjs
import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const { readNotebook, ladder, LANGS } = new Function(
  readFileSync(join(root, 'assets/problem.js'), 'utf8') + '\nreturn { readNotebook, ladder, LANGS };')();

let faults = 0, checked = 0, plain = 0;
for (const name of readdirSync(join(root, 'leetcode')).filter(f => /^\d{4}\.ipynb$/.test(f)).sort()) {
  const text = readFileSync(join(root, 'leetcode', name), 'utf8');
  const nb = readNotebook(JSON.parse(text).cells);
  const { question, steps } = ladder(nb);
  const wrong = Object.keys(LANGS).filter(l => !nb.code[LANGS[l]]?.src.trim()).map(l => `no ${l} code`);
  if (!nb.examples) wrong.push('no examples');
  if (!steps.length) wrong.push('nothing to reveal after the question');
  if (nb.newbie && !question.some(s => s.title)) wrong.push('the newbie section has no "What the question is actually asking"');
  if (!nb.newbie && text.includes('Explain Like')) wrong.push('its newbie section was not found');
  if (!nb.interview && text.includes('## Talking It')) wrong.push('its interview section was not found');
  for (const w of wrong) console.log(`${process.env.GITHUB_ACTIONS ? `::error file=leetcode/${name}::` : `${name}: `}${w}`);
  faults += wrong.length;
  plain += Boolean(nb.newbie);
  checked++;
}
console.log(`${checked} notebooks, ${plain} with a plain-language explanation: ${faults ? `${faults} fault(s)` : 'no faults'}`);
process.exit(faults ? 1 : 0);
