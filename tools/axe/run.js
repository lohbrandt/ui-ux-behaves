#!/usr/bin/env node
/*
 * Runs the UI/UX Behaves axe-core checks.
 *
 *   node tools/axe/run.js                 Runs every test case of every ACT rule in act-rules/
 *                                         and compares axe's outcome with the expected one.
 *                                         Exit code 1 if any case disagrees.
 *   node tools/axe/run.js --json out.json Same, and writes the per-case results as JSON.
 *   node tools/axe/run.js --url <url>     Checks a real page and lists what failed.
 *   node tools/axe/run.js --file <path>   Same for a local HTML file.
 *
 * Needs axe-core (npm install in tools/axe) and Playwright with a Chromium. Set CHROMIUM_PATH to
 * use a Chromium that Playwright did not install itself.
 */
'use strict';

const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const RULES_DIR = path.join(ROOT, 'act-rules');
const AXE_PATH = require.resolve('axe-core/axe.min.js', { paths: [__dirname] });
const UXB_PATH = path.join(__dirname, 'uxb-axe-rules.js');
const VIEWPORT = { width: 1280, height: 800 };

function loadPlaywright() {
  try {
    return require('playwright');
  } catch (e) {
    console.error('Playwright not found. Install it with `npm install` in tools/axe.');
    process.exit(2);
  }
}

// Reads the YAML front matter id and every "#### Passed|Failed|Inapplicable Example N" with the
// ```html block under it, the layout the ACT Rules Community Group uses.
function parseRule(file) {
  const text = fs.readFileSync(file, 'utf8');
  const id = (text.match(/^id:\s*(\S+)/m) || [])[1];
  const cases = [];
  const re = /^####\s+(Passed|Failed|Inapplicable) Example (\d+)\s*$([\s\S]*?)```html\n([\s\S]*?)```/gm;
  let m;
  while ((m = re.exec(text))) {
    cases.push({
      name: `${m[1]} Example ${m[2]}`,
      expected: m[1].toLowerCase(),
      html: m[4]
    });
  }
  return { id, file: path.relative(ROOT, file), cases };
}

function outcomeOf(result, ruleId) {
  const has = (list) => list.some((r) => r.id === ruleId && r.nodes.length > 0);
  if (has(result.violations)) return 'failed';
  if (has(result.incomplete)) return 'cantTell';
  if (has(result.passes)) return 'passed';
  return 'inapplicable';
}

async function axeOn(page, ruleIds) {
  await page.addScriptTag({ path: AXE_PATH });
  await page.addScriptTag({ path: UXB_PATH });
  return page.evaluate(
    (ids) =>
      window.axe.run(document, {
        runOnly: ids ? { type: 'rule', values: ids } : { type: 'tag', values: ['ui-ux-behaves'] },
        resultTypes: ['violations', 'incomplete', 'passes']
      }),
    ruleIds
  );
}

async function runTestCases(browser, jsonOut) {
  const files = fs
    .readdirSync(RULES_DIR)
    .filter((f) => /^uxb-.*\.md$/.test(f))
    .map((f) => path.join(RULES_DIR, f));
  const page = await browser.newPage({ viewport: VIEWPORT });
  const rows = [];
  for (const file of files) {
    const rule = parseRule(file);
    for (const tc of rule.cases) {
      await page.setContent(tc.html, { waitUntil: 'load' });
      const result = await axeOn(page, [rule.id]);
      const actual = outcomeOf(result, rule.id);
      const ok = actual === tc.expected;
      const detail = [...result.violations, ...result.passes, ...result.incomplete]
        .filter((r) => r.id === rule.id)
        .flatMap((r) => r.nodes.map((n) => (n.any[0] || n.all[0] || n.none[0] || {}).message))
        .filter(Boolean);
      rows.push({ rule: rule.id, case: tc.name, expected: tc.expected, actual, ok, detail });
    }
  }
  await page.close();

  for (const r of rows) {
    const mark = r.ok ? 'ok  ' : 'MISS';
    console.log(`${mark} ${r.rule.padEnd(26)} ${r.case.padEnd(24)} expected ${r.expected.padEnd(12)} got ${r.actual}`);
    if (!r.ok) for (const d of r.detail) console.log(`       ${d}`);
  }
  const byRule = {};
  for (const r of rows) {
    byRule[r.rule] = byRule[r.rule] || { cases: 0, agree: 0 };
    byRule[r.rule].cases++;
    if (r.ok) byRule[r.rule].agree++;
  }
  console.log('');
  for (const [id, s] of Object.entries(byRule)) {
    const consistency = s.agree === s.cases ? 'consistent' : 'inconsistent';
    console.log(`${id}: ${s.agree} of ${s.cases} test cases agree (${consistency})`);
  }
  const misses = rows.filter((r) => !r.ok).length;
  console.log(`\nTotal: ${rows.length - misses} of ${rows.length} test cases agree.`);
  if (jsonOut) {
    fs.writeFileSync(jsonOut, JSON.stringify({ axeCore: require('axe-core/package.json').version, rows }, null, 2));
  }
  return misses === 0;
}

async function runPage(browser, target) {
  const page = await browser.newPage({ viewport: VIEWPORT });
  await page.goto(target, { waitUntil: 'load' });
  const result = await axeOn(page, null);
  for (const v of result.violations) {
    console.log(`\n${v.id} (${v.impact}): ${v.help}\n  ${v.helpUrl}`);
    for (const n of v.nodes) {
      const msg = [...n.any, ...n.all, ...n.none].map((c) => c.message).join('; ');
      console.log(`  - ${n.target.join(' ')}: ${msg}`);
    }
  }
  const passed = result.passes.reduce((s, r) => s + r.nodes.length, 0);
  const failed = result.violations.reduce((s, r) => s + r.nodes.length, 0);
  console.log(`\n${failed} element(s) failed, ${passed} passed.`);
  await page.close();
  return failed === 0;
}

(async () => {
  const args = process.argv.slice(2);
  const opt = (name) => {
    const i = args.indexOf(name);
    return i >= 0 ? args[i + 1] : undefined;
  };
  const { chromium } = loadPlaywright();
  const browser = await chromium.launch(
    process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {}
  );
  let ok;
  try {
    if (opt('--url')) ok = await runPage(browser, opt('--url'));
    else if (opt('--file')) ok = await runPage(browser, 'file://' + path.resolve(opt('--file')));
    else ok = await runTestCases(browser, opt('--json'));
  } finally {
    await browser.close();
  }
  process.exit(ok ? 0 : 1);
})();
