import re, json, sys, glob
from html.parser import HTMLParser
INLINE={'a','strong','b','em','i','u','code','span','br','small','abbr','sup','sub','mark','time','img','wbr','kbd','s','q','cite','bdi'}
SKIP={'script','style','svg','noscript','template'}
VOID={'br','img','wbr','hr','meta','link','input','source','area','base','col','embed','param','track'}
class P(HTMLParser):
    def __init__(s,src):
        super().__init__(convert_charrefs=False); s.src=src
        ls=src.split('\n'); s.lo=[0]
        for l in ls: s.lo.append(s.lo[-1]+len(l)+1)
        s.root={'tag':'#root','ch':[],'inner':0}; s.st=[s.root]; s.skip=0
    def off(s): l,c=s.getpos(); return s.lo[l-1]+c
    def handle_starttag(s,t,a):
        o=s.off(); e=o+len(s.get_starttag_text())
        if s.skip:
            if t in SKIP and t not in VOID: s.skip+=1
            return
        n={'tag':t,'s':o,'inner':e,'ch':[]}
        s.st[-1]['ch'].append(n)
        if t in SKIP: s.skip=1; s.st.append(n); return
        if t in VOID: n['end']=e; n['iend']=e; return
        s.st.append(n)
    def handle_startendtag(s,t,a):
        o=s.off(); e=o+len(s.get_starttag_text())
        if s.skip: return
        s.st[-1]['ch'].append({'tag':t,'s':o,'inner':e,'iend':e,'end':e,'ch':[]})
    def handle_endtag(s,t):
        o=s.off()
        if s.skip:
            if t in SKIP:
                s.skip-=1
                if s.skip==0:
                    n=s.st.pop(); n['iend']=o; n['end']=s.src.index('>',o)+1
            return
        # pop to matching
        for i in range(len(s.st)-1,0,-1):
            if s.st[i]['tag']==t:
                while len(s.st)>i:
                    n=s.st.pop(); n['iend']=o if n['tag']==t else o; n['end']=s.src.index('>',o)+1 if n['tag']==t else o
                return
    def handle_data(s,d):
        if s.skip: return
        o=s.off(); s.st[-1]['ch'].append({'tag':'#text','s':o,'end':o+len(d)})
    def handle_entityref(s,n):
        if s.skip: return
        o=s.off(); s.st[-1]['ch'].append({'tag':'#text','s':o,'end':o+len(n)+2})
    def handle_charref(s,n):
        if s.skip: return
        o=s.off(); s.st[-1]['ch'].append({'tag':'#text','s':o,'end':o+len(n)+3})
    def handle_comment(s,d):
        if s.skip: return
        o=s.off(); s.st[-1]['ch'].append({'tag':'#comment','s':o,'end':o+len(d)+7})
def has_block(n):
    for c in n['ch']:
        if c['tag'] in ('#text','#comment'): continue
        if c['tag'] not in INLINE or c['tag'] in SKIP or has_block(c): return True
    return False
def runs(src):
    p=P(src); p.feed(src); p.close()
    out=[]
    def walk(n):
        cur=[]
        def flush():
            if cur:
                a,b=cur[0]['s'],cur[-1]['end']
                txt=src[a:b]
                if re.search(r'[A-Za-z]{2}',re.sub(r'<[^>]+>','',txt)):
                    # trim whitespace
                    la=len(txt)-len(txt.lstrip()); lb=len(txt.rstrip())
                    out.append((a+la,a+lb))
            cur.clear()
        for c in n['ch']:
            t=c['tag']
            if t=='#comment': flush(); continue
            if t=='#text' or (t in INLINE and t not in SKIP and not has_block(c)):
                cur.append(c)
            else:
                flush()
                if t not in SKIP: walk(c)
        flush()
    walk(p.root)
    return out
