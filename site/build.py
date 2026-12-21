# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""The evidence site: the repository's front pages, its receipts and every three-run table of the engine that stands, as
plain HTML a search engine, an AI crawler or a person reads without running anything (GitHub Pages).

Nothing is written by hand here: each page is rendered from the Markdown the repository already keeps, its links pointed at
the rendered page where there is one and at the file on GitHub where there is not. Every page carries the legal notice at
its top and end, a canonical address, a description, and structured data (schema.org: the software on the front page, a
dataset on every table and receipt page). robots.txt allows every crawler, AI crawlers named; sitemap.xml lists every page;
llms.txt, CITATION.cff, codemeta.json and the license papers are served as they stand.

    python3 site/build.py [OUT]        write the site into OUT (default _site/)
"""
from __future__ import annotations

import datetime as dt
import html
import json
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

TOP = Path(__file__).resolve().parents[1]
OWNER_REPO = "The-Omni-Compass-LLC/Omni-Compass"
BASE = "https://the-omni-compass-llc.github.io/Omni-Compass/"
BLOB = f"https://github.com/{OWNER_REPO}/blob/main/"
TREE = f"https://github.com/{OWNER_REPO}/tree/main/"
PUBLISHER = "Dubra Software Inc. / The Omni-Compass LLC"
NOTICE = ("© 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only. Any "
          "commercial use, commercialization, monetization, production use, redistribution or hosted service of any part of "
          "Omni-Compass requires a signed, paid Omni-Compass Enterprise License, or, for a pilot, a signed, paid pilot agreement "
          "for the systems and dates it names, from Dubra Software Inc. / The Omni-Compass LLC. Every copy, export, report and "
          "printout carries this notice with LICENSE, NOTICE and DISCLOSURES.md. All patents, copyrights and trademarks filed "
          "in the USA. www.omni-compass.com")
# the front pages, in the order a reader meets them: (source, page, title, kind)
FRONT = [
    ("README.md", "index.html", "Omni-Compass: the evidence", "software"),
    ("EVIDENCE.md", "evidence.html", "What the benchmarks establish", "page"),
    ("source/results/RECEIPTS.md", "receipts.html", "Every receipt, on the engine it ran on", "dataset"),
    ("source/results/THE_BENCHMARK.md", "benchmark.html", "The benchmark register", "dataset"),
    ("evidence/keda/README.md", "evidence/keda/index.html", "KEDA head-to-head receipts", "dataset"),
    ("VERSIONS_AND_PROOF.md", "versions-and-proof.html", "Versions and proof", "page"),
    ("versions/README.md", "versions/index.html", "Results by engine version", "page"),
    ("source/results/OMNI_INDEX.md", "omni-index.html", "The Omni index", "dataset"),
    ("source/results/OVERSIGHT.md", "oversight.html", "The oversight line", "dataset"),
    ("source/results/OVERSIGHT_PAGES.md", "oversight-pages.html", "The pages a person would have been sent", "dataset"),
    ("source/results/WHOLE_SYSTEM.md", "whole-system.html", "The whole system", "dataset"),
    ("source/results/CHIPS_BOARD.md", "chips.html", "The chips", "dataset"),
    ("source/results/live/V26_AKS_WORK_METER.md", "tables/V26_AKS_WORK_METER.html", "Azure AKS work per dollar (omni-v26)", "dataset"),
    ("source/results/live/POD_START_RESCORE.md", "tables/POD_START_RESCORE.html", "Pod start wait read both ways (the rule fixed 21 December 2026)", "dataset"),
    ("source/docs/WEBSITE_CLAIMS.md", "website-claims.html", "What the website may say, and what it must not", "page"),
    ("source/results/gpu/a10-v23-replay/MATCHED_WORK.md", "tables/A10_MATCHED_WORK.html", "The A10 for the same work, and its clock decisions replayed (post hoc)", "dataset"),
    ("source/docs/audits/OUTSIDE_AUDIT_2026-12-20_V27_CHIP_INTAKE.md", "audits/outside-2026-12-20.html", "Outside reading of 20 December 2026: intake and answers", "page"),
    ("SECURITY.md", "security.html", "Security", "page"),
    ("MIGRATION.md", "migration.html", "Where the project moved", "page"),
]
RAW_FILES = ["llms.txt", "CITATION.cff", "codemeta.json", "LICENSE", "NOTICE", "DISCLOSURES.md", "PATENTS.md", "TRADEMARKS.md",
             "THIRD_PARTY_NOTICES.md"]
AI_CRAWLERS = ["GPTBot", "ChatGPT-User", "OAI-SearchBot", "ClaudeBot", "Claude-User", "Claude-SearchBot", "PerplexityBot",
               "Google-Extended", "Applebot-Extended", "CCBot", "Bingbot", "Googlebot"]


def pages() -> list:
    """Every page: the front pages, then every three-run table of the engine that stands (results/live/V27_*.md)."""
    out = list(FRONT)
    for p in sorted((TOP / "source/results/live").glob("V27_*.md")):
        title = p.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        out.append((p.relative_to(TOP).as_posix(), f"tables/{p.stem}.html", title, "dataset"))
    return [x for x in out if (TOP / x[0]).is_file()]


def last_changed(rel: str) -> str:
    r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=TOP, capture_output=True, text=True)
    return r.stdout.strip() or dt.date.today().isoformat()


def describe(text: str) -> str:
    """The page's first plain paragraph, under 160 characters, for its description."""
    for block in re.split(r"\n\s*\n", text):
        b = block.strip()
        if not b or b[0] in "#>|<-*[" or b.startswith("```") or "©" in b:
            continue
        b = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b)
        b = re.sub(r"[*_`]", "", re.sub(r"\s+", " ", b))
        return (b[:157] + "...") if len(b) > 160 else b
    return "Omni-Compass evidence: receipts, three-run tables and the engine they ran on."


def link_fixer(src: str, out: str, rendered: dict):
    """Point a relative link at its rendered page, or at the file on GitHub; leave absolute links and anchors alone."""
    src_dir, out_dir = posixpath.dirname(src), posixpath.dirname(out)

    def fix(m):
        attr, href = m.group(1), html.unescape(m.group(2))
        if re.match(r"^(?:[a-z]+:|#|//)", href):
            return m.group(0)
        path, _, frag = href.partition("#")
        target = posixpath.normpath(posixpath.join(src_dir, path)) if path else src
        if target.startswith("../"):
            return m.group(0)
        if target in rendered:
            new = posixpath.relpath(rendered[target], out_dir or ".")
        elif (TOP / target).is_dir():
            new = TREE + target
        else:
            new = BLOB + target
        return f'{attr}="{html.escape(new + ("#" + frag if frag else ""), quote=True)}"'
    return lambda h: re.sub(r'(href|src)="([^"]+)"', fix, h)


def structured(kind: str, title: str, url: str, desc: str, src: str) -> dict:
    if kind == "software":
        meta = json.loads((TOP / "codemeta.json").read_text(encoding="utf-8"))
        return {"@context": "https://schema.org", "@type": "SoftwareSourceCode", "name": meta.get("name", "Omni-Compass"),
                "description": meta.get("description", desc), "url": url, "codeRepository": meta.get("codeRepository"),
                "programmingLanguage": meta.get("programmingLanguage"), "keywords": meta.get("keywords"),
                "license": BLOB + "LICENSE", "author": {"@type": "Organization", "name": PUBLISHER, "url": "https://www.omni-compass.com"},
                "copyrightHolder": {"@type": "Organization", "name": PUBLISHER}, "copyrightYear": 2026,
                "sameAs": ["https://github.com/" + OWNER_REPO, "https://www.omni-compass.com"]}
    if kind == "dataset":
        return {"@context": "https://schema.org", "@type": "Dataset", "name": title, "description": desc, "url": url,
                "license": BLOB + "LICENSE", "creator": {"@type": "Organization", "name": PUBLISHER},
                "isAccessibleForFree": True, "dateModified": last_changed(src),
                "distribution": [{"@type": "DataDownload", "encodingFormat": "text/markdown", "contentUrl": BLOB + src}]
                + ([{"@type": "DataDownload", "encodingFormat": "application/json",
                     "contentUrl": BLOB + src[:-3] + ".json"}] if (TOP / (src[:-3] + ".json")).is_file() else [])}
    return {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": url,
            "publisher": {"@type": "Organization", "name": PUBLISHER}}


CSS = """:root{--bg:#fff;--fg:#1b1f24;--mut:#57606a;--line:#d0d7de;--acc:#0b5cad;--box:#f6f8fa}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--fg:#e6edf3;--mut:#9da7b3;--line:#30363d;--acc:#58a6ff;--box:#161b22}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
header,main,footer{max-width:1100px;margin:0 auto;padding:0 16px}nav{display:flex;flex-wrap:wrap;gap:6px 16px;padding:12px 0;border-bottom:1px solid var(--line)}
nav a{color:var(--acc);text-decoration:none;font-weight:600}.notice{font-size:13px;color:var(--mut);border:1px solid var(--line);background:var(--box);padding:8px 12px;margin:12px 0;border-radius:6px}
a{color:var(--acc)}table{border-collapse:collapse;display:block;overflow-x:auto;max-width:100%;margin:12px 0}th,td{border:1px solid var(--line);padding:4px 8px;vertical-align:top}
th{background:var(--box)}code,pre{background:var(--box);border-radius:4px}pre{padding:10px;overflow-x:auto}code{padding:1px 4px}
blockquote{margin:0;padding:0 12px;border-left:4px solid var(--line);color:var(--mut)}img{max-width:100%}h1{line-height:1.25}"""
NAV = [("index.html", "Home"), ("evidence.html", "Evidence"), ("receipts.html", "Receipts"), ("benchmark.html", "Register"),
       ("versions/index.html", "Versions"), ("live/index.html", "Live engine"), ("security.html", "Security"), ("LICENSE", "License")]


def page(title, desc, url, body, kind, src, out, text=""):
    depth = out.count("/")
    # the notice at the top and the end of every page: the page's own where its source carries it, the site's where not
    top = "" if "All rights reserved" in text[:1500] else f'<p class="notice">{html.escape(NOTICE)}</p>'
    end = "" if "All rights reserved" in text[-1500:] else f'<p class="notice">{html.escape(NOTICE)}</p>'
    up = "../" * depth
    nav = "".join(f'<a href="{up}{h}">{html.escape(t)}</a>' for h, t in NAV)
    ld = json.dumps(structured(kind, title, url, desc, src), ensure_ascii=False)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · Omni-Compass</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="{html.escape(url, quote=True)}">
<meta name="robots" content="index, follow, max-snippet:-1">
<meta property="og:type" content="website"><meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}"><meta property="og:url" content="{html.escape(url, quote=True)}">
<meta property="og:site_name" content="Omni-Compass evidence">
<link rel="alternate" type="text/plain" title="llms.txt" href="{up}llms.txt">
<script type="application/ld+json">{ld}</script>
<style>{CSS}</style>
</head>
<body>
<header><nav aria-label="Site">{nav}</nav>{top}</header>
<main>
{body}
<p class="notice">Source of this page: <a href="{BLOB}{src}">{html.escape(src)}</a> in the repository, rendered as it stands
(last changed {last_changed(src)}). Every number on it comes from the repository's own files; nothing here is typed in.</p>
</main>
<footer>{end}</footer>
{MERMAID if 'class="mermaid"' in body else ""}
</body>
</html>
"""


# the diagrams' renderer, pinned to one version, loaded only on a page that has a diagram
MERMAID = ('<script type="module">import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.esm.min.mjs";'
           'mermaid.initialize({startOnLoad: true, securityLevel: "strict"});</script>')


def build(out: Path) -> int:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    ps = pages()
    rendered = {src: dst for src, dst, _, _ in ps}
    for rel in RAW_FILES:
        rendered.setdefault(rel, rel)
    rendered["source/docs/live/index.html"] = "live/index.html"
    urls = []
    for src, dst, title, kind in ps:
        text = (TOP / src).read_text(encoding="utf-8")
        body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "toc"], output_format="html")
        body = link_fixer(src, dst, rendered)(body)
        # a diagram written as a mermaid block is drawn in the browser, as GitHub draws it; its text stays in the page
        body = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>', r'<pre class="mermaid">\1</pre>', body, flags=re.S)
        url = BASE + ("" if dst == "index.html" else dst.removesuffix("index.html"))
        target = out / dst
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(title, describe(text), url, body, kind, src, dst, text), encoding="utf-8")
        urls.append((url, last_changed(src)))
    for rel in RAW_FILES:
        if (TOP / rel).is_file():
            shutil.copyfile(TOP / rel, out / rel)
    live = TOP / "source/docs/live/index.html"
    if live.is_file():
        (out / "live").mkdir(exist_ok=True)
        shutil.copyfile(live, out / "live/index.html")
        urls.append((BASE + "live/", last_changed("source/docs/live/index.html")))
    (out / "404.html").write_text(page("Not found", "This page is not on the evidence site.", BASE + "404.html",
                                       '<h1>Not found</h1><p><a href="index.html">The front page</a></p>', "page", "README.md",
                                       "404.html"), encoding="utf-8")
    (out / ".nojekyll").write_text("")
    (out / "robots.txt").write_text("".join(f"User-agent: {a}\nAllow: /\n\n" for a in AI_CRAWLERS)
                                    + f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                     '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"  <url><loc>{html.escape(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls)
                                     + "</urlset>\n")
    print(f"site: {len(ps)} pages, {len(RAW_FILES)} papers, the live engine, robots.txt and sitemap.xml ({len(urls)} addresses) -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(build(Path(sys.argv[1]) if len(sys.argv) > 1 else TOP / "_site"))

# © 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved. Evaluation and Simulation use only; any commercialization or
# monetization requires a signed, paid Omni-Compass Enterprise License. All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
