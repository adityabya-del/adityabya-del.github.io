import re
TAG=re.compile(r'<(/?)([a-zA-Z0-9]+)([^>]*)>')
VOID={'br','img','wbr','hr','input','source'}
def to_ph(u):
    tags=[]; out=[]; st=[]; pos=0; n=0
    for m in TAG.finditer(u):
        out.append(u[pos:m.start()]); pos=m.end()
        close,name=m.group(1),m.group(2).lower()
        if close:
            # find matching
            for i in range(len(st)-1,-1,-1):
                if st[i][0]==name:
                    k=st[i][1]; del st[i:]; out.append('⟦/%d⟧'%k); break
            else:
                n+=1; tags.append(m.group(0)); out.append('⟦%d/⟧'%n)
        elif name in VOID or m.group(3).rstrip().endswith('/'):
            n+=1; tags.append(m.group(0)); out.append('⟦%d/⟧'%n)
        else:
            n+=1; tags.append(m.group(0)); st.append((name,n)); out.append('⟦%d⟧'%n)
    out.append(u[pos:])
    return ''.join(out), tags
def from_ph(t,tags,orig):
    # rebuild closing tags names
    names={}
    for i,tg in enumerate(tags,1):
        m=TAG.match(tg); names[i]=m.group(2)
    def rep(m):
        s=m.group(0)
        k=re.match(r'⟦(/?)(\d+)(/?)⟧',s); cl,num,v=k.group(1),int(k.group(2)),k.group(3)
        if cl: return '</%s>'%names[num]
        return tags[num-1]
    return re.sub(r'⟦/?\d+/?⟧',rep,t)
