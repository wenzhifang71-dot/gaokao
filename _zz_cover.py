import io, json, re
H = r'C:\Users\Administrator\Documents\ChatGPT\语文\文言文学习.html'
t = io.open(H, encoding='utf-8', errors='replace').read()
def bal(text, start, op, cl):
    depth=0; ins=None; esc=False
    for j in range(start,len(text)):
        c=text[j]
        if ins:
            if esc: esc=False
            elif c=='\\': esc=True
            elif c==ins: ins=None
            continue
        if c=='"': ins=c
        elif c==op: depth+=1
        elif c==cl:
            depth-=1
            if depth==0: return start,j+1
    raise AssertionError
i=t.find('charGloss={')
a,b=bal(t,i+len('charGloss='),'{','}')
cg=json.loads(t[a:b])
m=re.search(r'id="data">(.*?)</script>', t, re.S)
data=json.loads(m.group(1))
books=data['books']
han=re.compile(r'[\u4e00-\u9fff]')
tot=0; cov=0; rows=[]
for bk in books:
    name=bk.get('id') or bk.get('title')
    gl=cg.get(name) or {}
    cs=set()
    for ln in (bk.get('lines') or []):
        cs |= set(han.findall(ln.get('source') or ''))
    if not cs: continue
    missing=[c for c in cs if c not in gl]
    tot+=len(cs); cov+=len(cs)-len(missing)
    rows.append((len(missing), name, len(cs)))
rows.sort(reverse=True)
print('全库字位对 %d，已覆盖 %d，缺 %d（%.1f%%）' % (tot, cov, tot-cov, 100.0*cov/tot))
print('有缺口的篇目数:', sum(1 for r in rows if r[0]>0), '/', len(rows))
print('缺口最大 12 篇:')
for n,name,cs in rows[:12]:
    print('   %-26s 缺 %3d / 共 %3d' % (name, n, cs))
