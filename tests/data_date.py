"""Move the data date (DATA_AS_OF) and nothing else. Used by .github/workflows/rules-freshness.yml.

    python3 tests/data_date.py 2027-01-04               # write the date and the CSP hash that follows from it
    python3 tests/data_date.py 2027-01-04 --verify REF  # fail unless the commit HEAD differs from REF only by that

--verify is the workflow's safety catch: it blanks the date and the hash in both versions and compares every other
byte, so an automatic run can never publish a changed rate, text or script.
"""
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import csp_hash

ROOT = Path(__file__).resolve().parent.parent
CONSTANT = re.compile(r"(?<=const DATA_AS_OF = ')\d{4}-\d{2}-\d{2}(?=';)")
FOOTER = re.compile(r'(?<=<span id="asOf">稅率及免稅額資料更新至 )\d{4} 年 \d{1,2} 月 \d{1,2} 日(?=</span>)')


def swap(pattern: re.Pattern, new: str, text: str, name: str) -> str:
    text, count = pattern.subn(new, text)
    if count != 1:
        raise SystemExit(f"FAIL: expected {name} once, found {count}")
    return text


def with_date(html: str, constant: str, footer: str) -> str:
    return swap(FOOTER, footer, swap(CONSTANT, constant, html, "DATA_AS_OF"), "the footer date")


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, encoding="utf-8").stdout


def verify(day: date, base: str) -> None:
    changed = git("diff", "--name-status", "--no-renames", base, "HEAD").split()
    if changed != ["M", "_headers", "M", "index.html"] or git("diff", "--summary", base, "HEAD"):
        raise SystemExit(f"FAIL: expected changes to _headers and index.html only, found: {' '.join(changed)}")
    old, new = ({name: git("show", f"{ref}:{name}") for name in ("index.html", "_headers")} for ref in (base, "HEAD"))
    if not CONSTANT.search(old["index.html"]).group() < CONSTANT.search(new["index.html"]).group() == day.isoformat():
        raise SystemExit("FAIL: the new date is not the day of the check, or not later than the old one")
    if new["index.html"] != dated(new["index.html"], day):
        raise SystemExit("FAIL: the two dates in index.html differ")
    blank = lambda name, text: swap(csp_hash.SOURCE, "HASH", with_date(text, "DATE", "DATE") if name == "index.html" else text, f"the CSP hash in {name}")
    for name in old:
        if blank(name, old[name]) != blank(name, new[name]):
            raise SystemExit(f"FAIL: {name} changed in more than the date and the hash")
    print(f"PASS: only the data date ({day}) and the CSP hash changed since {base}")


def dated(html: str, day: date) -> str:
    return with_date(html, day.isoformat(), f"{day.year} 年 {day.month} 月 {day.day} 日")


def main(argv) -> int:
    day = date.fromisoformat(argv[1])
    if "--verify" in argv:
        verify(day, argv[argv.index("--verify") + 1])
        return 0
    path = ROOT / "index.html"
    path.write_text(dated(path.read_text(encoding="utf-8"), day), encoding="utf-8")
    sys.argv = [argv[0], "--write"]
    return csp_hash.main()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
