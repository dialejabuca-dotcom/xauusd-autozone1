import json,glob,sys,bisect
from datetime import datetime as D,timedelta as TD
sys.path.insert(0,'/home/claude/repo'); import figuras_live as F, mercado as mk
from figuras import load_m15
v=load_m15(); K=[x['datetime'] for x in v]; H=[float(x['high']) for x in v]; L=[float(x['low']) for x in v]; C=[float(x['close']) for x in v]
d4=json.load(open('h4.json')); h4=sorted(d4['values'],key=lambda x:x['datetime']); T4=[x['datetime'] for x in h4]; H4=[float(x['high']) for x in h4]; L4=[float(x['low']) for x in h4]
def run(lg,e,sl,i0,maxb=96):
    R=abs(e-sl); tp=e+2*R if lg else e-2*R
    for j in range(i0,min(len(C),i0+maxb)):
        if (L[j]<=sl if lg else H[j]>=sl): return -1.0
        if (H[j]>=tp if lg else L[j]<=tp): return 2.0
    return None
def niveles(j,lg):
    lim=(D.strptime(K[j],'%Y-%m-%d %H:%M:%S')+TD(minutes=15)-TD(hours=4)).strftime('%Y-%m-%d %H:%M:%S'); k=bisect.bisect_right(T4,lim)
    hh=H4[max(0,k-180):k]; ll=L4[max(0,k-180):k]
    if lg: lv=[ll[i] for i in range(2,len(ll)-2) if ll[i]==min(ll[i-2:i+3])]
    else:  lv=[hh[i] for i in range(2,len(hh)-2) if hh[i]==max(hh[i-2:i+3])]
    # techos/pisos iguales en M15 (últimas 48 velas): extremos de pivote locales
    w=range(max(2,j-48),j-1)
    if lg: lv+= [L[i] for i in w if L[i]==min(L[i-2:i+3])]
    else:  lv+= [H[i] for i in w if H[i]==max(H[i-2:i+3])]
    return lv
def smart(lg,e,sl,j):
    lv=niveles(j,lg); nuevo=sl
    for p in lv:
        if lg and sl-10<=p<=sl+0.5: nuevo=min(nuevo,p-1)          # nivel/piso justo debajo del SL (o en el SL) → SL debajo
        if (not lg) and sl-0.5<=p<=sl+10: nuevo=max(nuevo,p+1)
    return nuevo
res={'base':{},'smart':{}}; seen=set(); W=400
for j in range(W,len(v)-1):
    for r in F.detect(v[j-W:j+1]):
        if not r['push'] and r['patron'] not in ('fig_BANDERA_LONG',): continue
        if not (2<=r['riesgo']<=20): continue
        key=(r['patron'],round(r['entrada'],1))
        if key in seen: continue
        seen.add(key); lg=r['tipo']=='LONG'
        a=run(lg,r['entrada'],r['sl'],j+1)
        s2=smart(lg,r['entrada'],r['sl'],j); b=run(lg,r['entrada'],s2,j+1) if abs(r['entrada']-s2)<=25 else None
        if a is None or b is None: continue
        res['base'].setdefault(r['patron'],[]).append((K[j],a)); res['smart'].setdefault(r['patron'],[]).append((K[j],b,abs(s2-r['sl'])))
for p in res['base']:
    A=res['base'][p]; B=res['smart'][p]
    h=lambda x,c: (sum(y[1] for y in x if (y[0]<'2026-08-20')==c)/max(1,len([1 for y in x if (y[0]<'2026-08-20')==c])))
    cambiados=sum(1 for y in B if y[2]>0)
    print(f"{p:32} n={len(A):3d} | SL actual R/t {sum(y[1] for y in A)/len(A):+.2f} TP {100*sum(y[1]>0 for y in A)/len(A):3.0f}% (mitades {h(A,True):+.2f}/{h(A,False):+.2f}) | SL inteligente R/t {sum(y[1] for y in B)/len(B):+.2f} TP {100*sum(y[1]>0 for y in B)/len(B):3.0f}% (mitades {h(B,True):+.2f}/{h(B,False):+.2f}) | SL movido en {cambiados}")
