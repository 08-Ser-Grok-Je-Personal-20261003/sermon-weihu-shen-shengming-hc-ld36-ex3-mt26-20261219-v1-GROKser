#!/usr/bin/env python3
"""Static-site builder for 「第三条诫命维护神的圣名」 (HC Lord's Day 36; Exodus 3; Matthew 26:57–68).

All text of the three ecumenical creeds and the Three Forms of Unity is inserted
PROGRAMMATICALLY from ./corpus/ld36-corpus.json (scraped verbatim from
https://ccifellowship.org) with HTML-escaping only. Author-written commentary
lives in ./src/*.html and may use directives such as {{HC 99}}, {{BC 1}},
{{DORT 1-7}}, {{CREED apostles}}, {{INC name}}.
Run:  python3 build.py   (then python3 verify_verbatim.py)
"""
import json, re, html, pathlib
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent
CORPUS = ROOT / "corpus"
SRC = ROOT / "src"
SITE = "https://ccifellowship.org"
BUILD_DATE = "2026-12-19"
VERSION = "v1.0"

C = json.loads((CORPUS / "ld36-corpus.json").read_text(encoding="utf-8"))
CREED_LABEL = {
    "apostles": "使徒信经",
    "nicene": "尼西亚信经",
    "athanasian": "亚他那修信经",
}
HC_ORDER = [1, 2, 31, 32, 92, 93, 94, 95, 99, 100, 101, 102, 122]
BC_ORDER = [1, 2, 8, 9, 10, 21, 25, 26, 27, 29, 34]
DORT_ORDER = ["1-7", "1-14", "3/4-6", "5-6", "5-15"]

GH_URL = "https://08-ser-grok-je-personal-20261003.github.io/sermon-weihu-shen-shengming-hc-ld36-ex3-mt26-20261219-v1-GROKser/"
SURGE_URL = "https://weihu-shen-shengming-hc-ld36-ex3-mt26-20261219-v1-grokser.surge.sh"
REPO_URL = "https://github.com/08-Ser-Grok-Je-Personal-20261003/sermon-weihu-shen-shengming-hc-ld36-ex3-mt26-20261219-v1-GROKser"


def esc(s):
    return html.escape(s, quote=True)


MARK_RE = re.compile(r"\^(\d+)")


def strip_markers(s):
    return MARK_RE.sub("", s)


def render_inline(raw, marks=None):
    spans = []
    for m in (marks or []):
        i = raw.find(m)
        if i < 0:
            raise SystemExit("mark not found in source text: %r" % m)
        spans.append((i, i + len(m)))
    spans.sort()
    out, pos = [], 0

    def seg(t):
        res, p = [], 0
        for mm in MARK_RE.finditer(t):
            res.append(esc(t[p:mm.start()]))
            res.append('<sup class="fn">%s</sup>' % mm.group(1))
            p = mm.end()
        res.append(esc(t[p:]))
        return "".join(res)

    for a, b in spans:
        if a < pos:
            raise SystemExit("overlapping marks")
        out.append(seg(raw[pos:a]))
        out.append('<mark class="hl">%s</mark>' % seg(raw[a:b]))
        pos = b
    out.append(seg(raw[pos:]))
    return "".join(out)


def render_paras(raw, marks=None):
    paras = re.split(r"\n\s*\n", raw.strip())
    return _render_paras_marks(paras, marks or [])


def _render_paras_marks(paras, marks):
    res = []
    remaining = list(marks)
    for p in paras:
        here = [m for m in remaining if p.strip().find(m) >= 0]
        for m in here:
            remaining.remove(m)
        res.append("<p>%s</p>" % render_inline(p.strip(), here))
    if remaining:
        raise SystemExit("mark(s) not found in a single paragraph: %r" % remaining)
    return "".join(res)


def fname(url):
    return url.split("book-of-praise/")[1].replace("/", "_") + ".html"


def raw_refs(url):
    path = CORPUS / "raw" / fname(url)
    if not path.exists():
        return []
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "lxml")
    ol = soup.select_one("ol.reference-list")
    if not ol:
        return []
    return [li.get_text(" ", strip=True) for li in ol.find_all("li")]


def refs_ol(refs):
    if not refs:
        return ""
    return '<ol class="vq-refs" data-field="refs">%s</ol>' % "".join("<li>%s</li>" % esc(r) for r in refs)


def link(url, text="原文 ↗"):
    return '<a class="src" href="%s" target="_blank" rel="noopener">%s</a>' % (esc(url), text)


def fig_hc(n, part="qa", anchor=False, marks=None):
    v = C["HC-%d" % n]
    h = ['<figure class="vq vq-hc" %sdata-doc="HC" data-id="HC-%d" data-source="%s">' % (
        'id="q%d" ' % n if anchor else "", n, esc(v["url"]))]
    h.append('<figcaption><span class="tag creed">HC</span><span>海德堡要理问答 · 主日%d · 问答%d</span>%s</figcaption>' % (
        v["ld"], n, link(v["url"])))
    if "q" in part:
        h.append('<div class="vq-q" data-field="question">%s</div>' % render_paras(v["question"]))
    if "a" in part:
        h.append('<div class="vq-a" data-field="answer">%s</div>' % render_paras(v["answer"], marks))
        h.append(refs_ol(v["refs"]))
    h.append("</figure>")
    return "".join(h)


def fig_bc(n, anchor=False):
    v = C["BC-%d" % n]
    refs = v.get("refs") or raw_refs(v["url"])
    h = ['<figure class="vq vq-bc" %sdata-doc="BC" data-id="BC-%d" data-source="%s">' % (
        'id="art%d" ' % n if anchor else "", n, esc(v["url"]))]
    h.append('<figcaption><span class="tag grace">BC</span><span>比利时信条 · %s</span>%s</figcaption>' % (
        esc(v["title"]), link(v["url"])))
    h.append('<div class="vq-title" data-field="title"><p>%s</p></div>' % render_inline(v["title"]))
    h.append('<div class="vq-t" data-field="text">%s</div>' % "".join(
        "<p>%s</p>" % render_inline(p) for p in v["paragraphs"]))
    h.append(refs_ol(refs))
    h.append("</figure>")
    return "".join(h)


def fig_dort(key, anchor=False):
    v = C["DORT-" + key]
    refs = v.get("refs") or raw_refs(v["url"])
    aid = "d" + key.replace("/", "-")
    h = ['<figure class="vq vq-dort" %sdata-doc="DORT" data-id="DORT-%s" data-source="%s">' % (
        'id="%s" ' % aid if anchor else "", key, esc(v["url"]))]
    h.append('<figcaption><span class="tag rose">Dort</span><span>多特信经 · %s · %s</span>%s</figcaption>' % (
        esc(v["head"]), esc(v["title"]), link(v["url"])))
    h.append('<div class="vq-title" data-field="title"><p>%s</p></div>' % render_inline(v["title"]))
    h.append('<div class="vq-t" data-field="text">%s</div>' % "".join(
        "<p>%s</p>" % render_inline(p) for p in v["paragraphs"]))
    h.append(refs_ol(refs))
    h.append("</figure>")
    return "".join(h)


def fig_creed(name, marks=None, anchor=False):
    v = C["CREED-" + name]
    h = ['<figure class="vq vq-creed" %sdata-doc="CREED" data-id="CREED-%s" data-source="%s">' % (
        'id="%s" ' % name if anchor else "", name, esc(v["url"]))]
    h.append('<figcaption><span class="tag creed">信经</span><span>%s</span>%s</figcaption>' % (
        esc(CREED_LABEL[name]), link(v["url"])))
    h.append('<div class="creed-text" data-field="text">%s</div>' % render_paras(v["text"], marks))
    h.append("</figure>")
    return "".join(h)


def json_script(sid, obj, source):
    s = json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
    return '<script type="application/json" id="%s" data-source="%s">%s</script>' % (sid, esc(source), s)


def data_blob(name):
    if name == "creeds":
        obj = {k.split("-", 1)[1]: {"title": CREED_LABEL[k.split("-", 1)[1]], "text": C[k]["text"], "url": C[k]["url"]}
               for k in C if k.startswith("CREED-")}
        return json_script("creeds-data", obj, SITE + "/books/book-of-praise/creeds")
    if name == "hc36":
        items = []
        for n in (99, 100, 122):
            raw = strip_markers(C["HC-%d" % n]["answer"])
            segs = [x for x in re.split(r"(?<=[。；])", raw) if x.strip()]
            out = []
            for x in segs:
                while len(x) > 36:
                    cs = [m.end() for m in re.finditer("[，、]", x) if 10 < m.end() < len(x) - 8]
                    if not cs:
                        out.append(x[:36]); x = x[36:]; continue
                    k = min(cs, key=lambda c: abs(c - len(x) / 2)); out.append(x[:k]); x = x[k:]
                if x:
                    out.append(x)
            segs = out
            assert "".join(segs) == raw, (n, len("".join(segs)), len(raw))
            items.append({"q": n, "field": "answer", "segments": segs, "url": C["HC-%d" % n]["url"]})
        return json_script("hc36-data", {"items": items}, C["HC-99"]["url"])
    raise KeyError(name)


# ---------------------------------------------------------------- icons
ICONS = {
 "book": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21.5z"/><path d="M4 5.5v16M8 7h8M8 11h6"/>',
 "scroll": '<path d="M7 3h11a2 2 0 0 1 2 2v2h-3v11a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3v-1h10v1a1 1 0 0 0 1 1"/><path d="M7 3a2 2 0 0 0-2 2v13M9 8h5M9 12h5"/>',
 "cross": '<path d="M12 3v18M6.5 9h11"/>',
 "drop": '<path d="M12 3s6 6.4 6 11a6 6 0 0 1-12 0c0-4.6 6-11 6-11z"/><path d="M9.5 14.5a2.6 2.6 0 0 0 2.5 2.5" />',
 "ring": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.4"/>',
 "circle": '<circle cx="12" cy="12" r="8.5"/>',
 "family": '<circle cx="8" cy="7" r="2.6"/><circle cx="16.5" cy="7.5" r="2.2"/><path d="M3.5 19v-2.5A4 4 0 0 1 7.5 12.5h1A4 4 0 0 1 12.5 16.5V19M13 19v-2a3.4 3.4 0 0 1 3.4-3.4h.2A3.4 3.4 0 0 1 20 17v2"/>',
 "baby": '<circle cx="12" cy="8" r="4"/><path d="M5 20c.6-3.6 3.4-5.5 7-5.5s6.4 1.9 7 5.5"/><path d="M10.5 8h.01M13.5 8h.01M10.8 9.8c.7.6 1.7.6 2.4 0"/>',
 "hand": '<path d="M8 12V6a1.5 1.5 0 0 1 3 0v5M11 11V4.5a1.5 1.5 0 0 1 3 0V11M14 11V6a1.5 1.5 0 0 1 3 0v8a6 6 0 0 1-6 6h-.5a5 5 0 0 1-4-2l-3-4.2a1.5 1.5 0 0 1 2.3-1.9L8 14"/>',
 "pin": '<path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
 "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
 "tree": '<path d="M12 21v-7M12 14c-4 0-6.5-3-5.5-6.2C7.4 5 10.5 4 12 2c1.5 2 4.6 3 5.5 5.8C18.5 11 16 14 12 14z"/>',
 "hourglass": '<path d="M6 3h12M6 21h12M7 3c0 5 5 6 5 9s-5 4-5 9M17 3c0 5-5 6-5 9s5 4 5 9"/>',
 "shield": '<path d="M12 3l7.5 3v5.5c0 4.6-3.2 8-7.5 9.5-4.3-1.5-7.5-4.9-7.5-9.5V6z"/><path d="M9 12l2.2 2.2L15.5 10"/>',
 "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
 "heart": '<path d="M12 20s-8-4.8-8-10.5A4.5 4.5 0 0 1 12 7a4.5 4.5 0 0 1 8 2.5C20 15.2 12 20 12 20z"/>',
 "crown": '<path d="M3.5 18.5h17l1-11-5 4-4.5-7-4.5 7-5-4z"/>',
 "star": '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>',
 "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.2l2.7 2.8L16.3 9"/>',
 "question": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.6 2.6 0 1 1 3.6 2.4c-.8.4-1.1 1-1.1 1.8M12 17h.01"/>',
 "bulb": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V16h5v-.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/>',
 "warn": '<path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4.5M12 17.4h.01"/>',
 "bookmark": '<path d="M6 3h12v18l-6-4.5L6 21z"/>',
 "pen": '<path d="M4 20l1-4L16.5 4.5a2.1 2.1 0 0 1 3 3L8 19z"/><path d="M14.5 6.5l3 3"/>',
 "bell": '<path d="M6 17V11a6 6 0 0 1 12 0v6l1.5 2h-15zM10 21h4"/>',
 "music": '<path d="M9 18V5l11-2v13"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
 "church": '<path d="M12 2v5M10 4.5h4M12 7l6 4v10H6V11zM10 21v-5h4v5M3 21h18"/>',
 "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
 "calendar": '<rect x="3.5" y="5" width="17" height="15" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
 "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l5 5"/>',
 "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
 "toc": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
 "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
 "palette": '<path d="M12 3a9 9 0 1 0 0 18c1.3 0 2-.8 2-1.8 0-1.2-1-1.4-1-2.5 0-1 .8-1.7 1.8-1.7H17a4 4 0 0 0 4-4C21 6.9 17 3 12 3z"/><path d="M7.5 11h.01M10 7.5h.01M14.5 7.5h.01"/>',
 "scale": '<path d="M12 3v18M6 21h12M5 7h14M5 7l-2.5 6a3 3 0 0 0 5 0zM19 7l-2.5 6a3 3 0 0 0 5 0z"/>',
 "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l3 3M14 9l2 2"/>',
 "seal": '<circle cx="12" cy="9" r="6"/><path d="M8.5 14.5L7 21l5-3 5 3-1.5-6.5"/><path d="M9.5 9l1.8 1.8L15 7.5"/>',
 "people": '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.3"/><path d="M3 19c0-3.5 2.7-6 6-6s6 2.5 6 6M15 14c3 0 6 1.4 6 5"/>',
 "sprout": '<path d="M12 21v-9M12 12C12 8 9 6 5 6c0 4 2.5 6 7 6zM12 14c0-3 2-5 6-5 0 3.5-2 5-6 5z"/>',
 "path": '<path d="M5 21c0-5 14-5 14-10S5 7 5 3M12 3v2M12 8v2M12 15v2"/>',
 "spark": '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8zM19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>',
 "flag": '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
 "layers": '<path d="M12 3l9 5-9 5-9-5zM3 13l9 5 9-5"/>',
 "list": '<path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01"/>',
 "mountain": '<path d="M2.5 20l7-12 4 6 2.5-4 5.5 10z"/>',
 "brain": '<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 5 1.5V5A2 2 0 0 0 9 4zM15 4a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-5 1.5V5a2 2 0 0 1 2-1z"/>',
 "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
 "up": '<path d="M12 19V6M6 11l6-6 6 6"/>',
 "print": '<path d="M7 9V3h10v6M6 17H4v-6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v6h-2M7 14h10v7H7z"/>',
 "shuffle": '<path d="M3 7h3c5 0 6 10 11 10h4M3 17h3c1.7 0 2.9-.9 3.9-2.2M21 7h-4c-1.7 0-2.9.9-3.9 2.2M18.5 4.5L21 7l-2.5 2.5M18.5 14.5L21 17l-2.5 2.5"/>',
 "text": '<path d="M5 6V4h14v2M12 4v16M9 20h6"/>',
 "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
 "bolt": '<path d="M13 2L4.5 13.5H11L10 22l8.5-11.5H12z"/>',
 "cup": '<path d="M7 3h10l-.6 6.2A4.4 4.4 0 0 1 12 13.2a4.4 4.4 0 0 1-4.4-4L7 3z"/><path d="M12 13.2V19M8 21h8M7.4 7h9.2"/>',
 "bread": '<path d="M4 13c0-4.4 3.6-7 8-7s8 2.6 8 7v4.5a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17.5z"/><path d="M9 9.5l-1.2 2.5M13 9l-1 2.6M16.6 9.8l-1 2.4"/>',
 "table": '<path d="M3 9h18M5 9v11M19 9v11M3 9l2-4h14l2 4"/><circle cx="9" cy="6.8" r=".6"/><circle cx="15" cy="6.8" r=".6"/>',
 "lamb": '<path d="M7 11a3.5 3.5 0 0 1 3.5-3.5H15a4 4 0 0 1 4 4v1.5a3 3 0 0 1-3 3H9.5A2.5 2.5 0 0 1 7 13.5z"/><path d="M7 11.5L4.5 10.5 4 8l3 .8M10 16v3.5M16 16v3.5"/>',
 "door": '<path d="M5 21V4h11v17M3 21h18M16 4l3 1.5V21"/><path d="M8 3.2c.8 1 .8 1.6 0 2.6M13 3.2c.8 1 .8 1.6 0 2.6" stroke="#b3202a"/><circle cx="13.5" cy="13" r=".7"/>',
 "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
}




def sprite():
    syms = "".join('<symbol id="i-%s" viewBox="0 0 24 24">%s</symbol>' % (k, v) for k, v in ICONS.items())
    return '<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>%s</defs></svg>' % syms


def icon(name, cls=""):
    if name not in ICONS:
        raise SystemExit("unknown icon " + name)
    return '<svg class="ic %s" aria-hidden="true" focusable="false"><use href="#i-%s"/></svg>' % (cls, name)


CO_ICON = {"key": "star", "hard": "mountain", "mem": "bookmark", "warn": "warn", "info": "info", "ok": "check"}
CO_NAME = {"key": "重点", "hard": "难点", "mem": "记忆", "warn": "警戒", "info": "提示", "ok": "恩典"}

VARS = {
    "n_apostles": lambda: len(re.sub(r"\s", "", C["CREED-apostles"]["text"])),
    "n_nicene": lambda: len(re.sub(r"\s", "", C["CREED-nicene"]["text"])),
    "n_athanasian": lambda: len(re.sub(r"\s", "", C["CREED-athanasian"]["text"])),
    "n_hcq": lambda: len(HC_ORDER),
    "n_bc": lambda: len(BC_ORDER),
    "n_dort": lambda: len(DORT_ORDER),
    "date": lambda: BUILD_DATE,
    "version": lambda: VERSION,
}

DIRECTIVE = re.compile(r"\{\{\s*([A-Z0-9_]+)([^{}]*)\}\}")


def run_directive(m):
    name, arg = m.group(1), m.group(2).strip()
    left, _, right = arg.partition("|")
    toks = left.split()
    if name == "HC":
        part = toks[1] if len(toks) > 1 else "qa"
        marks = [x.strip() for x in right.split(";") if x.strip()] if right else None
        return fig_hc(int(toks[0]), part, marks=marks)
    if name == "BC":
        return fig_bc(int(toks[0]))
    if name == "DORT":
        return fig_dort(toks[0])
    if name == "CREED":
        marks = [x.strip() for x in right.split(";") if x.strip()] if right else None
        return fig_creed(toks[0], marks)
    if name == "DATA":
        return data_blob(toks[0])
    if name == "VAR":
        return str(VARS[toks[0]]())
    if name == "I":
        return icon(toks[0], " ".join(toks[1:]))
    if name == "INC":
        return process(read_src("_inc/" + toks[0] + ".html"))
    raise SystemExit("unknown directive: " + m.group(0))


CO_RE = re.compile(r"^:::[ \t]*(key|hard|mem|warn|info|ok)[ \t]*(.*?)\n(.*?)\n:::[ \t]*$", re.S | re.M)


def expand_callouts(t):
    def f(m):
        kind, title, content = m.group(1), m.group(2).strip() or CO_NAME[m.group(1)], m.group(3)
        return '<div class="co %s rv">%s<div><b class="t">%s</b>%s</div></div>' % (kind, icon(CO_ICON[kind]), title, content)
    return CO_RE.sub(f, t)


def process(text):
    text = expand_callouts(text)
    return DIRECTIVE.sub(run_directive, text)


def read_src(name):
    return (SRC / name).read_text(encoding="utf-8")


# ---------------------------------------------------------------- markdown sermon
HID = {"n": 0}


def hid(text):
    HID["n"] += 1
    slug = re.sub(r"[^\w\u4e00-\u9fff]+", "-", text).strip("-")[:48] or "h"
    return "h-%d-%s" % (HID["n"], slug)


def md_inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


MARKER_MAP = [
    (re.compile(r"【会众原文阅读位置：HC-99、HC-100.*?】"),
     '<div class="co info rv"><div><b class="t">会众原文阅读</b><p>此处齐读第99、100问。原文由语料载入。</p></div></div>\n{{HC 99}}\n{{HC 100}}'),
    (re.compile(r"【会众原文阅读位置：HC-99.*?】"),
     '<div class="co info rv"><div><b class="t">会众原文阅读</b><p>此处齐读第99问，特别注意“相反”之后的正面要求。原文由语料载入。</p></div></div>\n{{HC 99}}'),
    (re.compile(r"【会众原文阅读位置：HC-92.*?】"),
     '<div class="co info rv"><div><b class="t">会众原文阅读</b><p>此处阅读第92问中第三条诫命部分。全文由语料载入，第三条诫命以标记标出，文字未改。</p></div></div>\n{{HC 92 | 三、不可妄称耶和华你神的名；因为妄称耶和华名的，耶和华必不以他为无罪。}}'),
    (re.compile(r"【会众原文阅读位置：HC-122.*?】"),
     '<div class="co info rv"><div><b class="t">会众原文阅读</b><p>此处宣读主祷文第一祈求的解释。原文由语料载入。</p></div></div>\n{{HC 122}}'),
]


def convert_md(md):
    md = md.split("# 第五部分｜原文引证库", 1)[0]
    # drop the document title block before 一句话总结; keep from 一句话总结
    if "## 一句话总结" in md:
        md = md[md.index("## 一句话总结"):]
    for rx, repl in MARKER_MAP:
        md = rx.sub(repl, md)
    if "【会众原文阅读位置" in md:
        raise SystemExit("unreplaced reading marker remains")
    lines = md.splitlines()
    out, i, n = [], 0, len(lines)
    in_disc = False
    disc_buf = []

    def flush_disc():
        nonlocal disc_buf, in_disc
        if not disc_buf:
            return
        # first line is heading already emitted? we'll handle specially
        disc_buf = []

    while i < n:
        line = lines[i]
        if line.startswith("# ") and not line.startswith("## "):
            title = line[2:].strip()
            hid_ = hid(title)
            if title.startswith("第三部分"):
                in_disc = True
            elif title.startswith("第四部分") or title.startswith("第一部分") or title.startswith("第二部分") or title.startswith("第五部分"):
                in_disc = False
            out.append('<section class="sec" id="s-%s"><h2 id="%s">%s</h2></section>' % (hid_, hid_, md_inline(title)))
            i += 1
            continue
        if line.startswith("## "):
            title = line[3:].strip()
            hid_ = hid(title)
            # discussion questions
            m = re.match(r"^(\d+)\.\s+(.*)$", title)
            if in_disc and m:
                # collect until next ## or # 
                body_lines = []
                i += 1
                while i < n and not lines[i].startswith("## ") and not (lines[i].startswith("# ") and not lines[i].startswith("## ")):
                    body_lines.append(lines[i]); i += 1
                body_html = convert_blocks(body_lines)
                out.append(
                    '<details class="dq" id="h-q-%s"><summary>%s. %s</summary><div class="dq-body">%s</div></details>'
                    % (m.group(1), m.group(1), md_inline(m.group(2)), body_html)
                )
                continue
            if title.startswith("第三部分"):
                in_disc = True
            elif title.startswith("第四部分") or title.startswith("第一部分") or title.startswith("第二部分"):
                in_disc = title.startswith("第三部分")
            out.append('<section class="sec" id="s-%s"><h2 id="%s">%s</h2>' % (hid_, hid_, md_inline(title)))
            # close section later? keep open-ended; CSS doesn't require close matching strictly, but close at next h2
            i += 1
            # gather until next heading of level 1 or 2
            body_lines = []
            while i < n and not lines[i].startswith("## ") and not (lines[i].startswith("# ") and not lines[i].startswith("###")):
                if lines[i].startswith("# ") and not lines[i].startswith("##"):
                    break
                body_lines.append(lines[i]); i += 1
            # if discussion intro, convert normally; questions handled above
            out.append(convert_blocks(body_lines))
            out.append("</section>")
            continue
        # leftover
        chunk = []
        while i < n and not lines[i].startswith("#"):
            chunk.append(lines[i]); i += 1
        if chunk:
            out.append(convert_blocks(chunk))
        elif i < n:
            i += 1
    html_body = "\n".join(out)
    html_body = inject_visuals(html_body)
    return html_body


def convert_blocks(lines):
    out, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip() or line.strip() == "---":
            i += 1
            continue
        if line.startswith("### "):
            title = line[4:].strip()
            hid_ = hid(title)
            out.append('<h3 id="%s">%s</h3>' % (hid_, md_inline(title)))
            i += 1
            continue
        if line.startswith("> "):
            buf = []
            while i < n and lines[i].startswith(">"):
                buf.append(lines[i][1:].lstrip()); i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % md_inline(" ".join(buf)))
            continue
        if line.startswith("|"):
            rows = []
            while i < n and lines[i].startswith("|"):
                rows.append(lines[i]); i += 1
            out.append(render_table(rows))
            continue
        if re.match(r"^[-*] ", line) or re.match(r"^\d+\. ", line):
            ordered = bool(re.match(r"^\d+\. ", line))
            items = []
            while i < n and (re.match(r"^[-*] ", lines[i]) or re.match(r"^\d+\. ", lines[i]) or (lines[i].startswith("  ") and items)):
                if re.match(r"^[-*] ", lines[i]) or re.match(r"^\d+\. ", lines[i]):
                    items.append(re.sub(r"^([-*] |\d+\. )", "", lines[i]))
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            tag = "ol" if ordered else "ul"
            out.append("<%s>%s</%s>" % (tag, "".join("<li>%s</li>" % md_inline(x) for x in items), tag))
            continue
        # paragraph, possibly continued
        buf = [line]
        i += 1
        while i < n and lines[i].strip() and not lines[i].startswith(("#", "|", ">", "-", "*")) and not re.match(r"^\d+\. ", lines[i]) and lines[i].strip() != "---":
            buf.append(lines[i]); i += 1
        text = " ".join(x.strip() for x in buf)
        if text.startswith("{{") or text.startswith("<div"):
            out.append(text)
        else:
            out.append("<p>%s</p>" % md_inline(text))
    return "\n".join(out)


def render_table(rows):
    def cells(row):
        parts = [c.strip() for c in row.strip().strip("|").split("|")]
        return parts
    body = [r for r in rows if not re.match(r"^\|\s*:?-{3,}", r)]
    if not body:
        return ""
    head = cells(body[0])
    rest = body[1:]
    wide = " wide" if len(head) >= 4 else ""
    h = ['<div class="tbl-wrap min2 rv"><table class="%s"><thead><tr>%s</tr></thead><tbody>' % (
        wide.strip(), "".join("<th>%s</th>" % md_inline(c) for c in head))]
    for r in rest:
        cs = cells(r)
        h.append("<tr>%s</tr>" % "".join("<td>%s</td>" % md_inline(c) for c in cs))
    h.append("</tbody></table></div>")
    return "".join(h)


def inject_visuals(body):
    inserts = [
        ("四条神学闭环", "{{INC loops}}"),
        ("出3章与太26:57–68互文对照", "{{INC mirror}}"),
        ("视觉化蓝图", "{{INC map-ld36}}\n{{INC loops}}\n{{INC timeline-name}}\n{{INC mindmap-ld36}}\n{{INC mirror}}\n{{INC radar-hc99}}\n{{INC flip-charge}}"),
    ]
    for needle, html_ins in inserts:
        # insert after the h2/h3 that contains needle
        pat = re.compile(r'(<h[23] id="[^"]*">[^<]*%s[^<]*</h[23]>)' % re.escape(needle))
        body, nsub = pat.subn(r"\1\n" + html_ins, body, count=1)
    return body


def sermon_body():
    HID["n"] = 0
    md = (SRC / "ld36-sermon-content.md").read_text(encoding="utf-8")
    converted = convert_md(md)
    head = '''<header class="sec">
  <div class="chips"><span class="chip">{{I church}} 欧陆改革宗主日讲章</span><span class="chip">{{I book}} 出埃及记3章 · 马太福音26:57–68</span><span class="chip">{{I scroll}} 海德堡要理问答 · 主日36 · 问99–100</span><span class="chip">{{I calendar}} 2026-12-19</span></div>
  <h1>第三条诫命维护神的圣名</h1>
  <p class="sub">① 认识祂名的特权 · ② 使用祂名的责任</p>
  <p class="keyline"><span class="chip gold">识</span><span class="chip grace">护</span>先识名，后护名；恩典赐名，感恩护名。</p>
</header>
<div class="card onescreen rv" id="onescreen">
  <h2 id="h-onescreen"><span class="num">★</span>一屏看全讲</h2>
  <p class="os-row"><b>经文</b>出埃及记3章；马太福音26:57–68。讲解一律标为大意。</p>
  <p class="os-row"><b>要理</b>主日36，问99–100。合法起誓见 <a href="hc.html#q101">主日37</a>。主祷文第一祈求见 <a href="hc.html#q122">问122</a>。</p>
  <p class="os-row"><b>口诀</b><a href="points.html#h-p1">识</a> · <a href="points.html#h-p2">护</a>。知、认、求、荣；戒咒、戒假、戒滥、戒默。</p>
  <p class="os-row"><b>审读</b>出埃及年代两说并列；何烈／西奈位置加框；公会夜审与《密西拿》只说有讨论；利24死刑属旧约神权政体，不是今日教会的模式。</p>
</div>
'''
    lib = ['<section class="sec" id="s-h-lib"><h2 id="h-lib">原文引证库</h2>',
           '<p>以下各块由构建脚本从 corpus/ld36-corpus.json 逐字载入。脚注标记以上标显示。讲解写在引文之外。</p>']
    for n in HC_ORDER:
        lib.append(fig_hc(n, anchor=True))
    for n in BC_ORDER:
        lib.append(fig_bc(n, anchor=True))
    for k in DORT_ORDER:
        lib.append(fig_dort(k, anchor=True))
    for name in ("apostles", "nicene", "athanasian"):
        lib.append(fig_creed(name, anchor=True))
    lib.append("</section>")
    return head + converted + "\n".join(lib)


# ---------------------------------------------------------------- generated corpus pages
def build_hc():
    chips = "".join('<a href="#q%d">%d</a>' % (n, n) for n in HC_ORDER)
    items = "".join('<section class="item" data-n="%d">%s</section>' % (n, fig_hc(n, "qa", anchor=True)) for n in HC_ORDER)
    return ('<div class="sec"><h1 style="font-size:clamp(1.6rem,1.2rem+2vw,2.4rem)">海德堡要理问答 · 主日36所用问答</h1>'
            '<p class="muted">本页列出本主日研读所用的问答：%s。全文由脚本从 corpus/ld36-corpus.json 逐字载入（来源 <a href="%s" target="_blank" rel="noopener">ccifellowship.org</a>）。脚注标记以上标显示，引用经文列于每问之下。本站语料只收录这些问答，不是129问全文。</p>'
            '<div class="ctrl" style="justify-content:flex-start"><input class="search" id="q-search" type="search" placeholder="搜索关键词（如：咒诅、圣名、安慰）…" aria-label="搜索"><label>跳到问答 <input id="jump-n" type="number" min="1" max="129" value="99" style="width:5.5em;padding:.4rem;border-radius:10px;border:1px solid var(--line);background:var(--panel);color:var(--text)"></label><button type="button" class="pri" id="jump-go">前往</button><span class="chip grace" id="count" aria-live="polite"></span></div>'
            '<div class="jump" id="jump" role="navigation" aria-label="问答跳转">%s</div>'
            '<div class="co info rv">%s<div><b class="t">提示</b><p>本主日正文：<a href="#q99">问99</a>、<a href="#q100">问100</a>。衔接：<a href="#q101">问101</a>、<a href="#q102">问102</a>。语境：<a href="#q92">问92</a>（第三条诫命）、<a href="#q122">问122</a>（主祷文第一祈求）。</p></div></div>'
            '%s</div>') % ("、".join("问%d" % n for n in HC_ORDER), esc(C["HC-99"]["url"]), chips, icon("info"), items)


def build_belgic():
    chips = "".join('<a href="#art%d">%d</a>' % (n, n) for n in BC_ORDER)
    items = "".join('<section class="item" data-n="%d">%s</section>' % (n, fig_bc(n, anchor=True)) for n in BC_ORDER)
    return ('<div class="sec"><h1 style="font-size:clamp(1.6rem,1.2rem+2vw,2.4rem)">比利时信条 · 主日36所用条文</h1>'
            '<p class="muted">本页列出本主日所用条文：第%s条。正文由脚本从 corpus/ld36-corpus.json 逐字载入。参考经文列表取自同日抓取的原始页面，与条文正文分开列出。本站语料不是37条全文。</p>'
            '<div class="ctrl" style="justify-content:flex-start"><input class="search" id="q-search" type="search" placeholder="搜索关键词（如：启示、洗礼、教会）…" aria-label="搜索"><span class="chip grace" id="count" aria-live="polite"></span></div>'
            '<div class="jump" id="jump" role="navigation" aria-label="条文跳转">%s</div>%s</div>') % (
        "、".join(str(n) for n in BC_ORDER), chips, items)


def build_dort():
    chips = "".join('<a href="#d%s">%s</a>' % (k.replace("/", "-"), k) for k in DORT_ORDER)
    items = "".join('<section class="item" data-n="%s">%s</section>' % (k, fig_dort(k, anchor=True)) for k in DORT_ORDER)
    return ('<div class="sec"><h1 style="font-size:clamp(1.6rem,1.2rem+2vw,2.4rem)">多特信经 · 主日36所用条文</h1>'
            '<p class="muted">本页列出：第一项第7、14条；第三、四项第6条；第五项第6、15条。条文正文由 corpus 逐字载入；站点参考经文另列于正文之后，不并入正文。本站语料不是多特全文。</p>'
            '<div class="ctrl" style="justify-content:flex-start"><input class="search" id="q-search" type="search" placeholder="搜索关键词（如：拣选、福音、持守）…" aria-label="搜索"><span class="chip grace" id="count" aria-live="polite"></span></div>'
            '<div class="jump" id="jump" role="navigation" aria-label="条文跳转">%s</div>%s</div>') % (chips, items)


def build_forms_read():
    blocks = []
    blocks.append('<header class="sec"><h1 style="font-size:clamp(1.6rem,1.2rem+2.4vw,2.6rem);margin-bottom:.3em">%s 三项联合信条 · 主日36阅读</h1>'
                  '<p class="lead" style="font-size:1rem">海德堡、比利时、多特在本主日所用的条文，全部由 corpus 逐字载入。完整分页见 <a href="hc.html">海德堡</a>、<a href="belgic.html">比利时</a>、<a href="dort.html">多特</a>。</p>'
                  '<div class="chips"><a class="chip water" href="#forms-hc">海德堡</a><a class="chip grace" href="#forms-bc">比利时</a><a class="chip rose" href="#forms-dort">多特</a></div></header>'
                  % icon("layers", "icolor-n"))
    blocks.append('<section class="sec" id="forms-hc"><h2 id="h-forms-hc">海德堡要理问答</h2>')
    for n in HC_ORDER:
        blocks.append(fig_hc(n, anchor=True))
    blocks.append("</section><section class=\"sec\" id=\"forms-bc\"><h2 id=\"h-forms-bc\">比利时信条</h2>")
    for n in BC_ORDER:
        blocks.append(fig_bc(n, anchor=True))
    blocks.append("</section><section class=\"sec\" id=\"forms-dort\"><h2 id=\"h-forms-dort\">多特信经</h2>")
    for k in DORT_ORDER:
        blocks.append(fig_dort(k, anchor=True))
    blocks.append("</section>")
    return "".join(blocks)


# ---------------------------------------------------------------- layout
NAV = [
    ("index.html", "首页", "church"),
    ("sermon.html", "讲章", "book"),
    ("creeds-read.html", "信经阅读", "scroll"),
    ("forms-read.html", "三项信条", "layers"),
    ("compare.html", "信经比较", "scale"),
    ("points.html", "两点专题", "mountain"),
    ("memorize.html", "背诵", "brain"),
    ("resources.html", "资源", "link"),
]
LOGO = ('<svg class="logo" viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e2b53e"/><stop offset="1" stop-color="#b7860b"/></linearGradient></defs>'
        '<rect x="5.2" y="6" width="8" height="16.5" rx="1.3" fill="none" stroke="url(#lg)" stroke-width="1.7"/>'
        '<rect x="15.2" y="6" width="8" height="16.5" rx="1.3" fill="none" stroke="url(#lg)" stroke-width="1.7"/>'
        '<path d="M7.2 10.2h4M7.2 13.2h4M17.2 10.2h4M17.2 13.2h4" stroke="#b3202a" stroke-width="1.15" stroke-linecap="round"/>'
        '<path d="M8 26.5c3.2-2.2 6.2-3.2 10.2-3.2" fill="none" stroke="#14663d" stroke-width="1.6" stroke-linecap="round"/>'
        '<path d="M16.4 22.2l2.2 1.2-2.3.5" fill="none" stroke="#14663d" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def heading_toc(body):
    items = []
    for m in re.finditer(r'<h([23])\s+id="([^"]+)"[^>]*>(.*?)</h\1>', body, re.S):
        lvl, hid_, inner = m.group(1), m.group(2), m.group(3)
        inner = re.sub(r"<svg.*?</svg>", "", inner, flags=re.S)
        inner = re.sub(r"<[^>]+>", "", inner)
        inner = html.unescape(inner).strip()
        if inner:
            items.append((lvl, hid_, inner))
    # discussion summaries
    for m in re.finditer(r'<details class="dq" id="([^"]+)"><summary>(.*?)</summary>', body, re.S):
        inner = re.sub(r"<[^>]+>", "", m.group(2))
        items.append(("3", m.group(1), html.unescape(inner).strip()))
    return items


LIVE_FOOT = ('<div class="live">线上链接 / Live links：'
             '<a href="%s" target="_blank" rel="noopener">GitHub Pages</a> · '
             '<a href="%s" target="_blank" rel="noopener">Surge</a> · '
             '<a href="%s" target="_blank" rel="noopener">Repository</a></div>') % (GH_URL, SURGE_URL, REPO_URL)


def layout(fname, title, desc, body, toc=True, bodycls=""):
    items = heading_toc(body) if toc else []
    has_toc = toc and items
    nav = "".join('<a href="%s"%s>%s<span>%s</span></a>' % (
        f, ' aria-current="page"' if f == fname or (fname in ("hc.html", "belgic.html", "dort.html") and f == "forms-read.html") else "",
        icon(ic), esc(lbl)) for f, lbl, ic in NAV)
    toc_html = ""
    if has_toc:
        toc_html = ('<aside id="toc" class="toc" aria-label="目录"><h2><span>%s 目录</span><button class="hbtn toc-close" type="button" aria-label="关闭目录">×</button></h2><nav>%s</nav></aside><div class="toc-scrim"></div>'
                    % (icon("toc"), "".join('<a class="l%s" href="#%s">%s</a>' % (l, i, esc(t)) for l, i, t in items)))
    toc_btn = '<button id="toc-btn" class="hbtn" type="button" aria-controls="toc" aria-expanded="false">%s<span class="lbl">目录</span></button>' % icon("toc") if has_toc else ""
    head = ('<!DOCTYPE html>\n<html lang="zh-Hans" data-theme="parchment">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
            '<title>%s · 维护神的圣名</title>\n<meta name="description" content="%s">\n<meta name="theme-color" content="#0e1a2b">\n'
            '<script>(function(){try{var t=localStorage.getItem("ld36-theme");if(!t)t=matchMedia("(prefers-color-scheme: dark)").matches?"dark":"parchment";document.documentElement.setAttribute("data-theme",t)}catch(e){}})()</script>\n'
            '<link rel="stylesheet" href="assets/style.css">\n</head>\n') % (esc(title), esc(desc))
    hdr = ('<body class="%s" data-toc="closed">\n%s\n<div id="progress" aria-hidden="true"></div>\n'
           '<header class="hdr"><a class="brand" href="index.html" aria-label="首页">%s<span class="brand-t">维护圣名 · 主日36</span></a>'
           '<nav class="nav" id="nav" aria-label="主导航">%s</nav>'
           '<div class="hdr-tools">%s<button id="theme-btn" class="hbtn" type="button">%s<span class="lbl">羊皮纸</span></button>'
           '<button id="nav-btn" class="hbtn only-m" type="button" aria-controls="nav" aria-expanded="false" aria-label="菜单">%s</button></div></header>\n') % (
        bodycls, sprite(), LOGO, nav, toc_btn, icon("palette"), icon("menu"))
    live = LIVE_FOOT if fname in ("index.html", "resources.html") else ""
    readbar = ('<div class="readbar no-print" role="region" aria-label="朗读">'
               '<button id="read-aloud" class="hbtn" type="button" aria-pressed="false">%s<span>朗读正文</span></button>'
               '<p id="read-status" class="muted small">使用浏览器自带语音，不会自动播放，也不是人声录音。若系统没有语音，请改用设备自带的朗读。</p></div>') % icon("music")
    foot = ('<footer class="ftr"><div>第三条诫命维护神的圣名 · 海德堡要理问答主日36（问99–100）· 出埃及记3章 · 马太福音26:57–68 · %s · 最后更新 %s</div>'
            '<div>三大普世信经与三项联合信条的原文均由构建脚本从 <a href="%s" target="_blank" rel="noopener">ccifellowship.org</a> 的存档逐字载入；讲章与解说为本站作者自撰。</div>'
            '%s<div><a href="resources.html">资源与出处</a> · <a href="#top">回到顶部</a></div></footer>\n'
            '<button id="totop" type="button" aria-label="回到顶部">%s</button>\n') % (VERSION, BUILD_DATE, SITE, live, icon("up"))
    scripts = '<script src="assets/app.js" defer></script>\n'
    extra = PAGE_SCRIPTS.get(fname, [])
    for s in extra:
        scripts += '<script src="assets/%s" defer></script>\n' % s
    layout_cls = "layout has-toc" if has_toc else "layout"
    main = '<div class="%s">%s<main id="main" class="main">%s%s</main></div>\n' % (layout_cls, toc_html, readbar, body)
    return head + hdr + '<a id="top"></a>' + main + foot + scripts + "</body>\n</html>\n"


PAGE_SCRIPTS = {
    "creeds-read.html": ["creeds.js"],
    "forms-read.html": ["forms.js"],
    "hc.html": ["forms.js"],
    "belgic.html": ["forms.js"],
    "dort.html": ["forms.js"],
    "memorize.html": ["memorize.js", "cloze.js"],
}

PAGES = {
    "index.html": ("首页", "海德堡要理问答主日36、出埃及记3章、马太福音26:57–68：第三条诫命维护神的圣名", False),
    "sermon.html": ("讲章", "欧陆改革宗主日讲章：第三条诫命维护神的圣名（出3；太26:57–68；HC主日36问99–100）", True),
    "creeds-read.html": ("三大普世信经 · 阅读与背诵", "使徒信经、尼西亚信经、亚他那修信经——干净阅读版与背诵模式（原文取自ccifellowship.org）", True),
    "forms-read.html": ("三项联合信条 · 主日36阅读", "海德堡、比利时、多特在主日36所用条文的干净阅读页", True),
    "compare.html": ("三大信经与三项信条比较", "三大普世信经、三项联合信条与标明的威斯敏斯特准则摘要，以及主日36对照表", True),
    "points.html": ("两点专题 · 识名与护名", "认识祂名的特权，使用祂名的责任；出3与太26对照", True),
    "memorize.html": ("速记中心", "闪卡、十五道填空、总结金句、七天复习与可打印摘要", True),
    "resources.html": ("研读资源与出处", "经文大意、神的名参照表、历史保留事项与延伸参考网站", True),
}


def main():
    out = {}
    for fname, (title, desc, toc) in PAGES.items():
        if fname == "sermon.html":
            body = process(sermon_body())
        elif fname == "forms-read.html":
            body = process(build_forms_read())
        else:
            if not (SRC / fname).exists():
                print("SKIP (no src)", fname)
                continue
            body = process(read_src(fname))
        out[fname] = layout(fname, title, desc, body, toc)
    out["hc.html"] = layout("hc.html", "海德堡要理问答 · 主日36所用问答", "海德堡问1、2、31、32、92–95、99–102、122", process(build_hc()), toc=False)
    out["belgic.html"] = layout("belgic.html", "比利时信条 · 主日36所用条文", "比利时信条第1、2、8、9、10、21、25、26、27、29、34条", process(build_belgic()), toc=False)
    out["dort.html"] = layout("dort.html", "多特信经 · 主日36所用条文", "多特信经1.7、1.14、3/4.6、5.6、5.15", process(build_dort()), toc=False)
    for fname, content in out.items():
        (ROOT / fname).write_text(content, encoding="utf-8")
        print("wrote %-24s %8.1f KB" % (fname, len(content.encode("utf-8")) / 1024))


if __name__ == "__main__":
    main()
