# Runs the same steps on two copies of the page and compares everything they produce: the inputs the page holds, the whole
# document (text, values, errors, what is hidden or disabled), PDF, CSV, print view and copied text.
# A tidy-up that should change nothing must report no differences; a real change lists where the two part.
# Usage: python3 tests/page_diff.py BASE.html NEW.html [SEEDS]   (UI_BROWSER=webkit for Safari's engine)
# Steps: every language, year and marital status; every amount box with good and malformed entries; then random use of all
# controls, the tax bill window included. The order of the steps is fixed by a seed, so both copies get the same ones.
import asyncio, os, re, sys, tempfile
from pathlib import Path
from playwright.async_api import async_playwright
import csp_hash

BROWSER = os.environ.get('UI_BROWSER', 'chromium')
assert BROWSER in ('chromium', 'webkit'), BROWSER
LANGS = ('yue', 'hans', 'en')

STEPS = r"""async ([mode, seed, want]) => {
  const $ = id => document.getElementById(id), all = (q, r = document) => [...r.querySelectorAll(q)];
  // Timers run at once and downloads, print and clipboard stay in the page, so every step ends when it returns.
  const timers = [], blobs = []; let copied = '';
  window.setTimeout = f => { timers.push(f); return 0; };
  const flush = () => { while (timers.length) timers.shift()(); };
  URL.createObjectURL = b => { blobs.push(b); return '#'; };
  URL.revokeObjectURL = () => {};
  HTMLAnchorElement.prototype.click = () => {};
  Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: async t => { copied = t; }}});
  const fnv = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); };
  const out = [], full = {}, made = {pdf: 0, csv: 0, print: 0, copy: 0, bill: 0, entries: 0};
  const keep = (label, text) => { if (want.includes(out.length)) full[out.length] = text; out.push([label, fnv(text)]); };
  // The inputs held, every value on screen and its error state, and the total.
  const brief = () => [JSON.stringify(window.__testState()), document.body.classList.contains('stale'), $('rBig').textContent,
    ...all('input,select').map(e => (e.id || e.outerHTML.slice(0, 90)) + '=' + (e.type === 'checkbox' ? e.checked : e.value) + (e.getAttribute('aria-invalid') || '')),
    ...all('.field-error').map(e => e.textContent)].join('\n');
  // The same, plus the whole document. What follows scrolling and window size (the bar, the result
  // panel's offset) is left out: it changes on its own timing.
  const snap = label => {
    flush();
    const c = document.body.cloneNode(true);
    all('script,style,#mbar', c).forEach(e => e.remove());
    c.querySelector('.res').removeAttribute('style');
    keep(label, brief() + '\n' + document.documentElement.lang + document.title + '\n' + c.innerHTML.replace(/></g, '>\n<'));
  };
  const fire = (e, type) => e.dispatchEvent(new Event(type, {bubbles: true}));
  const type = (e, v) => { e.focus(); e.value = v; fire(e, 'input'); };
  const leave = e => { fire(e, 'change'); if (document.activeElement === e) e.blur(); else { e.dispatchEvent(new FocusEvent('blur')); e.dispatchEvent(new FocusEvent('focusout', {bubbles: true})); } };
  const pick = (e, v) => { e.value = v; fire(e, 'input'); fire(e, 'change'); };
  const shown = e => e.isConnected && !e.disabled && !e.closest('[hidden],.hide,.modeOff') && e.getClientRects().length > 0;
  const read = async b => [...new Uint8Array(await b.arrayBuffer())].map(x => String.fromCharCode(x)).join('');
  const openAll = () => all('details').forEach(d => { d.open = true; });
  const exports = async label => {
    for (const id of ['csv', 'pdf']) {
      blobs.length = 0; $(id).click(); flush();
      if (blobs.length) { made[id]++; keep(label + ' ' + id, await read(blobs[0])); } else keep(label + ' ' + id, 'none');
    }
    copied = ''; $('copy').click(); await Promise.resolve(); await Promise.resolve(); flush();
    if (copied) made.copy++;
    keep(label + ' copy', copied);
    window.dispatchEvent(new Event('beforeprint'));
    if ($('printArea').textContent) made.print++;
    keep(label + ' print', $('printArea').innerHTML);
    window.dispatchEvent(new Event('afterprint'));
    const go = $('goCheck');
    if (go && !document.querySelector('dialog[open]')) {
      go.click();
      document.querySelector('#bdTabs [data-tab="est"]').click();
      blobs.length = 0; $('bdPdf').click(); flush();
      if (blobs.length) { made.bill++; keep(label + ' bill window pdf', await read(blobs[0])); } else keep(label + ' bill window pdf', 'none');
      snap(label + ' bill window');
      $('bdDone').click();
    }
  };
  const everythingOn = () => {
    document.querySelector('[data-v="married"]').click();
    openAll();
    all('.tg').forEach(b => { if (b.getAttribute('aria-pressed') !== 'true') b.click(); });
    openAll();
  };
  const GOOD = ['0', '12', '5', '50', '100', '1234.56', '39,000', '39,00', 'HK$12,345', ' 8000 ', '50.0', '6.50', '011', '１２３４５', '250000', '600000', '35000*13', '5000*12', '(1000+500)*12', '100000/3', '', '7'];
  const BAD = ['-5', '1e6', '1.2.3', '1 2', '$', 'abc', '5000*', '5000*12-', '100-5000', '999999999999999', '9999999*9999999', '1,,2'];

  if (mode === 'years') {
    everythingOn();
    for (const y of all('#yearSelect option').map(o => o.value)) for (const m of ['single', 'married']) {
      pick($('yearSelect'), y); document.querySelector('[data-v="' + m + '"]').click(); openAll();
      snap(y + ' ' + m);
      await exports(y + ' ' + m);
    }
  } else if (mode === 'boxes') {
    pick($('yearSelect'), '2025/26'); everythingOn();
    document.querySelector('#paidSeg [data-v="y"]').click();
    all('select[data-hbf="type"]').forEach(e => pick(e, '0.1'));
    // Four layouts, because some boxes replace others.
    const layouts = [() => {}, () => { $('leaseAdd').click(); }, () => { $('rentManual').click(); $('hliDirect').click(); }, () => { $('partMarriage').click(); }];
    const seen = new Set();
    for (const [n, change] of layouts.entries()) {
      change(); openAll();
      const key = e => e.id ? '#' + e.id : [e.closest('[id]').id, ...Object.entries(e.dataset).flat()].join('.');
      const boxes = () => all('.money input').filter(e => !e.closest('dialog') && shown(e));
      for (const k of boxes().map(key).filter(k => !seen.has(k) && seen.add(k))) for (const v of [...GOOD, ...BAD, '100']) {
        const e = boxes().find(x => key(x) === k);
        if (!e) { keep(n + ' ' + k, 'gone'); break; }
        made.entries++;
        type(e, v); flush(); keep(n + ' ' + k + ' typed ' + v, brief());
        leave(e); snap(n + ' ' + k + ' left ' + v);
      }
      await exports('layout ' + n);
    }
  } else {
    let a = seed * 7919 + 1;
    const rnd = () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const one = l => l[Math.floor(rnd() * l.length)];
    const SKIP = new Set(['pdf', 'csv', 'copy', 'bdPdf', 'shareCalculator', 'addToDesktop', 'mbar']);
    if (seed % 2) everythingOn();
    for (let i = 1; i <= 90; i++) {
      const dlg = document.querySelector('dialog[open]'), root = dlg || document.body;
      openAll();
      const boxes = all('input:not([type="checkbox"])', root).filter(shown);
      const rest = all('button,select,input[type="checkbox"]', root).filter(e => shown(e) && !SKIP.has(e.id) && !e.closest('#langSeg') && (e.id !== 'reset' || rnd() < .1));
      const e = boxes.length && rnd() < .45 ? one(boxes) : one(rest);
      const label = 'step ' + i + ' ' + (e.id || e.outerHTML.slice(0, 70));
      if (e.tagName === 'SELECT') pick(e, one([...e.options]).value);
      else if (e.tagName === 'BUTTON' || e.type === 'checkbox') e.click();
      else { type(e, one(rnd() < .85 ? GOOD : BAD)); if (rnd() < .8) leave(e); }
      snap(label);
      if (i % 15 === 0) {
        document.querySelector('dialog[open]') && $('bdDone').click();
        // Correct what is still wrong, or there would be nothing to export.
        for (let n = 0; n < 3; n++) for (const x of all('[aria-invalid="true"]')) { if (x.isConnected) { type(x, '50'); leave(x); } }
        snap('step ' + i + ' corrected');
        await exports('step ' + i);
      }
    }
  }
  return [out, made, full];
}"""

def instrumented(path, folder, name):
    html = Path(path).read_text(encoding='utf-8')
    html, hooked = re.subn(r"(window\.hkTax = \{[^}]*\};)", r"\1 window.__testState = () => JSON.parse(JSON.stringify(S));", html, count=1)
    assert hooked == 1, 'window.hkTax export line not found; the test state hook was not added'
    html = csp_hash.SOURCE.sub(f"script-src '{csp_hash.script_hash(html)}'", html)
    file = Path(folder) / name
    file.write_text(html, encoding='utf-8')
    return file

async def run(b, file, lang, mode, seed, want=()):
    ctx = await b.new_context(viewport={'width': 1280, 'height': 900}, reduced_motion='reduce')
    pg = await ctx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    await pg.route('**/fonts.googleapis.com/**', lambda r: r.abort())
    await pg.route('**/fonts.gstatic.com/**', lambda r: r.abort())
    await pg.goto(file.resolve().as_uri() + '?lang=' + lang)
    await pg.wait_for_function("document.documentElement.classList.contains('ready')")
    out, made, full = await pg.evaluate(STEPS, [mode, seed, list(want)])
    await ctx.close()
    return out, made, errors, full

def first_lines(a, b):
    x, y = a.split('\n'), b.split('\n')
    pairs = [(p, q) for p, q in zip(x, y) if p != q][:3]
    if not pairs: return f'{len(x)} lines vs {len(y)}'
    def cut(p, q):
        i = next((i for i, (c, d) in enumerate(zip(p, q)) if c != d), min(len(p), len(q)))
        return repr(p[max(0, i - 60):i + 80]) + ' -> ' + repr(q[max(0, i - 60):i + 80])
    return '\n      '.join(cut(p, q) for p, q in pairs)

async def main(base, new, seeds):
    problems, total, sums, shared = 0, 0, {}, set()
    with tempfile.TemporaryDirectory() as folder:
        files = [instrumented(base, folder, 'base.html'), instrumented(new, folder, 'new.html')]
        async with async_playwright() as p:
            b = await getattr(p, BROWSER).launch()
            jobs = [(lang, mode, seed) for lang in LANGS for mode, seed in [('years', 0), ('boxes', 0), *(('random', s) for s in range(seeds))]]
            for lang, mode, seed in jobs:
                (a, m1, e1, _), (z, _, e2, _) = await asyncio.gather(*(run(b, f, lang, mode, seed) for f in files))
                bad = [i for i in range(max(len(a), len(z))) if i >= len(a) or i >= len(z) or a[i] != z[i]]
                total += len(a)
                for k, v in m1.items(): sums[k] = sums.get(k, 0) + v
                shared.update(set(e1) & set(e2))
                if bad or e1 != e2:
                    problems += len(bad) + (e1 != e2)
                    print(f'{lang} {mode} {seed}: {len(bad)} of {len(a)} differ' + (f'; script errors differ: {e1[:3]} -> {e2[:3]}' if e1 != e2 else ''))
                    # Later steps start from what differed already, so the first few say the most.
                    texts = [(await run(b, f, lang, mode, seed, bad[:3]))[3] for f in files] if bad else []
                    for i in bad[:3]:
                        if i < len(a) and i < len(z): print(f'   {a[i][0]}:\n      {first_lines(*(t[str(i)] for t in texts))}')
                        else: print('   one copy took fewer steps')
            await b.close()
    print(f'{total} comparisons in {len(LANGS)} languages; files made by each copy: ' + ', '.join(f'{k} {v}' for k, v in sums.items() if k != 'entries') + f'; amount-box entries: {sums["entries"]}')
    for e in sorted(shared): print('Script error in both copies: ' + e)
    # Nothing to compare is not a pass.
    assert all(sums.values()), sums
    print('PASS: both copies behave and export the same' if not problems else f'FAIL: {problems} differences')
    return 1 if problems else 0

if __name__ == '__main__':
    if len(sys.argv) not in (3, 4): sys.exit('usage: page_diff.py BASE.html NEW.html [SEEDS]')
    sys.exit(asyncio.run(main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) == 4 else 8)))
