"""Static privacy checks on index.html and _headers (no dependencies, runs in milliseconds).

The Content Security Policy is what the browser enforces; these checks make sure nobody loosens it
by accident and that the page does not reference anything that would be fetched from elsewhere.
tests/ui_scan.py (privacy_session) checks the same promises in a real browser.

    python3 tests/privacy_static.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"
HEADERS = ROOT / "_headers"

# The whole policy, directive by directive. script-src is checked separately (one SHA-256 hash, see csp_hash.py).
# style-src keeps 'unsafe-inline' for inline styles only; no stylesheet can be loaded from elsewhere.
POLICY = {
    "default-src": "'none'",
    "style-src": "'unsafe-inline'",
    # 'self' lets iPhone fetch /apple-touch-icon.png (same site) when the page is added to the home screen.
    "img-src": "'self' data:",
    "font-src": "'none'",
    # The home-screen manifest (name and icons for Android) is a file on the same site; nothing else may be loaded as one.
    "manifest-src": "'self'",
    "connect-src": "'none'",
    "object-src": "'none'",
    "base-uri": "'none'",
    "form-action": "'none'",
}
HEADER_ONLY = {"frame-ancestors": "'none'"}  # a <meta> CSP cannot carry frame-ancestors
SCRIPT_SRC = re.compile(r"'sha256-[A-Za-z0-9+/]+=*'")

# Markup that makes the browser fetch something by itself. Links (<a href>) only open on a click,
# and og:/twitter: meta tags are read by apps that preview a shared link, not by the page.
EXTERNAL_MARKUP = [
    (r"<script\b[^>]*\bsrc\s*=", "external script"),
    (r"<(?:img|iframe|frame|embed|object|source|video|audio|track|portal|input)\b[^>]*\b(?:src|srcset|data|poster)\s*=", "embedded resource"),
    # rel="alternate" hreflang links only tell search engines about the other language versions; browsers fetch nothing.
    # The home-screen icon and manifest are files on the same site, read when the page is added to a phone's home screen.
    (r"<link\b(?![^>]*\bhref\s*=\s*[\"']data:)(?!\s+rel=\"alternate\" hreflang=\"[\w-]+\" href=\"https://hksalarytax\.pages\.dev/(?:\?lang=(?:hans|en))?\">)(?!\s+rel=\"apple-touch-icon\" sizes=\"180x180\" href=\"/apple-touch-icon\.png\">)(?!\s+rel=\"manifest\" href=\"/manifest\.webmanifest\">)[^>]*>", "link that loads a resource"),
    (r"@import\b", "CSS @import"),
    (r"url\(\s*(?![\"']?data:)", "CSS url() outside data:"),
    (r"<base\b", "<base> element"),
    (r"<meta\b[^>]*http-equiv\s*=\s*[\"']?refresh", "meta refresh"),
    (r"<form\b[^>]*\baction\s*=", "form with an action"),
]

# Browser APIs that send data or keep it on the device. The page uses none of them; the only storage
# access is the removal of the calculator's own legacy keys (purgeLegacyData), which never writes.
FORBIDDEN_JS = [
    (r"\bfetch\s*\(", "fetch()"),
    (r"XMLHttpRequest", "XMLHttpRequest"),
    (r"sendBeacon", "navigator.sendBeacon"),
    (r"WebSocket", "WebSocket"),
    (r"EventSource", "EventSource"),
    (r"RTCPeerConnection", "WebRTC"),
    (r"\b(?:Shared)?Worker\s*\(|importScripts|serviceWorker", "workers"),
    (r"\bimport\s*\(", "dynamic import()"),
    (r"\.src\s*=|\bnew\s+Image\b|srcdoc|window\.open\s*\(", "loading or opening an address from script"),
    (r"\bindexedDB\b|openDatabase", "IndexedDB / Web SQL"),
    (r"document\.cookie|cookieStore", "cookies"),
    (r"\bcaches\s*\.", "Cache Storage"),
    (r"\.setItem\s*\(|\b(?:local|session)Storage\s*(?:\.\s*\w+\s*=|\[[^\]]+\]\s*=(?!=))", "writing to Web Storage"),
]

problems = []


def bad(msg):
    problems.append(msg)
    print("FAIL:", msg)


def parse_policy(text, where):
    out = {}
    for part in text.split(";"):
        bits = part.split()
        if not bits:
            continue
        name, values = bits[0].lower(), " ".join(bits[1:])
        if name in out:
            bad(f"{where}: CSP directive {name} appears twice")
        out[name] = values
    return out


def check_policy(policy, where, expected):
    for name, want in expected.items():
        if policy.get(name) != want:
            bad(f"{where}: CSP {name} is {policy.get(name)!r}, expected {want!r}")
    script = policy.get("script-src", "")
    if not SCRIPT_SRC.fullmatch(script):
        bad(f"{where}: CSP script-src must be exactly one 'sha256-…' hash, found {script!r}")
    allowed = set(expected) | {"script-src"}
    for name, value in policy.items():
        if name not in allowed:
            bad(f"{where}: unexpected CSP directive {name} {value!r} (add it to POLICY in tests/privacy_static.py only after review)")
        if re.search(r"https?:|wss?:|\*|'unsafe-eval'|'wasm-unsafe-eval'|'strict-dynamic'|blob:|filesystem:", value):
            bad(f"{where}: CSP {name} allows a remote or unsafe source: {value!r}")


def main():
    html = HTML.read_text(encoding="utf-8")

    # 1. The page's own policy (<meta>, applies online and to the offline download).
    metas = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)">', html)
    if len(metas) != 1:
        bad(f"index.html: expected one CSP <meta>, found {len(metas)}")
    else:
        head = html[: html.find("</head>")]
        if '<meta http-equiv="Content-Security-Policy"' not in head or head.find("Content-Security-Policy") > head.find("<style"):
            bad("index.html: the CSP <meta> must sit in <head> before any style or script")
        check_policy(parse_policy(metas[0], "index.html"), "index.html", POLICY)

    # 2. The live site's policy (_headers, applies to every path including /download).
    rules, path = {}, None
    for line in HEADERS.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            path = line.strip()
            rules.setdefault(path, {})
        elif path and ":" in line:
            name, value = line.strip().split(":", 1)
            rules[path][name.strip().lower()] = value.strip()
    header = rules.get("/*", {}).get("content-security-policy")
    if not header:
        bad("_headers: no Content-Security-Policy for /*")
    else:
        live = parse_policy(header, "_headers")
        check_policy(live, "_headers", {**POLICY, **HEADER_ONLY})
        if metas and {k: v for k, v in live.items() if k not in HEADER_ONLY} != parse_policy(metas[0], "index.html"):
            bad("_headers and index.html carry different CSPs (apart from frame-ancestors)")
    for other, values in rules.items():
        if other != "/*" and "content-security-policy" in values:
            bad(f"_headers: {other} overrides the CSP; keep a single policy on /*")

    # 3. Nothing in the markup that the browser would fetch by itself.
    i = html.find("<script>")
    j = html.find("</script>", i)
    script = html[i:j]
    for pattern, what in EXTERNAL_MARKUP:
        for m in re.finditer(pattern, html, re.I):
            if i <= m.start() < j:
                continue  # the script is checked below
            line = html.count("\n", 0, m.start()) + 1
            bad(f"index.html:{line}: {what}: {m.group(0)[:100]!r}")

    # The JSON-LD block must be plain data (browsers do not run it): exactly one, valid JSON, in <head>.
    blocks = re.findall(r'<script type="application/ld\+json">([^<]*)</script>', html)
    others = re.findall(r"<script\b(?![^>]*>)|<script\s+(?!type=\"application/ld\+json\">)[^>]*>", html)
    if len(blocks) > 1 or others:
        bad("index.html: only one plain <script> and one JSON-LD data block are allowed")
    for b in blocks:
        try:
            json.loads(b)
        except ValueError as e:
            bad(f"index.html: the JSON-LD block is not valid JSON ({e})")
    if blocks and html.find("application/ld+json") > html.find("</head>"):
        bad("index.html: the JSON-LD block must sit in <head>")

    # 4. No network or storage API in the script.
    for pattern, what in FORBIDDEN_JS:
        for m in re.finditer(pattern, script):
            line = html.count("\n", 0, i + m.start()) + 1
            bad(f"index.html:{line}: script uses {what}: {script[max(0, m.start() - 30):m.end() + 30]!r}")

    if problems:
        print(f"\n{len(problems)} privacy check(s) failed")
        return 1
    print("PASS: strict CSP in index.html and _headers, no external resources, no network or storage APIs in the script")
    return 0


if __name__ == "__main__":
    sys.exit(main())
