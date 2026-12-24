import json,glob,sys,bisect
sys.path.insert(0,'/home/claude/repo'); import zonas_calc as Z
mp={}
for f in sorted(glob.glob('m15_[0-9].json'))+['m15_hoy24.json']:
    try:
        for x in json.load(open(f))['values']: mp[x['datetime']]=x
    except Exception: pass
K=sorted(mp); M=[mp[k] for k in K]
H=[float(x['high']) for x in M]; L=[float(x['low']) for x in M]; C=[float(x['close']) for x in M]
d4=json.load(open('h4.json')); h4=sorted(d4['values'] if isinstance(d4,dict) else d4,key=lambda x:x['datetime'])
T4=[x['datetime'] for x in h4]; H4=[float(x['high']) for x in h4]; L4=[float(x['low']) for x in h4]; C4=[float(x['close']) for x in h4]
def piv(hi,lo,w=2):
    n=len(hi); return [i for i in range(w,n-w) if hi[i]==max(hi[i-w:i+w+1])],[i for i in range(w,n-w) if lo[i]==min(lo[i-w:i+w+1])]
seen=set(); out=[]
for j in range(60,len(M)-1):
    for dd in Z.dobles(M[max(0,j-47):j+1]):
        if dd['t_break']!=K[j]: continue
        key=(dd['type'],dd['t_a'],dd['t_b'])
        if key in seen: continue
        seen.add(key); lg=dd['type']=='LONG'; ext=dd['ext']
        neck=dd['neck']; e=neck; sl=ext-1 if lg else ext+1; R=abs(e-sl)
        if R<2 or R>25: continue
        f0=None
        for q in range(j+1,min(len(C),j+17)):
            if (H[q]>=e if lg else L[q]<=e) if False else ((H[q]>=e) if not lg else (L[q]<=e)):
                f0=q; break
            if (L[q]<=e-2*R if lg else H[q]>=e+2*R): break
        if f0 is None: continue
        tp=e+2*R if lg else e-2*R; res=None
        for q in range(f0,min(len(C),f0+97)):
            if (L[q]<=sl if lg else H[q]>=sl): res=-1.0; break
            if (H[q]>=tp if lg else L[q]<=tp): res=2.0; break
        if res is None: continue
        from datetime import datetime as _D,timedelta as _T
        _lim=(_D.strptime(K[j],'%Y-%m-%d %H:%M:%S')+_T(minutes=15)-_T(hours=4)).strftime('%Y-%m-%d %H:%M:%S')
        k=bisect.bisect_right(T4,_lim); b=max(0,k-180)
        sh,sl4=piv(H4[b:k],L4[b:k])
        lv=[H4[b+i] for i in sh]+[L4[b+i] for i in sl4]       # pivotes 4H (piso o techo) 30 días
        c1=any(ext-8<=p<=ext+3 for p in lv) if not lg else any(ext-3<=p<=ext+8 for p in lv)
        ia=K.index(dd['t_a']); pre=H[max(0,ia-96):ia] if not lg else L[max(0,ia-96):ia]
        c2=bool(pre) and ((ext>max(pre)) if not lg else (ext<min(pre)))       # barrió el extremo de las 24 h previas
        c4=(C[ia]-C[max(0,ia-48)])>0 if not lg else (C[ia]-C[max(0,ia-48)])<0  # venía en contra (subiendo antes del techo)
        sma=sum(C4[max(0,k-30):k])/max(1,len(C4[max(0,k-30):k]))
        c3=(C4[k-1]<sma) if not lg else (C4[k-1]>sma)                           # tendencia 4H~5 días a favor
        out.append(dict(t=K[j],lg=lg,res=res,R=round(R,2),nivel=c1,barrida=c2,tend=c3,venia=c4))
json.dump(out,open('dobles_retest_causal.json','w'))
def st(a,lab):
    if not a: print(f"{lab:48} n=0"); return
    h1_=[x['res'] for x in a if x['t']<'2026-08-20']; h2=[x['res'] for x in a if x['t']>='2026-08-20']
    m=lambda b: f"{sum(b)/len(b):+.2f}({len(b)})" if b else '-'
    print(f"{lab:48} n={len(a):3d} TP {100*sum(x['res']>0 for x in a)/len(a):3.0f}% R/t {sum(x['res'] for x in a)/len(a):+.2f} | 1ª {m(h1_)} 2ª {m(h2)}")
print(out[0]['t'],out[-1]['t'])
for lab,g in (('SHORT (doble techo)',[x for x in out if not x['lg']]),('LONG (doble piso)',[x for x in out if x['lg']])):
    print('=====',lab); st(g,'solo el patrón')
    for c in ('nivel','barrida','tend','venia'): st([x for x in g if x[c]],f'+ {c}'); st([x for x in g if not x[c]],f'  sin {c}')
    st([x for x in g if x['nivel'] and x['barrida']],'+ nivel + barrida')
    st([x for x in g if x['nivel'] and x['tend']],'+ nivel + tendencia')
    st([x for x in g if x['nivel'] and x['barrida'] and x['tend']],'+ nivel + barrida + tendencia')
    st([x for x in g if x['nivel'] and x['barrida'] and x['venia']],'+ nivel + barrida + venía en contra')
    st([x for x in g if sum([x['nivel'],x['barrida'],x['tend'],x['venia']])>=3],'>= 3 de 4 confluencias')
    st([x for x in g if sum([x['nivel'],x['barrida'],x['tend'],x['venia']])<=1],'<= 1 confluencia')
