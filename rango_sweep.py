"""Barrida del extremo de un rango de acumulación EN CONTEXTO (caso 29-dic 8:30 COL).
Contexto: desplazamiento 15m vigente D (vela >=1.5x rango medio, cuerpo >=60%, sin cierre posterior más allá de su apertura).
Rango = velas desde la siguiente al desplazamiento hasta j-1 (>= 6 velas, ancho <= $W). Barrida = vela j pasa el extremo
CONTRARIO a D por > $0.30 y cierra de vuelta adentro → entrada a favor de D al cierre, SL mecha ± $1, 2R (y 3R aparte)."""
import sys,json
sys.path.insert(0,'/home/claude/limpio')
from figuras import load_m15
v=load_m15(); T=[x['datetime'] for x in v]; O=[float(x['open']) for x in v]; H=[float(x['high']) for x in v]; L=[float(x['low']) for x in v]; C=[float(x['close']) for x in v]
def sim(lg,e,sl,i0,m):
    R=abs(e-sl); tp=e+m*R if lg else e-m*R
    for j in range(i0,min(len(C),i0+192)):
        if (L[j]<=sl if lg else H[j]>=sl): return -1.0
        if (H[j]>=tp if lg else L[j]<=tp): return float(m)
    return None
def desp(j):
    for q in range(j, j-24, -1):
        a=sum(H[k]-L[k] for k in range(q-20,q))/20; r=H[q]-L[q]; b=abs(C[q]-O[q])
        if r>=1.5*a and b>=0.6*r:
            d='S' if C[q]<O[q] else 'L'
            if any((C[k]>O[q]) if d=='S' else (C[k]<O[q]) for k in range(q+1,j+1)): return None,None
            return d,q
    return None,None
res={}
usado=set()
for j in range(60,len(v)-2):
    d,q=desp(j-1)
    if d is None or j-q-1<6: continue
    rh=max(H[q+1:j]); rl=min(L[q+1:j]); W=rh-rl
    for modo in ('a_favor','contra'):
        # a_favor: barre el extremo contrario a D y se entra a favor de D (el caso de hoy). contra: barre el extremo a favor de D y se entra contra D.
        lg = (d=='L') if modo=='a_favor' else (d=='S')
        lv = rl if lg else rh
        if not ((L[j]<lv-0.3 and C[j]>lv) if lg else (H[j]>lv+0.3 and C[j]<lv)): continue
        if (modo,q) in usado: continue
        usado.add((modo,q))
        sl=(L[j]-1) if lg else (H[j]+1); e=C[j]; R=abs(e-sl)
        if not 2<=R<=20: continue
        for m in (2,3):
            r=sim(lg,e,sl,j+1,m)
            if r is not None: res.setdefault((modo,m),[]).append(dict(t=T[j],lg=lg,r=r,W=W,n=j-q-1))
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
for (modo,m),x in sorted(res.items()):
    for lg in (True,False):
        s=[t for t in x if t['lg']==lg]
        print(f"{modo:8} {m}R {'LONG ' if lg else 'SHORT'} todas {f(s)}")
        print(f"{'':8}    rango <= $15     {f([t for t in s if t['W']<=15])}")
        print(f"{'':8}    rango <= $15 y >=8 velas {f([t for t in s if t['W']<=15 and t['n']>=8])}")
