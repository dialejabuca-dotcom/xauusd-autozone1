"""v17.29 — FIGURAS CHARTISTAS en vivo (M15 cerradas). Mismas reglas que el backtest causal (figuras_bt.py).
  👤 HCH SHORT  — hombro-cabeza-hombro: entrada al confirmarse el hombro derecho (3 velas después del pico),
                  SL sobre el hombro derecho + 0.1 ATR. EN PRUEBA.
  🚩 BANDERA LONG — mástil >= 3 ATR en <= 8 velas + pausa 4–20 velas que no retrocede > 50%; entrada al cerrar sobre la bandera,
                  SL bajo la bandera − 0.1 ATR. EN PRUEBA.
  v17.30 (pedido de Ale): TODAS mandan entrada en prueba, también HCH invertido LONG, bandera bajista SHORT y triángulos
  (ventaja=False → el push dice que no tienen ventaja medida).
detect(bars) → lista de señales cuya vela de confirmación es la ÚLTIMA vela cerrada.
bars: [{'datetime','open','high','low','close'}] de vieja a nueva, solo velas cerradas.
"""
K = 3          # pivote fractal: 3 velas a cada lado
MINSW = 1.0    # oscilación mínima entre pivotes, en ATR

def _arr(bars):
    H=[float(b['high']) for b in bars]; L=[float(b['low']) for b in bars]; C=[float(b['close']) for b in bars]
    tr=[H[0]-L[0]]+[max(H[i]-L[i],abs(H[i]-C[i-1]),abs(L[i]-C[i-1])) for i in range(1,len(bars))]
    A=[];s=0.0
    for i,x in enumerate(tr):
        s = x if i==0 else s+(x-s)/14; A.append(s)
    return H,L,C,A

def _zigzag(H,L,A,hasta):
    """Pivotes confirmados con datos hasta la vela 'hasta' inclusive (sin mirar el futuro)."""
    raw=[]
    for i in range(K,hasta-K+1):
        if H[i]==max(H[i-K:i+K+1]): raw.append((i,H[i],'H'))
        if L[i]==min(L[i-K:i+K+1]): raw.append((i,L[i],'L'))
    piv=[]
    for p in raw:
        if piv and piv[-1][2]==p[2]:
            if (p[2]=='H' and p[1]>piv[-1][1]) or (p[2]=='L' and p[1]<piv[-1][1]): piv[-1]=p
            continue
        if piv and abs(p[1]-piv[-1][1]) < MINSW*A[p[0]]: continue
        piv.append(p)
    return piv

def _hch(H,L,C,A,piv,j):
    out=[]
    if len(piv)<5: return out
    p=piv[-5:]; tipos=''.join(x[2] for x in p)
    if tipos not in ('HLHLH','LHLHL'): return out
    ls,t1,hd,t2,rs=p
    if rs[0]+K!=j: return out                      # el hombro derecho se confirma justo en esta vela
    lg = tipos=='LHLHL'; s = -1 if lg else 1; a=A[hd[0]]
    if not (s*hd[1]>s*ls[1] and s*hd[1]>s*rs[1]): return out
    neck=(t1[1]+t2[1])/2; alt=s*(hd[1]-neck)
    if alt<1.5*a or abs(ls[1]-rs[1])>0.5*alt or abs(t1[1]-t2[1])>0.5*alt: return out
    if s*(ls[1]-neck)<0.35*alt or s*(rs[1]-neck)<0.35*alt: return out
    w1=hd[0]-ls[0]; w2=rs[0]-hd[0]
    if max(w1,w2)>2.5*min(w1,w2): return out
    b=max(0,ls[0]-3*(rs[0]-ls[0]))
    if s*(ls[1]-C[b])<0.5*alt: return out
    slope=(t2[1]-t1[1])/(t2[0]-t1[0]); nk=t1[1]+slope*(j-t1[0])
    if not (s*(C[j]-nk)>0 and s*(hd[1]-C[j])>0): return out
    e=C[j]; sl=rs[1]+s*0.1*a
    out.append(dict(fig='HCH', tipo='LONG' if lg else 'SHORT', entrada=e, sl=sl, cuello=round(nk,2),
                    cabeza=hd[1], altura=round(alt,2), activo=True, ventaja=not lg))
    return out

def _bandera(H,L,C,A,j,polemax=8,flagmin=4,flagmax=20):
    out=[]
    for f in range(flagmin,flagmax+1):
        i=j-1-f                                     # vela final del mástil; bandera = i+1..j-1; ruptura = j
        if i-polemax<0: break
        a=A[i]; lo=min(L[i-polemax:i+1]); hi=max(H[i-polemax:i+1])
        up = H[i]==hi and (hi-lo)>=3*a and L.index(lo,i-polemax,i+1)<i
        dn = L[i]==lo and (hi-lo)>=3*a and H.index(hi,i-polemax,i+1)<i
        if not (up or dn): continue
        pole=hi-lo; ok=True
        for g in range(flagmin,f+1):                # la bandera debió seguir viva en cada vela previa (igual que el backtest)
            fh=max(H[i+1:i+g+1]); fl=min(L[i+1:i+g+1])
            if up and (fh>hi or hi-fl>0.5*pole or fh-fl>0.5*pole): ok=False; break
            if dn and (fl<lo or fh-lo>0.5*pole or fh-fl>0.5*pole): ok=False; break
            if g<f and ((up and C[i+g+1]>fh) or (dn and C[i+g+1]<fl)): ok=False; break   # ya había roto antes
        if not ok: continue
        fh=max(H[i+1:j]); fl=min(L[i+1:j])
        if up and C[j]>fh:
            out.append(dict(fig='BANDERA', tipo='LONG', entrada=C[j], sl=fl-0.1*a, mastil=round(pole,2), activo=True, ventaja=True))
        if dn and C[j]<fl:
            out.append(dict(fig='BANDERA', tipo='SHORT', entrada=C[j], sl=fh+0.1*a, mastil=round(pole,2), activo=True, ventaja=False))
        if out: break
    return out

def _triangulo(H,L,C,A,piv,j):
    """Últimos 5 pivotes confirmados: techos y pisos que se cierran. Entrada en el PRIMER cierre fuera de la línea."""
    out=[]
    if len(piv)<5: return out
    p=piv[-5:]
    hs=[x for x in p if x[2]=='H']; ls=[x for x in p if x[2]=='L']
    if len(hs)<2 or len(ls)<2: return out
    a=A[p[-1][0]]
    alt0=max(x[1] for x in p)-min(x[1] for x in p)
    if alt0<2*a: return out
    dh=hs[-1][1]-hs[0][1]; dl=ls[-1][1]-ls[0][1]; plano=0.15*alt0
    if dh< -plano and dl> plano: tipo='simetrico'
    elif abs(dh)<=plano and dl> plano: tipo='ascendente'
    elif dh< -plano and abs(dl)<=plano: tipo='descendente'
    else: return out
    if (hs[-1][1]-ls[-1][1]) > 0.7*alt0: return out
    sh=(hs[-1][1]-hs[0][1])/(hs[-1][0]-hs[0][0]); sl_=(ls[-1][1]-ls[0][1])/(ls[-1][0]-ls[0][0])
    top=lambda k: hs[0][1]+sh*(k-hs[0][0]); bot=lambda k: ls[0][1]+sl_*(k-ls[0][0])
    st=p[-1][0]+K; w=p[-1][0]-p[0][0]
    if not (st<=j<p[-1][0]+w): return out
    for k in range(st,j+1):
        if top(k)<=bot(k): return out
    for k in range(st,j):
        if C[k]>top(k) or C[k]<bot(k): return out              # ya rompió antes
    d='LONG' if C[j]>top(j) else 'SHORT' if C[j]<bot(j) else None
    if not d: return out
    ult=[x for x in p if x[2]==('L' if d=='LONG' else 'H')][-1]
    sl=ult[1]-0.1*a if d=='LONG' else ult[1]+0.1*a
    out.append(dict(fig='TRIANGULO', subtipo=tipo, tipo=d, entrada=C[j], sl=sl, techo=round(top(j),2), piso=round(bot(j),2),
                    altura=round(alt0,2), activo=True, ventaja=False))
    return out

def detect(bars, j=None):
    H,L,C,A=_arr(bars)
    j=len(bars)-1 if j is None else j
    piv=_zigzag(H,L,A,j)
    res=_hch(H,L,C,A,piv,j)+_bandera(H,L,C,A,j)+_triangulo(H,L,C,A,piv,j)
    res.sort(key=lambda r: not r['ventaja'])          # primero las que tienen ventaja medida
    for r in res:
        R=abs(r['entrada']-r['sl']); sg=1 if r['tipo']=='LONG' else -1
        r.update(riesgo=round(R,2), entrada=round(r['entrada'],2), sl=round(r['sl'],2),
                 t1=round(r['entrada']+sg*R,2), t2=round(r['entrada']+sg*2*R,2), t3=round(r['entrada']+sg*3*R,2),
                 lotes=max(0.01, round(50/(R*100),2)) if R>0 else 0.01, t=bars[j]['datetime'], atr=round(A[j],2))
    return res
