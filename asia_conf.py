import json,sys,bisect
from collections import defaultdict
sys.path.insert(0,'/home/claude/limpio')
from figuras import load_m15
v=load_m15(); T=[x['datetime'] for x in v]; O=[float(x['open']) for x in v]; H=[float(x['high']) for x in v]; L=[float(x['low']) for x in v]; C=[float(x['close']) for x in v]
h4=list(reversed(json.load(open('h4.json'))['values'])); T4=[x['datetime'] for x in h4]
w1=list(reversed(json.load(open('w1.json'))['values']))
def sim(lg,e,sl,i0):
    R=abs(e-sl); tp=e+2*R if lg else e-2*R
    for j in range(i0,min(len(C),i0+192)):
        if (L[j]<=sl if lg else H[j]>=sl): return -1.0
        if (H[j]>=tp if lg else L[j]<=tp): return 2.0
    return None
def desp(j):
    for q in range(j, j-16, -1):
        a=sum(H[k]-L[k] for k in range(q-20,q))/20; r=H[q]-L[q]; b=abs(C[q]-O[q])
        if r>=1.5*a and b>=0.6*r:
            d='S' if C[q]<O[q] else 'L'
            if any((C[k]>O[q]) if d=='S' else (C[k]<O[q]) for k in range(q+1,j+1)): return None
            return d
    return None
dias=defaultdict(list)
for i,t in enumerate(T): dias[t[:10]].append(i)
tr=[]; barridas={}   # día → {(lado): índice de la barrida}
for d,idx in dias.items():
    asia=[i for i in idx if int(T[i][11:13])<7]; resto=[i for i in idx if 7<=int(T[i][11:13])<20]
    if len(asia)<20 or not resto or idx[0]<200: continue
    lo=min(L[i] for i in asia); hi=max(H[i] for i in asia)
    for lg,lv in ((True,lo),(False,hi)):
        for j in resto:
            if (L[j]<lv-0.3) if lg else (H[j]>lv+0.3):
                if (C[j]>lv) if lg else (C[j]<lv):
                    barridas[(d,lg)]=j
                    ext=L[j] if lg else H[j]; sl=ext-1 if lg else ext+1; e=C[j]; R=abs(e-sl)
                    if 2<=R<=20:
                        r=sim(lg,e,sl,j+1)
                        if r is not None:
                            h24=max(H[j-96:j]); l24=min(L[j-96:j]); pos=(e-l24)/((h24-l24) or 1)
                            eq=sum(1 for i in asia if ((L[i]<=lv+1.5) if lg else (H[i]>=lv-1.5)))
                            k4=bisect.bisect_right(T4,T[j])-2
                            piv=[float(h4[q]['low' if lg else 'high']) for q in range(max(2,k4-180),k4-1) if (all(float(h4[q]['low'])<float(h4[q+s]['low']) for s in (-2,-1,1,2)) if lg else all(float(h4[q]['high'])>float(h4[q+s]['high']) for s in (-2,-1,1,2)))]
                            kw=max(i for i,x in enumerate(w1) if x['datetime']<=T[j][:10])-1
                            dd=desp(j-1)
                            tr.append(dict(t=T[j],lg=lg,r=r,
                              descuento=(pos<=0.5) if lg else (pos>=0.5),
                              eq=eq>=2, nivel4h=any(abs(p-lv)<=3 for p in piv),
                              semanal=(float(w1[kw]['close'])>float(w1[kw]['open']))==lg,
                              venia=((C[j]-C[j-48])<-15) if lg else ((C[j]-C[j-48])>15),
                              londres=int(T[j][11:13])<12, prof=abs(ext-lv)>=2,
                              dir_contra=dd is not None and dd!=('L' if lg else 'S')))
                break
json.dump(tr,open('asia_trades.json','w'))
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
for lg in (True,False):
    x=[t for t in tr if t['lg']==lg]; print('LONG' if lg else 'SHORT','TODAS',f(x))
    for k in ('descuento','eq','nivel4h','semanal','venia','londres','prof','dir_contra'):
        print(f"   {k:11} con {f([t for t in x if t[k]])} | sin {f([t for t in x if not t[k]])}")

    sc=lambda t: sum(t[k] for k in ('descuento','eq','nivel4h','semanal'))
    for n in range(5): print('   confluencias',n,f([t for t in x if sc(t)==n]))
