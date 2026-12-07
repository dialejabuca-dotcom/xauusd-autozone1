#!/usr/bin/env python3
"""
AUTO-ZONAS XAUUSD v13.0
Detecta zonas SMC H1 y actualiza zones.json con merge inteligente.
Mantiene zonas válidas, elimina invalidadas, agrega nuevas.
"""
import json, base64, urllib.request, subprocess, shutil, os
from datetime import datetime, timezone, timedelta

TD_KEY = os.environ.get('TD_KEY', '')
GH_TOKEN = os.environ.get('GH_TOKEN', '')
GH_REPO = os.environ.get('GH_REPO', 'dialejabuca-dotcom/xauusd-autozone1')

def gh_get(path):
    req = urllib.request.Request(
        f'https://api.github.com/repos/{GH_REPO}/contents/{path}',
        headers={'Authorization': f'token {GH_TOKEN}'}
    )
    d = json.loads(urllib.request.urlopen(req).read())
    return json.loads(base64.b64decode(d['content']).decode()), d.get('sha','')

def td_get(interval, outputsize):
    url = f'https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval={interval}&outputsize={outputsize}&apikey={TD_KEY}'
    req = urllib.request.Request(url)
    return json.loads(urllib.request.urlopen(req).read())

# ── PASO 1: VERIFICAR MERCADO ──────────────────────────────────────────────────
ahora = datetime.now(timezone.utc)
col = ahora - timedelta(hours=5)
dia = col.weekday()  # 0=Lun 4=Vie 5=Sab 6=Dom
hora_col = col.hour + col.minute/60
cerrado = (dia == 5) or (dia == 4 and hora_col >= 17) or (dia == 6 and hora_col < 17)
print(f"DIA={dia} HORA_COL={hora_col:.2f} MERCADO={'CERRADO' if cerrado else 'OK'}")
if cerrado:
    print("Mercado cerrado — exit silencioso")
    exit(0)

# ── PASO 2: DATOS DE MERCADO ───────────────────────────────────────────────────
print("Descargando velas...")
h1_data    = td_get('1h', 50)
h4_data    = td_get('4h', 10)
daily_data = td_get('1day', 10)
week_data  = td_get('1week', 5)

if 'values' not in h1_data:
    raise Exception(f"TwelveData H1 error: {h1_data.get('message','sin respuesta')}")

vals   = h1_data['values']
closes = [float(v['close']) for v in vals]
highs  = [float(v['high'])  for v in vals]
lows   = [float(v['low'])   for v in vals]
opens  = [float(v['open'])  for v in vals]
precio_actual = closes[0]
print(f"H1 OK: {len(vals)} velas | precio={precio_actual}")

# ── PASO 3: SESGO ─────────────────────────────────────────────────────────────
swings_h = [highs[i] for i in range(1,19) if highs[i] > highs[i-1] and highs[i] > highs[i+1]]
swings_l = [lows[i]  for i in range(1,19) if lows[i]  < lows[i-1]  and lows[i]  < lows[i+1]]
sesgo_h1 = 'LATERAL'
if len(swings_h) >= 2 and len(swings_l) >= 2:
    hh = swings_h[-1] > swings_h[-2]; hl = swings_l[-1] > swings_l[-2]
    lh = swings_h[-1] < swings_h[-2]; ll = swings_l[-1] < swings_l[-2]
    if hh and hl: sesgo_h1 = 'ALCISTA'
    elif lh and ll: sesgo_h1 = 'BAJISTA'

sesgo_h4 = 'NEUTRO'
try:
    h4v = h4_data.get('values', [])
    h4h = [float(v['high']) for v in h4v]; h4l = [float(v['low']) for v in h4v]
    if len(h4v) >= 4:
        hh = h4h[0]>h4h[1] and h4h[1]>h4h[2]; hl = h4l[0]>h4l[1] and h4l[1]>h4l[2]
        lh = h4h[0]<h4h[1] and h4h[1]<h4h[2]; ll = h4l[0]<h4l[1] and h4l[1]<h4l[2]
        if (hh or hl) and not (lh or ll): sesgo_h4 = 'ALCISTA'
        elif (lh or ll) and not (hh or hl): sesgo_h4 = 'BAJISTA'
except: pass

sesgo_sem = sesgo_h1; sesgo_sem_fuerza = 'AMBIGUO'
try:
    wv = week_data.get('values', [])
    if len(wv) >= 2:
        wc = [float(v['close']) for v in wv]
        sesgo_sem = 'ALCISTA' if wc[0] > wc[1] else 'BAJISTA'
        sesgo_sem_fuerza = 'FUERTE' if abs(wc[0]-wc[1])/wc[1] > 0.015 else 'DEBIL'
except: pass

pdh = pdl = 0
try:
    dv = daily_data.get('values', [])
    if len(dv) >= 2: pdh = float(dv[1]['high']); pdl = float(dv[1]['low'])
except: pass

asian_high = max(highs[:8]) if highs else 0
asian_low  = min(lows[:8])  if lows  else 0
rango_total = max(highs[:20]) - min(lows[:20])
midpoint = min(lows[:20]) + rango_total / 2
zona_precio = 'PREMIUM' if precio_actual > midpoint else 'DISCOUNT'

print(f"SESGO H1={sesgo_h1} H4={sesgo_h4} SEM={sesgo_sem}({sesgo_sem_fuerza})")
print(f"ZONA={zona_precio} PDH={pdh} PDL={pdl}")

# ── PASO 4: DETECTAR ZONAS NUEVAS (OB hasta 4% de distancia) ──────────────────
precio = precio_actual
zonas_nuevas = []

for i in range(1, min(50, len(vals)-2)):
    cuerpo = opens[i] - closes[i]
    if cuerpo <= 0 or cuerpo/opens[i] < 0.003: continue
    zh = max(opens[i], closes[i-1]); zl = min(closes[i], opens[i-1])
    if zh - zl < 1: continue
    if precio > zh * 1.005: continue   # ya invalidada
    if zh < precio * 0.96: continue    # demasiado lejos
    t1 = min(lows[j] for j in range(i+1, min(i+15,len(lows)))) if i+1 < len(lows) else zl-20
    sl = round(zh + (zh-zl)*0.5, 2)
    zonas_nuevas.append({'type':'SHORT','zh':round(zh,2),'zl':round(zl,2),'sl':sl,'t1':round(t1,2),
        'impulso_high':round(max(highs[max(0,i-3):i+1]),2),'impulso_low':round(min(lows[i:min(i+8,len(lows))]),2),
        'zone_size':round(zh-zl,2),'idx':i,'touches':0,'created':vals[i]['datetime']})
    if len([z for z in zonas_nuevas if z['type']=='SHORT']) >= 3: break

for i in range(1, min(50, len(vals)-2)):
    cuerpo = closes[i] - opens[i]
    if cuerpo <= 0 or cuerpo/opens[i] < 0.003: continue
    zh = max(closes[i], opens[i-1]); zl = min(opens[i], closes[i-1])
    if zh - zl < 1: continue
    if precio < zl * 0.995: continue   # ya invalidada
    if zl > precio * 1.04: continue    # demasiado lejos
    t1 = max(highs[j] for j in range(i+1, min(i+15,len(highs)))) if i+1 < len(highs) else zh+20
    sl = round(zl - (zh-zl)*0.5, 2)
    zonas_nuevas.append({'type':'LONG','zh':round(zh,2),'zl':round(zl,2),'sl':sl,'t1':round(t1,2),
        'impulso_high':round(max(highs[i:min(i+8,len(highs))]),2),'impulso_low':round(min(lows[max(0,i-3):i+1]),2),
        'zone_size':round(zh-zl,2),'idx':i,'touches':0,'created':vals[i]['datetime']})
    if len([z for z in zonas_nuevas if z['type']=='LONG']) >= 3: break

print(f"Zonas nuevas detectadas: {len(zonas_nuevas)}")

# ── PASO 5: MERGE INTELIGENTE ──────────────────────────────────────────────────
try:
    zones_actual, _ = gh_get('zones.json')
    zonas_existentes = zones_actual.get('zones', [])
    print(f"Zonas existentes en GitHub: {len(zonas_existentes)}")
except Exception as e:
    print(f"No se pudo leer zones.json existente: {e}")
    zonas_existentes = []

zonas_validas = []
for z in zonas_existentes:
    zh_z = float(z['zh']); zl_z = float(z['zl']); tipo = z['type']
    if tipo == 'SHORT' and precio > zh_z * 1.005:
        print(f"  INVALIDADA {tipo} {zl_z}–{zh_z}"); continue
    if tipo == 'LONG'  and precio < zl_z * 0.995:
        print(f"  INVALIDADA {tipo} {zl_z}–{zh_z}"); continue
    if tipo == 'SHORT' and zh_z < precio * 0.96:
        print(f"  MUY LEJOS {tipo} {zl_z}–{zh_z}"); continue
    if tipo == 'LONG'  and zl_z > precio * 1.04:
        print(f"  MUY LEJOS {tipo} {zl_z}–{zh_z}"); continue
    zonas_validas.append(z)
    print(f"  MANTIENE {tipo} {zl_z}–{zh_z}")

for zn in zonas_nuevas:
    dup = any(zn['type']==zv['type'] and abs(zn['zh']-float(zv['zh']))<5 for zv in zonas_validas)
    if not dup:
        zonas_validas.append(zn)
        print(f"  NUEVA {zn['type']} {zn['zl']}–{zn['zh']}")

print(f"ZONAS FINALES: {len(zonas_validas)}")

# ── PASO 6: CONSTRUIR zones.json ───────────────────────────────────────────────
ahora_iso = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f') + 'Z'
zones_data = {
    'updated': ahora_iso,
    'sesgo': sesgo_h1, 'sesgo_h4': sesgo_h4,
    'sesgo_semanal': sesgo_sem, 'sesgo_semanal_fuerza': sesgo_sem_fuerza,
    'zona_precio': zona_precio,
    'pdh': pdh, 'pdl': pdl,
    'asian_high': asian_high, 'asian_low': asian_low,
    'precio_actual': precio_actual,
    'macro_contexto': {
        'asian_high': asian_high, 'asian_low': asian_low,
        'sesgo_macro': sesgo_h1, 'sesgo_h4': sesgo_h4,
        'sesgo_semanal': sesgo_sem, 'sesgo_semanal_fuerza': sesgo_sem_fuerza,
        'pdh': pdh, 'pdl': pdl, 'zona_precio': zona_precio, 'updated': ahora_iso
    },
    'zones': zonas_validas
}
with open('/tmp/az_zones_updated.json', 'w') as f:
    json.dump(zones_data, f, separators=(',',':'))
print(f"zones.json listo: {len(zonas_validas)} zonas | sesgo={sesgo_h1} | H4={sesgo_h4}")

# ── PASO 7: GIT PUSH ───────────────────────────────────────────────────────────
repo_path = '/tmp/az_repo'
if os.path.exists(repo_path): shutil.rmtree(repo_path)
subprocess.run(['git','clone',f'https://{GH_TOKEN}@github.com/{GH_REPO}',repo_path],
    check=True, capture_output=True)
shutil.copy('/tmp/az_zones_updated.json', f'{repo_path}/zones.json')
os.chdir(repo_path)
subprocess.run(['git','config','user.email','system@xauusd.bot'], check=True)
subprocess.run(['git','config','user.name','AUTO-ZONAS v13.0'], check=True)
subprocess.run(['git','add','zones.json'], check=True)
ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
result = subprocess.run(['git','commit','-m',f'auto-zonas v13.0: merge inteligente | {ts}'],
    capture_output=True, text=True)
if 'nothing to commit' not in result.stdout and 'nothing to commit' not in result.stderr:
    push = subprocess.run(['git','push','origin','main'], capture_output=True, text=True)
    if push.returncode != 0:
        raise Exception(f"Git push falló: {push.stderr}")
    print(f"GIT PUSH OK — {ts}")
else:
    print("Sin cambios — zones.json ya estaba al día")

# ── PASO 8: VERIFICAR ──────────────────────────────────────────────────────────
import time; time.sleep(3)
verified, _ = gh_get('zones.json')
print(f"VERIFICADO: updated={verified['updated']} zonas={len(verified['zones'])} sesgo={verified['sesgo']} H4={verified.get('sesgo_h4','?')}")
for z in verified['zones']:
    print(f"  {z['type']}: {z['zl']}–{z['zh']}")
