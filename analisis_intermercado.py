import json,glob,sys
exec(open('gestion.py').read().split("tabla('🔑 Nivel clave SHORT")[0].replace("def tabla","def _tabla"))
# trade sets (same as gestion.py) incl. LONG
sys.path.insert(0,'/home/claude/repo'); import figuras_live as F
from figuras import load_m15
v=load_m15()
sets={}
for lado in ('SHORT','LONG'):
    sets[f'🔑 nivel clave {lado}']=tr_n('A_slvivo',lado)
    sets[f'🔑 dentro {lado}']=tr_n('B2_fuerte',lado)
W=400
for j in range(W,len(v)-1):
    for r in F.detect(v[j-W:j+1]):
        if r['push'] and 2<=r['riesgo']<=20 and v[j]['datetime'] in idx:
            sets.setdefault(f"{r['patron']} {r['tipo']}",[]).append((r['tipo']=='LONG',r['entrada'],r['sl'],idx[v[j]['datetime']]+1,v[j]['datetime']))
# EUR/USD
eu={}
for f in glob.glob('eu_[0-9].json'):
    for x in json.load(open(f))['values']: eu[x['datetime']]=float(x['close'])
EK=sorted(eu); eo={}
dayfirst={}
for k in EK:
    d=k[:10]
    if d not in dayfirst: dayfirst[d]=k
# daily closes
dclose={}
for k in EK: dclose[k[:10]]=eu[k]
DD=sorted(dclose)
xd={}
for k in K: xd[k[:10]]=C[idx[k]]
tip={x['datetime']:float(x['close']) for x in json.load(open('tip_d.json'))['values']}; TD=sorted(tip)
def sma_state(series,keys,d,n=20):
    prev=[k for k in keys if k<d][-n:]
    if len(prev)<n: return None
    return series[prev[-1]]>sum(series[k] for k in prev)/n
def corr_ok(d,n=20):
    ds=[k for k in DD if k<d and k in xd][-(n+1):]
    if len(ds)<n+1: return None
    a=[xd[ds[i]]/xd[ds[i-1]]-1 for i in range(1,len(ds))]; b=[dclose[ds[i]]/dclose[ds[i-1]]-1 for i in range(1,len(ds))]
    ma=sum(a)/n; mb=sum(b)/n
    c=sum((x-ma)*(y-mb) for x,y in zip(a,b))/((sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))**.5)
    return c>0
def r1(t,lg):
    d=t[:10]
    if t not in eu or d not in dayfirst: return None
    o=eu[dayfirst[d]]; ch=(eu[t]/o-1)*100
    if abs(ch)<0.10: return 'neutro'
    return 'favor' if (ch>0)==lg else 'contra'
rows=[]
for nom,tr in sets.items():
    for lg,e,sl,i0,t in tr:
        res=run(lg,e,sl,i0,'base')
        if res is None: continue
        d=t[:10]
        s2=sma_state(dclose,DD,d); s3=sma_state(tip,TD,d)
        rows.append(dict(set=nom,lg=lg,t=t,res=res,
          R1=r1(t,lg),
          R2=None if s2 is None else ('favor' if s2==(not lg) else 'contra'),  # EUR sobre SMA = dólar débil = favor LONG
          R3=None if s3 is None else ('favor' if s3==lg else 'contra'),        # TIP sobre SMA = reales bajando = favor LONG
          corr=corr_ok(d)))
for r in rows:
    r['R4']=('doble_favor' if r['R2']=='favor' and r['R3']=='favor' else 'doble_contra' if r['R2']=='contra' and r['R3']=='contra' else 'mixto') if r['R2'] and r['R3'] else None
    r['R5']=None if r['corr'] is None or r['R1'] in (None,) else (r['R1'] if r['corr'] else 'corr_rota')
json.dump(rows,open('eu_rows.json','w'))
def st(xs):
    if not xs: return '   0'
    h1=[x['res'] for x in xs if x['t']<'2026-08-15']; h2=[x['res'] for x in xs if x['t']>='2026-08-15']
    m=lambda a: f"{sum(a)/len(a):+.2f}({len(a)})" if a else '  -  '
    return f"n={len(xs):3d} TP {100*sum(x['res']>0 for x in xs)/len(xs):3.0f}% R/t {sum(x['res'] for x in xs)/len(xs):+.2f} | 1ª {m(h1)} 2ª {m(h2)}"
grupos=[('TODOS',lambda r:True),('TODOS LONG',lambda r:r['lg']),('TODOS SHORT',lambda r:not r['lg'])]+[(s,lambda r,s=s:r['set']==s) for s in sets]
for regla in ('R1','R2','R3','R4','R5'):
    print(f"\n===== {regla} =====")
    for gn,f in grupos:
        g=[r for r in rows if f(r)]
        if len(g)<10: continue
        print(f"-- {gn} (base {st(g)})")
        for val in sorted(set(r[regla] for r in g if r[regla])):
            print(f"   {val:12} {st([r for r in g if r[regla]==val])}")
