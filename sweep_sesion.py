"""Barridas de niveles de sesión (ICT): mínimo/máximo de Asia (00:00–07:00 UTC) y del día anterior (PDH/PDL), barridos entre 07:00 y 20:00 UTC
y cierre de vuelta adentro. Variantes A (cierre de la barrida) y C (LIMIT en el nivel, test). SL mecha ∓ $1, 2R."""
import json,sys
from collections import defaultdict
sys.path.insert(0,'/home/claude/limpio')
from figuras import load_m15
exec(open('sweep_pro.py').read().split('res={}')[0].split('def sim')[0])
exec('def sim'+open('sweep_pro.py').read().split('def sim')[1].split('res={}')[0])
dias=defaultdict(list)
for i,t in enumerate(T): dias[t[:10]].append(i)
ks=sorted(dias); res=defaultdict(list)
for n,d in enumerate(ks[1:],1):
    idx=dias[d]; prev=dias[ks[n-1]]
    asia=[i for i in idx if int(T[i][11:13])<7]; resto=[i for i in idx if 7<=int(T[i][11:13])<20]
    if len(asia)<20 or not resto: continue
    niv={'Asia':(min(L[i] for i in asia),max(H[i] for i in asia)),'Día anterior':(min(L[i] for i in prev),max(H[i] for i in prev))}
    for nom,(lo,hi) in niv.items():
        for lg,lv in ((True,lo),(False,hi)):
            for j in resto:
                if (L[j]<lv-0.3) if lg else (H[j]>lv+0.3):
                    if (C[j]>lv) if lg else (C[j]<lv):
                        ext=L[j] if lg else H[j]; sl=ext-1 if lg else ext+1
                        e=C[j]; R=abs(e-sl)
                        if 2<=R<=20:
                            r=sim(lg,e,sl,j+1)
                            if r is not None: res[(nom,'A cierre',lg)].append((T[j],r))
                        R=abs(lv-sl)
                        if 2<=R<=20:
                            for k in range(j+1,j+9):
                                if (L[k]<=lv) if lg else (H[k]>=lv):
                                    r=-1.0 if ((L[k]<=sl) if lg else (H[k]>=sl)) else sim(lg,lv,sl,k+1)
                                    if r is not None: res[(nom,'C test',lg)].append((T[j],r))
                                    break
                    break   # solo la primera vez que se pasa el nivel en el día
M='2026-08-15'
for k in sorted(res):
    x=res[k]; a=[r for t,r in x if t<M]; b=[r for t,r in x if t>=M]
    print(f"{k[0]:13} {k[1]:9} {'LONG ' if k[2] else 'SHORT'} n={len(x):3d} TP {100*sum(r>0 for _,r in x)/len(x):3.0f}% R/t {sum(r for _,r in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})")
