import json,glob,sys
sys.path.insert(0,'/home/claude/repo'); import figuras_live as F
from figuras import load_m15
v=load_m15(); K=[x['datetime'] for x in v]; H=[float(x['high']) for x in v]; L=[float(x['low']) for x in v]; C=[float(x['close']) for x in v]
def run(lg,e,sl,i0,maxb=96):
    R=abs(e-sl); tp=e+2*R if lg else e-2*R
    for j in range(i0,min(len(C),i0+maxb)):
        if (L[j]<=sl if lg else H[j]>=sl): return -1.0
        if (H[j]>=tp if lg else L[j]<=tp): return 2.0
    return None
res={}; seen=set()
W=400
for j in range(W,len(v)-1):
    for r in F.detect(v[j-W:j+1]):
        if not (2<=r['riesgo']<=20): continue
        key=(r['patron'],r['tipo'],r.get('subtipo',''),round(r['entrada'],1))
        if key in seen: continue
        seen.add(key)
        x=run(r['tipo']=='LONG',r['entrada'],r['sl'],j+1)
        if x is None: continue
        res.setdefault(f"{r['patron']} {r.get('subtipo','')} {r['tipo']}",[]).append((K[j],x))
for k,xs in sorted(res.items()):
    a=[x for t,x in xs if t<'2026-08-20']; b=[x for t,x in xs if t>='2026-08-20']
    print(f"{k:34} n={len(xs):3d} TP {100*sum(x>0 for _,x in xs)/len(xs):3.0f}% R/t {sum(x for _,x in xs)/len(xs):+.2f} | 1ª {sum(a)/max(1,len(a)):+.2f}({len(a)}) 2ª {sum(b)/max(1,len(b)):+.2f}({len(b)})")
