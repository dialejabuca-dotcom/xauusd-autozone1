exec(open('rango_sweep.py').read().split('res={}')[0])
res={}; usado=set()
for j in range(60,len(v)-10):
    d,q=desp(j-1)
    if d is None or j-q-1<6: continue
    rh=max(H[q+1:j]); rl=min(L[q+1:j]); W=rh-rl
    lg=(d=='L'); lv=rl if lg else rh
    if not ((L[j]<lv-0.3 and C[j]>lv) if lg else (H[j]>lv+0.3 and C[j]<lv)): continue
    if q in usado: continue
    usado.add(q)
    ext=L[j] if lg else H[j]; base=min(O[j],C[j]) if lg else max(O[j],C[j]); mecha=abs(ext-base)
    for nom,ent,buf,lim in (('cierre, SL mecha+$1',C[j],1,False),('cierre, SL mecha+$3',C[j],3,False),
                            ('LIMIT base de la mecha, SL +$1',base,1,True),('LIMIT base de la mecha, SL +$3',base,3,True)):
        sl=ext-buf if lg else ext+buf; R=abs(ent-sl)
        if not 2<=R<=22: continue
        for m in (2,3):
            if not lim: r=sim(lg,ent,sl,j+1,m)
            else:
                r=None
                for k in range(j+1,j+9):
                    if (L[k]<=sl) if lg else (H[k]>=sl): r=-1.0 if ((L[k]<=ent) if lg else (H[k]>=ent)) else 'x'; break
                    if (L[k]<=ent) if lg else (H[k]>=ent): r=sim(lg,ent,sl,k+1,m); break
                if r=='x': r=None
            if r is not None: res.setdefault((nom,m),[]).append(dict(t=T[j],lg=lg,r=r,W=W,mecha=mecha))
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
for (nom,m),x in res.items():
    for lg in (False,True):
        s=[t for t in x if t['lg']==lg and t['W']<=15]
        print(f"{'LONG ' if lg else 'SHORT'} {m}R {nom:32} rango<=$15 {f(s)} | mecha>=$4 {f([t for t in s if t['mecha']>=4])}")
