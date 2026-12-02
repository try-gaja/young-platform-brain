#!/usr/bin/env bash
# mkdoc.sh, the mirror leg of competitor-watch, variant messaging.
#
#   mkdoc.sh <markdown file> <output dir>
#
# Writes <output dir>/report.html from the report without its frontmatter, through pandoc
# when it is installed and as escaped plain text otherwise, and prints two lines:
#   html: <path of the HTML>
#   hash: <SHA-256 of the body below the frontmatter>
# The Document store's connector uploads the HTML; the hash goes into the report's
# `mirrors:` field, the value the mirror-fresh check of brain-lint recomputes. Nothing
# is written inside the repository: the output dir is a scratch folder outside it.
set -euo pipefail

MD="${1:?markdown file}"; OUT="${2:?output dir}"
[ -f "$MD" ] || { printf 'STOP: %s does not exist\n' "$MD" >&2; exit 2; }
mkdir -p "$OUT"

# The frontmatter is repository metadata and never travels to the surface.
python3 - "$MD" "$OUT/body.md" <<'PY'
import hashlib, re, sys
text = open(sys.argv[1], encoding="utf-8").read()
parts = text.split("---\n", 2)
body = parts[2] if text.startswith("---\n") and len(parts) == 3 else text
open(sys.argv[2], "w", encoding="utf-8").write(body)
print("hash: " + hashlib.sha256(body.encode()).hexdigest())
PY

if command -v pandoc >/dev/null; then
  pandoc "$OUT/body.md" -f gfm -t html5 --standalone --metadata title="Competitor messaging report" \
    -o "$OUT/report.html"
else
  python3 - "$OUT/body.md" "$OUT/report.html" <<'PY'
import html, sys
body = open(sys.argv[1], encoding="utf-8").read()
open(sys.argv[2], "w", encoding="utf-8").write("<html><body><pre>" + html.escape(body) + "</pre></body></html>\n")
PY
fi
printf 'html: %s\n' "$OUT/report.html"
