exec(open('rango_sweep.py').read().split('res={}')[0])
res=[]; ult={}
for j in range(60,len(v)-2):
    for N in (8,):
        rh=max(H[j-N:j]); rl=min(L[j-N:j]); W=rh-rl
        if W>20: continue
        for lg in (True,False):
            lv=rl if lg else rh
            if not ((L[j]<lv-0.3 and C[j]>lv) if lg else (H[j]>lv+0.3 and C[j]<lv)): continue
            if ult.get(lg,-99)>=j-8: continue
            ult[lg]=j
            ext=L[j] if lg else H[j]; mecha=(min(O[j],C[j])-L[j]) if lg else (H[j]-max(O[j],C[j]))
            d,q=desp(j-1); ctx='sin desplazamiento' if d is None else ('desplazamiento a favor (continuación)' if (d=='L')==lg else 'desplazamiento en contra (giro)')
            for buf in (1,3):
                sl=ext-buf if lg else ext+buf; e=C[j]; R=abs(e-sl)
                if not 2<=R<=22: continue
                r=sim(lg,e,sl,j+1,2)
                if r is not None: res.append(dict(t=T[j],lg=lg,r=r,W=W,mecha=mecha,ctx=ctx,buf=buf))
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
for buf in (1,3):
  for lg in (True,False):
    s=[t for t in res if t['lg']==lg and t['buf']==buf]; nm=('LONG ' if lg else 'SHORT')+f' SL+${buf}'
    print(nm,'todas                         ',f(s))
    print(nm,'mecha >= $4                   ',f([t for t in s if t['mecha']>=4]))
    for c in ('sin desplazamiento','desplazamiento a favor (continuación)','desplazamiento en contra (giro)'):
        print(nm,c.ljust(30),f([t for t in s if t['ctx']==c]),'| +mecha>=$4',f([t for t in s if t['ctx']==c and t['mecha']>=4]))
