import re, sys

path = r"C:\Users\s2004\Desktop\kalos-tracker-ghpages\index.html"
html = open(path, encoding="utf-8").read()

required = [
    "function openLocationModal(",
    "function parseChecklistItem(",
    "function formatChecklistItemHTML(",
    "function escapeHtml(",
    "function applyActiveGameData(",
    "function switchGame(",
    "const LOCATIONS_X",
    "const LOCATIONS_EMERALD",
    "const POKEDEX_X",
    "const POKEDEX_EMERALD",
    "data-item-id=\"${it.id}\"",
    "id=\"gameSelect\"",
    "id=\"modalBody\"",
    "kalos_100_tracker_pkx_v4",
]

missing = [s for s in required if s not in html]
print("== Smoke check ==")
print(f"size={len(html)} chars")
print("missing:", missing if missing else "none")

# basic script tag balance
opens = len(re.findall(r"<script\b", html, re.I))
closes = len(re.findall(r"</script>", html, re.I))
print(f"script_tags={opens}/{closes}")

# duplicate IDs in static HTML (simple heuristic, ignore template placeholders)
ids = [i for i in re.findall(r'''\bid="([^"]+)"''', html) if "${" not in i]
dups = sorted({i for i in ids if ids.count(i) > 1})
print("duplicate_html_ids:", dups[:20] if dups else "none")

ok = not missing and opens == closes and not dups
print("result:", "OK" if ok else "WARN/FAIL")
sys.exit(0 if ok else 1)
