# Verify LD36 verbatim blocks against freshly fetched ccifellowship.org HTML (independent re-extraction)
import json,re,copy,sys,glob,os
from bs4 import BeautifulSoup
HERE=os.path.dirname(os.path.abspath(__file__))
R=os.path.join(HERE,'raw')
def soup(f):
    s=BeautifulSoup(open(os.path.join(R,f),encoding='utf8').read(),'lxml'); m=s.select_one('main'); return m.select_one('#block-tulip-content') or m
def sup(el):
    el=copy.copy(el)
    for x in el.select('sup'): x.replace_with('^'+x.get_text())
    return el
def title(f):
    return re.search(r'<title>(.*?) \|',open(os.path.join(R,f),encoding='utf8').read()).group(1).strip()
def fname(url): return url.split('book-of-praise/')[1].replace('/','_')+'.html'
C=json.load(open(os.path.join(HERE,'ld36-corpus.json')))
def fresh(k):
    v=C[k]; f=fname(v['url']); c=soup(f)
    if v['kind']=='hc':
        for art in c.find_all('article'):
            h4=art.find('h4')
            if h4 and art.find('article') is None and h4.get_text().strip().startswith(f"{v['q']}．"):
                return h4.get_text().strip()+'\n\n'+'\n\n'.join(sup(p).get_text().strip() for p in art.find_all('p'))
    if v['kind']=='creed':
        return '\n\n'.join(x.get_text().strip() for x in c.select_one('.alert').find_all('p')).rstrip()
    art=c.select_one('article.article-body') or c
    return title(f)+'\n\n'+'\n\n'.join(sup(p).get_text().strip() for p in art.find_all('p') if not p.find_parent('ol',class_='reference-list'))
def block(k,v):
    if v['kind']=='hc': return v['question']+'\n\n'+v['answer']
    if v['kind']=='creed': return v['text'].rstrip()
    return v['title']+'\n\n'+'\n\n'.join(v['paragraphs'])
rep=[]
# A corpus json vs fresh HTML
bad=[k for k in C if block(k,C[k])!=fresh(k)]
rep.append(f"A. corpus JSON vs fresh ccifellowship.org HTML: {len(C)-len(bad)}/{len(C)} match; mismatches: {bad}")
# B corpus md
md=open(os.path.join(HERE,'ld36-corpus.md')).read()
mb=dict((m.group(1),m.group(2)) for m in re.finditer(r"## ([A-Z]+-[^｜\s]+)(?:｜[^\n]*)?\n.*?```text\n(.*?)\n```",md,re.S))
bad=[k for k in C if mb.get(k)!=fresh(k)]
rep.append(f"B. corpus markdown vs fresh HTML: {len(C)-len(bad)}/{len(C)} match; mismatches: {bad}")
# C sermon draft library
docs=sys.argv[1:] or ['/workspace/ld36/ld36-sermon-content.md']
for d in docs:
    if not os.path.exists(d): rep.append(f"C. {d}: not found"); continue
    doc=open(d).read()
    body,lib=doc.split('# 第五部分｜原文引证库',1)
    blocks=re.findall(r"## ([^｜\s]+)｜[^\n]*\n.*?```text\n(.*?)\n```",lib,re.S)
    bad=[b for b,t in blocks if fresh(b)!=t]
    rep.append(f"C. {d}: library verbatim blocks {len(blocks)-len(bad)}/{len(blocks)} match fresh HTML; mismatches: {bad}")
    ids=set(b for b,_ in blocks)
    refs=set(re.findall(r"\b((?:HC|BC|DORT)-[0-9/]+(?:-[0-9]+)?|CREED-[a-z]+)",body))
    rep.append(f"   referenced ids missing from library: {sorted(r for r in refs if r not in ids)}")
    # leak scan: body text outside library containing >=N chars of confessional text
    corp=[re.sub(r'\^\d+','',fresh(k)) for k in C]
    big=re.sub(r'\s','','\n'.join(corp))
    B=re.sub(r'\s','',body)
    for N in (12,):
        hits=[];seen=set()
        for i in range(len(B)-N+1):
            s=B[i:i+N]
            if s in seen: continue
            if s in big and not re.search(r'[A-Za-z0-9|#*`]',s): hits.append(s); seen.add(s)
        rep.append(f"   body passages (>= {N} chars) identical to confessional text: {len(hits)} {hits[:20]}")
    # secrets scan
    import os
    sec=[n for n in ('SURGE_PASSWORD','NETLIFY_AUTH_TOKEN') if os.environ.get(n) and os.environ.get(n) in doc]
    rep.append(f"   secret strings found: {sec}")
print('\n'.join(rep))
