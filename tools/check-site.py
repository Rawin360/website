#!/usr/bin/env python3
"""Checks site/ without any dependency: internal links and anchors, sitemap, canonical, head tags, JSON-LD,
one h1 and ordered headings, and that the header and footer are the same on every page.

Run from the repository root:  python3 tools/check-site.py
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ORIGIN = "https://rawin360.ir"
SITE = Path(__file__).resolve().parent.parent / "site"
# The only outside links: our own pages on other platforms, in the footer.
OUTSIDE = {
    "https://t.me/rawin360",
    "https://wa.me/rawin360",
    "https://www.instagram.com/rawin360.ir/",
    "https://eitaa.com/rawin360",
    "https://ble.ir/rawin360",
    "https://rubika.ir/rawin360",
    "https://splus.ir/rawin360",
    "https://www.linkedin.com/company/rawin360",
}
errors = []


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.headings, self.meta, self.canonical = [], [], [], {}, None
        self.title, self.ld, self.text, self._in = "", [], "", None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        for key in ("href", "src"):
            if key in a:
                self.links.append(a[key])
        if re.fullmatch("h[1-6]", tag):
            self.headings.append(int(tag[1]))
        if tag == "meta" and ("name" in a or "property" in a):
            self.meta[a.get("name") or a["property"]] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a["href"]
        if tag in ("title", "style"):
            self._in = tag
        if tag == "script":
            self._in = tag
            self.ld.append("")

    def handle_endtag(self, tag):
        if tag == self._in:
            self._in = None

    def handle_data(self, data):
        if self._in == "title":
            self.title += data
        elif self._in == "script":
            self.ld[-1] += data
        elif self._in is None:
            self.text += " " + data


def flat(text):
    return re.sub(r"\s+", " ", text).strip()


files = {("/" + str(f.relative_to(SITE))).removesuffix("index.html"): f for f in sorted(SITE.rglob("*.html"))}
raw = {url: f.read_text(encoding="utf-8") for url, f in files.items()}
pages = {url: Page(text) for url, text in raw.items()}
indexed = {url: p for url, p in pages.items() if "noindex" not in p.meta.get("robots", "")}


def check_link(url, link):
    if link.startswith(("tel:", "mailto:", "data:")):
        return
    link = link.removeprefix(ORIGIN) or "/"
    if link in OUTSIDE:
        return
    if link.startswith("http"):
        errors.append(f"{url}: outside link {link}")
        return
    path, _, anchor = link.partition("#")
    path = path or url
    if path in pages:
        if anchor and anchor not in pages[path].ids:
            errors.append(f"{url}: no #{anchor} on {path}")
    elif not (path.startswith("/") and (SITE / path[1:]).is_file()):
        errors.append(f"{url}: broken link {link}")


for url, page in pages.items():
    for link in page.links:
        check_link(url, link)
    for i in {i for i in page.ids if page.ids.count(i) > 1}:
        errors.append(f"{url}: id {i} is used twice")

for url, page in indexed.items():
    if page.canonical != ORIGIN + url or page.meta.get("og:url") != ORIGIN + url:
        errors.append(f"{url}: canonical or og:url is not this page")
    for name in ("description", "og:title", "og:description", "og:image", "twitter:card"):
        if not page.meta.get(name):
            errors.append(f"{url}: no {name}")
    if page.headings.count(1) != 1 or page.headings[0] != 1:
        errors.append(f"{url}: needs one h1, before every other heading")
    if any(b > a + 1 for a, b in zip(page.headings, page.headings[1:])):
        errors.append(f"{url}: a heading level is skipped")
    text = flat(page.text)
    for block in page.ld:
        for node in json.loads(block)["@graph"]:
            for q in node.get("mainEntity", []) if node["@type"] == "FAQPage" else []:
                for said in (q["name"], q["acceptedAnswer"]["text"]):
                    if flat(said) not in text:
                        errors.append(f"{url}: FAQ in JSON-LD is not on the page: {said[:40]}")
            for crumb in node.get("itemListElement", []):
                check_link(url, crumb["item"])

for what in ("title", "description"):
    seen = {}
    for url, page in indexed.items():
        value = page.title if what == "title" else page.meta.get("description")
        if value in seen:
            errors.append(f"{url}: same {what} as {seen[value]}")
        seen[value] = url

sitemap = [e.text for e in ET.parse(SITE / "sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
if sorted(sitemap) != sorted(ORIGIN + u for u in indexed):
    errors.append(f"sitemap.xml differs from the pages: {set(sitemap) ^ {ORIGIN + u for u in indexed}}")


def part(url, start, end):
    """A shared block of a page, without what is meant to differ: the current page mark and '/#x' against '#x'."""
    text = raw[url]
    if start not in text:
        return None
    block = text[text.index(start):]
    block = block[:block.index(end)]
    return flat(re.sub(r' aria-current="\w+"', "", block).replace('href="/#', 'href="#'))


for name, start, end in (("header bar", '<div class="wrap bar">', "</nav>"),
                         ("contact", '<section class="section" id="contact"', "</section>"),
                         ("footer", '<footer class="foot dark">', "</footer>")):
    for url in indexed:
        if part(url, start, end) != part("/", start, end):
            errors.append(f"{url}: {name} is not the one of the home page")

for e in errors:
    print("ERROR", e)
print(f"{len(pages)} pages, {sum(len(p.links) for p in pages.values())} links, {len(errors)} errors")
sys.exit(bool(errors))
