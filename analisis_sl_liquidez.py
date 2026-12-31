"""SL DETRÁS DE LA LIQUIDEZ (Ale 31-dic): el SL va $4.50 más allá del extremo más obvio cercano (mínimo/máximo de 24 h si está a
<= $15 de la entrada; si no, la mecha de la barrida), en vez de $1 de la mecha. Se mide en ↩️ rompimiento fallido (reclaim2) LONG/SHORT."""
exec(open('reclaim2.py').read().split('\nres=[]; usado=set()')[0])
out={}
usado=set()
for i in range(100,len(v)-5):
    for lg in (True,False):
        lv,toq=banda(lg,range(i-48,i))
        if toq<3 or not ((C[i]<lv-0.3) if lg else (C[i]>lv+0.3)): continue
        if ((C[i-1]<lv-0.3) if lg else (C[i-1]>lv+0.3)): continue
        if (lg,round(lv,1)) in usado: continue
        usado.add((lg,round(lv,1)))
        for k in range(1,4):
            j=i+k
            if (C[j]>lv) if lg else (C[j]<lv):
                ext=min(L[i:j+1]) if lg else max(H[i:j+1]); e=C[j]
                x24=min(L[i-96:i]) if lg else max(H[i-96:i])
                obv = min(ext,x24) if lg else max(ext,x24)
                if abs(e-obv)>15: obv=ext
                for nom,sl in (('mecha ∓ $1',ext-1 if lg else ext+1),('mecha ∓ $4.5',ext-4.5 if lg else ext+4.5),('detrás de la liquidez (24 h) ∓ $4.5',obv-4.5 if lg else obv+4.5)):
                    R=abs(e-sl)
                    if 2<=R<=25:
                        for m in (2,3):
                            r=sim(lg,e,sl,j+1,m)
                            if r is not None: out.setdefault((lg,nom,m),[]).append(dict(t=T[j],r=r))
                break
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f}, 2ª {sum(b)/max(1,len(b)):+.2f})"
for k in sorted(out): print('LONG ' if k[0] else 'SHORT',f'{k[2]}R',k[1].ljust(36),f(out[k]))
