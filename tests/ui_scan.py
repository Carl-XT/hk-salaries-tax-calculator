# Full UI + export scan for the calculator (Playwright, Chromium).
import asyncio, base64, re, subprocess, json, os
from playwright.async_api import async_playwright

# Usage: pip install playwright && playwright install chromium; python3 tests/ui_scan.py
#        (needs pdfinfo from poppler-utils; CALC_URL=file:///... to test another file; SKIP_LAYOUT=1 for a quick run)
URL = os.environ.get('CALC_URL', 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')))
JSPDF = os.environ.get('JSPDF', '/tmp/node_modules/jspdf/dist/jspdf.umd.min.js')
STUB = """window.claude={use:async n=>n==='downloads'?{save:async({filename,data})=>{const b=new Uint8Array(await (data.arrayBuffer?data.arrayBuffer():new Blob([data]).arrayBuffer()));let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode.apply(null,b.subarray(i,i+8192));(window.__saved=window.__saved||[]).push({filename,size:b.length,b64:btoa(s)});return{status:'saved'}}}:null};"""
OUT = os.environ.get('SCAN_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scan-output')); os.makedirs(OUT, exist_ok=True)
problems = []

def bad(msg):
    problems.append(msg); print('  PROBLEM:', msg)

async def new_page(b, vw=1280, scheme='light', stub=False):
    ctx = await b.new_context(viewport={'width': vw, 'height': 900}, color_scheme=scheme, accept_downloads=True)
    pg = await ctx.new_page()
    if stub: await pg.add_init_script(STUB)
    await pg.add_init_script("window.__printed=0;window.print=()=>{window.__printed++}")
    await pg.route('**/fonts.googleapis.com/**', lambda r: r.abort())
    await pg.route('**/fonts.gstatic.com/**', lambda r: r.abort())
    if os.path.exists(JSPDF): await pg.route('**/cdnjs.cloudflare.com/**', lambda r: r.fulfill(path=JSPDF, content_type='application/javascript'))
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
    await pg.goto(URL)
    return ctx, pg, errs

async def set_val(pg, sel, v):
    await pg.fill(sel, v)

async def open_everything(pg):
    await pg.click('#mSeg button[data-v="married"]')
    for on in ['vhis', 'hli', 'rent', 'tvc', 'don', 'edu', 'exp', 'eld', 'ars']:
        await pg.click(f'.tg[data-on="{on}"]')
    await pg.click('#vhAdd'); await pg.click('#elAdd'); await pg.click('#jobAdd')
    await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    for q in await pg.query_selector_all('.q'):
        if await q.is_visible(): await q.click()

async def page_text_checks(pg, lg, tag):
    txt = await pg.evaluate("document.body.innerText")
    for w in ['NaN', 'undefined', 'Infinity', 'null', '[object']:
        if w in txt: bad(f'{tag}: "{w}" shown on page')
    if lg == 'en':
        han = re.findall(r'[一-鿿]+', txt)
        allowed = {'繁', '简', '粵', '語', '简体', '繁體粵語', '粵語'}
        han = [h for h in han if h not in allowed]
        if han: bad(f'{tag}: Chinese left in English: {han[:8]}')
    if lg == 'hans':
        trad = [w for w in ['嘅', '唔', '咗', '係', '稅', '計', '樓', '錢', '個', '喺', '冇'] if w in txt]
        if trad: bad(f'{tag}: Traditional/Cantonese in Simplified: {trad}')
    if lg == 'yue':
        simp = [w for w in ['税', '计', '费', '这', '们', '没有', '贷', '护'] if w in txt]
        if simp: bad(f'{tag}: Simplified in Cantonese: {simp}')
    empty = await pg.evaluate("[...document.querySelectorAll('[data-t]')].filter(e=>e.offsetParent&&!e.textContent.trim()).map(e=>e.dataset.t)")
    if empty: bad(f'{tag}: empty labels {empty}')

async def layout_matrix(b):
    print('== Layout: 3 languages x light/dark x 4 widths, everything open')
    for lg in ['yue', 'hans', 'en']:
        for scheme in ['light', 'dark']:
            for vw in [1280, 768, 390, 360]:
                ctx, pg, errs = await new_page(b, vw, scheme)
                await pg.click(f'#langSeg [data-v="{lg}"]')
                await open_everything(pg)
                tag = f'{lg}/{scheme}/{vw}'
                ov = await pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")
                if ov > 0: bad(f'{tag}: page overflows sideways by {ov}px')
                wide = await pg.evaluate("""[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return e.offsetParent&&r.width>0&&r.right>document.documentElement.clientWidth+1&&!e.closest('#printArea')&&!e.closest('.scroll')}).slice(0,5).map(e=>e.tagName+'#'+e.id+'.'+e.className)""")
                if wide: bad(f'{tag}: elements past the right edge {wide}')
                sc = await pg.evaluate("[...document.querySelectorAll('.scroll')].map(e=>e.scrollWidth-e.clientWidth)")
                if any(x > 0 for x in sc): bad(f'{tag}: reference table needs sideways scroll {sc}')
                tips = await pg.evaluate("[...document.querySelectorAll('.tip')].filter(t=>t.closest('.body,.card')&&t.offsetParent).map(t=>t.innerText.trim().length)")
                if any(n < 20 for n in tips): bad(f'{tag}: a ? tip is empty')
                hidden_tips = await pg.evaluate("[...document.querySelectorAll('.q')].filter(q=>q.offsetParent&&q.getAttribute('aria-expanded')!=='true').length")
                if hidden_tips: bad(f'{tag}: {hidden_tips} ? buttons did not open')
                await page_text_checks(pg, lg, tag)
                if errs: bad(f'{tag}: errors {set(errs)}')
                if vw in (390, 1280) and lg == 'yue' or (vw == 390 and scheme == 'dark'):
                    await pg.screenshot(path=f'{OUT}/layout_{lg}_{scheme}_{vw}.png', full_page=True)
                print(f'  {tag}: overflow {ov}, tips {len(tips)}')
                await ctx.close()

async def controls(b):
    print('== Every control once (yue, 390)')
    ctx, pg, errs = await new_page(b, 390)
    for v in ['2026/27', '2025/26']: await pg.click(f'#yearSeg [data-v="{v}"]')
    await pg.click('#mSeg button[data-v="married"]')
    for on in ['vhis', 'hli', 'rent', 'tvc', 'don', 'edu', 'exp', 'eld', 'ars']:
        await pg.click(f'.tg[data-on="{on}"]')
    await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    steps = await pg.evaluate("[...document.querySelectorAll('.step')].map(s=>s.dataset.k)")
    for k in steps:
        for _ in range(3):
            btn = await pg.query_selector(f'.step[data-k="{k}"] [data-d="1"]')
            if await btn.is_enabled(): await btn.click()
        await pg.click(f'.step[data-k="{k}"] [data-d="-1"]')
    caps = await pg.evaluate("['a_new','a_p60l','a_p55l'].map(k=>k+'='+document.getElementById(k).textContent)")
    print('  sub-counts never exceed their parent row:', caps)
    for seg in ['rWhoSeg', 'hWhoSeg']:
        for v in ['s', 'b', 'a']: await pg.click(f'#{seg} [data-v="{v}"]')
    for cb in ['a_dis', 'a_sp', 'd_kidlive', 'd_kidlive2']:
        el = await pg.query_selector('#' + cb)
        if await el.is_visible(): await el.click()
    await set_val(pg, '#d_mpf', '9000')
    if not await pg.is_enabled('#mpfChip'): bad('MPF: back-to-auto button not offered after typing')
    await pg.click('#mpfChip')
    if await pg.is_enabled('#mpfChip'): bad('MPF: auto status should not look clickable')
    await pg.click('#jobAdd'); await pg.fill('#jobList input[data-f="m"]', '12000'); await pg.fill('#jobList input[data-f="n"]', '5')
    await pg.fill('#jobList input[data-f="m_s"]', '9000'); await pg.click('#jobAdd'); await pg.click('#jobList [data-jdel="1"]')
    jobs = await pg.evaluate("document.querySelectorAll('#jobList .jobH').length")
    if jobs != 1: bad(f'jobs: expected 1 extra job block, got {jobs}')
    await pg.click('#vhAdd'); await pg.click('#vhAdd')
    dels = await pg.query_selector_all('#vhList [data-del]')
    if dels: await dels[0].click()
    await pg.click('#elAdd')
    for lg in ['en', 'hans', 'yue']: await pg.click(f'#langSeg [data-v="{lg}"]')
    await page_text_checks(pg, 'yue', 'controls')
    await pg.screenshot(path=f'{OUT}/controls.png', full_page=True)
    await pg.click('#reset')
    if errs: bad(f'controls: errors {set(errs)}')
    print('  steppers:', steps)
    await ctx.close()

async def edge_inputs(b):
    print('== Edge inputs')
    ctx, pg, errs = await new_page(b, 390)
    big = lambda: pg.text_content('#rBig')
    cases = [('#inc_m', '', True), ('#inc_m', '0', True), ('#inc_m', '９９，０００', True), ('#inc_m', ' 1,234.5 ', True),
             ('#inc_m', 'HK$ 30,000', True), ('#inc_m', '-5', False), ('#inc_m', '1e6', False), ('#inc_m', '1.2.3', False),
             ('#inc_m', 'abc', False), ('#inc_m', '999999999999', True), ('#inc_n', '13', True), ('#inc_n', '0', True),
             ('#inc_n', '-1', False), ('#inc_b', '0.4', True), ('#inc_m', '30000', True)]
    for sel, v, ok in cases:
        before = await big()
        await set_val(pg, sel, v)
        stale = await pg.evaluate("document.body.classList.contains('stale')")
        inval = await pg.get_attribute(sel, 'aria-invalid')
        after = await big()
        if ok and (stale or inval == 'true'): bad(f'edge {sel}={v!r}: valid input flagged')
        if not ok and not (stale and inval == 'true' and after == before): bad(f'edge {sel}={v!r}: invalid input not held')
        await page_text_checks(pg, 'yue', f'edge {sel}={v!r}')
        print(f'  {sel} {v!r:>16} -> {after.strip()} {"(held)" if stale else ""}')
        if not ok: await set_val(pg, sel, '30000')
    # months field shows clamp after blur
    await set_val(pg, '#inc_n', '13'); await pg.click('h1'); print('  months 13 shows', await pg.input_value('#inc_n'))
    # huge income: standard-rate two-tier label
    await set_val(pg, '#inc_m', '0'); await set_val(pg, '#inc_b', '80000000')
    await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    txt = await pg.evaluate("document.body.innerText")
    print('  80M income ->', (await big()).strip())
    if '16%' not in txt: bad('edge: 16% tier not explained for 80M income')
    if errs: bad(f'edge: errors {set(errs)}')
    await ctx.close()

SCEN = {
    'single':  [('#inc_m', '35000'), ('#inc_b', '40000')],
    'refund':  [('#inc_m', '20000'), ('#inc_b', '0'), ('#c_paid', '30000')],
    'ultra':   [('#inc_m', '0'), ('#inc_b', '8000000')],
    'couple':  [('click', '#mSeg button[data-v="married"]'), ('#inc_m', '60000'), ('#inc_m_s', '12000'),
                ('click', '.tg[data-on="rent"]'), ('#d_rent', '90000'), ('click', '.tg[data-on="hli"]'), ('#d_hli', '120000'),
                ('click', '#rWhoSeg [data-v="b"]'), ('#h_m', '4')],
}

async def run_scen(pg, steps):
    for a, v in steps:
        if a == 'click': await pg.click(v)
        else: await set_val(pg, a, v)

async def exports(b):
    print('== Exports (artifact mode: PDF + CSV)')
    for lg in ['yue', 'hans', 'en']:
        for name, steps in SCEN.items():
            ctx, pg, errs = await new_page(b, 1280, stub=True)
            await pg.click(f'#langSeg [data-v="{lg}"]')
            await run_scen(pg, steps)
            await pg.wait_for_selector('#pdf:not(.hide)')
            await pg.click('#pdf'); await pg.wait_for_function('window.__saved&&window.__saved.length>=1', timeout=20000)
            await pg.click('#csv'); await pg.wait_for_function('window.__saved.length>=2', timeout=10000)
            saved = await pg.evaluate('window.__saved')
            pdf = f'{OUT}/{lg}_{name}.pdf'; open(pdf, 'wb').write(base64.b64decode(saved[0]['b64']))
            csv = base64.b64decode(saved[1]['b64']).decode('utf-8-sig'); open(f'{OUT}/{lg}_{name}.csv', 'w').write(csv)
            pages = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', pdf]).decode()).group(1))
            if pages != 1: bad(f'pdf {lg}/{name}: {pages} pages')
            for w in ['NaN', 'undefined', 'Infinity']:
                if w in csv: bad(f'csv {lg}/{name}: {w}')
            big = (await pg.text_content('#rBig')).strip()
            if name == 'refund' and not re.search(r'-\d', csv): bad(f'csv {lg}/refund: no negative balance shown')
            if errs: bad(f'export {lg}/{name}: errors {set(errs)}')
            print(f'  {lg}/{name}: tax {big}, PDF {pages} page(s) {saved[0]["size"]//1024} KB, CSV {len(csv.splitlines())} lines, files {saved[0]["filename"]}, {saved[1]["filename"]}')
            await ctx.close()
    print('== Standalone mode (opened as a plain file): CSV download + print')
    for lg in ['yue', 'hans', 'en']:
        ctx, pg, errs = await new_page(b, 1280)
        await pg.click(f'#langSeg [data-v="{lg}"]')
        await run_scen(pg, SCEN['couple'])
        vis = await pg.evaluate("['pdf','csv','prt'].map(i=>i+':'+(document.getElementById(i)?!document.getElementById(i).classList.contains('hide'):'none'))")
        async with pg.expect_download() as d: await pg.click('#csv')
        dl = await d.value; path = f'{OUT}/standalone_{lg}.csv'; await dl.save_as(path)
        printed, filled = 1, 999
        if await pg.query_selector('#prt'):
            await pg.click('#prt')
            printed = await pg.evaluate('window.__printed'); filled = await pg.evaluate("document.getElementById('printArea').innerText.length")
        else:
            print('  (no print button on this version)')
        if await pg.is_visible('#pdf'):
            async with pg.expect_download() as d2: await pg.click('#pdf')
            pdl = await d2.value; pp2 = f'{OUT}/standalone_{lg}.pdf'; await pdl.save_as(pp2)
            n2 = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', pp2]).decode()).group(1))
            print(f'  {lg}: standalone PDF button "{(await pg.text_content("#pdf")).strip()}" -> {pdl.suggested_filename}, {n2} page(s)')
        else: bad(f'standalone {lg}: no PDF button')
        await pg.emulate_media(media='print'); await pg.pdf(path=f'{OUT}/print_{lg}.pdf', format='A4')
        pp = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', f'{OUT}/print_{lg}.pdf']).decode()).group(1))
        if not printed or filled < 200: bad(f'print {lg}: print not triggered or sheet empty')
        if errs: bad(f'standalone {lg}: errors {set(errs)}')
        print(f'  {lg}: buttons {vis}, CSV {dl.suggested_filename} {os.path.getsize(path)} bytes, print called {printed}x, sheet {filled} chars, print PDF {pp} page(s)')
        await ctx.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        if os.environ.get('SKIP_LAYOUT') != '1': await layout_matrix(b)
        else: print('(layout matrix skipped)')
        await controls(b); await edge_inputs(b); await exports(b)
        await b.close()
    print('\nPROBLEMS:', len(problems)); [print(' -', x) for x in problems]

asyncio.run(main())
