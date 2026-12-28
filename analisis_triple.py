import json,glob
mp={}
for f in sorted(glob.glob('m15_[0-9].json'))+['m15_hoy24.json','m15_cierre.json']:
    try:
        for x in json.load(open(f))['values']: mp[x['datetime']]=x
    except Exception: pass
import sys; sys.path.insert(0,'/home/claude/repo'); import mercado as mk
K=[k for k in sorted(mp) if mk.abierto(k)]; M=[mp[k] for k in K]
H=[float(x['high']) for x in M]; L=[float(x['low']) for x in M]; C=[float(x['close']) for x in M]; O=[float(x['open']) for x in M]
out=[]; last={True:-99,False:-99}
for j in range(20,len(M)-1):
    for lg in (True,False):
        w=range(j-11,j+1)
        ext=min(L[q] for q in w) if lg else max(H[q] for q in w)
        band=3.5
        tq=[q for q in w if (L[q]<=ext+band if lg else H[q]>=ext-band)]
        # toques separados: velas que tocan la banda con al menos una vela fuera entre grupos
        grupos=[]; prev=None
        for q in tq:
            if prev is None or q>prev+1: grupos.append(q)
            prev=q
        if len(grupos)<3 or grupos[-1]!=j: continue        # el 3er toque es la vela que acaba de cerrar
        if j-last[lg]<8: continue
        # la vela j cierra con rechazo (cierre en la mitad favorable)
        r=H[j]-L[j] or 1e-9
        if lg and (C[j]-L[j])/r<0.5: continue
        if (not lg) and (H[j]-C[j])/r<0.5: continue
        e=O[j+1]; sl=ext-1 if lg else ext+1; R=abs(e-sl)
        if R<2 or R>15: continue
        last[lg]=j
        tp=e+2*R if lg else e-2*R; res=None
        for q in range(j+1,min(len(C),j+97)):
            if (L[q]<=sl if lg else H[q]>=sl): res=-1.0; break
            if (H[q]>=tp if lg else L[q]<=tp): res=2.0; break
        if res is None: continue
        mv=C[j]-C[max(0,j-32)]
        out.append(dict(t=K[j],lg=lg,res=res,R=round(R,2),contra=(mv<-10) if lg else (mv>10)))
def st(a,lab):
    if not a: print(f"{lab:40} n=0"); return
    h1=[x['res'] for x in a if x['t']<'2026-08-20']; h2=[x['res'] for x in a if x['t']>='2026-08-20']
    m=lambda b: f"{sum(b)/len(b):+.2f}({len(b)})" if b else '-'
    print(f"{lab:40} n={len(a):3d} TP {100*sum(x['res']>0 for x in a)/len(a):3.0f}% R/t {sum(x['res'] for x in a)/len(a):+.2f} | 1ª {m(h1)} 2ª {m(h2)}")
for lab,g in (('LONG triple piso',[x for x in out if x['lg']]),('SHORT triple techo',[x for x in out if not x['lg']])):
    st(g,lab); st([x for x in g if x['contra']],'  después de caer/subir > $10 en 8 h'); st([x for x in g if not x['contra']],'  sin ese movimiento previo')
print([x for x in out if x['t']>='2026-12-27'])
