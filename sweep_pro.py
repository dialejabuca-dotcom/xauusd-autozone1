"""Toma de liquidez: sistema (entrada al cierre de la barrida) vs modelos profesionales. Datos limpios M15 abr–dic, causal.
Nivel = pivote (±2 velas) de las últimas 48 velas, con >= 4 velas de antigüedad (Raschke) y sin haber sido roto antes.
Barrida = vela que pasa el nivel > $0.30 y CIERRA de vuelta adentro (SFP). SL = extremo de la mecha ∓ $1. Objetivo 2R, máx 48 h.
A cierre: entrada al cierre de la vela de barrida (lo que hace hoy barrida_cierre).
B MSS (ICT): entrada al primer cierre que rompe el máximo (LONG) de las 3 velas previas a la barrida, dentro de 8 velas.
C test (Wyckoff/Raschke): LIMIT en el nivel barrido, válida 8 velas; se cancela si antes vuelve a pasar la mecha.
D 50% mecha: LIMIT en la mitad de la mecha (lo que hace la 🧹), válida 8 velas."""
import json,sys
sys.path.insert(0,'/home/claude/limpio')
from figuras import load_m15
v=load_m15(); T=[x['datetime'] for x in v]; O=[float(x['open']) for x in v]; H=[float(x['high']) for x in v]; L=[float(x['low']) for x in v]; C=[float(x['close']) for x in v]
def sim(lg,e,sl,i0):
    R=abs(e-sl); tp=e+2*R if lg else e-2*R
    for j in range(i0,min(len(C),i0+192)):
        if (L[j]<=sl if lg else H[j]>=sl): return -1.0
        if (H[j]>=tp if lg else L[j]<=tp): return 2.0
    return None
res={}; seen=set()
def add(k,lg,t,r,ctx):
    if r is None: return
    res.setdefault(k,[]).append(dict(t=t,lg=lg,r=r,**ctx))
for j in range(60,len(v)-10):
    for lg in (True,False):
        pv=[i for i in range(j-48,j-4) if (L[i]==min(L[i-2:i+3]) if lg else H[i]==max(H[i-2:i+3]))]
        if not pv: continue
        p=min(pv,key=lambda i:L[i]) if lg else max(pv,key=lambda i:H[i]); lv=L[p] if lg else H[p]
        if any((L[q]<lv-0.3) if lg else (H[q]>lv+0.3) for q in range(p+1,j)): continue
        sw=(L[j]<lv-0.3 and C[j]>lv) if lg else (H[j]>lv+0.3 and C[j]<lv)
        if not sw or (lg,p) in seen: continue
        seen.add((lg,p))
        ext=L[j] if lg else H[j]; sl=ext-1 if lg else ext+1; prof=abs(ext-lv)
        mv=C[j]-C[j-48]; ctx=dict(prof=round(prof,2),venia=(mv<-15) if lg else (mv>15),hora=int(T[j][11:13]))
        # A
        e=C[j]; R=abs(e-sl)
        if 2<=R<=20: add('A cierre de la barrida',lg,T[j],sim(lg,e,sl,j+1),ctx)
        # B MSS
        lvl_mss=max(H[j-3:j]) if lg else min(L[j-3:j])
        for k in range(j+1,j+9):
            if (L[k]<=sl) if lg else (H[k]>=sl): break
            if (C[k]>lvl_mss) if lg else (C[k]<lvl_mss):
                e=C[k]; R=abs(e-sl)
                if 2<=R<=20: add('B MSS (ICT)',lg,T[j],sim(lg,e,sl,k+1),ctx)
                break
        # C test en el nivel / D 50% mecha
        for nom,lim in (('C test en el nivel (Wyckoff/Raschke)',lv),('D LIMIT 50% mecha (🧹)',(ext+lv)/2)):
            R=abs(lim-sl)
            if not (2<=R<=20): continue
            for k in range(j+1,j+9):
                if (L[k]<=sl) if lg else (H[k]>=sl):
                    if (L[k]<=lim) if lg else (H[k]>=lim): add(nom,lg,T[j],-1.0,ctx)
                    break
                if (L[k]<=lim) if lg else (H[k]>=lim):
                    add(nom,lg,T[j],sim(lg,lim,sl,k+1) if not ((L[k]<=sl) if lg else (H[k]>=sl)) else -1.0,ctx); break
json.dump(res,open('sweep_pro.json','w'))
M='2026-08-15'
def f(x):
    if not x: return 'n=0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):4d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f}, 2ª {sum(b)/max(1,len(b)):+.2f}) total {sum(t['r'] for t in x):+.0f}R"
for k in sorted(res):
    print(k)
    for lg in (True,False):
        x=[t for t in res[k] if t['lg']==lg]; print('   ','LONG ' if lg else 'SHORT',f(x))
        for lab,cond in (('venía en contra >$15',lambda t:t['venia']),('barrida ≥ $3',lambda t:t['prof']>=3),('venía + ≥$3',lambda t:t['venia'] and t['prof']>=3)):
            print('       ',lab.ljust(22),f([t for t in x if cond(t)]))
