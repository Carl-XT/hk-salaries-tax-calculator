"""Keep the Content Security Policy's script hash in step with the page's one inline script.

The CSP allows only the script whose SHA-256 it names, so any edit inside <script>...</script>
changes the hash that index.html (meta tag) and _headers (live site) must carry.

    python3 tests/csp_hash.py          # check: exit 1 and print the fix if either file is stale
    python3 tests/csp_hash.py --write  # update both files in place
"""
import base64
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"
HEADERS = ROOT / "_headers"
SOURCE = re.compile(r"script-src '(?:unsafe-inline|sha256-[A-Za-z0-9+/=]+)'")


# The one JSON-LD block in <head> is data for search engines: browsers never run it, so the CSP needs no hash for it.
DATA_BLOCK = re.compile(r'<script type="application/ld\+json">[^<]*</script>')


def script_hash(html: str) -> str:
    html = DATA_BLOCK.sub("", html, count=1)
    blocks = re.findall(r"<script>(.*?)</script>", html, re.S)
    if len(blocks) != 1 or "<script " in html:
        raise SystemExit("Expected exactly one plain <script> block in index.html")
    digest = hashlib.sha256(blocks[0].encode("utf-8")).digest()
    return "sha256-" + base64.b64encode(digest).decode()


def main() -> int:
    html = HTML.read_text(encoding="utf-8")
    headers = HEADERS.read_text(encoding="utf-8")
    want = f"script-src '{script_hash(html)}'"
    stale = []
    for path, text in ((HTML, html), (HEADERS, headers)):
        found = SOURCE.findall(text)
        if len(found) != 1:
            raise SystemExit(f"{path.name}: expected one script-src directive, found {len(found)}")
        if found[0] != want:
            stale.append((path, text))
    if not stale:
        print(f"PASS: CSP {want} matches the inline script in index.html and _headers")
        return 0
    if "--write" in sys.argv:
        for path, text in stale:
            path.write_text(SOURCE.sub(want, text), encoding="utf-8")
            print(f"Updated {path.name}: {want}")
        return 0
    for path, _ in stale:
        print(f"FAIL: {path.name} does not carry {want}")
    print("The inline script changed. Run: python3 tests/csp_hash.py --write")
    return 1


if __name__ == "__main__":
    sys.exit(main())
