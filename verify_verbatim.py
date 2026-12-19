#!/usr/bin/env python3
"""Verify that corpus JSON and every built HTML quotation match freshly extracted
ccifellowship.org HTML in corpus/raw/. Independent of build.py.
Exit 0 only if 32/32 match and HTML figures match corpus.
"""
import json, re, copy, sys, html
from html.parser import HTMLParser
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
CORPUS = ROOT / "corpus"
RAW = CORPUS / "raw"
C = json.loads((CORPUS / "ld36-corpus.json").read_text(encoding="utf-8"))
MARK = re.compile(r"\^(\d+)")


def soup(f):
    s = BeautifulSoup((RAW / f).read_text(encoding="utf-8"), "lxml")
    m = s.select_one("main")
    return m.select_one("#block-tulip-content") or m


def sup(el):
    el = copy.copy(el)
    for x in el.select("sup"):
        x.replace_with("^" + x.get_text())
    return el


def title(f):
    return re.search(r"<title>(.*?) \|", (RAW / f).read_text(encoding="utf-8")).group(1).strip()


def fname(url):
    return url.split("book-of-praise/")[1].replace("/", "_") + ".html"


def fresh(k):
    v = C[k]
    f = fname(v["url"])
    c = soup(f)
    if v["kind"] == "hc":
        for art in c.find_all("article"):
            h4 = art.find("h4")
            if h4 and art.find("article") is None and h4.get_text().strip().startswith("%s．" % v["q"]):
                return h4.get_text().strip() + "\n\n" + "\n\n".join(sup(p).get_text().strip() for p in art.find_all("p"))
    if v["kind"] == "creed":
        return "\n\n".join(x.get_text().strip() for x in c.select_one(".alert").find_all("p")).rstrip()
    art = c.select_one("article.article-body") or c
    return title(f) + "\n\n" + "\n\n".join(
        sup(p).get_text().strip() for p in art.find_all("p") if not p.find_parent("ol", class_="reference-list")
    )


def block(k, v):
    if v["kind"] == "hc":
        return v["question"] + "\n\n" + v["answer"]
    if v["kind"] == "creed":
        return v["text"].rstrip()
    return v["title"] + "\n\n" + "\n\n".join(v["paragraphs"])


def paras_from_html(inner):
    # convert <sup>n</sup> back to ^n, strip tags, unescape
    t = re.sub(r'<sup class="fn">(\d+)</sup>', r"^\1", inner)
    t = re.sub(r"<br\s*/?>", "\n", t)
    parts = re.findall(r"<p>(.*?)</p>", t, flags=re.S)
    if not parts:
        parts = [t]
    out = []
    for p in parts:
        p = re.sub(r"<[^>]+>", "", p)
        out.append(html.unescape(p).strip())
    return "\n\n".join(out)


class FigParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.figs = []
        self.cur = None
        self.field = None
        self.buf = []
        self.depth_fig = 0
        self.capture = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "figure" and a.get("data-doc"):
            self.cur = {"doc": a.get("data-doc"), "id": a.get("data-id"), "fields": {}}
            self.depth_fig = 1
            return
        if self.cur is None:
            return
        if tag == "figure":
            self.depth_fig += 1
        if a.get("data-field") and tag in ("div", "ol"):
            self.field = a["data-field"]
            self.buf = []
            self.capture = True
            self.field_tag = tag
            self.field_depth = 1
            return
        if self.capture:
            self.buf.append(self.get_starttag_text())
            if tag == self.field_tag:
                self.field_depth += 1

    def handle_endtag(self, tag):
        if self.cur is None:
            return
        if self.capture:
            if tag == self.field_tag:
                self.field_depth -= 1
                if self.field_depth == 0:
                    self.cur["fields"][self.field] = "".join(self.buf)
                    self.capture = False
                    self.field = None
                    return
            self.buf.append("</%s>" % tag)
            return
        if tag == "figure":
            self.depth_fig -= 1
            if self.depth_fig == 0:
                self.figs.append(self.cur)
                self.cur = None

    def handle_data(self, data):
        if self.capture:
            self.buf.append(data)

    def handle_entityref(self, name):
        if self.capture:
            self.buf.append("&%s;" % name)

    def handle_charref(self, name):
        if self.capture:
            self.buf.append("&#%s;" % name)


def expected_html_block(fid, fields):
    v = C[fid]
    if v["kind"] == "hc":
        q = paras_from_html(fields.get("question", ""))
        a = paras_from_html(fields.get("answer", ""))
        return q + "\n\n" + a
    if v["kind"] == "creed":
        return paras_from_html(fields.get("text", "")).rstrip()
    title_ = paras_from_html(fields.get("title", ""))
    text = paras_from_html(fields.get("text", ""))
    return title_ + "\n\n" + text


def main():
    bad = [k for k in C if block(k, C[k]) != fresh(k)]
    print("A. corpus JSON vs fresh ccifellowship.org HTML: %d/%d match; mismatches: %s" % (len(C) - len(bad), len(C), bad))
    html_bad = []
    seen = set()
    pages = sorted(ROOT.glob("*.html"))
    fig_count = 0
    for p in pages:
        parser = FigParser()
        parser.feed(p.read_text(encoding="utf-8"))
        for fig in parser.figs:
            fig_count += 1
            fid = fig["id"]
            if fid not in C:
                html_bad.append((p.name, fid, "unknown id"))
                continue
            got = expected_html_block(fid, fig["fields"])
            exp = fresh(fid)
            if got != exp:
                html_bad.append((p.name, fid, "mismatch"))
            else:
                seen.add(fid)
    missing = [k for k in C if k not in seen]
    print("B. built HTML figures checked: %d; mismatches: %d; corpus ids present: %d/32; missing: %s" % (
        fig_count, len(html_bad), len(seen), missing))
    if html_bad[:8]:
        for item in html_bad[:8]:
            print("   ", item)
            fid = item[1]
            # debug first mismatch lengths
    ok = (not bad) and (not html_bad) and (not missing) and len(C) == 32
    print("RESULT: %s  32/32 exact match, mismatches: %d" % ("PASS" if ok else "FAIL", len(bad) + len(html_bad) + len(missing)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
