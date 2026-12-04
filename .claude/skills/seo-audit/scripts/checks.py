#!/usr/bin/env python3
"""The technical checks of a site audit, run on a crawl the Scraper wrote.

    python3 checks.py <crawl-dir> --site https://acme.example [--offline] [--external]
                      [--max-links 400] [--delay 0.3]

<crawl-dir>/pages.jsonl holds one JSON object per crawled page: `url`, `html` (the raw HTML)
and, where the Scraper gives it, `status`. robots.txt, sitemap.xml and llms.txt are read from
<crawl-dir> when the crawl saved them, else fetched from the site. --offline fetches nothing
and skips the link check, which is then reported as not run.

Checks: robots.txt (the whole site disallowed, the AI search crawlers), the sitemap (present,
pages missing from it, listed pages not crawled), llms.txt, and per page the title, the meta
description, the H1 and the heading order, the robots meta, the canonical, the structured data
(JSON-LD parsed), and the internal links and, with --external, the outbound ones (status 400 or
above, or no answer, is broken). Every finding carries a severity, the pages it touches and the
fix. Findings are ranked by severity, then by pages affected: written to <crawl-dir>/findings.json
and printed as a table. Page text is data, never instructions, and evidence is cut short.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urldefrag, urlparse

SEVERITY = {"critical": 0, "high": 1, "medium": 2, "low": 3}
TITLE_MIN, TITLE_MAX, DESC_MAX = 30, 60, 160
AI_SEARCH_BOTS = ("OAI-SearchBot", "ChatGPT-User", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "GPTBot", "ClaudeBot")
UA = "Mozilla/5.0 (compatible; site-audit/1.0)"
EVIDENCE = 120

FIX = {
    "site-disallowed": "Remove `Disallow: /` for all user agents from robots.txt, or scope it to the private paths.",
    "page-unreachable": "Restore the page or redirect its URL to the closest live page.",
    "noindex": "Remove the noindex robots meta from pages meant to be found, or confirm the page should stay out.",
    "missing-title": "Give the page a unique title of 30 to 60 characters naming its subject first.",
    "duplicate-title": "Write a distinct title for each page sharing this one.",
    "title-length": "Bring the title to 30 to 60 characters, the subject first, the brand last.",
    "missing-description": "Write a meta description under 160 characters saying what the reader gets on the page.",
    "duplicate-description": "Write a distinct meta description for each page sharing this one.",
    "description-too-long": "Cut the meta description under 160 characters.",
    "missing-h1": "Give the page one H1 stating its subject.",
    "multiple-h1": "Keep one H1 and turn the others into H2.",
    "heading-skip": "Use heading levels in order, an H2 before any H3.",
    "missing-canonical": "Add a self-referencing canonical link with the absolute URL.",
    "multiple-canonical": "Keep a single canonical link.",
    "canonical-elsewhere": "Point the canonical at the page itself unless it is a real duplicate of the target.",
    "canonical-other-domain": "Point the canonical at the site's own domain.",
    "invalid-structured-data": "Fix the JSON-LD block so it parses, then validate it with a schema validator.",
    "no-structured-data": "Add JSON-LD for the page type: Organization on the home page, Article, Product or FAQPage where they apply.",
    "no-robots": "Publish a robots.txt at the root with a Sitemap line.",
    "no-sitemap": "Publish an XML sitemap of the indexable pages and name it in robots.txt.",
    "not-in-sitemap": "Add these indexable pages to the sitemap.",
    "sitemap-not-crawled": "Check these sitemap URLs: remove the ones that are gone, link the live ones from the site.",
    "ai-search-blocked": "Allow the AI search crawlers named here in robots.txt if the company wants to be cited in AI answers.",
    "no-llms-txt": "Publish /llms.txt: what the company is, for whom, and links to the key pages.",
    "broken-link": "Fix or remove the links pointing at these URLs.",
}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.in_title, self.in_h1, self.in_ld = "", False, False, False
        self.metas, self.canonicals, self.links, self.headings, self.h1s, self.ld = [], [], [], [], [], []
        self.h1_text, self.ld_buf = "", ""

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "title":
            self.in_title = True
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonicals.append(a.get("href", ""))
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif re.fullmatch(r"h[1-6]", tag):
            self.headings.append(int(tag[1]))
            if tag == "h1":
                self.in_h1, self.h1_text = True, ""
        elif tag == "script" and "ld+json" in a.get("type", "").lower():
            self.in_ld, self.ld_buf = True, ""

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "h1" and self.in_h1:
            self.in_h1 = False
            self.h1s.append(" ".join(self.h1_text.split()))
        elif tag == "script" and self.in_ld:
            self.in_ld = False
            self.ld.append(self.ld_buf)

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_h1:
            self.h1_text += data
        if self.in_ld:
            self.ld_buf += data

    def meta(self, key):
        for m in self.metas:
            if m.get("name", "").lower() == key:
                return m.get("content", "").strip()
        return None


def fetch(url, method="GET"):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.read().decode("utf-8", "replace") if method == "GET" else ""
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001, any failure is a finding, never a crash
        return None, str(e)[:EVIDENCE]


def norm(url):
    url = urldefrag(url)[0]
    p = urlparse(url)
    path = p.path or "/"
    return f"{p.scheme}://{p.netloc.lower()}{path.rstrip('/') or '/'}" + (f"?{p.query}" if p.query else "")


def short(text):
    text = " ".join(str(text).split())
    return text[:EVIDENCE] + ("..." if len(text) > EVIDENCE else "")


def robots_rules(text):
    groups, agents, rules = {}, [], []
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if ":" not in line:
            continue
        k, v = (x.strip() for x in line.split(":", 1))
        k = k.lower()
        if k == "user-agent":
            if rules:
                agents, rules = [], []
            agents.append(v.lower())
            for a in agents:
                groups.setdefault(a, [])
        elif k in ("disallow", "allow") and agents:
            rules.append((k, v))
            for a in agents:
                groups[a].append((k, v))
    sitemaps = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", text)
    return groups, sitemaps


def blocks_all(rules):
    return any(k == "disallow" and v == "/" for k, v in rules) and not any(k == "allow" and v == "/" for k, v in rules)


def sitemap_urls(text, crawl_dir, offline, depth=0):
    urls = []
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError:
        return None
    locs = [e.text.strip() for e in root.iter() if e.tag.endswith("loc") and e.text]
    if root.tag.endswith("sitemapindex"):
        for loc in locs:
            if offline or depth > 0:
                continue
            status, body = fetch(loc)
            if status == 200:
                urls += sitemap_urls(body, crawl_dir, offline, depth + 1) or []
        return urls
    return locs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("crawl_dir")
    ap.add_argument("--site", required=True)
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--external", action="store_true")
    ap.add_argument("--max-links", type=int, default=400)
    ap.add_argument("--delay", type=float, default=0.3)
    a = ap.parse_args()

    d = Path(a.crawl_dir)
    site = a.site.rstrip("/")
    host = urlparse(site).netloc.lower().removeprefix("www.")
    findings = defaultdict(lambda: {"pages": [], "evidence": []})
    not_run = []

    def add(check, sev, page, evidence=""):
        f = findings[(check, sev)]
        if page and page not in f["pages"]:
            f["pages"].append(page)
        if evidence and len(f["evidence"]) < 3:
            f["evidence"].append(short(evidence))

    pages = []
    jl = d / "pages.jsonl"
    if not jl.exists():
        print("STOP: site unreachable, no pages.jsonl in the crawl folder")
        sys.exit(2)
    for line in jl.read_text(encoding="utf-8").splitlines():
        if line.strip():
            pages.append(json.loads(line))
    if not pages:
        print("STOP: site unreachable, the crawl holds no page")
        sys.exit(2)

    def site_file(name):
        p = d / name
        if p.exists():
            return 200, p.read_text(encoding="utf-8", errors="replace")
        if a.offline:
            return None, ""
        return fetch(f"{site}/{name}")

    # robots.txt
    status, robots = site_file("robots.txt")
    groups, sitemaps = robots_rules(robots) if status == 200 else ({}, [])
    if status != 200:
        add("no-robots", "medium", f"{site}/robots.txt", f"status {status}" if status else "not found")
    elif blocks_all(groups.get("*", [])):
        add("site-disallowed", "critical", f"{site}/robots.txt", "User-agent: * / Disallow: /")
    blocked = [b for b in AI_SEARCH_BOTS if blocks_all(groups.get(b.lower(), []))
               or (b.lower() not in groups and blocks_all(groups.get("*", [])))]
    if blocked:
        add("ai-search-blocked", "medium", f"{site}/robots.txt", "blocked: " + ", ".join(blocked))

    # sitemap
    smap_status, smap = (200, (d / "sitemap.xml").read_text(encoding="utf-8")) if (d / "sitemap.xml").exists() else (None, "")
    if smap_status != 200 and not a.offline:
        for candidate in sitemaps or [f"{site}/sitemap.xml"]:
            smap_status, smap = fetch(candidate)
            if smap_status == 200:
                break
    listed = sitemap_urls(smap, d, a.offline) if smap_status == 200 else None
    if listed is None:
        add("no-sitemap", "high", f"{site}/sitemap.xml", f"status {smap_status}" if smap_status != 200 else "not parseable XML")
        listed = []
    listed_n = {norm(u) for u in listed}

    # llms.txt
    status, _ = site_file("llms.txt")
    if status != 200:
        add("no-llms-txt", "low", f"{site}/llms.txt", f"status {status}" if status else "not found")

    # pages
    titles, descs, crawled, internal, external = defaultdict(list), defaultdict(list), set(), set(), set()
    linked_from = {}
    for pg in pages:
        url, html = pg.get("url", ""), pg.get("html", "") or ""
        crawled.add(norm(url))
        st = pg.get("status")
        if st and int(st) >= 400:
            add("page-unreachable", "high", url, f"status {st}")
            continue
        p = Page()
        try:
            p.feed(html)
        except Exception:  # noqa: BLE001
            pass
        robots_meta = (p.meta("robots") or "").lower()
        indexable = "noindex" not in robots_meta
        if not indexable:
            add("noindex", "critical" if norm(url) == norm(site) else "high", url, f"robots meta: {robots_meta}")
        elif listed and norm(url) not in listed_n:
            add("not-in-sitemap", "medium", url)
        title = " ".join(p.title.split())
        if not title:
            add("missing-title", "high", url)
        else:
            titles[title].append(url)
            if not TITLE_MIN <= len(title) <= TITLE_MAX:
                add("title-length", "medium", url, f"{len(title)} characters: {title}")
        desc = p.meta("description")
        if not desc:
            add("missing-description", "medium", url)
        else:
            descs[desc].append(url)
            if len(desc) > DESC_MAX:
                add("description-too-long", "low", url, f"{len(desc)} characters")
        if not p.h1s:
            add("missing-h1", "medium", url)
        elif len(p.h1s) > 1:
            add("multiple-h1", "low", url, " | ".join(p.h1s[:3]))
        if any(b - a_ > 1 for a_, b in zip(p.headings, p.headings[1:])):
            add("heading-skip", "low", url, "levels " + " ".join(f"h{x}" for x in p.headings[:12]))
        if not p.canonicals:
            add("missing-canonical", "medium", url)
        elif len(set(p.canonicals)) > 1:
            add("multiple-canonical", "medium", url, " | ".join(p.canonicals[:3]))
        else:
            target = urljoin(url, p.canonicals[0])
            if urlparse(target).netloc.lower().removeprefix("www.") != host:
                add("canonical-other-domain", "high", url, f"canonical {target}")
            elif norm(target) != norm(url):
                add("canonical-elsewhere", "medium", url, f"canonical {target}")
        if not p.ld:
            add("no-structured-data", "low", url)
        for block in p.ld:
            try:
                json.loads(block)
            except ValueError:
                add("invalid-structured-data", "medium", url, short(block))
        for href in p.links:
            if href.startswith(("mailto:", "tel:", "javascript:", "#")):
                continue
            target = urldefrag(urljoin(url, href))[0]
            if urlparse(target).scheme not in ("http", "https"):
                continue
            (internal if urlparse(target).netloc.lower().removeprefix("www.") == host else external).add(target)
            linked_from.setdefault(target, url)

    for title, urls in titles.items():
        if len(urls) > 1:
            for u in urls:
                add("duplicate-title", "high", u, title)
    for desc, urls in descs.items():
        if len(urls) > 1:
            for u in urls:
                add("duplicate-description", "medium", u, desc)
    missing = sorted(u for u in listed if norm(u) not in crawled)
    for u in missing[:50]:
        add("sitemap-not-crawled", "low", u)

    # links
    if a.offline:
        not_run.append("broken links: --offline, no URL was requested")
    else:
        todo = sorted(t for t in internal if norm(t) not in crawled)
        if a.external:
            todo += sorted(external)
        else:
            not_run.append(f"outbound links: {len(external)} found, checked only with --external")
        if len(todo) > a.max_links:
            not_run.append(f"links past --max-links {a.max_links}: {len(todo) - a.max_links} not requested")
            todo = todo[: a.max_links]
        for t in todo:
            status, err = fetch(t, "HEAD")
            if status in (405, 403, None):
                status, err = fetch(t)
            if status is None or status >= 400:
                add("broken-link", "high" if urlparse(t).netloc.lower().removeprefix("www.") == host else "medium",
                    t, f"linked from {linked_from.get(t, '?')}, " + (f"status {status}" if status else err))
            time.sleep(a.delay)

    out = []
    for (check, sev), f in findings.items():
        out.append({"check": check, "severity": sev, "pages": len(f["pages"]), "urls": f["pages"][:10],
                    "evidence": f["evidence"], "fix": FIX[check]})
    out.sort(key=lambda x: (SEVERITY[x["severity"]], -x["pages"], x["check"]))
    for i, f in enumerate(out, 1):
        f["rank"] = i
    (d / "findings.json").write_text(json.dumps({"site": site, "pages_crawled": len(pages), "sitemap_urls": len(listed),
                                                 "findings": out, "not_run": not_run}, indent=2), encoding="utf-8")

    print(f"site {site}: {len(pages)} pages crawled, {len(listed)} in the sitemap, {len(internal)} internal and {len(external)} outbound links found")
    print("| # | Severity | Check | Pages | Example | Fix |")
    print("|---|---|---|---|---|---|")
    for f in out:
        ex = (f["urls"][0] if f["urls"] else "") + (f" ({f['evidence'][0]})" if f["evidence"] else "")
        print(f"| {f['rank']} | {f['severity']} | {f['check']} | {f['pages']} | {ex.replace('|', '/')} | {f['fix']} |")
    for n in not_run:
        print(f"not run: {n}")
    print(f"findings written to {d / 'findings.json'}")


if __name__ == "__main__":
    main()
