"""Ale 31-dic: ¿el martillo / la barrida se lee mejor en 5 min que en 15 min? Velas M5 limpias 14-ago → 31-dic (Twelve Data UTC).
Patrón: rompimiento fallido de piso/techo con varios toques (banda $1.50 con más toques dentro de los $8 extremos de 12 h)
→ vela que cierra fuera → vuelve a cerrar adentro. Se mide en 15 min (como hoy) y en 5 min (entrada en la siguiente corrida del
sistema, que es cada 15 min). Resultado con velas M5, 2R y 3R, SL extremo ∓ $1. Martillo 15m: mecha >= 60% del rango y cierre en el tercio a favor."""
import json
from datetime import datetime,timedelta
v5=json.load(open('m5_limpio.json'))
T5=[x['datetime'] for x in v5]; O5=[float(x['open']) for x in v5]; H5=[float(x['high']) for x in v5]; L5=[float(x['low']) for x in v5]; C5=[float(x['close']) for x in v5]
idx5={t:i for i,t in enumerate(T5)}
# M15 a partir de M5
g={}
for i,t in enumerate(T5):
    k=t[:14]+'%02d:00'%(int(t[14:16])//15*15); g.setdefault(k,[]).append(i)
K15=sorted(k for k in g if len(g[k])==3)
O15=[O5[g[k][0]] for k in K15]; H15=[max(H5[i] for i in g[k]) for k in K15]; L15=[min(L5[i] for i in g[k]) for k in K15]; C15=[C5[g[k][-1]] for k in K15]
def sim5(lg,e,sl,i0,m):
    R=abs(e-sl); tp=e+m*R if lg else e-m*R
    for j in range(i0,min(len(C5),i0+576)):
        if (L5[j]<=sl if lg else H5[j]>=sl): return -1.0
        if (H5[j]>=tp if lg else L5[j]<=tp): return float(m)
    return None
def banda(xs,lg):
    ext=min(xs) if lg else max(xs); best=(None,0)
    for x in [x for x in xs if ((x<=ext+8) if lg else (x>=ext-8))]:
        tq=[y for y in xs if ((x<=y<=x+1.5) if lg else (x-1.5<=y<=x))]
        if len(tq)>best[1]: best=((min(tq) if lg else max(tq)),len(tq))
    return best
def martillo(o,h,l,c,lg):
    r=h-l
    if r<=0: return False
    return ((min(o,c)-l)>=0.6*r and c>=l+2*r/3) if lg else ((h-max(o,c))>=0.6*r and c<=h-r/3)
res=[]
def corre(O,H,L,C,K,N,kmax,tf):
    usado=set()
    for i in range(N+5,len(C)-5):
        for lg in (True,False):
            xs=L[i-N:i] if lg else H[i-N:i]
            lv,toq=banda(xs,lg)
            if lv is None or toq<3 or not ((C[i]<lv-0.3) if lg else (C[i]>lv+0.3)): continue
            if ((C[i-1]<lv-0.3) if lg else (C[i-1]>lv+0.3)): continue
            if (lg,round(lv,1)) in usado: continue
            usado.add((lg,round(lv,1)))
            for k in range(1,kmax+1):
                j=i+k
                if j>=len(C): break
                if (C[j]>lv) if lg else (C[j]<lv):
                    ext=min(L[i:j+1]) if lg else max(H[i:j+1]); sl=ext-1 if lg else ext+1
                    # momento en que el sistema lo ve: cierre de la vela j; en 5 min se entra en la próxima corrida (múltiplo de 15 min)
                    tfin=datetime.strptime(K[j],'%Y-%m-%d %H:%M:%S')+timedelta(minutes=tf)
                    while tfin.minute%15: tfin+=timedelta(minutes=5)
                    ent_bar=(tfin-timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
                    if ent_bar not in idx5: break
                    ie=idx5[ent_bar]; e=C5[ie]; R=abs(e-sl)
                    if (e<=sl) if lg else (e>=sl): break
                    # martillo en la vela de 15 min que contiene la barrida
                    kk=K[i][:14]+'%02d:00'%(int(K[i][14:16])//15*15)
                    ham=False
                    if kk in g and len(g[kk])==3:
                        ii=g[kk]; ham=martillo(O5[ii[0]],max(H5[q] for q in ii),min(L5[q] for q in ii),C5[ii[-1]],lg)
                    if tf==15: ham=martillo(O[j],H[j],L[j],C[j],lg) or martillo(O[i],H[i],L[i],C[i],lg)
                    if 2<=R<=20:
                        for m in (2,3):
                            r=sim5(lg,e,sl,ie+1,m)
                            if r is not None: res.append(dict(tf=tf,t=K[j],lg=lg,m=m,r=r,ham=ham,toq=toq))
                    break
corre(O15,H15,L15,C15,K15,48,3,15)
corre(O5,H5,L5,C5,T5,144,6,5)
M='2026-10-22'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
for m in (2,3):
  for lg in (True,False):
    for tf in (15,5):
        s=[t for t in res if t['tf']==tf and t['lg']==lg and t['m']==m]; nm=f"{'LONG ' if lg else 'SHORT'} {m}R en {tf:2d} min"
        print(nm,'todas',f(s),'| con martillo 15m',f([t for t in s if t['ham']]),'| sin',f([t for t in s if not t['ham']]))
json.dump(res,open('m5_res.json','w'))
