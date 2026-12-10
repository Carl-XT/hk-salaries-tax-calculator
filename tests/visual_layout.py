"""Cross-browser responsive geometry and before/after screenshots.

Run: python tests/visual_layout.py
Optional: VISUAL_BASE_SHA=<git commit> for a previous-version image comparison.
The geometry checks are hard failures; pixel changes are reported for review,
not rejected automatically (intentional copy changes also change pixels).
No screenshots or generated artifacts are committed to the repository.
"""
import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("VISUAL_OUT", ROOT / "tests" / "scan-output" / "visual"))
WIDTHS = (320, 360, 375, 390, 393, 414, 430, 768, 1280)
LANGS = ("yue", "hans", "en")
THEMES = ("light", "dark")
CAPTURE = (320, 393, 1280)

GEOMETRY = """() => {
  const failures = [], visible = e => e && e.getClientRects().length &&
    getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width > 0;
  const width = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > width + 1)
    failures.push('page horizontal overflow: ' + (document.documentElement.scrollWidth - width));
  for (const h of document.querySelectorAll('.card>summary,.card>.chead')) {
    const title = h.querySelector('.sh'), status = h.querySelector('.st');
    if (!visible(h) || !visible(title) || !visible(status)) continue;
    const a = title.getBoundingClientRect(), b = status.getBoundingClientRect(), c = h.getBoundingClientRect();
    const id = h.closest('.card').id;
    if (a.right > b.left + 1 || Math.abs((a.top+a.bottom-b.top-b.bottom)/2) > 2 ||
        b.right > c.right + 1 || a.left < c.left - 1)
      failures.push(id + ': title/status not aligned');
    const heading = title.querySelector('h2');
    if (heading && heading.scrollWidth > heading.clientWidth + 1)
      failures.push(id + ': heading clipped horizontally');
  }
  for (const e of document.querySelectorAll('.card input:not([type=checkbox]),.card select,.card .step,.card .seg')) {
    if (!visible(e) || e.closest('[hidden]')) continue;
    const r = e.getBoundingClientRect(), c = e.closest('.card').getBoundingClientRect();
    if (r.left < c.left - 1 || r.right > c.right + 1)
      failures.push((e.id || e.className) + ': control outside card');
  }
  return failures;
}"""

async def settle(page):
    await page.evaluate("document.fonts.ready")
    await page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")

async def capture(page, path):
    await settle(page)
    await page.screenshot(path=str(path), full_page=True, animations="disabled", caret="hide")

async def visit(browser, file, width, lang, theme, label, check, take):
    context = await browser.new_context(viewport={"width": width, "height": 852 if width < 768 else 900},
                                        color_scheme=theme, device_scale_factor=1)
    page = await context.new_page()
    errors, problems = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        await page.goto(file.as_uri() + "?lang=" + lang, wait_until="load")
        expected_lang = {"yue": "zh-HK", "hans": "zh-Hans", "en": "en"}[lang]
        if await page.locator("html").get_attribute("lang") != expected_lang:
            await page.locator('#langSeg [data-v="' + lang + '"]').click()
        await settle(page)
        if check and await page.locator("html").get_attribute("lang") != expected_lang:
            problems.append("language not applied")
        for state in ("initial", "expanded"):
            if state == "expanded":
                await page.select_option("#yearSelect", "2025/26")
                await page.evaluate("document.querySelectorAll('details.card').forEach(d=>d.open=true)")
                await settle(page)
            if check:
                problems.extend(state + ": " + item for item in await page.evaluate(GEOMETRY))
            if take:
                await capture(page, OUT / (label + "_" + state + ".png"))
        if check:
            problems.extend("page error: " + err for err in errors)
        return problems
    finally:
        await context.close()

def image_diff(before, after, output):
    with Image.open(before) as a, Image.open(after) as b:
        old_size, new_size = a.size, b.size
        size = (max(a.width, b.width), max(a.height, b.height))
        x = Image.new("RGB", size, "white")
        y = Image.new("RGB", size, "white")
        x.paste(a.convert("RGB"), (0, 0))
        y.paste(b.convert("RGB"), (0, 0))
        diff = ImageChops.difference(x, y)
        channels = diff.split()
        mask = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
        changed = sum(mask.histogram()[1:])
        # Amplify small pixel differences for the reviewer.
        diff.point(lambda n: min(255, n * 3)).save(output)
        return {"before_size": old_size, "after_size": new_size,
                "changed_pixels": changed, "changed_percent": round(100 * changed / (size[0] * size[1]), 3)}

async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    failures, report = [], []
    with TemporaryDirectory() as tmp:
        baseline = None
        sha = os.environ.get("VISUAL_BASE_SHA", "")
        if sha and set(sha) != {"0"}:
            baseline = Path(tmp) / "baseline.html"
            baseline.write_bytes(subprocess.check_output(["git", "show", sha + ":index.html"], cwd=ROOT))
        async with async_playwright() as p:
            for name in ("chromium", "webkit"):
                browser = await getattr(p, name).launch()
                try:
                    for width in WIDTHS:
                        for lang in LANGS:
                            for theme in THEMES:
                                tag = f"{name}_{width}_{lang}_{theme}"
                                take = width in CAPTURE
                                issues = await visit(browser, ROOT / "index.html", width, lang, theme,
                                                     tag + "_after", True, take)
                                failures.extend(tag + ": " + issue for issue in issues)
                                if take and baseline:
                                    await visit(browser, baseline, width, lang, theme,
                                                tag + "_before", False, True)
                                    for state in ("initial", "expanded"):
                                        result = image_diff(OUT / (tag + "_before_" + state + ".png"),
                                                            OUT / (tag + "_after_" + state + ".png"),
                                                            OUT / (tag + "_diff_" + state + ".png"))
                                        report.append({"case": tag + "_" + state, **result})
                                print(tag, "FAIL" if issues else "OK", flush=True)
                finally:
                    await browser.close()
    (OUT / "report.json").write_text(json.dumps({"baseline": sha or None, "pixel_comparisons": report,
                                                "geometry_failures": failures}, indent=2), encoding="utf-8")
    lines = ["# Visual review", "", "Geometry failures fail CI. Pixel differences require human review; intended copy changes also change pixels.",
             "", f"Baseline: {sha or 'not supplied'}", "", "| Case | Before | After | Changed pixels |", "|---|---|---|---:|"]
    for r in report:
        lines.append(f"| {r['case']} | {r['before_size']} | {r['after_size']} | {r['changed_percent']}% |")
    lines.extend(["", "## Geometry failures", ""] + (failures or ["None"]))
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    for failure in failures:
        print("PROBLEM:", failure, flush=True)
    return int(bool(failures))

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
