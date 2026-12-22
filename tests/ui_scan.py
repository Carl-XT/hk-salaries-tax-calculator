# Full UI + export scan for the calculator (Playwright; Chromium by default, UI_BROWSER=webkit for Safari's engine).
import asyncio, re, subprocess, json, os, sys
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import csp_hash  # same folder: lets the instrumented test copy carry its own CSP hash

# Usage: pip install playwright && playwright install chromium; python3 tests/ui_scan.py
#        UI_BROWSER=webkit (after playwright install webkit) runs the same checks in Safari's engine;
#        the browser print-to-PDF check needs Chromium and is skipped there.
#        (needs pdfinfo from poppler-utils; CALC_URL=file:///... to test another file; SKIP_LAYOUT=1 for a quick run)
# The page opens in Traditional Chinese without ?lang=. BASE_URL is that default; the scans below are written in
# English, so URL asks for English and a page loaded from CALC_HTML is switched with the EN button.
BASE_URL = os.environ.get('CALC_URL', 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')))
URL = BASE_URL + ('&' if '?' in BASE_URL else '?') + 'lang=en'
LOCAL_HTML = os.environ.get('CALC_HTML')
OUT = os.environ.get('SCAN_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scan-output')); os.makedirs(OUT, exist_ok=True)
problems = []
BROWSER = os.environ.get('UI_BROWSER', 'chromium')
assert BROWSER in ('chromium', 'webkit'), BROWSER

async def english(pg):
    await pg.wait_for_selector('html.ready')
    if await pg.evaluate("document.documentElement.lang") != 'en':
        await pg.click('#langSeg button[data-v="en"]')

def bad(msg):
    problems.append(msg); print('  PROBLEM:', msg)

async def new_page(b, vw=1280, scheme='light', *, height=900, load=True, open_steps=True, touch=False):
    ctx = await b.new_context(viewport={'width': vw, 'height': height}, color_scheme=scheme, accept_downloads=True,
                              **({'has_touch': True, 'is_mobile': True} if touch else {}))
    pg = await ctx.new_page()
    await pg.add_init_script("window.__printed=0;window.print=()=>{window.__printed++}")
    if open_steps:
        # Phones start with steps 2 and 3 folded; a user taps them open before using them.
        await pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>setTimeout(()=>document.querySelectorAll('details.card').forEach(d=>d.open=true),0))")
    await pg.route('**/fonts.googleapis.com/**', lambda r: r.abort())
    await pg.route('**/fonts.gstatic.com/**', lambda r: r.abort())
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'ERR_FAILED' not in m.text else None)
    if load:
        if LOCAL_HTML:
            await pg.set_content(Path(LOCAL_HTML).read_text(encoding='utf-8'), wait_until='domcontentloaded')
            await english(pg)
        else:
            await pg.goto(URL)
        await every_field(pg)
    return ctx, pg, errs

async def every_field(pg):
    # The scan exercises annual income, all three family groups, and 2025/26
    # so that step 4 shows, with the amount of provisional tax paid. first_use() covers the defaults.
    await pg.evaluate("""()=>{const c=s=>document.querySelector(s);
      c('#yearSelect').value='2025/26';c('#yearSelect').dispatchEvent(new Event('change',{bubbles:true}));
      for(const k of ['fk','fp','fo']){const b=c('.tg[data-on="'+k+'"]'); if(b.getAttribute('aria-pressed')!=='true') b.click();}
      c('#paidSeg [data-v="y"]').click();}""")

async def first_use(b):
    print('== First use: defaults a new visitor sees')
    ctx, pg, errs = await new_page(b, 390, height=844, load=False)
    try:
        # A visitor with no ?lang= link sees Traditional Chinese; the rest of this check reads the English labels.
        if LOCAL_HTML: await pg.set_content(Path(LOCAL_HTML).read_text(encoding='utf-8'), wait_until='domcontentloaded')
        else: await pg.goto(BASE_URL)
        await pg.wait_for_selector('html.ready')
        default = await pg.evaluate("({lang:document.documentElement.lang,title:document.title})")
        if default != {'lang': 'zh-HK', 'title': '香港薪俸稅傻瓜式計算器'}: bad(f'first use: default language {default}')
        await english(pg)
        seen = await pg.evaluate("""()=>({lang:document.documentElement.lang,
          year:document.querySelector('#yearSelect').value,
          yearly:!!document.getElementById('inc_y').offsetParent, monthly:!!document.getElementById('inc_m'),
          kids:!!document.querySelector('.step[data-k="a_kid"]').offsetParent, tax:document.getElementById('rBig').textContent})""")
        want = {'lang': 'en', 'year': '2026/27', 'yearly': True, 'monthly': False, 'kids': False, 'tax': 'HK$ 20,590'}
        for k, v in want.items():
            if seen[k] != v: bad(f'first use: {k} is {seen[k]!r}, expected {v!r}')
        assert await pg.is_visible('#rSample')
        assert await pg.locator('#incHelp, #inc_m, #inc_n, #inc_b').count() == 0
        assert await pg.locator('#mSeg button').all_text_contents() == ['Single', 'Married']
        assert await pg.evaluate("Math.abs(document.querySelector('#mSeg button:first-child').getBoundingClientRect().top-document.querySelector('#mSeg button:last-child').getBoundingClientRect().top)<1")
        # Editing a displayed amount must not leave a misplaced thousands separator.
        income = pg.locator('#inc_y')
        await income.click()
        await next_frame(pg)
        await income.press('Home')
        await pg.keyboard.insert_text('1')
        assert await income.input_value() == '1390000'
        assert await income.get_attribute('aria-invalid') != 'true'
        assert not await pg.is_visible('#rSample')
        await income.blur()
        assert await income.input_value() == '1,390,000'
        await income.focus()
        await income.press('End')
        await pg.keyboard.insert_text('0')
        await income.blur()
        assert await income.input_value() == '13,900,000'
        await income.fill('1,39,000')
        await income.blur()
        assert await income.get_attribute('aria-invalid') == 'true'
        await pg.click('#reset')
        await pg.click('#mSeg [data-v="married"]')
        await pg.fill('#inc_y_s', '25000*12')
        await pg.locator('#inc_y_s').blur()
        assert await pg.input_value('#inc_y') == ''
        assert await pg.text_content('#rBig') == 'HK$ 0'
        assert not await pg.is_visible('#rSample')
        await pg.click('#reset')
        assert await pg.is_visible('#rSample')
        await pg.fill('#inc_y', '30,000 5,000+0')
        await pg.locator('#inc_y').blur()
        assert await pg.get_attribute('#inc_y', 'aria-invalid') == 'true'
        assert await pg.is_disabled('#pdf')
        await pg.fill('#inc_y', '390005.50')
        assert await pg.text_content('#rBig') == 'HK$ 20,590'
        assert await pg.is_enabled('#pdf')
        await pg.fill('#inc_y', '-5')
        error_id = await pg.get_attribute('#inc_y', 'aria-describedby')
        assert await pg.is_visible('#' + error_id) and 'positive' in await pg.text_content('#' + error_id)
        await pg.fill('#inc_y', '250000'); await pg.locator('#inc_y').blur()
        if (await pg.text_content('#rBig')) != 'HK$ 3,550': bad('first use: yearly 250,000 should give HK$ 3,550')
        await pg.fill('#inc_y', '120000'); await pg.locator('#inc_y').blur()
        assert await pg.input_value('#d_mpf') == '6,000'
        await pg.click('#mSeg [data-v="married"]'); await pg.fill('#inc_y_s', '360000')
        await pg.locator('#inc_y_s').blur()
        assert await pg.input_value('#d_mpf_s') == '18,000'
        await pg.click('.tg[data-on="fk"]')
        if not await pg.is_visible('.step[data-k="a_kid"]'): bad('first use: ticking children should show the count')
        if errs: bad(f'first use: errors {set(errs)}')
    finally:
        await ctx.close()
    print('  defaults, annual income, compact marital buttons and family box checked')

async def set_val(pg, sel, v):
    await pg.fill(sel, v)

async def open_everything(pg):
    await pg.click('#mSeg button[data-v="married"]')
    for on in ['vhis', 'hli', 'rent', 'tvc', 'don', 'edu', 'exp', 'eld', 'ars']:
        await pg.click(f'.tg[data-on="{on}"]')
    await pg.click('#vhAdd'); await pg.click('#elAdd')
    await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    for q in await pg.query_selector_all('.q'):
        if await q.is_visible(): await q.click()

async def page_text_checks(pg, lg, tag):
    txt = await pg.evaluate("document.body.innerText")
    for w in ['NaN', 'undefined', 'Infinity', 'null', '[object']:
        if w in txt: bad(f'{tag}: "{w}" shown on page')
    if lg == 'en':
        han = re.findall(r'[一-鿿]+', txt)
        allowed = {'繁', '简', '粵', '語', '简体', '繁體粵語', '粵語', '简体中文'}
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

async def folded_steps(b):
    for vw, want in ((390, False), (1280, True)):
        ctx, pg, errs = await new_page(b, vw, load=False, open_steps=False)
        if LOCAL_HTML: await pg.set_content(Path(LOCAL_HTML).read_text(encoding='utf-8'), wait_until='domcontentloaded'); await english(pg)
        else: await pg.goto(URL)
        # Start-up sets the folded state before the first render, so a filled result means it has run.
        await pg.wait_for_function("document.getElementById('rBig').textContent.trim() !== 'HK$ 0'")
        got = await pg.evaluate("[document.getElementById('c2').open, document.getElementById('c3').open]")
        if got != [want, want]: bad(f'steps 2/3 open state at {vw}px: {got}, expected {want}')
        await ctx.close()

async def next_frame(pg):
    # Handlers update the page synchronously; two animation frames make sure the new layout has been computed.
    await pg.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

async def hidden_respected(b):
    # An element with the hidden attribute must not be displayed (a layout rule such as .row{display:grid} must not win).
    for vw in (390, 1280):
        ctx, pg, errs = await new_page(b, vw)
        for setup in ("", "document.querySelector('#mSeg [data-v=married]').click()",
                      "document.querySelectorAll('.tg[aria-pressed=false]').forEach(b=>b.click());document.querySelectorAll('details').forEach(d=>d.open=true)"):
            if setup: await pg.evaluate("()=>{" + setup + "}")
            await next_frame(pg)
            shown = await pg.evaluate("[...document.querySelectorAll('[hidden]')].filter(e=>getComputedStyle(e).display!=='none').map(e=>e.id||e.className).slice(0,8)")
            if shown: bad(f'hidden but displayed at {vw}px: {shown}')
        await ctx.close()

async def page_canvas(b):
    # Native Safari controls its own chrome. Verify the canvas it samples and the page below.
    for width in (393, 1050, 1051, 1440, 2048):
        for scheme in ('light', 'dark'):
            await check_canvas(b, width, scheme)

async def check_canvas(b, width, scheme):
    ctx, pg, errs = await new_page(b, width, scheme, height=852)
    try:
        await next_frame(pg)
        colors = await pg.evaluate("""() => ['html','body','header.top','main','.ref','.foot','.card']
            .map(sel=>getComputedStyle(document.querySelector(sel)).backgroundColor)""")
        root, body, header, main, ref, foot, card = colors
        assert root == body == header and header != main, colors
        assert main == ref == foot == card, colors
        surface = await pg.locator('.form-surface').evaluate("""el => {
            const r = el.getBoundingClientRect();
            return [r.left, r.right - document.documentElement.clientWidth, getComputedStyle(el).backgroundColor];
        }""")
        assert surface == [0, 0, card], (width, scheme, surface)
        assert await pg.locator('main').evaluate("el => el.offsetWidth <= 1240")
        await pg.evaluate('window.scrollTo(0, window.innerHeight)')
        await next_frame(pg)
        assert await pg.evaluate("document.querySelector('header.top').getBoundingClientRect().bottom <= 0")
        assert not errs, errs
    finally:
        await ctx.close()

async def mobile_breakdown(b):
    ctx, pg, errs = await new_page(b, 375, height=667, load=False)
    try:
        if LOCAL_HTML: await pg.set_content(Path(LOCAL_HTML).read_text(encoding='utf-8'), wait_until='domcontentloaded'); await english(pg)
        else: await pg.goto(URL)
        await pg.wait_for_selector('#mbar:not(.away)')
        assert await pg.is_visible('#mSample')
        assert await pg.locator('.foot #asOf').count() == 1
        assert (await pg.locator('#mbar').bounding_box())['height'] < 60
        await pg.click('#det > summary')
        await pg.locator('#rTab').evaluate("el=>el.scrollIntoView({block:'start'})")
        await pg.wait_for_selector('#mbar.away', state='attached')
        assert await pg.locator('#rTab .stage').count() == 3
        assert await pg.text_content('#rTab .final td:last-child') == '20,590'
        assert not await pg.is_visible('#rTab .bands table')
        await pg.click('#rTab .bands summary')
        assert await pg.is_visible('#rTab .bands table')
        assert await pg.locator('#rTab .bands tr').count() == 5
        await pg.fill('#inc_y', '400000')
        assert await pg.is_visible('#rTab .bands table')
        assert await pg.text_content('#rTab .final td:last-child') == '22,290'
        assert not await pg.is_visible('#mSample')
        await pg.click('#mSeg [data-v="married"]')
        await pg.fill('#inc_y_s', '400000')
        assert await pg.locator('#rTab .final').count() == 3
        assert await pg.locator('#rTab .bands').count() == 2
        assert not errs, errs
    finally:
        await ctx.close()

async def motion_preferences(b):
    ctx, pg, errs = await new_page(b, 393, load=False)
    try:
        if LOCAL_HTML: await pg.set_content(Path(LOCAL_HTML).read_text(encoding='utf-8'), wait_until='domcontentloaded'); await english(pg)
        else: await pg.goto(URL)
        for motion in ('no-preference', 'reduce'):
            await pg.emulate_media(reduced_motion=motion)
            await pg.evaluate("document.querySelector('#det').open = true")
            await next_frame(pg)
            enabled = motion == 'no-preference'
            assert await pg.locator('#rTab').evaluate("el => getComputedStyle(el).animationName") == ('showDetail' if enabled else 'none')
            assert await pg.locator('#rBar i').first.evaluate("el => parseFloat(getComputedStyle(el).transitionDuration) > 0") == enabled
            # Width transitions require persistent bars. The displayed tax must still update synchronously.
            result = await pg.evaluate("""() => {
                const first = document.querySelector('#rBar i'), income = document.querySelector('#inc_y');
                income.value = '400000';
                income.dispatchEvent(new Event('input', {bubbles: true}));
                return [first === document.querySelector('#rBar i'), document.querySelector('#rBig').textContent];
            }""")
            assert result == [True, 'HK$ 22,290'], result
            await pg.evaluate("document.querySelector('#det').open = false")
            await pg.fill('#inc_y', '390000')
        assert not errs, errs
    finally:
        await ctx.close()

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
                if any(x > 0 for x in sc): print(f'  {tag}: reference table has its own horizontal scroll {sc}')
                tips = await pg.evaluate("[...document.querySelectorAll('.tip')].filter(t=>t.closest('.body,.card')&&t.offsetParent).map(t=>t.innerText.trim().length)")
                if any(n < 20 for n in tips): bad(f'{tag}: a ? tip is empty')
                hidden_tips = await pg.evaluate("[...document.querySelectorAll('.q')].filter(q=>q.offsetParent&&q.getAttribute('aria-expanded')!=='true').length")
                if hidden_tips: bad(f'{tag}: {hidden_tips} ? buttons did not open')
                # A long translated heading must not push the status/chevron below the heading.
                step_headers = await pg.evaluate("""() => [...document.querySelectorAll('.card>summary,.card>.chead')].flatMap(h => {
                    const title=h.querySelector('.sh'), status=h.querySelector('.st');
                    if(!title || !status || !h.offsetParent || !status.getClientRects().length) return [];
                    const a=title.getBoundingClientRect(), b=status.getBoundingClientRect(), c=h.getBoundingClientRect();
                    return (a.right>b.left+1 || Math.abs((a.top+a.bottom-b.top-b.bottom)/2)>2 || b.right>c.right+1)
                        ? [h.closest('.card').id] : [];
                })""")
                if step_headers: bad(f'{tag}: step title/status wrap or overlap: {step_headers}')
                # Keep the toolbar stable when switching between languages at the same width.
                # Measure relative to the header, not the viewport: opening tips
                # scrolls the page and clicking the toolbar scrolls it back.
                toolbar = "(()=>{const h=document.querySelector('header.top').getBoundingClientRect();return ['#langSeg','#themeBtn','#yearSelect'].map(q=>{const r=document.querySelector(q).getBoundingClientRect();return [r.x-h.x,r.y-h.y,r.width,r.height]})})()"
                # The label must not collapse into one character per line.
                marital = await pg.evaluate("""() => {
                    const label=document.querySelector('.row.marital > .lb');
                    const text=label.querySelector('span');
                    const r=document.createRange();r.selectNodeContents(text);
                    return {lines:r.getClientRects().length,width:label.clientWidth,scroll:label.scrollWidth};
                }""")
                if marital['lines'] != 1 or marital['scroll'] > marital['width'] + 1:
                    bad(f'{tag}: marital label wraps or overflows: {marital}')
                original = await pg.evaluate(toolbar)
                for other in ['en', 'hans', 'yue']:
                    await pg.click(f'#langSeg [data-v="{other}"]')
                    moved = await pg.evaluate(toolbar)
                    if any(abs(x-y)>1 for before,after in zip(original,moved) for x,y in zip(before,after)):
                        bad(f'{tag}: header controls shifted after switching to {other}: {original} -> {moved}')
                    if await pg.input_value('#yearSelect') != '2025/26':
                        bad(f'{tag}: selected assessment year changed during language switch')
                await pg.click(f'#langSeg [data-v="{lg}"]')
                await page_text_checks(pg, lg, tag)
                if errs: bad(f'{tag}: errors {set(errs)}')
                if vw in (390, 1280) and lg == 'yue' or (vw == 390 and scheme == 'dark'):
                    await pg.screenshot(path=f'{OUT}/layout_{lg}_{scheme}_{vw}.png', full_page=True)
                print(f'  {tag}: overflow {ov}, tips {len(tips)}')
                await ctx.close()

BILL_SIZES = [(360, 740), (393, 852), (768, 1024), (1051, 800), (1440, 900), (1280, 600)]

async def bill_window(b):
    # The tax-bill window opened from the result card, on both tabs, at phone, tablet, laptop and short screens; the check tab
    # again for a couple who both earn, with a box for each spouse.
    # It must fit the screen, keep its header and footer buttons in view, scroll its own body when the content
    # is taller than the screen, and sit at the bottom as a sheet under 600px wide.
    print('== Tax bill window: 2 tabs, and the check tab for a couple, x 3 languages x light/dark x 6 sizes')
    scrolled = 0
    measure = """() => {
      const d=document.getElementById('billDemo'), body=d.querySelector('.bdBody'), r=d.getBoundingClientRect(),
            W=document.documentElement.clientWidth, H=window.innerHeight, cs=getComputedStyle(d);
      const inView=q=>{const e=document.querySelector(q),x=e&&e.getBoundingClientRect();
        return !!x&&x.width>0&&x.left>=r.left-1&&x.right<=r.right+1&&x.top>=-1&&x.bottom<=H+1};
      const wide=[...d.querySelectorAll('*')].filter(e=>{if(!e.getClientRects().length)return false;
        const x=e.getBoundingClientRect();return x.right>r.right+1||x.left<r.left-1}).slice(0,5).map(e=>e.tagName+'#'+e.id);
      const foot=d.querySelector('footer'), head=d.querySelector('header');
      return {left:r.left,right:r.right,top:r.top,bottom:r.bottom,width:r.width,W,H,
        page:document.documentElement.scrollWidth-document.documentElement.clientWidth,
        sideways:Math.max(d.scrollWidth-d.clientWidth,body.scrollWidth-body.clientWidth,foot.scrollWidth-foot.clientWidth,head.scrollWidth-head.clientWidth),
        // Which part is too wide, and what in it reaches past the content edges given by Reset and Done.
        over:(()=>{const L=document.getElementById('bdReset').getBoundingClientRect().left,Rt=document.getElementById('bdDone').getBoundingClientRect().right;
          return [['window',d],['body',body],['footer',foot],['header',head]].filter(([,c])=>c.scrollWidth>c.clientWidth).map(([n,c])=>n+' '+c.scrollWidth+'/'+c.clientWidth)
            .concat([...d.querySelectorAll('*')].filter(e=>{if(!e.getClientRects().length)return false;const x=e.getBoundingClientRect();return x.width>0&&(x.right>Rt+1||x.left<L-1)})
            .slice(0,6).map(e=>(e.id||e.tagName)+' '+e.getBoundingClientRect().left.toFixed(0)+'..'+e.getBoundingClientRect().right.toFixed(0)+' of '+L.toFixed(0)+'..'+Rt.toFixed(0)))
            .concat([...body.querySelectorAll('*')].filter(e=>e.getClientRects().length&&e.scrollWidth>e.clientWidth+1&&e.clientWidth>0)
            .slice(0,6).map(e=>'overflows itself: '+(e.id||e.tagName+'.'+e.className)+' '+e.scrollWidth+'/'+e.clientWidth+' "'+e.textContent.slice(0,40)+'"'))})(),
        wide, outerScroll:d.scrollHeight-d.clientHeight,
        // The PDF button belongs to the estimate tab and is hidden on the check tab.
        buttons:['#bdClose','#bdReset','#bdPdf','#bdDone'].filter(q=>!(q==='#bdPdf'&&document.getElementById('bdPdf').hidden)&&!inView(q)),
        tall:body.scrollHeight>body.clientHeight+1, overflowY:getComputedStyle(body).overflowY,
        bottomRadius:parseFloat(cs.borderBottomLeftRadius), bg:cs.backgroundColor, title:getComputedStyle(document.getElementById('bdTitle')).color,
        pageBg:(()=>{const x=document.createElement('div');x.style.background='var(--bg)';document.body.append(x);
          const c=getComputedStyle(x).backgroundColor;x.remove();return c})(), pageInk:getComputedStyle(document.body).color,
        // Download PDF is centred on the window (when shown).
        pdfOff:(()=>{const b=document.getElementById('bdPdf');if(b.hidden)return 0;const x=b.getBoundingClientRect();return Math.abs((x.left+x.right)/2-(r.left+r.right)/2)})(),
        // A picked tab or answer keeps the page's dark text on a pale fill, so the navy total is the one strong colour.
        picked:[...d.querySelectorAll('.seg button[aria-pressed=true]')].filter(b=>b.getClientRects().length&&getComputedStyle(b).color!==getComputedStyle(document.body).color).map(b=>b.textContent.trim()),
        // Amount boxes match the main page: HK$ inside the box, no hint text.
        boxes:[...d.querySelectorAll('input')].filter(i=>i.placeholder||i.closest('.money')?.firstElementChild?.textContent!=='HK$').map(i=>i.id)};
    }"""
    # One left and one right edge for the whole window: every block in the body, the title and Close in the header,
    # and Reset and Done in the footer line up within 1px, with or without a scrollbar; figures end on that right edge;
    # the tabs and the three answers are cells of equal width.
    edges = """() => {
      const d=document.getElementById('billDemo'), R=e=>e.getBoundingClientRect(), near=(a,b)=>Math.abs(a-b)<=1,
            vis=e=>!!e&&e.getClientRects().length>0&&R(e).width>0, id=e=>e.id||e.tagName.toLowerCase()+(e.className?'.'+e.className:'');
      const L=R(document.getElementById('bdReset')).left, Rt=R(document.getElementById('bdDone')).right, bad=[];
      if(!near(R(document.getElementById('bdTitle')).left,L))bad.push('title starts at '+R(document.getElementById('bdTitle')).left.toFixed(1));
      if(!near(R(document.getElementById('bdClose')).right,Rt))bad.push('Close ends at '+R(document.getElementById('bdClose')).right.toFixed(1));
      for(const e of d.querySelectorAll('.bdBody>*,#bdBirth>*,#bdEst>*,#bdChk>*,#bdInputs>label,#bdPaidRow .money,#bdTotal>*,#nbOut>*'))
        if(vis(e)){const x=R(e);if(!near(x.left,L)||!near(x.right,Rt))bad.push(id(e)+' '+x.left.toFixed(1)+'..'+x.right.toFixed(1))}
      for(const e of d.querySelectorAll('#bdSalary,#bdTotal div>:last-child,#bdRows div>:last-child'))
        if(vis(e)&&(!near(R(e).right,Rt)||e.scrollWidth>e.clientWidth+1))bad.push('figure '+(e.id||e.textContent)+' ends at '+R(e).right.toFixed(1)+', text '+e.scrollWidth+'/'+e.clientWidth);
      for(const g of ['bdTabs','bdChoices','bdBirthA']){const el=document.getElementById(g);if(!vis(el))continue;
        const w=[...el.children].map(c=>R(c).width);if(Math.max(...w)-Math.min(...w)>1)bad.push(g+' cells '+w.map(x=>x.toFixed(1)).join('/'))}
      // A couple's two boxes: side by side on one line, equally wide, each figure shown in full.
      for(const g of d.querySelectorAll('.nbTwo')){const c=[...g.querySelectorAll('.money')].filter(vis).map(R);if(c.length<2)continue;
        if(!near(c[0].width,c[1].width)||!near(c[0].top,c[1].top)||c[1].left-c[0].right<6)bad.push('two boxes '+c.map(x=>x.left.toFixed(1)+'..'+x.right.toFixed(1)+' at '+x.top.toFixed(1)).join(' and '))}
      for(const e of d.querySelectorAll('#bdChk input'))if(vis(e)&&e.scrollWidth>e.clientWidth+1)bad.push(e.id+' cuts its figure '+e.scrollWidth+'/'+e.clientWidth);
      return {L,R:Rt,bad:bad.slice(0,8)};
    }"""
    async def lined_up(pg, t):
        e = await pg.evaluate(edges)
        if e['bad']: bad(f"{t}: not on the window's edges {e['L']:.1f}..{e['R']:.1f}: {e['bad']}")
    reach_end = """() => {
      const body=document.querySelector('#billDemo .bdBody'); body.scrollTop=body.scrollHeight;
      const r=body.getBoundingClientRect(), kids=[...body.querySelectorAll('*')].filter(e=>e.getClientRects().length);
      const last=Math.max(...kids.map(e=>e.getBoundingClientRect().bottom));
      return {moved:body.scrollTop>0,last,bottom:r.bottom};
    }"""
    for lg in ['yue', 'hans', 'en']:
        for scheme in ['light', 'dark']:
            for vw, vh in BILL_SIZES:
                ctx, pg, errs = await new_page(b, vw, scheme, height=vh)
                tag = f'bill window {lg}/{scheme}/{vw}x{vh}'
                try:
                    await pg.click(f'#langSeg [data-v="{lg}"]')
                    await pg.evaluate("()=>{const y=document.querySelector('#yearSelect');y.value='2026/27';y.dispatchEvent(new Event('change',{bubbles:true}))}")
                    # With a newborn entered, the window also asks which year the baby was born in, above both tabs' content.
                    await pg.evaluate("()=>{for(const k of ['a_kid','a_new'])document.querySelector(`.step[data-k=\"${k}\"] [data-d=\"1\"]`).click()}")
                    await pg.click('#goFinal')
                    await pg.wait_for_selector('#billDemo[open]')
                    if not await pg.is_visible('#bdBirthQ') or await pg.is_visible('#bdTotal b'): bad(f'{tag}: birth question missing, or a total shown before it is answered')
                    await lined_up(pg, f'{tag}/birth question')
                    await pg.click('#bdBirthA [data-late="0"]')
                    for tab in ['est', 'chk', 'couple']:
                        if tab == 'couple':
                            await pg.click('#bdDone')
                            await pg.click('#mSeg [data-v="married"]')
                            await set_val(pg, '#inc_y', '1234567')
                            await set_val(pg, '#inc_y_s', '1234567')
                            await pg.click('#goFinal')
                        await pg.click(f'#bdTabs [data-tab="{"est" if tab == "est" else "chk"}"]')
                        if tab == 'est':
                            for c in ['u', 'n', 'y']:
                                await pg.click(f'#bdChoices [data-paid="{c}"]')
                                await lined_up(pg, f'{tag}/{tab}/{c}')
                            # The tallest estimate: income fields open, an amount of provisional tax paid, details open.
                            await pg.click('#bdEdit')
                            await pg.click('#bdChoices [data-paid="y"]')
                            await pg.fill('#bdPaid', '3000')
                            await pg.evaluate("()=>{document.getElementById('bdDetails').open=true}")
                            if not await pg.is_visible('#bdTotal b'): bad(f'{tag}/{tab}: no total shown')
                        else:
                            await lined_up(pg, f'{tag}/{tab}/empty')
                            pair = await pg.locator('#nbFin_s, #nbProv_s').filter(visible=True).count()
                            if pair != (2 if tab == 'couple' else 0): bad(f'{tag}/{tab}: {pair} boxes for a spouse')
                            await pg.fill('#nbFin', '36,789')
                            await pg.fill('#nbProv', '37579')
                            if tab == 'couple':
                                await lined_up(pg, f'{tag}/{tab}/one box filled')
                                await pg.fill('#nbFin_s', '1,234,567')
                                await pg.fill('#nbProv_s', '1234567')
                            if not (await pg.inner_text('#nbOut')).strip(): bad(f'{tag}/{tab}: notice check shows nothing')
                        await pg.evaluate("()=>{document.querySelector('#billDemo .bdBody').scrollTop=0}")
                        m = await pg.evaluate(measure)
                        t = f'{tag}/{tab}'
                        await lined_up(pg, t)
                        if m['left'] < -1 or m['right'] > m['W'] + 1 or m['top'] < -1 or m['bottom'] > m['H'] + 1:
                            bad(f"{t}: window leaves the screen {m['left']:.0f},{m['top']:.0f}-{m['right']:.0f},{m['bottom']:.0f} on {m['W']}x{m['H']}")
                        if m['page'] > 0 or m['sideways'] > 0 or m['wide']:
                            bad(f"{t}: sideways overflow page {m['page']}, window {m['sideways']}, elements {m['wide']}, inside {m['over']}")
                        if m['buttons']: bad(f"{t}: buttons not fully in view {m['buttons']}")
                        if m['pdfOff'] > 1.5: bad(f"{t}: Download PDF is {m['pdfOff']:.1f}px off the window's centre")
                        if m['picked']: bad(f"{t}: picked buttons filled dark like the total {m['picked']}")
                        if m['boxes']: bad(f"{t}: amount boxes unlike the main page {m['boxes']}")
                        if m['outerScroll'] > 1: bad(f"{t}: the whole window scrolls by {m['outerScroll']}px, so the header or footer can leave view")
                        if m['overflowY'] not in ('auto', 'scroll'): bad(f"{t}: body cannot scroll ({m['overflowY']})")
                        if m['tall']:
                            end = await pg.evaluate(reach_end)
                            if not end['moved'] or end['last'] > end['bottom'] + 1: bad(f'{t}: cannot scroll to the end of the window {end}')
                            scrolled += 1
                        if m['W'] <= 600:
                            if abs(m['bottom'] - m['H']) > 1 or abs(m['width'] - m['W']) > 1 or m['bottomRadius'] > 0:
                                bad(f"{t}: not a bottom sheet under 600px wide: {m['width']:.0f} wide, bottom {m['bottom']:.0f} of {m['H']}, radius {m['bottomRadius']}")
                        elif abs(m['left'] - (m['W'] - m['right'])) > 1 or m['width'] > 501:
                            bad(f"{t}: window not centred or wider than 500px: {m['left']:.0f}..{m['right']:.0f} of {m['W']}")
                        # The window uses the page's own colours, so it follows the light and dark themes.
                        if m['bg'] != m['pageBg'] or m['title'] != m['pageInk']:
                            bad(f"{t}: window colours {m['bg']} / title {m['title']}, page {m['pageBg']} / {m['pageInk']}")
                        if lg == 'yue' and (scheme == 'light' or vw == 393) or (lg == 'en' and scheme == 'light' and vw == 360):
                            await pg.evaluate("()=>{document.querySelector('#billDemo .bdBody').scrollTop=0}")
                            await pg.screenshot(path=f'{OUT}/bill_{lg}_{scheme}_{vw}x{vh}_{tab}.png')
                    await pg.click('#bdDone')
                    if await pg.evaluate("document.getElementById('billDemo').open"): bad(f'{tag}: Done did not close the window')
                    if errs: bad(f'{tag}: errors {set(errs)}')
                finally:
                    await ctx.close()
    if not scrolled: bad('bill window: no size made the window body scroll, so scrolling was never tested')
    print(f'  checked {3 * 2 * len(BILL_SIZES) * 3} views; the body scrolled in {scrolled}')

async def controls(b):
    print('== Every control once (yue, 390)')
    ctx, pg, errs = await new_page(b, 390)
    for v in ['2026/27', '2025/26']: await pg.select_option('#yearSelect',v)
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
    cases = [('#inc_y', '', True), ('#inc_y', '0', True), ('#inc_y', '９９，０００', True), ('#inc_y', ' 1,234.5 ', True),
             ('#inc_y', 'HK$ 30,000', True), ('#inc_y', '-5', False), ('#inc_y', '1e6', False), ('#inc_y', '1.2.3', False),
             ('#inc_y', 'abc', False), ('#inc_y', '999999999999', True), ('#inc_y', '0.4', True), ('#inc_y', '360000', True)]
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
    # huge income: standard-rate two-tier label
    await set_val(pg, '#inc_y', '80000000')
    await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    txt = await pg.evaluate("document.body.innerText")
    print('  80M income ->', (await big()).strip())
    if '16%' not in txt: bad('edge: 16% tier not explained for 80M income')
    if errs: bad(f'edge: errors {set(errs)}')
    await ctx.close()

SCEN = {
    'single':  [('#inc_y', '460000')],
    'refund':  [('#inc_y', '240000'), ('#c_paid', '30000')],
    'ultra':   [('#inc_y', '8000000')],
    'couple':  [('click', '#mSeg button[data-v="married"]'), ('#inc_y', '720000'), ('#inc_y_s', '144000'),
                ('click', '.tg[data-on="rent"]'), ('#d_rent', '90000'), ('click', '.tg[data-on="hli"]'), ('#d_hli', '120000'),
                ('click', '#rWhoSeg [data-v="b"]'), ('#h_m', '4')],
}

async def run_scen(pg, steps):
    for a, v in steps:
        if a == 'click': await pg.click(v)
        else: await set_val(pg, a, v)

async def exports(b):
    print('== Exports (native browser PDF + CSV)')
    for lg in ['yue', 'hans', 'en']:
        for name, steps in SCEN.items():
            ctx, pg, errs = await new_page(b, 1280)
            await pg.click(f'#langSeg [data-v="{lg}"]')
            await run_scen(pg, steps)
            await pg.wait_for_selector('#pdf:not(.hide)')
            async with pg.expect_download(timeout=20000) as p_dl:
                await pg.click('#pdf')
            pdf_dl = await p_dl.value
            pdf = f'{OUT}/{lg}_{name}.pdf'
            await pdf_dl.save_as(pdf)
            async with pg.expect_download(timeout=10000) as c_dl:
                await pg.click('#csv')
            csv_dl = await c_dl.value
            csv_path = f'{OUT}/{lg}_{name}.csv'
            await csv_dl.save_as(csv_path)
            with open(csv_path, encoding='utf-8-sig') as f:
                csv = f.read()
            pages = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', pdf]).decode()).group(1))
            if pages != 1: bad(f'pdf {lg}/{name}: {pages} pages')
            for w in ['NaN', 'undefined', 'Infinity']:
                if w in csv: bad(f'csv {lg}/{name}: {w}')
            big = (await pg.text_content('#rBig')).strip()
            if name == 'refund' and not re.search(r'-\d', csv): bad(f'csv {lg}/refund: no negative balance shown')
            if errs: bad(f'export {lg}/{name}: errors {set(errs)}')
            print(f'  {lg}/{name}: tax {big}, PDF {pages} page(s) {os.path.getsize(pdf)//1024} KB, CSV {len(csv.splitlines())} lines, files {pdf_dl.suggested_filename}, {csv_dl.suggested_filename}')
            if name == 'couple' and BROWSER != 'chromium':
                print(f'  {lg}: browser print-to-PDF check skipped (page.pdf needs Chromium)')
            elif name == 'couple':
                # The old standalone export repeated this exact scenario in the same mode.
                # Reuse its page for the three browser-print checks instead.
                await pg.emulate_media(media='print')
                print_path = f'{OUT}/print_{lg}.pdf'
                # Capture the generated print DOM during beforeprint, before afterprint clears private data.
                await pg.evaluate("""() => {window.addEventListener('beforeprint', () => {
                  const p=document.getElementById('printArea');
                  window.__printSnapshot=[p.textContent.length,p.querySelectorAll('table tr').length];
                },{once:true})}""")
                await pg.pdf(path=print_path, format='A4')
                pages = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', print_path]).decode()).group(1))
                filled, printed = await pg.evaluate("window.__printSnapshot || [0,0]")
                assert await pg.evaluate("document.getElementById('printArea').textContent.length === 0"), "Print data must be cleared after printing"
                printed_text = subprocess.check_output(['pdftotext', print_path, '-']).decode('utf-8')
                assert re.search(r'\d[\d,]{2,}', printed_text), "Generated print PDF must contain numeric data"
                if printed == 0 or filled < 200 or pages < 1: bad(f'print {lg}: print sheet empty')
                if errs: bad(f'print {lg}: errors {set(errs)}')
                print(f'  {lg}: print rows {printed}, {pages} page(s)')
            await ctx.close()

async def bill_exports(b):
    # The bill in the exported files follows the final year's income while a forecast is being edited, and the
    # newborn's birth year chosen in the tax-bill window.
    print('== Tax bill in the exports: forecast editing and a newborn')
    ctx, pg, errs = await new_page(b, 1280)
    pg.set_default_timeout(10000)
    async def csv():
        async with pg.expect_download(timeout=10000) as d: await pg.click('#csv')
        path = f'{OUT}/bill_check.csv'
        await (await d.value).save_as(path)
        with open(path, encoding='utf-8-sig') as f: return f.read().replace(',', '')
    async def pdf(button):
        async with pg.expect_download(timeout=20000) as d: await pg.click(button)
        path = f'{OUT}/bill_check.pdf'
        await (await d.value).save_as(path)
        n = int(re.search(r'Pages:\s+(\d+)', subprocess.check_output(['pdfinfo', path]).decode()).group(1))
        if n != 1: bad(f'bill exports: {button} gives {n} pages')
    year = "y=>{const e=document.querySelector('#yearSelect');e.value=y;e.dispatchEvent(new Event('change',{bubbles:true}))}"
    step = "k=>document.querySelector(`.step[data-k=\"${k}\"] [data-d=\"1\"]`).click()"
    try:
        await pg.evaluate(year, '2025/26')
        # every_field() answers Yes to provisional tax paid without an amount, and the window would ask for it.
        await pg.click('#paidSeg [data-v="u"]')
        await pg.fill('#inc_y', '600000')
        await pg.click('#forecastMore summary')
        await pg.click('#forecastEdit')
        await pg.fill('#inc_y', '300000')
        await pg.locator('#inc_y').blur()
        if '111790' not in await csv(): bad('bill exports: forecast editing, CSV without the 2025/26-based total 111790')
        await pdf('#pdf')
        await pg.click('#goFinal')
        await pdf('#bdPdf')
        await pg.click('#bdDone')
        await pg.click('#reset')
        await pg.evaluate(year, '2026/27')
        await pg.click('#mSeg button[data-v="married"]')
        await pg.fill('#inc_y', '900000')
        await pg.fill('#inc_y_s', '0')
        await pg.locator('#inc_y_s').blur()
        await pg.evaluate(step, 'a_kid')
        await pg.evaluate(step, 'a_new')
        for late, total in ((None, None), (0, '74900'), (1, '166700')):
            if late is not None:
                await pg.click('#goFinal')
                await pg.click(f'#bdBirthA [data-late="{late}"]')
                await pdf('#bdPdf')
                await pg.click('#bdDone')
            out = await csv()
            shown = [x for x in ('74900', '166700') if x in out]
            if shown != ([total] if total else []): bad(f'bill exports: newborn answer {late}: CSV shows {shown}, expected {total}')
        if errs: bad(f'bill exports: errors {set(errs)}')
    finally:
        await ctx.close()

async def add_to_desktop(b):
    # The footer's "Add to desktop" sits beside Share in the same style, at every width and language, and the manifest
    # lets Chromium offer its install prompt.
    print('== Add to desktop: beside Share, steps, install prompt')
    root = Path(__file__).resolve().parents[1]
    html = Path(LOCAL_HTML or root / 'index.html').read_text(encoding='utf-8')
    headers = site_headers()
    headers['Content-Security-Policy'] = csp_hash.SOURCE.sub(f"script-src '{csp_hash.script_hash(html)}'", headers['Content-Security-Policy'])
    manifest = {'text': (root / 'manifest.webmanifest').read_text(encoding='utf-8')}
    origin = 'https://hksalarytax.pages.dev/'
    async def serve(route):
        name = route.request.url.split('?')[0][len(origin):]
        if name == 'manifest.webmanifest':
            await route.fulfill(status=200, headers=dict(headers, **{'Content-Type': 'application/manifest+json'}), body=manifest['text'])
        elif name.endswith('.png'):
            await route.fulfill(status=200, headers=dict(headers, **{'Content-Type': 'image/png'}), body=(root / name).read_bytes())
        else:
            await route.fulfill(status=200, headers=dict(headers, **{'Content-Type': 'text/html; charset=utf-8'}), body=html)
    for lg in ['yue', 'hans', 'en']:
        for scheme in ['light', 'dark']:
            for vw in [320, 360, 393, 768, 1280]:
                ctx, pg, errs = await new_page(b, vw, scheme, load=False)
                try:
                    await ctx.route(origin + '**', serve)
                    await pg.goto(origin + '?lang=' + lg)
                    # The wallet before the title: on the page's left edge, centred on the title's first line, decorative,
                    # and the header no taller than without it.
                    h = await pg.evaluate("""()=>{const v=document.querySelector('.brand svg'),t=document.querySelector('.brand h1'),r=document.createRange();r.selectNodeContents(t);
                      const l=r.getClientRects()[0],x=v.getBoundingClientRect(),top=document.querySelector('.top'),tall=top.offsetHeight;
                      const m={left:x.left-document.querySelector('.ctl').getBoundingClientRect().left,off:(x.top+x.bottom)/2-(l.top+l.bottom)/2,gap:l.left-x.right,h:x.height,font:parseFloat(getComputedStyle(t).fontSize),
                        lines:new Set([...r.getClientRects()].map(q=>Math.round(q.top))).size,hidden:v.getAttribute('aria-hidden')};
                      v.style.display='none';m.taller=tall-top.offsetHeight;v.style.display='';return m}""")
                    if abs(h['left']) > 1 or abs(h['off']) > 2 or not 4 < h['gap'] < 16 or not .8 < h['h'] / h['font'] < 1.1 or h['hidden'] != 'true' or h['taller'] != 0 or (lg != 'en' and h['lines'] != 1):
                        bad(f'title icon {lg}/{scheme}/{vw}: {h}')
                    if vw in (393, 1280): await pg.screenshot(path=f'{OUT}/head_{lg}_{scheme}_{vw}.png')
                    await pg.locator('#addToDesktop').scroll_into_view_if_needed()
                    # Buttons fade their colours for 140 ms. Share is there from the first paint and may still be fading in,
                    # while the other starts hidden and does not fade, so compare them once both have settled.
                    m = await pg.evaluate("""async()=>{const q=i=>document.getElementById(i),a=q('shareCalculator'),b=q('addToDesktop');
                      await Promise.all([a,b].flatMap(e=>e.getAnimations()).map(t=>t.finished.catch(()=>0)));
                      const x=a.getBoundingClientRect(),y=b.getBoundingClientRect(),
                      st=e=>{const c=getComputedStyle(e);return [c.fontSize,c.color,c.backgroundColor,c.borderColor,c.borderRadius,c.paddingLeft].join('|')};
                      return {row:Math.abs(x.top-y.top)<1,tall:Math.abs(x.height-y.height)<1,gap:y.left-x.right,right:y.right,same:st(a)===st(b),styles:st(a)===st(b)?'':[st(a),st(b)],lines:y.height}}""")
                    tag = f'add to desktop {lg}/{scheme}/{vw}'
                    if not (m['row'] and m['tall'] and m['same'] and 0 < m['gap'] < 24 and m['right'] <= vw): bad(f'{tag}: not beside Share in the same style {m}')
                    await pg.click('#addToDesktop')
                    if not (await pg.inner_text('#shareStatus')).strip(): bad(f'{tag}: a press shows nothing')
                    if await pg.evaluate('document.documentElement.scrollWidth>document.documentElement.clientWidth'): bad(f'{tag}: the page scrolls sideways')
                    if vw in (393, 1280): await pg.screenshot(path=f'{OUT}/add_{lg}_{scheme}_{vw}.png')
                    await pg.click('#addToDesktop')
                    if (await pg.inner_text('#shareStatus')).strip(): bad(f'{tag}: a second press leaves the steps on screen')
                    if errs: bad(f'{tag}: errors {set(errs)}')
                finally:
                    await ctx.close()
    if BROWSER == 'chromium':
        # What Chromium itself says about installing the site; the same manifest without display_override must be refused,
        # or the browser build cannot judge it. A test window is private, which it reports as a reason of its own.
        async def reasons():
            ctx, pg, errs = await new_page(b, 1280, load=False)
            try:
                await ctx.route(origin + '**', serve)
                await pg.goto(origin)
                await pg.wait_for_function("!!document.querySelector('link[rel=manifest]')")
                cdp = await ctx.new_cdp_session(pg)
                await cdp.send('Page.enable')
                got = await cdp.send('Page.getInstallabilityErrors')
                return sorted(e['errorId'] for e in got.get('installabilityErrors', []) if e['errorId'] != 'in-incognito')
            finally:
                await ctx.close()
        try:
            now = await reasons()
            manifest['text'] = re.sub(r'  "display_override".*\n', '', manifest['text'])
            without = await reasons()
            print(f'  Chromium install check: {now or "installable"}; without display_override: {without or "installable"}')
            if without and now: bad(f'add to desktop: Chromium cannot install the site: {now}')
            if not without: print('  (this Chromium build does not judge the manifest, so the install check says nothing)')
        except Exception as e:
            print('  Chromium install check not available in this build:', str(e)[:200])

async def inactive_inputs(b):
    print('== Inactive invalid inputs')
    ctx, pg, errs = await new_page(b, 390, height=844)
    pg.set_default_timeout(10000)
    try:
        await pg.click('#langSeg [data-v="en"]')
        await pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")

        async def blocked(yes):
            assert await pg.evaluate("document.body.classList.contains('stale')") == yes
            for button in ['pdf', 'csv', 'copy']:
                assert await pg.locator('#' + button).is_disabled() == yes

        async def toggle(k):
            await pg.locator('.tg[data-on="' + k + '"]').click()

        async def invalid(sel):
            await pg.fill(sel, '1200')
            await pg.fill(sel, '-5')
            await blocked(True)

        for k, sel in [('edu','#d_edu'),('exp','#d_exp'),('don','#d_don'),('tvc','#d_tvc'),('ars','#d_ars'),('rent','#d_rent'),('hli','#d_hli'),('vhis','#vhList input[data-w="a"]'),('eld','#elList input[data-w="a"]')]:
            await toggle(k); await invalid(sel); await toggle(k); await blocked(False)
            await toggle(k); await blocked(False)
            assert await pg.input_value(sel) == '1,200', (k, await pg.input_value(sel))
            await toggle(k)
        await toggle('edu'); await invalid('#d_edu')
        await pg.evaluate("document.querySelector('#c3').open=false")
        await blocked(True)
        await pg.evaluate("document.querySelector('#c3').open=true")
        await toggle('edu'); await blocked(False)
        await pg.click('#mSeg [data-v="married"]'); await invalid('#inc_y_s')
        await pg.click('#mSeg [data-v="single"]'); await blocked(False)
        await pg.click('#mSeg [data-v="married"]'); await blocked(False)
        assert await pg.input_value('#inc_y_s') == '1,200'
        await pg.click('#mSeg [data-v="single"]'); await invalid('#c_paid')
        await pg.select_option('#yearSelect','2026/27'); await blocked(False)
        await pg.select_option('#yearSelect','2025/26'); await blocked(False)
        assert await pg.input_value('#c_paid') == '1,200'
        await pg.fill('#d_mpf','1200'); await pg.fill('#d_mpf','-5'); await blocked(True)
        await pg.click('#mpfChip'); await blocked(False)
        assert await pg.input_value('#d_mpf') != '-5'
        await pg.evaluate("document.querySelector('#housingMore').open=true")
        await pg.select_option('#hb-0-type','0.1'); await invalid('#hb-0-income')
        await pg.select_option('#hb-0-type','0'); await blocked(False)
        await pg.select_option('#hb-0-type','0.1'); await blocked(False)
        assert await pg.input_value('#hb-0-income') == '1,200'
        await pg.fill('#hb-0-knownValue', '0')
        assert await pg.locator('#hb-0-income').is_hidden()
        await pg.fill('#hb-0-knownValue', '')
        assert await pg.input_value('#hb-0-income') == '1,200'
        await pg.fill('#hb-0-knownValue', '9876')
        await pg.fill('#hb-0-knownValue', '-5')
        await blocked(True)
        await pg.fill('#hb-0-knownValue', '9876')
        await blocked(False)
        await toggle('hli')
        await pg.evaluate("document.querySelector('#shareMore').open=true")
        await pg.fill('#h_share','100'); await pg.fill('#h_share','-5'); await blocked(True)
        await toggle('hli'); await blocked(False); await toggle('hli'); await blocked(False)
        assert await pg.input_value('#h_share') == '100'
        await toggle('hli')
        for ext in ['csv','pdf']:
            async with pg.expect_download(timeout=20000) as d:
                await pg.click('#' + ext)
            download = await d.value
            assert download.suggested_filename.endswith('.' + ext)
            if ext == 'csv':
                csv_text = Path(await download.path()).read_text(encoding='utf-8-sig')
                assert '9876' in csv_text.replace(',', '')
        assert not errs, errs
    finally:
        await ctx.close()
    print('PASS: nine deduction toggles, active collapsed field, spouse, year, automatic MPF, housing, ownership, CSV and PDF')

async def provisional_forecast(b):
    print('== Independent provisional-tax forecast')
    html = Path(LOCAL_HTML or (Path(__file__).resolve().parents[1] / 'index.html')).read_text(encoding='utf-8')
    ctx, pg, errs = await new_page(b, load=False)
    pg.set_default_timeout(10000)
    try:
        with TemporaryDirectory() as tmp:
            # State inspection is injected only into the test copy, never exposed by the deployed page.
            # Matches the export line whatever it lists, and fails loudly if the line is gone.
            instrumented, hooked = re.subn(r"(window\.hkTax = \{[^}]*\};)", r"\1 window.__testState = () => JSON.parse(JSON.stringify(S));", html, count=1)
            assert hooked == 1, "window.hkTax export line not found; the test state hook was not added"
            # The CSP allows only the script with the published hash; the test copy carries its own hash.
            instrumented = csp_hash.SOURCE.sub(f"script-src '{csp_hash.script_hash(instrumented)}'", instrumented)
            async def load():
                await pg.set_content(instrumented, wait_until="domcontentloaded")

            async def state():
                return await pg.evaluate("window.__testState()")

            async def bill():
                return await pg.evaluate("()=>{const st=window.__testState();return hkTax.billCalc(hkTax.compute('2025/26',st),st)}")

            await load()
            await every_field(pg)
            await pg.click('#langSeg [data-v="en"]')
            await pg.fill("#inc_y", "650000")
            await pg.fill("#d_mpf", "0")
            await pg.fill("#c_paid", "20000")
            await pg.locator("#c_paid").blur()
            before = await bill()
            assert before["prov"] == 67850, before
            await pg.click("#forecastMore summary")
            await pg.click("#forecastEdit")
            assert (await state())["forecastEditing"] and (await state())["year"] == "2026/27"
            assert await pg.is_visible("#forecastBanner") and not await pg.is_visible("#cashCard")
            await pg.fill("#inc_y", "500000")
            await pg.fill("#d_mpf", "0")
            await pg.click('.tg[data-on="edu"]')
            await pg.fill("#d_edu", "10000")
            await pg.locator("#d_edu").blur()
            assert (await state())["forecastEditing"] and (await state())["inc_y"] == "500000"
            await pg.click("#forecastBack")
            st = await state()
            assert st["inc_y"] == "650000" and st["c_paid"] == "20000"
            assert st["nextInputs"]["inc_y"] == "500000" and st["nextInputs"]["d_edu"] == "10000"
            after = await bill()
            assert all(after[k] == v for k, v in before.items()), (before, after)
            assert after["forecast"]["prov"] == 40650, after
            assert after["forecast"]["tot"] == before["bal"] + 40650
            for lg in ["en", "hans", "yue"]:
                await pg.click(f'#langSeg [data-v="{lg}"]')
                assert "40,650" in await pg.inner_text("#rCash")
                assert await pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                for ext in ["csv", "pdf"]:
                    async with pg.expect_download(timeout=20000) as d:
                        await pg.click("#" + ext)
                    path = Path(tmp) / f"{lg}.{ext}"
                    await (await d.value).save_as(path)
                    assert path.stat().st_size > 100
                    if ext == "csv":
                        assert "40650" in path.read_text(encoding="utf-8-sig")
                    else:
                        info = subprocess.check_output(["pdfinfo", str(path)], text=True)
                        assert any(line.startswith("Pages:") and line.split()[-1] == "1" for line in info.splitlines())
            await pg.set_viewport_size({"width": 390, "height": 844})
            await pg.click("#forecastEdit")
            assert await pg.is_visible("#forecastBanner")
            assert await pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            await pg.fill("#inc_y", "0")
            await pg.locator("#inc_y").blur()
            await pg.select_option('#yearSelect','2025/26')
            assert (await bill())["forecast"]["prov"] == 0
            assert (await state())["inc_y"] == "650000"
            await pg.click("#forecastClear")
            assert "forecast" not in await bill() and await bill() == before
            await pg.click("#reset")
            assert not (await state()).get("nextInputs")
            assert not errs, errs
    finally:
        await ctx.close()
    print('PASS: provisional forecast, year isolation within one page, three-language exports, mobile, clear and reset')

def site_headers():
    # The live site's headers for every path (_headers "/*"), so the routed page runs under the same CSP
    # as hksalarytax.pages.dev, on top of the page's own <meta> policy.
    rules, path = {}, None
    for line in (Path(__file__).resolve().parents[1] / '_headers').read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.lstrip().startswith('#'): continue
        if not line[0].isspace(): path = line.strip(); rules.setdefault(path, {})
        elif path and ':' in line:
            name, value = line.strip().split(':', 1); rules[path][name.strip()] = value.strip()
    return rules['/*']

async def privacy_session(b):
    print('== Privacy: no persistent form data, nothing sent elsewhere, exports stay on the device')
    html = Path(LOCAL_HTML or (Path(__file__).resolve().parents[1] / 'index.html')).read_text(encoding='utf-8')
    headers = dict(site_headers(), **{'Content-Type': 'text/html; charset=utf-8'})
    headers['Content-Security-Policy'] = csp_hash.SOURCE.sub(f"script-src '{csp_hash.script_hash(html)}'", headers['Content-Security-Policy'])
    ctx, pg, errs = await new_page(b, load=False)
    origin = 'https://calculator.test/'
    try:
        # A real origin with a routed local response, no external server needed.
        await ctx.route(origin + '**', lambda r: r.fulfill(status=200, headers=headers, body=html))
        await ctx.add_init_script("""(() => {
            if (location.origin !== "https://calculator.test") return;
            if (!localStorage.getItem('unrelated-test-key')) {
                localStorage.setItem('unrelated-test-key', 'preserve');
                localStorage.setItem('hk-salaries-tax-v4', JSON.stringify({inc_y:'987654'}));
                sessionStorage.setItem('hk-salaries-tax-v4', 'old data');
            }
            window.__storageWrites = [];
            window.__csp = [];
            document.addEventListener('securitypolicyviolation', e => window.__csp.push(e.violatedDirective + ' ' + e.blockedURI));
            const original = Storage.prototype.setItem;
            Storage.prototype.setItem = function(k,v) {
                window.__storageWrites.push(k);
                return original.call(this,k,v);
            };
        })();""")
        # Every request from every page of this context (downloads and new pages included).
        requests = []
        ctx.on('request', lambda req: requests.append(req.url))
        await pg.goto(origin)
        async def clean(page):
            assert await page.evaluate("localStorage.getItem('unrelated-test-key') === 'preserve'")
            assert await page.evaluate("!Object.keys(localStorage).some(k=>k.startsWith('hk-salaries-tax-')) && !Object.keys(sessionStorage).some(k=>k.startsWith('hk-salaries-tax-'))")
            assert await page.evaluate("window.__storageWrites.length === 0")
            assert await page.evaluate("window.__csp.length === 0"), await page.evaluate("window.__csp")
        def same_origin_only():
            outside = [u for u in requests if not (u.startswith(origin) or u.startswith('data:') or u.startswith('blob:'))]
            assert not outside, 'Requests outside the page: ' + str(outside)
        await clean(pg)
        assert await pg.input_value('#inc_y') == '390,000'
        await pg.fill('#inc_y', '765432')
        await pg.locator('#inc_y').blur()
        await pg.click('#mSeg [data-v="married"]')
        await pg.fill('#inc_y_s', '135792')
        await pg.locator('#inc_y_s').blur()
        await pg.click('.tg[data-on="fk"]')
        await clean(pg)
        same_origin_only()
        # Exports and copy run under the live CSP and send nothing anywhere.
        tax = re.sub(r'\D', '', await pg.text_content('#rBig'))
        await pg.wait_for_selector('#pdf:not(.hide)')
        for button in ('#pdf', '#csv'):
            async with pg.expect_download(timeout=20000) as dl:
                await pg.click(button)
            assert os.path.getsize(await (await dl.value).path()) > 0, button
        await pg.click('#copy')
        await next_frame(pg)
        await clean(pg)
        same_origin_only()
        # No entered figure (or the result) in any address the page asked for or now shows.
        secrets = ['765432', '765,432', '135792', '135,792'] + ([tax] if len(tax) >= 4 else [])
        leaked = [(s, u) for u in requests + [pg.url] for s in secrets if s in u]
        assert not leaked, 'Entered figures in a request or the address: ' + str(leaked)
        # Nothing left on the device: no cookies, IndexedDB, Cache Storage, service worker or session data.
        left = await pg.evaluate("""async () => ({
            local: Object.keys(localStorage), session: sessionStorage.length, cookie: document.cookie,
            idb: indexedDB.databases ? (await indexedDB.databases()).map(d => d.name) : [],
            caches: self.caches ? await caches.keys() : [],
            workers: navigator.serviceWorker ? (await navigator.serviceWorker.getRegistrations()).length : 0})""")
        assert left == {'local': ['unrelated-test-key'], 'session': 0, 'cookie': '', 'idb': [], 'caches': [], 'workers': 0}, left
        assert await ctx.cookies() == [], await ctx.cookies()
        await pg.reload()
        assert await pg.input_value('#inc_y') == '390,000'
        assert await pg.input_value('#inc_y_s') == ''
        await clean(pg)
        await pg.fill('#inc_y', '888888')
        await pg.locator('#inc_y').blur()
        await pg.close()
        pg = await ctx.new_page()
        await pg.goto(origin)
        assert await pg.input_value('#inc_y') == '390,000'
        await clean(pg)
        same_origin_only()
        assert not errs, errs
    finally:
        await ctx.close()
    print('PASS: legacy data removed, unrelated data retained, no writes, no cookies/IndexedDB/caches, '
          'same-origin requests only (exports included), no figures in addresses, no CSP violations under the live headers, reload and close/reopen reset')

async def no_language_flash(b):
    print('== Start-up: no flash of Chinese before the language is set')
    html = Path(LOCAL_HTML or (Path(__file__).resolve().parents[1] / 'index.html')).read_text(encoding='utf-8')
    vis = "getComputedStyle(document.body).visibility"
    # Loaded normally with no ?lang=: visible, marked ready, in Traditional Chinese.
    ctx, pg, errs = await new_page(b, load=False)
    try:
        await pg.goto(BASE_URL)
        got = await pg.evaluate("({v:" + vis + ",ready:document.documentElement.classList.contains('ready'),lang:document.documentElement.lang,title:document.title})")
        if got != {'v': 'visible', 'ready': True, 'lang': 'zh-HK', 'title': '香港薪俸稅傻瓜式計算器'}: bad('Start-up: page after load ' + str(got))
    finally:
        await ctx.close()
    # Before the script has run (simulated by leaving it out): hidden, then shown after 3 seconds as a fallback,
    # also with reduced motion, whose rule turns other animations off. Served from a routed origin.
    origin = 'https://calculator.test/'
    i = html.index('<script>'); j = html.index('</script>', i) + len('</script>')  # the page script, not the JSON-LD block
    async def serve(ctx, body):
        await ctx.route(origin + '**', lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=body))
    for motion in ('no-preference', 'reduce'):
        ctx = await b.new_context(reduced_motion=motion)
        try:
            await serve(ctx, html[:i] + html[j:])
            pg = await ctx.new_page()
            await pg.goto(origin, wait_until='domcontentloaded')
            if await pg.locator('h1').is_visible(): bad('Start-up: markup shows before the script sets the language (' + motion + ')')
            await pg.locator('h1').wait_for(state='visible', timeout=6000)
        except Exception as e:
            bad('Start-up: page never shows without the script (' + motion + '): ' + str(e)[:160])
        finally:
            await ctx.close()
    # JavaScript off: the form and the notice show straight away.
    ctx = await b.new_context(java_script_enabled=False)
    try:
        await serve(ctx, html)
        pg = await ctx.new_page()
        await pg.goto(origin, wait_until='domcontentloaded')
        if not await pg.locator('h1').is_visible(): bad('Start-up: page hidden with JavaScript off')
        # Playwright's text matching skips <noscript>, so find the notice by its markup.
        if not await pg.locator('noscript .notice').is_visible(): bad('Start-up: no-JavaScript notice not shown')
    finally:
        await ctx.close()
    print('PASS: visible once ready, hidden before, shown by the fallback, visible with JavaScript off')

async def no_opening_jump(b):
    # The page shows itself at the end of its script. Any style that arrives after that moves the form while the
    # reader is looking at it. So the page is sent in two pieces, held right after the script, and every element
    # must already be where it is once the rest has arrived.
    print('== Start-up: nothing moves once the page shows')
    html = Path(LOCAL_HTML or (Path(__file__).resolve().parents[1] / 'index.html')).read_text(encoding='utf-8')
    i = html.index('<script>'); j = html.index('</script>', i) + len('</script>')
    k = html.rindex('<style>', 0, i); e = html.index('</style>', k) + len('</style>')
    # The same page with its last style block after the script: the check has to notice that one.
    late = html[:k] + html[e:j] + html[k:e] + html[j:]
    boxes = """async () => {
      await new Promise(r => setTimeout(r, 500));
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      return [...document.querySelectorAll('body *')].filter(x => !/^(STYLE|SCRIPT|NOSCRIPT)$/.test(x.tagName)).map(x => {
        const r = x.getBoundingClientRect();
        return [x.tagName.toLowerCase() + (x.id ? '#' + x.id : '') + [...x.classList].map(c => '.' + c).join(''), r.x, r.y, r.width, r.height];
      });
    }"""
    async def moved(body, touch):
        rest = asyncio.Event()
        async def answer(reader, writer):
            try:
                path = (await reader.readuntil(b'\r\n\r\n')).split()[1]
                if path != b'/':
                    writer.write(b'HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
                else:
                    cut = body.index('</script>', body.index('<script>')) + len('</script>')
                    writer.write(b'HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\nConnection: close\r\n\r\n' + body[:cut].encode())
                    await writer.drain()
                    await rest.wait()
                    writer.write(body[cut:].encode())
                await writer.drain()
            except (ConnectionError, asyncio.IncompleteReadError):
                pass
            finally:
                writer.close()
        server = await asyncio.start_server(answer, '127.0.0.1', 0)
        ctx, pg, errs = await new_page(b, 393 if touch else 1280, height=852 if touch else 900, load=False, open_steps=False, touch=touch)
        try:
            await pg.add_init_script("""window.__shift = null;
              if (window.PerformanceObserver && (PerformanceObserver.supportedEntryTypes || []).includes('layout-shift')) {
                window.__shift = 0;
                new PerformanceObserver(l => { for (const x of l.getEntries()) window.__shift += x.value; }).observe({type: 'layout-shift', buffered: true});
              }""")
            await pg.goto(f'http://127.0.0.1:{server.sockets[0].getsockname()[1]}/', wait_until='commit')
            await pg.wait_for_selector('html.ready')
            before = await pg.evaluate(boxes)
            rest.set()
            await pg.wait_for_load_state('load')
            after = await pg.evaluate(boxes)
            assert [x[0].split('.')[0] for x in before] == [x[0].split('.')[0] for x in after], 'different elements'
            return [x[0] for x, y in zip(before, after) if any(abs(m - n) > 1 for m, n in zip(x[1:], y[1:]))], await pg.evaluate('window.__shift')
        finally:
            rest.set()
            await ctx.close()
            server.close()
    for touch in (True, False):
        tag = 'phone' if touch else 'computer'
        now, shift = await moved(html, touch)
        was, late_shift = await moved(late, touch)
        print(f'  {tag}: {len(now)} elements move, layout shift {shift}; with the last styles after the script: {len(was)} move, layout shift {late_shift}')
        if now or (shift or 0) > 0.01: bad(f'Start-up ({tag}): {len(now)} elements move after the page shows (layout shift {shift}): ' + ', '.join(now[:8]))
        if not was: bad(f'Start-up ({tag}): the check does not notice styles that arrive after the script')

async def bill_keyboard(b):
    # On a phone, choosing the check tab or "paid provisional tax: yes" must not put the cursor in an amount box,
    # since that opens the keyboard before the user taps the box. On a computer the cursor still moves there.
    print('== Tax bill window: no keyboard on phones until an amount box is tapped')
    for touch in (True, False):
        ctx, pg, errs = await new_page(b, 393 if touch else 1280, height=852 if touch else 900, touch=touch)
        tag = 'bill keyboard ' + ('phone' if touch else 'computer')
        try:
            phone = await pg.evaluate("matchMedia('(hover: none) and (pointer: coarse)').matches")
            if phone != touch:
                bad(f'{tag}: the browser does not report it as a {"touch" if touch else "mouse"} device')
                continue
            press = pg.tap if touch else pg.click
            await pg.evaluate("()=>{const y=document.querySelector('#yearSelect');y.value='2026/27';y.dispatchEvent(new Event('change',{bubbles:true}))}")
            await press('#goFinal')
            await pg.wait_for_selector('#billDemo[open]')
            focused = "document.activeElement&&document.activeElement.id"
            for sel, box in (('#bdTabs [data-tab="chk"]', 'nbFin'), ('#bdTabs [data-tab="est"]', None), ('#bdChoices [data-paid="y"]', 'bdPaid')):
                await press(sel)
                await pg.wait_for_timeout(100)
                now = await pg.evaluate(focused)
                if touch and await pg.evaluate("document.activeElement&&document.activeElement.tagName==='INPUT'"):
                    bad(f'{tag}: {sel} put the cursor in #{now}, which opens the keyboard')
                if not touch and box and now != box:
                    bad(f'{tag}: {sel} left the cursor on #{now}, not #{box}')
            if touch:
                await press('#bdPaidRow .money')
                if await pg.evaluate(focused) != 'bdPaid': bad(f'{tag}: tapping the paid amount box did not put the cursor in it')
            if errs: bad(f'{tag}: errors {set(errs)}')
        finally:
            await ctx.close()

async def main():
    async with async_playwright() as p:
        options = {'executable_path': os.environ['CHROMIUM_PATH']} if BROWSER == 'chromium' and os.environ.get('CHROMIUM_PATH') else {}
        print('Browser:', BROWSER)
        b = await getattr(p, BROWSER).launch(**options)
        await no_language_flash(b)
        await no_opening_jump(b)
        await folded_steps(b)
        await hidden_respected(b)
        await page_canvas(b)
        await mobile_breakdown(b)
        await motion_preferences(b)
        if os.environ.get('SKIP_LAYOUT') != '1': await layout_matrix(b); await bill_window(b)
        else: print('(layout matrix and tax bill window skipped)')
        await bill_keyboard(b)
        await controls(b); await edge_inputs(b)
        await first_use(b); await inactive_inputs(b); await provisional_forecast(b); await privacy_session(b); await exports(b); await bill_exports(b); await add_to_desktop(b)
        await b.close()
    print('\nPROBLEMS:', len(problems)); [print(' -', x) for x in problems]
    return int(bool(problems))

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
