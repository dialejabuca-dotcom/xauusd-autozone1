import json
exec(open('asia_conf.py').read().split("M='2026-08-15'")[0].replace("json.dump(tr,open('asia_trades.json','w'))",""))
M='2026-08-15'
def f(x):
    if not x: return 'n=  0'
    a=[t['r'] for t in x if t['t']<M]; b=[t['r'] for t in x if t['t']>=M]
    return f"n={len(x):3d} TP {100*sum(t['r']>0 for t in x)/len(x):3.0f}% R/t {sum(t['r'] for t in x)/len(x):+.2f} (1ª {sum(a)/max(1,len(a)):+.2f} n{len(a)}, 2ª {sum(b)/max(1,len(b)):+.2f} n{len(b)})"
x=[t for t in tr if t['lg']]
print('LONG sin dir contra + Londres ',f([t for t in x if not t['dir_contra'] and t['londres']]))
print('LONG sin dir contra + nivel4h ',f([t for t in x if not t['dir_contra'] and t['nivel4h']]))
print('LONG sin dir contra o nivel4h ',f([t for t in x if not t['dir_contra'] or t['nivel4h']]))
# Asia sweep como confluencia de otras entradas: ¿hubo barrida de Asia a favor ese día antes de la entrada?
def asia_favor(t,lg):
    d=t[:10]; j=barridas.get((d,lg)); return j is not None and T[j]<=t
zt=json.load(open('zona_trades.json'))
for lg in (True,False):
    s=[dict(t=z['t'],r=z['r']) for z in zt if (z['tipo']=='LONG')==lg]
    print('⚡ replica','LONG ' if lg else 'SHORT','con barrida Asia a favor',f([z for z in s if asia_favor(z['t'],lg)]),'| sin',f([z for z in s if not asia_favor(z['t'],lg)]))
    print('⚡ replica','LONG ' if lg else 'SHORT','con barrida Asia EN CONTRA',f([z for z in s if asia_favor(z['t'],not lg)]))
