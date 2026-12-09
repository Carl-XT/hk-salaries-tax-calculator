// Helper for engine3.py: runs the page's own engine on the states in argv[2] and prints JSON results.
// Usage: node run_states3.js states.json [index.html]   (default: ../index.html)
const fs = require('fs'), path = require('path');
const { JSDOM } = require('jsdom');
const file = process.argv[3] || path.join(__dirname, '..', 'index.html');
const w = new JSDOM(fs.readFileSync(file, 'utf8'), { runScripts: 'dangerously', pretendToBeVisual: true }).window;
const { compute } = w.hkTax;
const states = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
console.log(JSON.stringify(states.map(st => {
  const o = {};
  for (const yr of Object.keys(w.hkTax.Y)) { const r = compute(yr, st); o[yr] = { tax: r.tax, way: r.way }; }
  return o;
})));
