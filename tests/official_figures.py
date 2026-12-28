"""Compare every figure in the calculator's tax rules with the official pages that publish it.

Runs daily from .github/workflows/rules-freshness.yml. Only when it passes may the Monday run move DATA_AS_OF
(tests/data_date.py), so nothing here counts as a match unless it was read and is equal: a page that cannot be
read, a sentence or table line that is missing or worded differently, and a line the script does not know all fail.

    python3 tests/official_figures.py              # needs pdftotext (poppler-utils) and node
    python3 tests/official_figures.py --self-test  # also alter every figure and every line, and check that each is caught

How it compares: the script writes out what each page should say from the calculator's own figures, then looks for
exactly that. The IRD table (PAM 61) is compared whole, word for word, apart from its edition month, so a new row,
year or note stops the date as well as a changed amount.

After a yearly update, edit COLUMNS and the "Year of Assessment" lines below to follow the new table.
"""
import copy
import html as htmllib
import http.client
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HTML = Path(__file__).resolve().parent.parent / "index.html"
TABLE = "https://www.ird.gov.hk/eng/pdf/pam61e.pdf"
HOLDOVER = "https://www.ird.gov.hk/eng/faq/hpt.htm"
HOUSING = "https://www.ird.gov.hk/eng/tax/ere_house_missing_test.htm"
DONATIONS = "https://www.ird.gov.hk/eng/faq/acd.htm"
MPF = "https://www.mpfa.org.hk/en/MPF-system/mandatory-contributions/employees"
TREASURY = "https://www.fstb.gov.hk/en/financial_ser/MPF-system.htm"
NAMES = {TABLE: "稅務局免稅額、扣除及稅率表", HOLDOVER: "稅務局暫繳稅緩繳 FAQ", HOUSING: "稅務局居所福利",
         DONATIONS: "稅務局慈善捐款 FAQ", MPF: "積金局僱員供款",
         TREASURY: "財庫局強積金制度"}
# Each figure needs one page that was read. The MPF figures have two official pages, because the MPFA site often does
# not answer GitHub's machines; whichever of the two can be read must match.
GROUPS = [(TABLE,), (HOLDOVER,), (HOUSING,), (DONATIONS,), (MPF, TREASURY)]
WAITS = (0, 30, 120, 300, 600)  # seconds before each round of tries

# Columns of the IRD table and the years each one covers.
COLUMNS = [("2020/21", "2021/22"), ("2022/23",), ("2023/24",), ("2024/25", "2025/26"), ("2026/27",)]


# ---------- the calculator's side

def once(pattern: str, text: str, name: str):
    found = re.findall(pattern, text, re.S)
    if len(found) != 1:
        raise SystemExit(f"FAIL: expected {name} once in index.html, found {len(found)}")
    return found[0]


def calculator_figures(html: str) -> dict:
    """The TAX RULES block run by node, plus the two sets of figures the engine keeps outside it."""
    block = once(r"(const FINAL = '.*?)/\* =+\s+2\. TEXT IN THREE LANGUAGES", html, "the TAX RULES block")
    script = block + """
      const years = {};
      for (const y in Y) { years[y] = {...Y[y], cap: {}}; for (const k in Y[y].cap) years[y].cap[k] = Y[y].cap[k]; }
      process.stdout.write(JSON.stringify({PROV, HOLDOVER_DUE, RULES, years}));"""
    out = subprocess.run(["node", "-"], input=script, capture_output=True, text=True, timeout=30)
    if out.returncode:
        raise SystemExit("FAIL: could not run the TAX RULES block\n" + out.stderr)
    figures = json.loads(out.stdout)
    flat, two, one = once(r"\[\[0,ui\.none\],\[([\d.]+),h\.flat\],\[([\d.]+),h\.two\],\[([\d.]+),h\.one\]\]", html, "the housing rates")
    figures["housing"] = {"flat": float(flat), "two": float(two), "one": float(one)}
    figures["donationMin"] = int(once(r">= (\d+)\) \? v\('don'\) : 0", html, "the least donation"))
    return figures


# ---------- what the pages should say

def money(n) -> str:
    return f"{n:,.0f}" if float(n).is_integer() else f"{n:,}"


def pct(x) -> str:
    return f"{round(x * 100, 6):g}%"


def day(iso: str) -> str:
    y, m, d = map(int, iso.split("-"))
    return f"{d} {'January February March April May June July August September October November December'.split()[m - 1]} {y}"


def expected_table(f: dict):
    """The IRD table as `pdftotext -raw` prints it, filled with the calculator's figures. Returns (lines, problems)."""
    years, rules, problems = f["years"], f["RULES"], []
    if list(years) != [y for column in COLUMNS for y in column]:
        problems.append("計算器的年度與程式認識的稅務局表格欄目不同，要更新 COLUMNS。")
        return [], problems
    if f["PROV"] != COLUMNS[-1][-1]:
        problems.append(f"PROV 是 {f['PROV']}，不是表格最後一年。")

    def row(label, value, shown=lambda y: True):
        cells = []
        for column in COLUMNS:
            texts = list(dict.fromkeys(value(years[y]) if shown(years[y]) else "-" for y in column))
            cells.append("／".join(texts))
        return " ".join([label, *cells])

    def since(flag):
        """First year with the flag, when every later year has it too."""
        on = [y for y in years if flag(years[y])]
        if not on or on != list(years)[-len(on):]:
            problems.append("計算器內某項新規則不是由某年起一直適用，與表格不符。")
            return "?"
        return on[0]

    of = lambda key: lambda y: money(y[key])
    cap = lambda key: lambda y: money(y["cap"][key])
    adc, rent, ars = (lambda y: y["adc"]), (lambda y: y["rentEnabled"]), (lambda y: y["arsEnabled"])
    parent60 = "Parent / grandparent aged 60 or above or is eligible to claim an allowance"
    parent55 = "Parent / grandparent aged 55 or above but below 60"
    scheme = "under the Government’s Disability Allowance Scheme"
    heads = lambda title: [title + " 2020/21 and 2024/25 and 2026/27 and",
                           "Year of Assessment 2021/22 2022/23 2023/24 2025/26 onwards #", "$ $ $ $ $"]
    lines = ["Allowances, Deductions and Tax Rate Table", *heads("1. Allowances"),
             row("Basic Allowance", of("basic")),
             row("Married Person’s Allowance", of("married")),
             row("Child Allowance (For each of the 1st to 9th child)", of("child")),
             row("For each child born during the year, the Child Allowance will be increased by (Note)", of("newb")),
             row("Dependent Brother or Sister Allowance (For each dependant)", cap("sib")),
             "Dependent Parent and Dependent Grandparent Allowance (For each dependant)",
             row(parent60, of("p60")), scheme, row(parent55, of("p55")),
             "Additional Dependent Parent and Dependent Grandparent Allowance",
             row(parent60, of("p60")), scheme, row(parent55, of("p55")),
             row("Single Parent Allowance", of("single")),
             row("Personal Disability Allowance", cap("dis")),
             row("Disabled Dependant Allowance (For each dependant)", cap("dis")),
             *heads("2. Deductions – Maximum Limits"),
             row("Expenses of Self-Education", cap("edu")),
             row("Elderly Residential Care Expenses", of("eld")),
             row("Home Loan Interest : Basic", cap("home")),
             row(": Additional", cap("homeKid"), adc),
             row("Mandatory Contributions to Recognized Retirement Schemes", cap("mpf")),
             row("Qualifying Premiums Paid under Voluntary Health Insurance Scheme (VHIS) Policy", cap("vhis")),
             "(For each insured person)",
             row("Qualifying Annuity Premiums and Tax Deductible MPF Voluntary Contributions", cap("tvc")),
             row("Domestic Rents Deduction : Basic", cap("home"), rent),
             row(": Additional", cap("homeKid"), adc),
             "Approved Charitable Donations",
             row("[(Income – Allowable Expenses – Depreciation Allowances) x Percentage ]", lambda y: pct(y["cap"]["donPct"])),
             row("Assisted Reproductive (AR) Service Expenses", cap("ars"), ars),
             "3. Calculation of Tax Payable",
             "Tax payable is calculated at progressive rates on your net chargeable income or at standard rate on your net income (before deduction of the allowances),",
             "whichever is lower. It is further reduced by the tax reduction, subject to a maximum.",
             "Net Chargeable Income = Income – Deductions – Allowances",
             "Year of Assessment",
             "Net Chargeable Income Rate Tax Net Chargeable Income Rate Tax",
             "$ $ $ $"]
    # Progressive bands: the same on both sides of the table.
    both = lambda text: f"{text} {text}"
    band, total = rules["bw"], 0
    for i, rate in enumerate(rules["rates"][:-1]):
        tax = round(band * rate, 6)
        total += tax
        lines.append(("On the First " if i == 0 else "On the Next ") + both(f"{money(band)} {pct(rate)} {money(tax)}"))
        if i:
            lines.append(both(f"{money(band * (i + 1))} {money(total)}"))
    lines += ["Remainder " + both(pct(rules["rates"][-1])),
              f"Standard Rate {pct(rules['std'])} -",
              "Two-tiered Standard Rates",
              f"On the first ${money(rules['stdCut'])} of net income - {pct(rules['std'])}",
              f"Remainder - {pct(rules['std2'])}",
              "Tax Reduction",
              "Year of Assessment % of Tax Reduction Maximum Per Case ($) Applicable Tax Types"]
    # One-off reductions: one line per amount; the first two years share a line in the table.
    for column in (COLUMNS[0], *[(y,) for column in COLUMNS[1:] for y in column]):
        known = [years[y]["redKnown"] for y in column]
        if any(years[y]["red"] and not years[y]["redKnown"] for y in column):
            problems.append(f"{column[0]} 未公布寬減，計算器卻有寬減金額。")
        if all(known):
            amount = "／".join(dict.fromkeys(money(years[y]["red"]) for y in column))
            lines.append(f"{' and '.join(column)} 100% {amount} profits tax, salaries tax and tax under personal assessment")
        elif any(known):
            problems.append(f"{' 及 '.join(column)} 的寬減狀態不一致。")
    if {y["newbYears"] for y in years.values()} != {1, 2}:
        problems.append("新生嬰兒額外免稅額的年數與表格附註不同。")
    tier = since(lambda y: y["standardTier"])
    before = list(years)[max(0, list(years).index(tier) - 1)] if tier in years else "?"
    lines += ["# until superseded PAM 61(e)",
              f"Note: Starting from the year of assessment {since(lambda y: y['newbYears'] == 2)}, a taxpayer is entitled to an additional "
              "Child Allowance for each child in the first two years following childbirth. EDITION",
              f"{next(iter(years))} to {before} {tier} and onwards #",
              "Salaries Tax /", "Personal Assessment", "Allowances, Deductions", "and", "Tax Rate Table",
              "Inland Revenue Department", "The Government of the Hong Kong Special Administrative Region",
              "of the People’s Republic of China"]
    return lines, problems


def expected_sentences(f: dict):
    """(page, what it is, sentence). Text in [[ ]] comes from the calculator; the rest is the page's wording."""
    due, home, rules = f["HOLDOVER_DUE"], f["housing"], f["RULES"]
    return [
        (HOLDOVER, "緩繳申請限期",
         "in respect of all or a part of the 1st instalment of tax, you should lodge an application for holdover on or before "
         f"[[{day(due['first'])}]]. Any holdover application in connection with the 2nd instalment of tax should be lodged on or before [[{day(due['second'])}]]."),
        (HOUSING, "僱主提供居所的租值比率",
         f"A residential unit / serviced apartment [[{pct(home['flat'])}]] 2 rooms in a hotel, hostel or boarding house [[{pct(home['two'])}]] "
         f"1 room in a hotel, hostel or boarding house [[{pct(home['one'])}]]"),
        (DONATIONS, "捐款最低總額", f"The aggregate of your donation must not be less than $[[{money(f['donationMin'])}]]."),
        (MPF, "強積金供款率", f"mandatory contributions of [[{pct(rules['mpfRate'])}]] of the employee’s relevant income"),
        (MPF, "強積金有關入息上下限",
         f"For monthly paid employees, the current minimum and maximum relevant income levels are $[[{money(rules['mpfMin'])}]] and $[[{money(rules['mpfMax'])}]] respectively."),
        (TREASURY, "強積金供款率及有關入息上下限",
         f"regular mandatory contributions to an MPF scheme calculated at [[{pct(rules['mpfRate'])}]] of the relevant income of the employee / self-employed persons, "
         f"subject to the statutory minimum and maximum relevant income levels which stand at $[[{money(rules['mpfMin'])}]] and $[[{money(rules['mpfMax'])}]] respectively for monthly paid employees."),
    ]


# ---------- reading and comparing

class Unreadable(Exception):
    """final: refused, moved or gone, so asking again is pointless."""
    def __init__(self, reason: str, final: bool = False):
        super().__init__(reason)
        self.final = final


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "HKSalaryTax-rates-check/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            if response.url != url:
                raise Unreadable(f"網址轉去了 {response.url}", final=True)
            return response.read(8_000_000)
    except urllib.error.HTTPError as error:
        raise Unreadable(f"HTTP {error.code}", final=error.code < 500)
    except (OSError, http.client.HTTPException) as error:
        raise Unreadable(str(error) or type(error).__name__)


def read_pages(read=None, waits=WAITS):
    """Every page's text; pages of a group with none read are tried again in later rounds. Returns (pages, {url: Unreadable})."""
    pages, failed = {}, {}
    for wait in waits:
        left = [url for group in GROUPS if not any(url in pages for url in group)
                for url in group if not (url in failed and failed[url].final)]
        if not left:
            break
        time.sleep(wait)
        for url in left:
            try:
                pages[url] = (read or page_text)(url)
                failed.pop(url, None)
            except Unreadable as error:
                failed[url] = error
    return pages, failed


def unread(pages: dict, failed: dict) -> list:
    """Groups of which no page could be read."""
    return [(url, f"讀不到這一頁：{failed[url]}") for group in GROUPS if not any(url in pages for url in group) for url in group]


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\u200b", "")).strip()


def page_text(url: str) -> str:
    """PDF: one line per table line. HTML: the words of the page on one line."""
    data = download(url)
    if url.endswith(".pdf"):
        out = subprocess.run(["pdftotext", "-raw", "-enc", "UTF-8", "-", "-"], input=data, capture_output=True, timeout=60)
        if out.returncode:
            raise Unreadable("不是可以讀取的 PDF")
        return "\n".join(filter(None, map(squash, out.stdout.decode("utf-8").splitlines())))
    text = re.sub(r"(?is)<!--.*?-->|<(script|style|noscript)\b.*?</\1>", " ", data.decode("utf-8", "replace"))
    return squash(htmllib.unescape(re.sub(r"<[^>]+>", " ", text)))


EDITION = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) 20\d\d$")


def compare_table(f: dict, text: str) -> list:
    want, problems = expected_table(f)
    got = [EDITION.sub("EDITION", line) if line.startswith("Note:") else line for line in text.splitlines()]
    if got == want or not want:
        return problems
    import difflib
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, want, got, autojunk=False).get_opcodes():
        if op != "equal":
            problems.append("稅率表不同。\n  計算器：" + (" ⏎ ".join(want[a1:a2]) or "（沒有這一行）")
                            + "\n  稅務局：" + (" ⏎ ".join(got[b1:b2]) or "（沒有這一行）"))
    return problems


def compare_sentence(what: str, sentence: str, text: str) -> list:
    parts = re.split(r"\[\[(.*?)\]\]", sentence)
    pattern = "".join(re.escape(p) if i % 2 == 0 else r"([\w,.%]+(?: \w+ \d{4})?)" for i, p in enumerate(parts))
    found = set(re.findall(pattern, text))
    if not found:
        return [f"{what}：網頁上找不到原來那句，可能改了寫法。"]
    want = tuple(parts[1::2])
    return [f"{what}不同。\n  計算器：{'、'.join(want)}\n  官方網頁：{'、'.join(got)}"
            for got in ((g,) if isinstance(g, str) else g for g in sorted(found)) if got != want]


def check(f: dict, pages: dict) -> list:
    """Every difference between the calculator and the pages that were read, as (page, message)."""
    problems = [(TABLE, p) for p in compare_table(f, pages[TABLE])] if TABLE in pages else []
    for url, what, sentence in expected_sentences(f):
        if url in pages:
            problems += [(url, p) for p in compare_sentence(what, sentence, pages[url])]
    return problems


# ---------- does the check really notice?

def leaves(node, path=()):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from leaves(value, path + (key,))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from leaves(value, path + (i,))
    else:
        yield path, node


def unused(f: dict, path: tuple) -> bool:
    """A cap for a deduction that did not exist in that year: the engine never reads it, the table shows a dash."""
    if path[0] != "years" or path[2] != "cap":
        return False
    year = f["years"][path[1]]
    return (path[3] == "homeKid" and not year["adc"]) or (path[3] == "ars" and not year["arsEnabled"])


def self_test(f: dict, pages: dict) -> int:
    """Alter each figure of the calculator, then each line, figure and page of the official text. All must be caught."""
    missed, tried, skipped = [], 0, []
    for path, value in leaves(f):
        if unused(f, path):
            skipped.append(".".join(map(str, path)))
            continue
        changed = copy.deepcopy(f)
        node = changed
        for key in path[:-1]:
            node = node[key]
        if isinstance(value, bool):
            node[path[-1]] = not value
        elif isinstance(value, str):
            node[path[-1]] = "2025/26" if "/" in value else value[:-1] + ("1" if value[-1] != "1" else "2")
        else:
            node[path[-1]] = round(value + (0.01 if 0 < value < 1 else 1), 6)
        tried += 1
        if not check(changed, pages):
            missed.append(f"calculator {'.'.join(map(str, path))}: {value} -> {node[path[-1]]}")
    def down(urls):
        def read(asked):
            if asked in urls or asked not in pages:
                raise Unreadable("timed out")
            return pages[asked]
        return read
    for group in GROUPS:  # figures whose pages all stay down are reported as unread, never passed over
        tried += 1
        if not unread(*read_pages(down(group), (0, 0))):
            missed.append(f"{NAMES[group[0]]}: page down")
    altered = [(url, "empty page", "") for url in pages]
    lines = pages[TABLE].splitlines()
    for i, line in enumerate(lines):
        altered.append((TABLE, f"line removed: {line[:60]}", "\n".join(lines[:i] + lines[i + 1:])))
        altered.append((TABLE, f"line added after: {line[:60]}", "\n".join(lines[:i + 1] + ["New Allowance 1,000"] + lines[i + 1:])))
        for m in re.finditer(r"\d", EDITION.sub("", line)):
            digit = str((int(m.group()) + 1) % 10)
            altered.append((TABLE, f"digit {m.start()} in: {line[:60]}", "\n".join(lines[:i] + [line[:m.start()] + digit + line[m.end():]] + lines[i + 1:])))
    for url, what, sentence in expected_sentences(f):
        if url not in pages:
            continue
        plain = sentence.replace("[[", "").replace("]]", "")
        altered.append((url, what + " removed", pages[url].replace(plain, "")))
        for m in re.finditer(r"\[\[(.*?)\]\]", sentence):
            shift = sentence[:m.start()].count("[[") * 4
            at = m.start() - shift
            old = m.group(1)
            new = str((int(old[0]) + 1) % 10) + old[1:]
            altered.append((url, f"{what}: {old} -> {new}", pages[url].replace(plain, plain[:at] + new + plain[at + len(old):])))
    for url, what, text in altered:
        tried += 1
        if text == pages[url] or not check(f, {**pages, url: text}):
            missed.append(f"{NAMES[url]}: {what}")
    for m in missed:
        print("MISSED:", m)
    print(f"Self-test: {tried - len(missed)}/{tried} alterations caught. Not in use that year, so not compared: {', '.join(skipped) or 'none'}.")
    return len(missed)


def output_title(title: str) -> None:
    """Becomes the name of the workflow's result job, which is what the email about a failed run shows."""
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"title={title}\n")


def report(title: str, problems: list) -> None:
    """Plain output, plus a GitHub annotation and the run's summary page."""
    output_title(title)
    print(f"FAIL: {title}")
    for url, text in problems:
        print(f"- {NAMES[url]} {url}\n  {text}")
    if os.environ.get("GITHUB_ACTIONS"):
        body = "\n".join(f"{NAMES[url]}：{text}" for url, text in problems)
        print(f"::error title={title}::" + body.replace("%", "%25").replace("\r", "").replace("\n", "%0A"))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write(f"## {title}\n\n網站沒有改動，資料日期維持不變。\n\n")
            for url, text in problems:
                out.write(f"**[{NAMES[url]}]({url})**\n\n```\n{text}\n```\n\n")


def main(argv) -> int:
    figures = calculator_figures(HTML.read_text(encoding="utf-8"))
    pages, failed = read_pages()
    # What could be read is compared even when another page is down, so a changed figure is never hidden by an outage.
    problems = check(figures, pages)
    missing = unread(pages, failed)
    for url, error in failed.items():
        print(f"Not read: {NAMES[url]} {url} ({error})")
    if problems:
        report("官方網頁的數字或寫法與計算器不同", problems + missing)
        return 1
    if missing:
        report("有官方網頁讀不到，數字未必有變", missing)
        return 1
    edition = next((m.group() for line in pages[TABLE].splitlines() if line.startswith("Note:") and (m := EDITION.search(line))), "?")
    print(f"PASS: the whole IRD table (edition {edition}) and {sum(url in pages for url, _, _ in expected_sentences(figures))} statements on "
          f"{len(pages) - 1} other official pages match the calculator, {next(iter(figures['years']))} to {figures['PROV']}.")
    if "--self-test" in argv and self_test(figures, pages):
        report("核對程式的自我測試不通過", [(TABLE, "有假的改動沒有被發現，詳情見記錄。")])
        return 1
    output_title("官方網頁的數字與計算器相同")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
