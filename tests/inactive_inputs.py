"""Regression for invalid drafts in disabled calculator fields."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

HTML = Path(__file__).resolve().parents[1] / 'index.html'

def main():
    opts = {}
    if os.environ.get('CHROMIUM_PATH'):
        opts['executable_path'] = os.environ['CHROMIUM_PATH']
    with sync_playwright() as p:
        browser = p.chromium.launch(**opts)
        pg = browser.new_page(accept_downloads=True, viewport={'width':390,'height':844})
        pg.set_default_timeout(10000)
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.route('**/*', lambda r: r.abort())
        pg.set_content(HTML.read_text(encoding='utf-8'), wait_until='domcontentloaded')
        pg.click('#langSeg [data-v="en"]')
        pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        def blocked(yes):
            assert pg.evaluate("document.body.classList.contains('stale')") == yes
            assert all(pg.locator('#'+x).is_disabled() == yes for x in ['pdf','csv','copy'])
        def toggle(k):
            pg.locator('.tg[data-on="'+k+'"]').click()
        def invalid(sel):
            pg.fill(sel,'1200')
            pg.fill(sel,'-5')
            blocked(True)
        for k, sel in [('edu','#d_edu'),('exp','#d_exp'),('don','#d_don'),('tvc','#d_tvc'),('ars','#d_ars'),('rent','#d_rent'),('hli','#d_hli'),('vhis','#vhList input[data-w="a"]'),('eld','#elList input[data-w="a"]')]:
            toggle(k); invalid(sel); toggle(k); blocked(False)
            toggle(k); blocked(False)
            assert pg.input_value(sel)=='1,200', (k,pg.input_value(sel))
            toggle(k)
        toggle('edu'); invalid('#d_edu')
        pg.evaluate("document.querySelector('#c3').open=false")
        blocked(True)
        pg.evaluate("document.querySelector('#c3').open=true")
        toggle('edu'); blocked(False)
        pg.click('#mSeg [data-v="married"]'); invalid('#inc_m_s')
        pg.click('#mSeg [data-v="single"]'); blocked(False)
        pg.click('#mSeg [data-v="married"]'); blocked(False)
        assert pg.input_value('#inc_m_s')=='1,200'
        pg.click('#mSeg [data-v="single"]'); invalid('#c_paid')
        pg.click('#yearSeg [data-v="2026/27"]'); blocked(False)
        pg.click('#yearSeg [data-v="2025/26"]'); blocked(False)
        assert pg.input_value('#c_paid')=='1,200'
        pg.fill('#d_mpf','1200'); pg.fill('#d_mpf','-5'); blocked(True)
        pg.click('#mpfChip'); blocked(False)
        assert pg.input_value('#d_mpf')!='-5'
        pg.evaluate("document.querySelector('#housingMore').open=true")
        pg.select_option('#hb-0-type','0.1'); invalid('#hb-0-income')
        pg.select_option('#hb-0-type','0'); blocked(False)
        pg.select_option('#hb-0-type','0.1'); blocked(False)
        assert pg.input_value('#hb-0-income')=='1,200'
        toggle('hli')
        pg.evaluate("document.querySelector('#shareMore').open=true")
        pg.fill('#h_share','100'); pg.fill('#h_share','-5'); blocked(True)
        toggle('hli'); blocked(False); toggle('hli'); blocked(False)
        assert pg.input_value('#h_share')=='100'
        toggle('hli')
        for ext in ['csv','pdf']:
            with pg.expect_download(timeout=20000) as d:
                pg.click('#'+ext)
            assert d.value.suggested_filename.endswith('.'+ext)
        assert not errors, errors
        browser.close()
    print('PASS: nine deduction toggles, active collapsed field, spouse, year, automatic MPF, housing, ownership, CSV and PDF')

if __name__ == '__main__':
    main()
