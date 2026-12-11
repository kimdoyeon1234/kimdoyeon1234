"""Remove the star / fork counters from the 3D contribution SVG."""
import re, sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read()
for d in ("M8 .25", "M5 3.25"):  # star icon, fork icon
    s = re.sub(
        r'<g transform="translate\([^"]*\), scale\(2\)"><path [^>]*d="' + re.escape(d) + r'[^"]*"[^>]*></path></g>'
        r'<text[^>]*>[^<]*<title>[^<]*</title></text>',
        "", s, count=1)
open(p, "w", encoding="utf-8").write(s)
