import json,sys
src=open('contra_dir.py').read().split("tot={'contra'")[0]; exec(src)
exec(open('asia_conf.py').read().split("M='2026-08-15'")[0].replace("json.dump(tr,open('asia_trades.json','w'))","").replace("from figuras import load_m15",""), globals())
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[r for t,r in x if t<M]; b=[r for t,r in x if t>=M]
    return f"n={len(x):3d} R/t {sum(r for _,r in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f}, 2ª {sum(b)/max(1,len(b)):+.2f})"
for lg in (True,False):
    fav=[];con=[];sin=[]
    for nom,trs in sets.items():
        for l,e,sl,i0,t in trs:
            if l!=lg: continue
            r=run(l,e,sl,i0,'base')
            if r is None: continue
            jf=barridas.get((t[:10],lg)); jc=barridas.get((t[:10],not lg))
            if jf is not None and T[jf]<=t: fav.append((t,r))
            elif jc is not None and T[jc]<=t: con.append((t,r))
            else: sin.append((t,r))
    print('🔑+figuras','LONG ' if lg else 'SHORT','barrida Asia a favor',f(fav),'| en contra',f(con),'| ninguna',f(sin))
