// Compares the page with the frozen baseline in tests/edge-cases.json (500 hard cases × 2 years).
// No Python needed. Rebuild the baseline with: python3 tests/edge_cases_extended.py --write
// Usage: npm install jsdom; node tests/edge-cases.js [path/to/index.html]   (default: ../index.html)
const fs = require('fs'), path = require('path');
const { JSDOM } = require('jsdom');
const file = process.argv[2] || path.join(__dirname, '..', 'index.html');
const w = new JSDOM(fs.readFileSync(file, 'utf8'), { runScripts: 'dangerously', pretendToBeVisual: true }).window;
const cases = JSON.parse(fs.readFileSync(path.join(__dirname, 'edge-cases.json'), 'utf8'));
if (cases.length !== 500 || cases.some(c => Object.keys(c.expected).sort().join(',') !== '2025/26,2026/27')) throw Error('Incomplete frozen baseline');
const per = {}, fails = [];
for (const c of cases)
  for (const yr of Object.keys(c.expected)) {
    const got = w.hkTax.compute(yr, c.state).tax, ok = Number.isFinite(got) && Number.isFinite(c.expected[yr]) && Math.abs(got - c.expected[yr]) < 1e-6;
    (per[c.cat] = per[c.cat] || { ok: 0, bad: 0 })[ok ? 'ok' : 'bad']++;
    if (!ok) fails.push([c.cat, c.label, yr, 'page ' + got, 'expected ' + c.expected[yr]]);
  }
for (const k of Object.keys(per).sort()) console.log(`  ${k.padEnd(14)} ${String(per[k].ok).padStart(4)} ok ${String(per[k].bad).padStart(3)} differ`);
fails.slice(0, 40).forEach(f => console.log('  DIFF', f.join(' | ')));
const total = Object.values(per).reduce((t, p) => t + p.ok + p.bad, 0);
console.log(`TOTAL: ${total - fails.length} agree, ${fails.length} differ (${cases.length} cases)`);
process.exit(fails.length ? 1 : 0);
