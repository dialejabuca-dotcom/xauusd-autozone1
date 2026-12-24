import json,bisect
exec(open('gestion.py').read().split("tabla('🔑 Nivel clave SHORT")[0])
d=json.load(open('h1.json')); h1=sorted(d['values'] if isinstance(d,dict) else d,key=lambda x:x['datetime'])
HT=[x['datetime'] for x in h1]; HH=[float(x['high']) for x in h1]; HL=[float(x['low']) for x in h1]
d4=json.load(open('h4.json')); h4=sorted(d4['values'] if isinstance(d4,dict) else d4,key=lambda x:x['datetime'])
T4=[x['datetime'] for x in h4]; H4=[float(x['high']) for x in h4]; L4=[float(x['low']) for x in h4]
from datetime import datetime as D,timedelta as TD
rows=[]
for lado in ('SHORT','LONG'):
  for lg,e,sl,i0,t in tr_n('A_slvivo',lado):
    res=run(lg,e,sl,i0,'base')
    if res is None: continue
    lim=(D.strptime(t,'%Y-%m-%d %H:%M:%S')+TD(minutes=15)-TD(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
    j=bisect.bisect_right(HT,lim)
    if j<70: continue
    hh=list(HH[j-60:j]); ll=list(HL[j-60:j])
    psh=[hh[i] for i in range(2,58) if hh[i]==max(hh[i-2:i+3])]; psl=[ll[i] for i in range(2,58) if ll[i]==min(ll[i-2:i+3])]
    if len(psh)<2 or len(psl)<2: continue
    alc=psh[-1]>psh[-2] and psl[-1]>psl[-2]; baj=psh[-1]<psh[-2] and psl[-1]<psl[-2]
    est_contra = alc if not lg else baj
    est_favor = baj if not lg else alc
    r8h=max(HH[j-8:j]); r8l=min(HL[j-8:j]); pos=(e-r8l)/(r8h-r8l) if r8h>r8l else .5
    pos_mal = pos<0.33 if not lg else pos>0.67     # vender abajo del rango / comprar arriba
    lim4=(D.strptime(t,'%Y-%m-%d %H:%M:%S')+TD(minutes=15)-TD(hours=4)).strftime('%Y-%m-%d %H:%M:%S'); k=bisect.bisect_right(T4,lim4)
    h_=H4[max(0,k-180):k]; l_=L4[max(0,k-180):k]
    if not lg: ob=[l_[i] for i in range(2,len(l_)-2) if l_[i]==min(l_[i-2:i+3]) and e-6<=l_[i]<=e]   # piso 4H justo debajo (≤$6)
    else: ob=[h_[i] for i in range(2,len(h_)-2) if h_[i]==max(h_[i-2:i+3]) and e<=h_[i]<=e+6]
    rows.append(dict(lg=lg,t=t,res=res,est_contra=est_contra,est_favor=est_favor,pos_mal=pos_mal,obst=bool(ob)))
def st(a,lab):
    if not a: print(f"{lab:52} n=0"); return
    h1_=[x['res'] for x in a if x['t']<'2026-09-15']; h2=[x['res'] for x in a if x['t']>='2026-09-15']
    m=lambda b: f"{sum(b)/len(b):+.2f}({len(b)})" if b else '-'
    print(f"{lab:52} n={len(a):3d} TP {100*sum(x['res']>0 for x in a)/len(a):3.0f}% R/t {sum(x['res'] for x in a)/len(a):+.2f} | 1ª {m(h1_)} 2ª {m(h2)}")
for lab,g in (('🔑 SHORT',[x for x in rows if not x['lg']]),('🔑 LONG',[x for x in rows if x['lg']])):
    print('=====',lab); st(g,'todos')
    st([x for x in g if x['est_contra']],'estructura 1H EN CONTRA (HH+HL para SHORT)'); st([x for x in g if x['est_favor']],'estructura 1H a favor'); st([x for x in g if not x['est_contra'] and not x['est_favor']],'estructura mixta')
    st([x for x in g if x['pos_mal']],'entrada en tercio malo del rango 8h (vender abajo)'); st([x for x in g if not x['pos_mal']],'entrada en tercio bueno/medio')
    st([x for x in g if x['obst']],'piso/techo 4H a <= $6 en el camino'); st([x for x in g if not x['obst']],'camino libre')
    bad=lambda x: x['est_contra'] or x['pos_mal'] or x['obst']
    st([x for x in g if bad(x)],'ALGUNA de las 3 fallas'); st([x for x in g if not bad(x)],'NINGUNA falla')
