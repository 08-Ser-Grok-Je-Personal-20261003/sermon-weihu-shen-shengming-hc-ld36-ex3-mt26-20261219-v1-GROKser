#!/usr/bin/env python3
"""Headless layout QA: overflow, TOC, cloze/flashcards, console errors, screenshots.
usage: python3 tools/qa.py [outdir] [--shots]"""
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else Path("/tmp/shots-ld36")
SHOTS = "--shots" in sys.argv
OUT.mkdir(parents=True, exist_ok=True)
WIDTHS = [(360, 780), (400, 860), (768, 1024), (1280, 800)]
pages = [p.name for p in sorted(ROOT.glob("*.html"))]

JS_OVERFLOW = r"""
() => {
  const W = window.innerWidth, res = {sw: document.documentElement.scrollWidth, bw: document.body.scrollWidth, W, bad: []};
  const inScroll = el => { for (let e = el; e && e !== document.body; e = e.parentElement) {
      if (e.classList && (e.classList.contains('tbl-wrap') || e.classList.contains('svg-wrap') || e.classList.contains('scrollbox'))) return true;
      const cs = getComputedStyle(e); if ((cs.overflowX === 'auto' || cs.overflowX === 'scroll') && e !== document.documentElement) return true; } return false; };
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('svg') && el.tagName.toLowerCase() !== 'svg') continue;
    const r = el.getBoundingClientRect(); if (r.width === 0 && r.height === 0) continue;
    const cs = getComputedStyle(el); if (cs.position === 'fixed' || cs.visibility === 'hidden' || cs.display === 'none') continue;
    if (el.closest('[hidden]') || el.closest('.sr-only')) {}
    if (inScroll(el)) continue;
    if (el.closest('#toc')) continue;
    if (r.right > W + 1 || r.left < -1) res.bad.push(['out', el.tagName + '.' + (el.className && el.className.baseVal === undefined ? el.className : ''), Math.round(r.left), Math.round(r.right)]);
    else if (el.scrollWidth > el.clientWidth + 2 && ['visible','clip'].indexOf(cs.overflowX) < 0 && !inScroll(el.parentElement||el)) res.bad.push(['inner', el.tagName + '.' + el.className + ' «' + (el.textContent||'').slice(0,30) + '»', el.scrollWidth, el.clientWidth]);
  }
  for (const card of document.querySelectorAll('.card,.co,.vq,.vs,.sitecard,.print-sheet,details.dq,.fc-face')) {
    if (inScroll(card)) continue;
    const cr = card.getBoundingClientRect();
    for (const ch of card.querySelectorAll('*')) {
      if (inScroll(ch) && ch.closest('.tbl-wrap,.svg-wrap')) continue;
      if (ch.closest('svg') && ch.tagName.toLowerCase() !== 'svg') continue;
      const r = ch.getBoundingClientRect(); if (!r.width) continue;
      if (getComputedStyle(ch).position==='absolute') continue;
      if (ch.closest('.tbl-wrap,.svg-wrap')) continue;
      if (r.right > cr.right + 2 || r.left < cr.left - 2) { res.bad.push(['card', card.className + ' > ' + ch.tagName, Math.round(r.left - cr.left), Math.round(r.right - cr.right)]); break; }
    }
  }
  return res;
}
"""

JS_OVERLAP = r"""
() => {
  const bad = [];
  const texts = [...document.querySelectorAll('h1,h2,h3,p,li,summary,figcaption,.sumline')].filter(el => {
    const cs = getComputedStyle(el);
    if (cs.display==='none'||cs.visibility==='hidden') return false;
    if (el.closest('[hidden]')||el.closest('#toc')||el.closest('svg')) return false;
    const det = el.closest('details');
    if (det && !det.open && !el.closest('summary')) return false;
    const r = el.getBoundingClientRect();
    return r.width>8 && r.height>8;
  });
  for (let i=0;i<texts.length;i++){
    const a=texts[i].getBoundingClientRect();
    for (let j=i+1;j<Math.min(texts.length,i+12);j++){
      if (texts[i].contains(texts[j])||texts[j].contains(texts[i])) continue;
      const b=texts[j].getBoundingClientRect();
      const ix=Math.max(0, Math.min(a.right,b.right)-Math.max(a.left,b.left));
      const iy=Math.max(0, Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top));
      const area=ix*iy, minA=Math.min(a.width*a.height,b.width*b.height);
      if (ix>12 && iy>12 && area>0.45*minA) bad.push([texts[i].tagName, texts[j].tagName, Math.round(ix), Math.round(iy)]);
    }
  }
  return bad.slice(0,8);
}
"""

report = []
def log(page, w, msg):
    report.append((page, w, msg)); print("[%s @%d] %s" % (page, w, msg))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--disable-gpu"])
    for pg in pages:
        for w, h in WIDTHS:
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m, errs=errs: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e, errs=errs: errs.append("PAGEERROR " + str(e)))
            page.goto((ROOT / pg).as_uri())
            page.wait_for_timeout(350)
            page.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in')); document.querySelectorAll('.item').forEach(e=>e.style.contentVisibility='visible')")
            for th in ("parchment", "light", "dark"):
                page.evaluate("t=>document.documentElement.setAttribute('data-theme',t)", th)
                r = page.evaluate(JS_OVERFLOW)
                ok = r["sw"] <= w + 1 and r["bw"] <= w + 1
                if not ok:
                    log(pg, w, "FAIL scrollWidth %s/%s > %s (theme %s)" % (r["sw"], r["bw"], w, th))
                if r["bad"]:
                    log(pg, w, "OVERFLOW %s: %s" % (th, json.dumps(r["bad"][:6], ensure_ascii=False)))
                ov = page.evaluate(JS_OVERLAP)
                if ov:
                    log(pg, w, "OVERLAP %s: %s" % (th, json.dumps(ov, ensure_ascii=False)))
            page.evaluate("document.documentElement.setAttribute('data-theme','parchment')")
            if page.query_selector("#toc-btn"):
                body = lambda: page.evaluate("document.body.getAttribute('data-toc')")
                s0 = body()
                page.click("#toc-btn"); page.wait_for_timeout(300)
                s1 = body()
                if s0 == s1:
                    log(pg, w, "FAIL toc toggle no state change %s" % s0)
                if w < 1100 and s1 == "open":
                    page.mouse.click(w - 4, 300); page.wait_for_timeout(250)
                    if body() != "closed":
                        page.evaluate("document.body.setAttribute('data-toc','closed')")
                else:
                    page.click("#toc-btn"); page.wait_for_timeout(200)
            if pg == "creeds-read.html":
                for mode in ("cloze", "prog", "test"):
                    page.click('#modes button[data-mode=%s]' % mode); page.wait_for_timeout(200)
                    n = page.evaluate("document.querySelectorAll('.practice:not([hidden])').length")
                    if n < 1: log(pg, w, "FAIL mode %s shows no practice area" % mode)
                    r = page.evaluate(JS_OVERFLOW)
                    if r["sw"] > w + 1: log(pg, w, "FAIL overflow in mode %s" % mode)
                page.click('#modes button[data-mode=read]')
            if pg == "memorize.html":
                for dck in ("heads", "texts", "concepts", "hc36", "creed", "all"):
                    page.click('[data-deck=%s]' % dck); page.wait_for_timeout(80)
                    q = page.evaluate("document.getElementById('fc-q').textContent.length")
                    if q < 2: log(pg, w, "FAIL deck %s empty" % dck)
                    page.click("#fc", position={"x":6,"y":6}); page.wait_for_timeout(650)
                    fl = page.evaluate("document.getElementById('fc').classList.contains('flip')")
                    if not fl: log(pg, w, "FAIL deck %s card did not flip" % dck)
                    page.click('[data-grade=good]'); page.wait_for_timeout(60)
                n = page.evaluate("document.querySelectorAll('#quiz-ser .q-opts button').length")
                if n < 2: log(pg, w, "FAIL quiz no options")
                else:
                    page.click("#quiz-ser .q-opts button >> nth=0"); page.wait_for_timeout(80)
                page.fill(".cloze-in >> nth=0", "何烈")
                page.click(".cloze-check >> nth=0"); page.wait_for_timeout(60)
                fb = page.evaluate("document.querySelector('.cloze-fb').textContent")
                if "正确" not in fb: log(pg, w, "FAIL cloze check %s" % fb)
            if pg in ("hc.html", "belgic.html", "dort.html"):
                term = {"hc.html": "咒诅", "belgic.html": "洗礼", "dort.html": "拣选"}[pg]
                page.fill("#q-search", term); page.wait_for_timeout(300)
                vis = page.evaluate("[...document.querySelectorAll('.item')].filter(e=>!e.hidden && getComputedStyle(e).display!=='none').length")
                tot = page.evaluate("document.querySelectorAll('.item').length")
                if not (0 < vis < tot): log(pg, w, "FAIL search filter visible=%d total=%d" % (vis, tot))
                page.fill("#q-search", "")
            if errs:
                log(pg, w, "CONSOLE ERRORS: %s" % errs[:4])
            if page.query_selector("#read-aloud") is None:
                log(pg, w, "FAIL missing read-aloud control")
            if SHOTS and pg in ("index.html", "sermon.html", "points.html", "memorize.html", "creeds-read.html", "compare.html") and w in (360, 1280):
                page.evaluate("document.querySelectorAll('.rv').forEach(e=>e.classList.add('in'))")
                page.screenshot(path=str(OUT / ("%s-%d.png" % (pg[:-5], w))), full_page=False)
            ctx.close()
    ctx = b.new_context(viewport={"width": 400, "height": 800})
    page = ctx.new_page()
    page.goto((ROOT / "index.html").as_uri())
    page.evaluate("localStorage.setItem('ld36-theme','parchment')")
    page.reload()
    page.click("#theme-btn")
    t1 = page.evaluate("() => ({attr: document.documentElement.getAttribute('data-theme'), store: localStorage.getItem('ld36-theme')})")
    if t1["attr"] != "light" or t1["store"] != "light":
        log("index.html", 400, "FAIL theme switch %s" % t1)
    else:
        print("[index.html @400] theme switch OK")
    ctx.close()
    b.close()
print("\nQA done; %d findings" % len(report))
json.dump(report, open(OUT / "report.json", "w"), ensure_ascii=False, indent=1)
sys.exit(1 if report else 0)
