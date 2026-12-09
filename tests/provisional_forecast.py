"""Regression checks for independent provisional-tax forecasts.
Run from repository root: python3 tests/provisional_forecast.py
Requires Playwright + Chromium and pdfinfo; CHROMIUM_PATH is optional.
"""
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

HTML = Path(__file__).resolve().parents[1] / "index.html"


def main():
    html = HTML.read_text(encoding="utf-8")
    with sync_playwright() as p, TemporaryDirectory() as tmp:
        opts = {"args": ["--no-sandbox"]}
        if os.environ.get("CHROMIUM_PATH"):
            opts["executable_path"] = os.environ["CHROMIUM_PATH"]
        browser = p.chromium.launch(**opts)
        pg = browser.new_page(accept_downloads=True, viewport={"width": 1280, "height": 900})
        pg.set_default_timeout(10000)
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        pg.route("**/fonts.gstatic.com/**", lambda r: r.abort())

        # Explicit storage substitute makes the recovery check independent of file-origin
        # storage restrictions. This does not test real browser persistence.
        def load(saved=None):
            stub = '<script>Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:k=>window.__store[k]??null,setItem:(k,v)=>window.__store[k]=v}});window.__store=' + json.dumps(saved or {}) + ';</script>'
            pg.set_content(html.replace("<head>", "<head>" + stub, 1), wait_until="domcontentloaded")

        def state():
            return pg.evaluate("JSON.parse(localStorage.getItem('hk-salaries-tax-v4'))")

        def bill():
            return pg.evaluate("()=>{const st=JSON.parse(localStorage.getItem('hk-salaries-tax-v4'));return hkTax.billCalc(hkTax.compute('2025/26',st),st)}")

        load()
        pg.click('#langSeg [data-v="en"]')
        pg.fill("#inc_m", "50000")
        pg.fill("#inc_b", "50000")
        pg.fill("#d_mpf", "0")
        pg.fill("#c_paid", "20000")
        pg.locator("#c_paid").blur()
        before = bill()
        assert before["prov"] == 67850, before
        pg.click("#forecastMore summary")
        pg.click("#forecastEdit")
        assert state()["forecastEditing"] and state()["year"] == "2026/27"
        assert pg.is_visible("#forecastBanner") and not pg.is_visible("#cashCard")
        pg.fill("#inc_m", "40000")
        pg.fill("#inc_b", "20000")
        pg.fill("#d_mpf", "0")
        pg.click('.tg[data-on="edu"]')
        pg.fill("#d_edu", "10000")
        pg.locator("#d_edu").blur()
        load(pg.evaluate("window.__store"))
        assert state()["forecastEditing"] and state()["inc_m"] == "40000"
        pg.click("#forecastBack")
        st = state()
        assert st["inc_m"] == "50000" and st["inc_b"] == "50000" and st["c_paid"] == "20000"
        assert st["nextInputs"]["inc_m"] == "40000" and st["nextInputs"]["d_edu"] == "10000"
        after = bill()
        assert all(after[k] == v for k, v in before.items()), (before, after)
        assert after["forecast"]["prov"] == 40650, after
        assert after["forecast"]["tot"] == before["bal"] + 40650
        for lg in ["en", "hans", "yue"]:
            pg.click(f'#langSeg [data-v="{lg}"]')
            assert "40,650" in pg.inner_text("#rCash")
            assert pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            for ext in ["csv", "pdf"]:
                with pg.expect_download(timeout=20000) as d:
                    pg.click("#" + ext)
                path = Path(tmp) / f"{lg}.{ext}"
                d.value.save_as(path)
                assert path.stat().st_size > 100
                if ext == "csv":
                    assert "40650" in path.read_text(encoding="utf-8-sig")
                else:
                    info = subprocess.check_output(["pdfinfo", str(path)], text=True)
                    assert any(line.startswith("Pages:") and line.split()[-1] == "1" for line in info.splitlines())
        pg.set_viewport_size({"width": 390, "height": 844})
        pg.click("#forecastEdit")
        assert pg.is_visible("#forecastBanner")
        assert pg.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
        pg.fill("#inc_m", "0")
        pg.fill("#inc_b", "0")
        pg.locator("#inc_b").blur()
        pg.click('#yearSeg [data-v="2025/26"]')
        assert bill()["forecast"]["prov"] == 0
        assert state()["inc_m"] == "50000"
        pg.click("#forecastClear")
        assert "forecast" not in bill() and bill() == before
        pg.click("#reset")
        assert not state().get("nextInputs")
        assert not errors, errors
        browser.close()
    print("PASS: provisional forecast, year isolation, storage recovery, three-language exports, mobile, clear and reset")


if __name__ == "__main__":
    main()
