"""Remind the maintainer when the dated tax data in index.html is due for its yearly update.

Runs weekly from .github/workflows/rules-freshness.yml, not on pull requests, so a due update never
blocks an unrelated merge. A failed run is the reminder (GitHub emails the repository owner).

    python3 tests/rules_freshness.py                    # check against today's Hong Kong date
    python3 tests/rules_freshness.py --today 2027-06-01  # check as if it were that day

Checks:
  1. From 1 June of PROV's end year, the bill in the calculator (FINAL and PROV) is a year old: the Budget
     for the next year has normally been enacted by then. Switch FINAL/PROV and HOLDOVER_DUE (UPDATING.md).
  2. HOLDOVER_DUE must fall inside the bill cycle that FINAL/PROV describe (December and March of PROV's year).
  3. DATA_AS_OF older than MAX_AGE_DAYS: re-check the rates and allowances and update the date.
  4. Text written for search engines and AI crawlers (the <head> of index.html and llms.txt) and the links to the
     IRD calculator (st_comp_YYYY_YY) must name PROV as the latest year, and llms.txt must name FINAL.
"""
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HTML = Path(__file__).resolve().parent.parent / "index.html"
LLMS = HTML.parent / "llms.txt"
MAX_AGE_DAYS = 200


def constant(html: str, pattern: str, name: str) -> str:
    m = re.search(pattern, html)
    if not m:
        raise SystemExit(f"FAIL: could not find {name} in index.html")
    return m.group(1)


def main(argv) -> int:
    html = HTML.read_text(encoding="utf-8")
    final = constant(html, r"const FINAL = '(\d{4}/\d{2})'", "FINAL")
    prov = constant(html, r"PROV = '(\d{4}/\d{2})'", "PROV")
    as_of = date.fromisoformat(constant(html, r"const DATA_AS_OF = '(\d{4}-\d{2}-\d{2})'", "DATA_AS_OF"))
    first = date.fromisoformat(constant(html, r"HOLDOVER_DUE = \{ first: '(\d{4}-\d{2}-\d{2})'", "HOLDOVER_DUE.first"))
    second = date.fromisoformat(constant(html, r"HOLDOVER_DUE = \{[^}]*second: '(\d{4}-\d{2}-\d{2})'", "HOLDOVER_DUE.second"))
    if "--today" in argv:
        today = date.fromisoformat(argv[argv.index("--today") + 1])
    else:
        today = datetime.now(timezone(timedelta(hours=8))).date()  # Hong Kong
    prov_end = int(prov[:4]) + 1
    problems = []
    if int(final[:4]) + 1 != int(prov[:4]):
        problems.append(f"FINAL {final} and PROV {prov} are not consecutive years.")
    if today >= date(prov_end, 6, 1):
        problems.append(f"It is {today}: the calculator still shows the bill for {final} final and {prov} provisional tax. "
                        f"Switch FINAL/PROV to the next years once the Budget measures are enacted, and update HOLDOVER_DUE (UPDATING.md).")
    if not (first.year == prov_end - 1 and second.year == prov_end and first < second):
        problems.append(f"HOLDOVER_DUE ({first}, {second}) does not belong to the bill paid in January and April {prov_end}.")
    head = html[:html.find("</head>")]
    llms = LLMS.read_text(encoding="utf-8") if LLMS.exists() else ""
    for name, text in (("index.html <head>", head), ("llms.txt", llms)):
        years = re.findall(r"20\d\d/\d\d", text)
        if years and max(years) != prov:
            problems.append(f"{name} names {max(years)} as the latest year, not {prov}. Update its year range.")
    if llms and final not in llms:
        problems.append(f"llms.txt does not name {final}, the year of the current final tax.")
    for name, text in (("index.html", html), ("llms.txt", llms)):
        for y in sorted(set(re.findall(r"st_comp_(\d{4})_(\d{2})", text))):
            if f"{y[0]}/{y[1]}" != prov:
                problems.append(f"{name} links the IRD calculator for {y[0]}/{y[1]}, not {prov}. Update the st_comp_ links.")
    age = (today - as_of).days
    if age > MAX_AGE_DAYS:
        problems.append(f"DATA_AS_OF is {as_of}, {age} days ago. Re-check rates and allowances against the IRD and update it.")
    if problems:
        for p in problems:
            print("FAIL: " + p)
        return 1
    print(f"PASS: {final} final and {prov} provisional rules, holdover {first} and {second}, checked {as_of} ({age} days ago) are current on {today}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
