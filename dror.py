"""¿Un desplazamiento 15m que va CONTRA el movimiento de las 4 h previas (un rebote dentro de una caída, o un retroceso dentro de una subida)
debe contar como 'dirección' y bloquear entradas? Casos 30-dic 10:15 COL (🔑 SHORT bloqueado por rebote +$21 tras caída de $50) y 29-dic 21:15."""
src=open('contra_dir.py').read().split("tot={'contra'")[0]; exec(src)
def desp_q(j):
    for q in range(j, max(j-16,20), -1):
        a=sum(H[k]-L[k] for k in range(q-20,q))/20; r=H[q]-L[q]; b=abs(C[q]-O[q])
        if r>=1.5*a and b>=0.6*r:
            d='SHORT' if C[q]<O[q] else 'LONG'
            if any((C[k]>O[q]) if d=='SHORT' else (C[k]<O[q]) for k in range(q+1,j+1)): return None,None
            return d,q
    return None,None
rows=[]
for nom,tr in sets.items():
    for lg,e,sl,i0,t in tr:
        r=run(lg,e,sl,i0,'base')
        if r is None: continue
        d,q=desp_q(i0-1); dirn='LONG' if lg else 'SHORT'
        if d is None: g='sin dirección'
        else:
            prev=(lambda a,b:a if abs(a)>=abs(b) else b)(C[q-1]-C[q-17],C[q-1]-C[q-33])   # movimiento de las 4 h antes del desplazamiento
            rebote = (d=='LONG' and prev<=-15) or (d=='SHORT' and prev>=15)
            if d==dirn: g='a favor'
            else: g='contra un REBOTE (la entrada va con el movimiento grande)' if rebote else 'contra una dirección real'
        rows.append((g,t,r,lg))
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[r for _,t,r,_ in x if t<M]; b=[r for _,t,r,_ in x if t>=M]
    return f"n={len(x):3d} TP {100*sum(r>0 for *_,r,_ in x)/len(x):3.0f}% R/t {sum(r for *_,r,_ in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
for g in ('a favor','contra una dirección real','contra un REBOTE (la entrada va con el movimiento grande)','sin dirección'):
    x=[w for w in rows if w[0]==g]
    print(f"{g:58} {f(x)} | LONG {f([w for w in x if w[3]])} | SHORT {f([w for w in x if not w[3]])}")
