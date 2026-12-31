"""DOBLE ROMPIMIENTO FALSO (teoría de Ale, caso 30-dic): rango → rompe falso un extremo (A, vuelve adentro) → rompe falso el
extremo contrario (B, barre los SL y vuelve adentro en 1–3 velas) → entrada en dirección contraria a B.
Caso 30-dic COL: rango 3513.83–3538.23 → 18:00 sube a 3546.00 y cierra 3524.72 (A arriba) → 20:00 baja a 3509.26 (B abajo)
→ 20:15 cierra 3524.55 adentro → LONG, sube a 3578. Comparado con B solo (rompimiento fallido sin A antes)."""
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
for b in range(60,len(v)-5):              # b = vela que rompe el extremo B
    for lg in (True,False):               # lg=True: B rompe ABAJO → entrada LONG
        hi=max(H[b-16:b]); lo=min(L[b-16:b]); W=hi-lo
        if W>35 or W<5: continue
        lvB=lo if lg else hi
        if not ((L[b]<lvB-0.3) if lg else (H[b]>lvB+0.3)): continue
        # ¿hubo un rompimiento falso A del extremo CONTRARIO en las 16 velas previas (dentro del rango de antes)?
        A=None
        for a in range(b-16,b):
            hiA=max(H[a-12:a]); loA=min(L[a-12:a])
            if lg and H[a]>hiA+0.3 and max(C[a:a+3])<=hiA+0.3 and C[a+2 if a+2<b else a]<hiA: A=a
            if (not lg) and L[a]<loA-0.3 and min(C[a:a+3])>=loA-0.3 and C[a+2 if a+2<b else a]>loA: A=a
        # recuperación: en 0–3 velas una vela cierra de vuelta adentro
        for k in range(0,4):
            j=b+k
            if (C[j]>lvB) if lg else (C[j]<lvB):
                if any(((C[q]>lvB) if lg else (C[q]<lvB)) for q in range(b,j)): break
                ext=min(L[b:j+1]) if lg else max(H[b:j+1]); key=(lg,b-b%4)
                if key in usado: break
                usado.add(key)
                for buf in (1,3):
                    sl=ext-buf if lg else ext+buf; e=C[j]; R=abs(e-sl)
                    if 2<=R<=22:
                        for m in (2,3):
                            r=sim(lg,e,sl,j+1,m)
                            if r is not None: res.append(dict(t=T[j],lg=lg,A=A is not None,buf=buf,m=m,r=r,W=W,ext24=((ext<min(L[max(0,b-96):b])) if lg else (ext>max(H[max(0,b-96):b]))),toq=sum(1 for q in range(b-16,b) if ((L[q]<=lvB+1.5) if lg else (H[q]>=lvB-1.5)))))
                break
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
for m in (2,3):
 for lg in (True,False):
  s=[t for t in res if t['lg']==lg and t['buf']==3 and t['m']==m]; nm=('LONG ' if lg else 'SHORT')+f' {m}R'
  print(nm,'DOBLE + barre extremo 24h       ',f([t for t in s if t['A'] and t['ext24']]))
  print(nm,'DOBLE + barre 24h + piso>=4 toq.',f([t for t in s if t['A'] and t['ext24'] and t['toq']>=4]))
  print(nm,'solo B + barre extremo 24h      ',f([t for t in s if not t['A'] and t['ext24']]))
  print(nm,'DOBLE sin barrer 24h            ',f([t for t in s if t['A'] and not t['ext24']]))
