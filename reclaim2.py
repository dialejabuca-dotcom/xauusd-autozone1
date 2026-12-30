"""Igual que reclaim.py pero el piso/techo es la BANDA de $1.50 con más toques dentro de los $8 más bajos (altos) de las 48 velas,
en vez del mínimo absoluto (una mecha suelta más abajo escondía pisos como el de 3539 del 29-dic)."""
exec(open('reclaim.py').read().split('res=[]')[0])
def banda(lg,w):
    xs=[L[q] for q in w] if lg else [H[q] for q in w]
    ext=min(xs) if lg else max(xs); cand=[x for x in xs if ((x<=ext+8) if lg else (x>=ext-8))]
    best=None
    for x in cand:
        tq=[y for y in xs if ((x<=y<=x+1.5) if lg else (x-1.5<=y<=x))]
        if best is None or len(tq)>best[1]: best=(min(tq) if lg else max(tq),len(tq))
    return best
res=[]; usado=set()
for i in range(60,len(v)-5):
    for lg in (True,False):
        lv,toq=banda(lg,range(i-48,i))
        if toq<3 or not ((C[i]<lv-0.3) if lg else (C[i]>lv+0.3)): continue
        if ((C[i-1]<lv-0.3) if lg else (C[i-1]>lv+0.3)): continue
        if (lg,round(lv,1)) in usado: continue
        usado.add((lg,round(lv,1)))
        for k in range(1,4):
            j=i+k
            if (C[j]>lv) if lg else (C[j]<lv):
                ext=min(L[i:j+1]) if lg else max(H[i:j+1]); sl=ext-1 if lg else ext+1; e=C[j]; R=abs(e-sl)
                if 2<=R<=20:
                    for m in (2,3):
                        r=sim(lg,e,sl,j+1,m)
                        if r is not None: res.append(dict(t=T[j],lg=lg,m=m,r=r,toq=toq,k=k,prof=abs(ext-lv),asia=int(T[j][11:13])<7 or int(T[j][11:13])>=22))
                break
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
for m in (2,3):
    for lg in (True,False):
        s=[t for t in res if t['lg']==lg and t['m']==m]; nm=('LONG ' if lg else 'SHORT')+f' {m}R'
        print(nm,'todas            ',f(s)); print(nm,'toques >= 5      ',f([t for t in s if t['toq']>=5]))
        print(nm,'recupera 1 vela  ',f([t for t in s if t['k']==1]),'| 2-3',f([t for t in s if t['k']>1]))
