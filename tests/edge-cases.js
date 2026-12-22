// Compares the page with the frozen baseline in tests/edge-cases.json (496 distinct cases × 2 years, plus earlier years,
// tenancy lists and the year of marriage for the years each is about).
// No Python needed. Rebuild the baseline with: python3 tests/edge_cases_extended.py --write
// Usage: node tests/edge-cases.js [index.html] (frozen checks)
//        node tests/edge-cases.js --states states.json [index.html] (JSON bridge for independent Python checks)
const fs = require('fs'), path = require('path');
const { JSDOM, VirtualConsole } = require('jsdom');
const args = process.argv.slice(2);
const statesMode = args[0] === '--states';
const file = (statesMode ? args[2] : args[0]) || path.join(__dirname, '..', 'index.html');
const virtualConsole = new VirtualConsole(), pageErrors = [];
virtualConsole.on('jsdomError', e => pageErrors.push(String(e && (e.stack || e.message) || e)));
const w = new JSDOM(fs.readFileSync(file, 'utf8'), { runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole }).window;
if (pageErrors.length) { console.error('Page script error:\n' + pageErrors.join('\n')); process.exit(2); }
// The independent engines find the least tax to the dollar, and so does the page (r.least); that figure is compared exactly.
// The tax shown for a couple taxed separately may be HK$1 more, because the claims shown are split tidily. Never less, never more.
const least = r => r.least ?? r.tax;
const tidy = r => r.tax === least(r) || (r.way === 'sep' && least(r) > 0 && r.tax === least(r) + 1), untidy = [];
if (statesMode) {
  // Each result carries the tax and the figures edge_cases.py checks; extra fields are ignored by other callers.
  const states = JSON.parse(fs.readFileSync(args[1], 'utf8'));
  const results = states.map(st => Object.fromEntries(Object.keys(w.hkTax.Y).map(yr => {
    const r = w.hkTax.compute(yr, st), d = [...r.D, ...(r.spD || [])];
    if (!tidy(r)) untidy.push(`${yr}: ${r.tax} shown, least ${least(r)}: ${JSON.stringify(st)}`);
    const o = { tax: least(r), way: r.way, gross: r.gross, inc: r.inc, rv: r.rv || 0, mpfA: r.mpfA, bill_total: w.hkTax.billCalc(r, st).tot };
    for (const k of ['mpf', 'hli', 'tvc', 'qdap', 'don', 'ars', 'rent', 'vhis']) o[k] = d.filter(x => x.k === k).reduce((s, x) => s + x.a, 0);
    return [yr, o];
  })));
  console.log(JSON.stringify(results));
  w.close();
  if (pageErrors.length) { console.error('Page script error:\n' + pageErrors.join('\n')); process.exitCode = 2; }
  if (untidy.length) { console.error('Tax shown is neither the least tax nor HK$1 more:\n' + untidy.join('\n')); process.exitCode = 2; }
} else {
  const cases = JSON.parse(fs.readFileSync(path.join(__dirname, 'edge-cases.json'), 'utf8'));
  const recent = cases.filter(c => Object.keys(c.expected).sort().join(',') === '2025/26,2026/27'), rest = cases.filter(c => !recent.includes(c));
  const years = new Set(rest.flatMap(c => Object.keys(c.expected)));
  if (recent.length !== 496 || rest.length !== 78 || cases.some(c => !Object.keys(c.expected).length) || Object.keys(w.hkTax.Y).some(y => !years.has(y))) throw Error('Incomplete frozen baseline');
  const per = {}, fails = [];
  for (const c of cases)
    for (const yr of Object.keys(c.expected)) {
      const r = w.hkTax.compute(yr, c.state), got = least(r), ok = Number.isFinite(got) && Number.isFinite(c.expected[yr]) && Math.abs(got - c.expected[yr]) < 1e-6 && tidy(r);
      (per[c.cat] = per[c.cat] || { ok: 0, bad: 0 })[ok ? 'ok' : 'bad']++;
      if (!ok) fails.push([c.cat, c.label, yr, 'page ' + got + (tidy(r) ? '' : ', shown as ' + r.tax), 'expected ' + c.expected[yr]]);
    }
  for (const k of Object.keys(per).sort()) console.log(`  ${k.padEnd(14)} ${String(per[k].ok).padStart(4)} ok ${String(per[k].bad).padStart(3)} differ`);
  fails.slice(0, 40).forEach(f => console.log('  DIFF', f.join(' | ')));
  const total = Object.values(per).reduce((t, p) => t + p.ok + p.bad, 0);
  console.log(`TOTAL: ${total - fails.length} agree, ${fails.length} differ (${cases.length} cases)`);
  w.close();
  process.exitCode = fails.length ? 1 : 0;
}
