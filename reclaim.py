"""Rompimiento FALLIDO de un piso/techo con varios toques (caso 29-dic 20:00–20:30 COL: piso 3539 con 12 toques, rompe a 3534/3533,
vuelve a cerrar arriba a las 20:30 → +$24). Piso = mínimo de las 48 velas previas con >= T toques a <= $1.50. Rompimiento = cierre
debajo del piso - $0.30. Recuperación = dentro de 1–3 velas una vela CIERRA otra vez arriba del piso → entrada al cierre,
SL = extremo del rompimiento - $1, objetivo 2R y 3R. Espejo para techos (SHORT)."""
import sys; sys.path.insert(0,'/home/claude/limpio')
from figuras import load_m15
v=load_m15(); T=[x['datetime'] for x in v]; O=[float(x['open']) for x in v]; H=[float(x['high']) for x in v]; L=[float(x['low']) for x in v]; C=[float(x['close']) for x in v]
def sim(lg,e,sl,i0,m):
    R=abs(e-sl); tp=e+m*R if lg else e-m*R
    for j in range(i0,min(len(C),i0+192)):
        if (L[j]<=sl if lg else H[j]>=sl): return -1.0
        if (H[j]>=tp if lg else L[j]<=tp): return float(m)
    return None
res=[]; usado=set()
for i in range(60,len(v)-5):
    for lg in (True,False):
        w=range(i-48,i)
        lv=min(L[q] for q in w) if lg else max(H[q] for q in w)
        toq=sum(1 for q in w if ((L[q]<=lv+1.5) if lg else (H[q]>=lv-1.5)))
        if toq<3: continue
        if not ((C[i]<lv-0.3) if lg else (C[i]>lv+0.3)): continue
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
        print(nm,'todas            ',f(s))
        print(nm,'toques >= 5      ',f([t for t in s if t['toq']>=5]))
        print(nm,'toques >= 8      ',f([t for t in s if t['toq']>=8]))
        print(nm,'recupera en 1 vela',f([t for t in s if t['k']==1]),'| en 2-3',f([t for t in s if t['k']>1]))
        print(nm,'rompe >= $3      ',f([t for t in s if t['prof']>=3]))
        print(nm,'sesión Asia      ',f([t for t in s if t['asia']]),'| resto',f([t for t in s if not t['asia']]))
