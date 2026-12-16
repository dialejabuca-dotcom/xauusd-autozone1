"""ZONAS v2 (2026-12-16) — usado por .github/workflows/auto-zonas.yml
- OB LONG/SHORT (misma regla de impulso 0.4% que antes).
- FIX alternancia: LONG solo si la zona está POR DEBAJO o en el precio (zh <= precio*1.005);
  SHORT solo si está POR ENCIMA o en el precio (zl >= precio*0.995). Antes una LONG por encima del
  precio entraba/salía según el precio oscilara alrededor de zl*0.995 → zonas distintas cada corrida.
- ROLE REVERSAL / BREAKER (ICT): si una vela M15 cierra con CUERPO COMPLETO al otro lado de un OB,
  el OB cambia de bando (LONG roto → SHORT, SHORT roto → LONG). Vale para los 2 primeros retesteos.
Entrada: /tmp/az_h1.json, /tmp/az_m15.json, /tmp/az_macro.json  → salida: zones.json
"""
import json, sys
from datetime import datetime, timezone

def _v(path):
    return json.load(open(path))['values']          # más reciente primero

def obs(h1):
    hi=[float(v['high']) for v in h1]; lo=[float(v['low']) for v in h1]
    op=[float(v['open']) for v in h1]; cl=[float(v['close']) for v in h1]; t=[v['datetime'] for v in h1]
    out=[]
    for i in range(len(h1)-2):
        if op[i] > cl[i]*1.004:                       # impulso bajista → última vela alcista previa = OB SHORT
            for j in range(i+1, min(i+10, len(h1))):
                if cl[j] > op[j]:
                    zh,zl=max(op[j],cl[j]),min(op[j],cl[j])
                    if zh-zl>1.0: out.append({'type':'SHORT','zh':zh,'zl':zl,'t':t[j]})
                    break
        if cl[i] > op[i]*1.004:                       # impulso alcista → última vela bajista previa = OB LONG
            for j in range(i+1, min(i+10, len(h1))):
                if op[j] > cl[j]:
                    zh,zl=max(op[j],cl[j]),min(op[j],cl[j])
                    if zh-zl>1.0: out.append({'type':'LONG','zh':zh,'zl':zl,'t':t[j]})
                    break
    # quitar duplicados exactos, conservar orden (más reciente primero)
    seen=set(); res=[]
    for z in out:
        k=(z['type'],round(z['zh'],2),round(z['zl'],2))
        if k not in seen: seen.add(k); res.append(z)
    return res

def flip_info(z, m15):
    """Devuelve (roto, retests) con velas M15 posteriores al OB. m15 más antiguo primero."""
    after=[c for c in m15 if c['datetime'] > z['t']]
    # ruptura MÁS RECIENTE: última vela que cerró del lado original fuera de la zona (LONG: close > zh),
    # luego la primera vela con CUERPO COMPLETO del otro lado (LONG: max(open,close) < zl).
    # Si el precio vuelve a cerrar del lado original, esa vela pasa a ser el nuevo punto de partida
    # (role reversal fallido → la ruptura anterior se anula).
    k0=None
    for k,c in enumerate(after):
        cl=float(c['close'])
        if (z['type']=='LONG' and cl > z['zh']) or (z['type']=='SHORT' and cl < z['zl']): k0=k
    brk=None
    for k in range((k0+1) if k0 is not None else 0, len(after)):
        o,cl=float(after[k]['open']),float(after[k]['close'])
        if (z['type']=='LONG' and max(o,cl) < z['zl']) or (z['type']=='SHORT' and min(o,cl) > z['zh']): brk=k; break
    if brk is None: return False, 0
    retests=0; dentro=False
    for c in after[brk+1:]:
        h,l=float(c['high']),float(c['low'])
        toca = (h >= z['zl']) if z['type']=='LONG' else (l <= z['zh'])
        if toca and not dentro: retests+=1
        dentro=toca
    return True, retests

def calcular(h1, m15_newest_first):
    precio=float(h1[0]['close'])
    m15=list(reversed(m15_newest_first))
    if m15: precio=float(m15[-1]['close'])
    cand=obs(h1)
    short_z=[];long_z=[];flips=[]
    for z in cand:
        roto, rt = flip_info(z, m15)
        size=z['zh']-z['zl']
        if roto:
            nuevo='SHORT' if z['type']=='LONG' else 'LONG'
            # flip válido: precio todavía del lado roto, a <=1.5% de la zona, <=2 retesteos
            lado_ok = precio < z['zh']*1.005 if nuevo=='SHORT' else precio > z['zl']*0.995
            cerca = abs(precio-(z['zl'] if nuevo=='SHORT' else z['zh']))/precio <= 0.015
            if lado_ok and cerca and rt <= 2:
                flips.append({'type':nuevo,'zh':z['zh'],'zl':z['zl'],'origen':'flip','retests':rt,'ob_t':z['t'],'size':size})
            continue
        if z['type']=='SHORT' and z['zl'] >= precio*0.995 and not short_z: short_z.append(z)
        if z['type']=='LONG'  and z['zh'] <= precio*1.005 and not long_z: long_z.append(z)
    def fmt(z, origen='ob'):
        size=z['zh']-z['zl']; d=dict(type=z['type'],zh=round(z['zh'],2),zl=round(z['zl'],2))
        if z['type']=='SHORT': d.update(sl=round(z['zh']+size,2), t1=round(z['zl']-size*1.5,2))
        else: d.update(sl=round(z['zl']-size,2), t1=round(z['zh']+size*1.5,2))
        d['origen']=origen
        if origen=='flip': d['retests']=z['retests']
        return d
    zones=[fmt(z) for z in short_z+long_z]+[fmt(f,'flip') for f in sorted(flips, key=lambda f: abs(precio-(f['zl'] if f['type']=='SHORT' else f['zh'])))[:2]]  # las 2 más cercanas al precio
    return precio, zones

if __name__=='__main__':
    h1=_v('/tmp/az_h1.json')
    try: m15=_v('/tmp/az_m15.json')
    except Exception: m15=[]
    precio, zones = calcular(h1, m15)
    hi=[float(v['high']) for v in h1]; lo=[float(v['low']) for v in h1]
    sh,sl=[],[]
    for i in range(1,len(h1)-1):
        if hi[i]>hi[i-1] and hi[i]>hi[i+1]: sh.append(hi[i])
        if lo[i]<lo[i-1] and lo[i]<lo[i+1]: sl.append(lo[i])
    sesgo='LATERAL'
    if len(sh)>=2 and len(sl)>=2:
        if sh[0]<sh[1] and sl[0]<sl[1]: sesgo='BAJISTA'
        elif sh[0]>sh[1] and sl[0]>sl[1]: sesgo='ALCISTA'
    macro=json.load(open('/tmp/az_macro.json'))
    out={'updated':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'sesgo':sesgo,
         'sesgo_semanal':macro['sesgo_semanal'],'macro_contexto':macro,'precio_actual':round(precio,2),
         'high_48h':round(max(hi[:48]),2),'low_48h':round(min(lo[:48]),2),'zones':zones}
    json.dump(out,open('zones.json','w'),separators=(',',':'))
    print(f'zones.json: {len(zones)} zonas', zones)
