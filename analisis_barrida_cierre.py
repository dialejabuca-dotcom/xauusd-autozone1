import json,glob,bisect
from datetime import datetime as D,timedelta as TD
mp={}
for f in sorted(glob.glob('m15_[0-9].json'))+['m15_hoy24.json','m15_cierre.json']:
    try:
        for x in json.load(open(f))['values']: mp[x['datetime']]=x
    except Exception: pass
K=sorted(mp); M=[mp[k] for k in K]
H=[float(x['high']) for x in M]; L=[float(x['low']) for x in M]; C=[float(x['close']) for x in M]
d4=json.load(open('h4.json')); h4=sorted(d4['values'] if isinstance(d4,dict) else d4,key=lambda x:x['datetime'])
T4=[x['datetime'] for x in h4]; H4=[float(x['high']) for x in h4]; L4=[float(x['low']) for x in h4]
out=[]; last={}
for j in range(100,len(M)-1):
  for lg in (False,True):
    # swing previo: máximo (o mínimo) pivote de las 8–48 velas anteriores
    a=j-48; b=j-2
    if lg: piv=[i for i in range(a+2,b-1) if L[i]==min(L[i-2:i+3])]; 
    else:  piv=[i for i in range(a+2,b-1) if H[i]==max(H[i-2:i+3])]
    if not piv: continue
    p=max(piv,key=lambda i:H[i]) if not lg else min(piv,key=lambda i:L[i])
    lvl=H[p] if not lg else L[p]
    # la vela j (o j-1) barrió el swing y la vela j CIERRA de vuelta del otro lado
    ext=max(H[j-1],H[j]) if not lg else min(L[j-1],L[j])
    swept=(ext>lvl+0.3) if not lg else (ext<lvl-0.3)
    back=(C[j]<lvl) if not lg else (C[j]>lvl)
    # no barrió antes en las velas entre p y j-1 (primera barrida)
    prev=any((H[q]>lvl+0.3) for q in range(p+1,j-1)) if not lg else any((L[q]<lvl-0.3) for q in range(p+1,j-1))
    if not(swept and back) or prev: continue
    if last.get(lg,-99)>=j-4: continue
    e=C[j]; sl=ext+1 if not lg else ext-1; R=abs(e-sl)
    if R<2 or R>20: continue
    last[lg]=j
    tp=e-2*R if not lg else e+2*R; res=None
    for q in range(j+1,min(len(C),j+97)):
        if (H[q]>=sl if not lg else L[q]<=sl): res=-1.0; break
        if (L[q]<=tp if not lg else H[q]>=tp): res=2.0; break
    if res is None: continue
    lim=(D.strptime(K[j],'%Y-%m-%d %H:%M:%S')+TD(minutes=15)-TD(hours=4)).strftime('%Y-%m-%d %H:%M:%S'); k=bisect.bisect_right(T4,lim)
    hh=H4[max(0,k-180):k]; ll=L4[max(0,k-180):k]
    ps=[hh[i] for i in range(2,len(hh)-2) if hh[i]==max(hh[i-2:i+3])]+[ll[i] for i in range(2,len(ll)-2) if ll[i]==min(ll[i-2:i+3])]
    niv=any((ext-8<=x<=ext+3) if not lg else (ext-3<=x<=ext+8) for x in ps)
    out.append(dict(t=K[j],lg=lg,res=res,niv=niv,e=round(e,2),sl=round(sl,2)))
def st(a,lab):
    if not a: print(f"{lab:40} n=0"); return
    h1_=[x['res'] for x in a if x['t']<'2026-08-20']; h2=[x['res'] for x in a if x['t']>='2026-08-20']
    m=lambda b: f"{sum(b)/len(b):+.2f}({len(b)})" if b else '-'
    print(f"{lab:40} n={len(a):3d} TP {100*sum(x['res']>0 for x in a)/len(a):3.0f}% R/t {sum(x['res'] for x in a)/len(a):+.2f} | 1ª {m(h1_)} 2ª {m(h2)}")
for lab,g in (('SHORT',[x for x in out if not x['lg']]),('LONG',[x for x in out if x['lg']])):
    print('==',lab); st(g,'barrida de máximo/mínimo + cierre de vuelta'); st([x for x in g if x['niv']],'  + en nivel 4H'); st([x for x in g if not x['niv']],'  sin nivel 4H')
print([x for x in out if x['t']>='2026-12-24'])
