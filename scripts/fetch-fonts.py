#!/usr/bin/env python3
"""
Download the PRISM fonts locally so overlays work fully offline.

Fetches the Google Fonts CSS for every family the PRISM sets use (see CSS_URL),
downloads every woff2 it references into ../fonts/, and
rewrites ../fonts/prism-fonts.css with local @font-face rules (preserving each
weight and unicode-range exactly as Google serves them).

Standard library only. Run on YOUR machine (the build sandbox can't reach the
font CDN). Re-runnable; safe to commit the results.
"""
import os
import re
import sys
import urllib.request

# Holo (1.x): Space Grotesk + JetBrains Mono.  Signal: Chakra Petch (+ JetBrains
# Mono).  Soft Holo: Sora + Nunito.  Haunt: Cinzel +
# Cinzel Decorative (+ Nunito).  Kindling: Fraunces (+ Nunito).  One file
# serves every set; browsers only download the faces a scene actually uses.
#
# Fraunces is requested as static instances with its SOFT and WONK axes baked
# in (opsz 144, SOFT 100, WONK 1): the soft, slightly wonky cut is the whole
# point of using it, and a static file keeps it working in OBS's CEF without
# font-variation-settings.
FRAUNCES = "Fraunces:ital,opsz,wght,SOFT,WONK@0,144,700,100,1;0,144,900,100,1;1,144,600,100,1"
CSS_URL = ("https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700"
           "&family=JetBrains+Mono:wght@400;500;600;700"
           "&family=Chakra+Petch:wght@500;600;700"
           "&family=Sora:wght@400;600;800"
           "&family=Nunito:wght@600;700;800"
           "&family=Cinzel:wght@700;900"
           "&family=Cinzel+Decorative:wght@700;900"
           "&family=" + FRAUNCES + "&display=swap")
# a modern browser UA so Google returns woff2 (not ttf)
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

FONTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
FONTS_DIR = os.path.abspath(FONTS_DIR)


def _get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read() if binary else r.read().decode("utf-8")


def slug(family):
    return re.sub(r"[^a-z0-9]+", "-", family.lower()).strip("-")


def main():
    # --family NAME (repeatable): fetch only these families and MERGE them into
    # the existing prism-fonts.css, leaving every other family's files and
    # rules untouched. Google re-cuts its files now and then, so a full
    # re-fetch churns every woff2 in the repo for no visible change.
    only = set()
    args = sys.argv[1:]
    while args:
        a = args.pop(0)
        if a == "--family" and args:
            only.add(args.pop(0))
        else:
            sys.exit("usage: fetch-fonts.py [--family NAME ...]")
    os.makedirs(FONTS_DIR, exist_ok=True)
    print("Fetching font CSS from Google...")
    css = _get(CSS_URL)

    blocks = re.findall(r"@font-face\s*{[^}]*}", css, re.S)
    if not blocks:
        sys.exit("No @font-face blocks found. Google may have changed its format.")

    out, counters, downloaded, seen = [], {}, 0, {}
    for b in blocks:
        fam = re.search(r"font-family:\s*'([^']+)'", b)
        wgt = re.search(r"font-weight:\s*(\d+)", b)
        sty = re.search(r"font-style:\s*(\w+)", b)
        url = re.search(r"src:\s*url\(([^)]+)\)\s*format\('woff2'\)", b)
        rng = re.search(r"unicode-range:\s*([^;]+);", b)
        if not (fam and wgt and url):
            continue
        family, weight, src = fam.group(1), wgt.group(1), url.group(1).strip("'\"")
        style = sty.group(1) if sty else "normal"
        if only and family not in only:
            continue
        # italic faces get their own names; normal ones keep the historic
        # names, so re-running never renames a file a set already ships
        key = "%s-%s%s" % (slug(family), weight, "" if style == "normal" else "-" + style)
        if src in seen:
            # Variable families (Fraunces) answer several weights with the
            # SAME file. Point every weight at the first copy: one download,
            # one cache entry, no duplicate woff2s in the repo.
            fname = seen[src]
        else:
            counters[key] = counters.get(key, 0) + 1
            fname = seen[src] = "%s-%d.woff2" % (key, counters[key])
            print("  downloading %s  (%s %s %s)" % (fname, family, weight, style))
            with open(os.path.join(FONTS_DIR, fname), "wb") as f:
                f.write(_get(src, binary=True))
            downloaded += 1

        rule = ("@font-face{font-family:'%s';font-style:%s;font-weight:%s;"
                "font-display:swap;src:url('%s') format('woff2');" % (family, style, weight, fname))
        if rng:
            rule += "unicode-range:%s;" % rng.group(1).strip()
        rule += "}"
        out.append(rule)

    if only:
        missing = only - set(re.findall(r"font-family:'([^']+)'", "\n".join(out)))
        if missing:
            sys.exit("Google returned nothing for: %s" % ", ".join(sorted(missing)))
        css_path = os.path.join(FONTS_DIR, "prism-fonts.css")
        with open(css_path, "r", encoding="utf-8") as f:
            old = f.read().splitlines()
        kept = [l for l in old if not any("font-family:'%s';" % fam in l for fam in only)]
        with open(css_path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(kept).rstrip("\n") + "\n" + "\n".join(out) + "\n")
        print("Done: %d woff2 files merged into prism-fonts.css (%s)" % (downloaded, ", ".join(sorted(only))))
        return

    header = ("/* PRISM fonts: LOCAL (generated by scripts/fetch-fonts.py).\n"
              "   Delete this file's contents and restore the Google @import to\n"
              "   go back online. */\n")
    with open(os.path.join(FONTS_DIR, "prism-fonts.css"), "w", encoding="utf-8") as f:
        f.write(header + "\n".join(out) + "\n")

    print("Done: %d woff2 files -> %s" % (downloaded, FONTS_DIR))
    print("prism-fonts.css rewritten to use them. Commit the fonts + css.")


if __name__ == "__main__":
    main()
