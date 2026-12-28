import json,glob,bisect,sys
from datetime import datetime as D,timedelta as TD
sys.path.insert(0,'/home/claude/repo'); import mercado as mk
mp={}
for f in sorted(glob.glob('m15_[0-9].json'))+['m15_hoy24.json','m15_cierre.json']:
    try:
        for x in json.load(open(f))['values']: mp[x['datetime']]=x
    except Exception: pass
K=[k for k in sorted(mp) if mk.abierto(k)]; M=[mp[k] for k in K]
H=[float(x['high']) for x in M]; L=[float(x['low']) for x in M]; C=[float(x['close']) for x in M]
d4=json.load(open('h4.json')); h4=sorted(d4['values'] if isinstance(d4,dict) else d4,key=lambda x:x['datetime'])
h4=[x for x in h4 if mk.abierto(x['datetime'])]
T4=[x['datetime'] for x in h4]; H4=[float(x['high']) for x in h4]; L4=[float(x['low']) for x in h4]
out=[]; last={True:-99,False:-99}
for j in range(40,len(M)-1):
    lim=(D.strptime(K[j],'%Y-%m-%d %H:%M:%S')+TD(minutes=15)-TD(hours=4)).strftime('%Y-%m-%d %H:%M:%S'); k=bisect.bisect_right(T4,lim)
    if k<20: continue
    hh=H4[max(0,k-180):k]; ll=L4[max(0,k-180):k]
    sup=[ll[i] for i in range(2,len(ll)-2) if ll[i]==min(ll[i-2:i+3])]
    res=[hh[i] for i in range(2,len(hh)-2) if hh[i]==max(hh[i-2:i+3])]
    for lg,lv in ((True,sup),(False,res)):
        if j-last[lg]<8: continue
        for lvl in lv:
            w=range(j-8,j)   # las 8 velas previas (2 h)
            if lg:
                if not (C[j-1]<lvl and C[j]>lvl): continue          # primera vela que cierra de vuelta ARRIBA del soporte
                ext=min(L[q] for q in range(j-8,j+1))
                if not (1<=lvl-ext<=25): continue                   # rompió el soporte al menos $1
                if any(C[q]>lvl for q in range(j-8,j-1) if L[q]<lvl-1 and q>min(i for i in w if L[i]<lvl)): pass
            else:
                if not (C[j-1]>lvl and C[j]<lvl): continue
                ext=max(H[q] for q in range(j-8,j+1))
                if not (1<=ext-lvl<=25): continue
            e=C[j]; sl=ext-1 if lg else ext+1; R=abs(e-sl)
            if R<2 or R>20: continue
            tp=e+2*R if lg else e-2*R; r=None
            for q in range(j+1,min(len(C),j+97)):
                if (L[q]<=sl if lg else H[q]>=sl): r=-1.0; break
                if (H[q]>=tp if lg else L[q]<=tp): r=2.0; break
            if r is None: break
            mv=C[j-8]-C[max(0,j-40)]
            out.append(dict(t=K[j],lg=lg,res=r,R=round(R,2),lvl=round(lvl,2),venia=(mv<0) if lg else (mv>0))); last[lg]=j; break
def st(a,lab):
    if not a: print(f"{lab:46} n=0"); return
    h1=[x['res'] for x in a if x['t']<'2026-08-20']; h2=[x['res'] for x in a if x['t']>='2026-08-20']
    m=lambda b: f"{sum(b)/len(b):+.2f}({len(b)})" if b else '-'
    print(f"{lab:46} n={len(a):3d} TP {100*sum(x['res']>0 for x in a)/len(a):3.0f}% R/t {sum(x['res'] for x in a)/len(a):+.2f} | 1ª {m(h1)} 2ª {m(h2)}")
for lab,g in (('LONG spring (rompe soporte 4H y cierra arriba)',[x for x in out if x['lg']]),('SHORT upthrust (rompe techo 4H y cierra abajo)',[x for x in out if not x['lg']])):
    st(g,lab); st([x for x in g if x['venia']],'  después de venir en contra (caída/subida previa)'); st([x for x in g if not x['venia']],'  sin movimiento previo')
print([x for x in out if x['t']>='2026-12-27'])
