# Compares the computed style of every element (and its ::before/::after) between two copies of the page.
# A CSS clean-up that should not change the look must report no differences; a UI change lists what it changed.
# Usage: python3 tests/style_diff.py BASE.html NEW.html   (UI_BROWSER=webkit for Safari's engine)
# Covers 6 widths (one short phone), light and dark, English and Cantonese, with every section open
# and the same form state that ui_scan.py fills. Hover and focus styles are not compared.
import asyncio, os, sys
from pathlib import Path
from playwright.async_api import async_playwright

BROWSER = os.environ.get('UI_BROWSER', 'chromium')
assert BROWSER in ('chromium', 'webkit'), BROWSER
SIZES = [(340, 560), (390, 844), (420, 900), (600, 900), (1050, 900), (1280, 900)]

SETUP = r"""async () => {
  const c = s => document.querySelector(s);
  c('#yearSelect').value = '2025/26'; c('#yearSelect').dispatchEvent(new Event('change', {bubbles: true}));
  for (const k of ['fk', 'fp', 'fo']) { const b = c('.tg[data-on="' + k + '"]'); if (b && b.getAttribute('aria-pressed') !== 'true') b.click(); }
  c('#paidSeg [data-v="y"]')?.click();
  document.querySelectorAll('details').forEach(d => d.open = true);
  const skip = new Set(['STYLE', 'SCRIPT', 'NOSCRIPT', 'TEMPLATE']);
  const els = [document.documentElement, ...document.querySelectorAll('html *')].filter(e => !skip.has(e.tagName));
  const fnv = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(36); };
  const dump = (e, p) => { const cs = getComputedStyle(e, p); const o = {}; for (const k of Array.from({length: cs.length}, (_, i) => cs[i]).sort()) o[k] = cs.getPropertyValue(k); return o; };
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.classList.length ? '.' + [...e.classList].join('.') : '');
  window.__sd = {els, dump, fnv};
  return els.map(name);
}"""
# Hashes are taken after the page has settled; called again for a second look when two pages disagree.
HASH = r"""async (wait) => {
  await new Promise(r => setTimeout(r, wait));
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  const {els, dump, fnv} = window.__sd;
  return els.map(e => ['', '::before', '::after'].map(p => fnv(JSON.stringify(dump(e, p || null)))).join('|'));
}"""
DETAIL = r"""([i, p]) => window.__sd.dump(window.__sd.els[i], p || null)"""

async def snapshot(b, path, w, h, scheme, lang):
    ctx = await b.new_context(viewport={'width': w, 'height': h}, color_scheme=scheme, reduced_motion='reduce')
    pg = await ctx.new_page()
    await pg.route('**/fonts.googleapis.com/**', lambda r: r.abort())
    await pg.route('**/fonts.gstatic.com/**', lambda r: r.abort())
    await pg.goto(Path(path).resolve().as_uri() + '?lang=' + lang)
    await pg.wait_for_function("document.documentElement.classList.contains('ready')")
    names = await pg.evaluate(SETUP)
    return ctx, pg, names, await pg.evaluate(HASH, 400)

async def main(base, new):
    problems = 0
    async with async_playwright() as p:
        b = await getattr(p, BROWSER).launch()
        for w, h in SIZES:
            for scheme in ('light', 'dark'):
                for lang in ('en', 'yue'):
                    label = f'{BROWSER} {w}x{h} {scheme} {lang}'
                    c1, p1, n1, a = await snapshot(b, base, w, h, scheme, lang)
                    c2, p2, n2, z = await snapshot(b, new, w, h, scheme, lang)
                    if n1 != n2:
                        print(f'{label}: the pages have different elements ({len(n1)} vs {len(n2)})'); problems += 1
                    else:
                        bad = [i for i in range(len(a)) if a[i] != z[i]]
                        # Properties are read in sorted order, because Chromium lists custom properties in the order the
                        # style sheet declares them, which a clean-up may change. A difference is also read again up to
                        # three times before it counts, in case a page was still updating.
                        for _ in range(3):
                            if not bad: break
                            a = await p1.evaluate(HASH, 500); z = await p2.evaluate(HASH, 500)
                            bad = [i for i in bad if a[i] != z[i]]
                        real = []
                        for i in bad:
                            for k, pseudo in enumerate(['', '::before', '::after']):
                                if a[i].split('|')[k] == z[i].split('|')[k]: continue
                                s1 = await p1.evaluate(DETAIL, [i, pseudo]); s2 = await p2.evaluate(DETAIL, [i, pseudo])
                                diff = {q: (s1.get(q), s2.get(q)) for q in sorted(set(s1) | set(s2)) if s1.get(q) != s2.get(q)}
                                if diff: real.append((i, n1[i] + pseudo, diff))
                        differ = len({r[0] for r in real}); settled = len(bad) - differ
                        note = f' ({settled} more matched when read property by property)' if settled else ''
                        print(f'{label}: {len(n1)} elements, {differ} with a different style{note}')
                        for _, el, diff in real[:8]:
                            print(f'   {el}: ' + '; '.join(f'{q}: {x!r} -> {y!r}' for q, (x, y) in list(diff.items())[:6]))
                        problems += differ
                    await c1.close(); await c2.close()
        await b.close()
    print('PASS: computed styles are identical' if not problems else f'FAIL: {problems} style differences')
    return 1 if problems else 0

if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit('usage: style_diff.py BASE.html NEW.html')
    sys.exit(asyncio.run(main(sys.argv[1], sys.argv[2])))
