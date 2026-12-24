import json,glob,sys
sys.path.insert(0,'/home/claude/repo'); import zonas_calc as Z
mp={}
for f in sorted(glob.glob('m15_*.json')):
    for x in json.load(open(f))['values']: mp[x['datetime']]=x
K=sorted(mp); M=[mp[k] for k in K]; idx={k:i for i,k in enumerate(K)}
H=[float(x['high']) for x in M]; L=[float(x['low']) for x in M]; C=[float(x['close']) for x in M]
d=json.load(open('h1.json')); h1=sorted(d['values'] if isinstance(d,dict) else d,key=lambda x:x['datetime'])
hk=[x['datetime'] for x in h1]
trades={}; 
for j in range(60,len(h1)):
    t=h1[j]['datetime']  # vela H1 que abre en t; usamos las cerradas antes de t
    hist=list(reversed(h1[j-60:j]))  # más reciente primero, cerradas
    if t not in idx: continue
    i=idx[t]
    m15=list(reversed(M[max(0,i-200):i]))
    try: precio,zones=Z.calcular(hist,m15)
    except Exception as e: continue
    rg=max(float(x['high']) for x in h1[j-8:j])-min(float(x['low']) for x in h1[j-8:j])
    for z in zones:
        if z.get('origen')!='flip': continue
        k=(z['type'],z['zl'],z['zh'])
        if k in trades: continue
        lg=z['type']=='LONG'; e=z['zh'] if lg else z['zl']; sl=z['zl']-4 if lg else z['zh']+4; R=abs(e-sl)
        if R<2 or R>30: continue
        # orden LIMIT válida 4 h (16 velas M15) desde t; se llena si toca e
        fill=None
        for q in range(i,min(len(C),i+16)):
            if (L[q]<=e if lg else H[q]>=e): fill=q; break
        if fill is None: continue
        res=None; tp=e+2*R if lg else e-2*R; t3=e+3*R if lg else e-3*R; r3=None
        for q in range(fill,min(len(C),fill+96)):
            if (L[q]<=sl if lg else H[q]>=sl): res=-1.0 if res is None else res; break
            if res is None and (H[q]>=tp if lg else L[q]<=tp): res=2.0
            if (H[q]>=t3 if lg else L[q]<=t3): r3=3.0; break
        if res is None: continue
        trades[k]=dict(t=K[fill],lg=lg,res=res,lat=rg<50,rg=round(rg,1),rt=z.get('retests'))
T=list(trades.values()); json.dump(T,open('flip_trades.json','w'))
def st(a,lab):
    if not a: print(lab,'n=0'); return
    h1_=[x['res'] for x in a if x['t']<'2026-09-15']; h2=[x['res'] for x in a if x['t']>='2026-09-15']
    m=lambda b: f"{sum(b)/len(b):+.2f}({len(b)})" if b else '-'
    print(f"{lab:34} n={len(a):3d} TP {100*sum(x['res']>0 for x in a)/len(a):3.0f}% R/t {sum(x['res'] for x in a)/len(a):+.2f} | 1ª {m(h1_)} 2ª {m(h2)}")
print(T[0]['t'],T[-1]['t'])
for lab,f in (('TODAS',lambda x:True),('LONG',lambda x:x['lg']),('SHORT',lambda x:not x['lg'])):
    a=[x for x in T if f(x)]
    st(a,lab); st([x for x in a if x['lat']],'  en LATERAL (rango8h<$50)'); st([x for x in a if not x['lat']],'  NO lateral')
    for r in (0,1,2): st([x for x in a if x['rt']==r],f'  retests={r}')
