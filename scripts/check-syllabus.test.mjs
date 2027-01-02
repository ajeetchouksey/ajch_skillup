// node --test scripts/check-syllabus.test.mjs
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { guideLinks, norm, parseMicrosoft } from './check-syllabus.mjs';

const md = `# Study guide
## Updates to the exam
- Not a skill
## Skills measured as of April 1, 2026
### Audience profile
- Not a skill either
### Skills at a glance
- First (40–45%)
### First (40–45%)
#### Group
- Old one
- Old two
- Old three
- Old four
### Second (55–60%)
- Old five
## Skills measured as of May 2, 2027
### Audience profile
- Nor this
### First (45–50%)
#### Group
- One
- Two & more
- Three
### Second (50–55%)
#### Other group
- Four
- Five
## Study resources
- A link
`;
const html = `<html><body>${md.split('\n').map((l) => {
  const h = l.match(/^(#+) (.*)/);
  const t = (h ? h[2] : l.slice(2)).replace('&', '&amp;').replace('–', '&ndash;');
  return h ? `<h${h[1].length} id="x">${t}</h${h[1].length}>` : l ? `<ul><li>\n<p>${t}</p>\n</li></ul>` : '';
}).join('\n')}</body></html>`;
const want = {
  date: '2027-05-02',
  domains: [{ title: 'First', weight: '45-50%' }, { title: 'Second', weight: '50-55%' }],
  items: ['Group', 'One', 'Two & more', 'Three', 'Other group', 'Four', 'Five'],
};

test('reads the newest skills list from Markdown', () => assert.deepEqual(parseMicrosoft(md), want));
test('reads the same list from HTML', () => assert.deepEqual(parseMicrosoft(html), want));
test('a page without a skills list is not a guide', () => assert.equal(parseMicrosoft('<html><h2>Sign in</h2></html>'), null));
test('punctuation alone is not a change', () => assert.equal(norm('Pay‑as‑you–go  “Microsoft’s” plan.'), norm("pay-as-you-go “Microsoft's” plan")));
test('finds exam guide links only', () => assert.deepEqual(
  guideLinks('<a href="https://x.net/a/Claude_Exam_Guide_v2.pdf">g</a> <a href="https://x.net/b/Policy.pdf">p</a> "https://x.net/a/Claude_Exam_Guide_v2.pdf"'),
  ['https://x.net/a/Claude_Exam_Guide_v2.pdf']));
