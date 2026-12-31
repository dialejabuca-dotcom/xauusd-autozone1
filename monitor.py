#!/usr/bin/env python3
"""MONITOR XAUUSD v17.24 — ejecutado desde GitHub por scheduled tasks
   CAMBIO v17.24 (2026-12-17, pedido por Ale): 🪤 TRAMPA en prueba ($50), LONG y SHORT — ver trampa.py.
   Rango 8 h + falso rompimiento en un borde → LIMIT en el borde contrario (18% del rango, SL 27% fuera, T1 2R,
   válida 2 h). No cambia las señales existentes. Estado e historial en signal.json['trampa'].
   Backtest de este mismo código, 23-may→17-dic, spread 0.40: 170 trades, 38% gan, +0.08R/trade
   (LONG 89: −0.03R | SHORT 81: +0.20R; mitades +0.09 / +0.07). Ventaja pequeña: por eso va en prueba.
   CAMBIO v17.23 (2026-12-17): el sistema no veía rupturas falsas ni SHORT en lateral (17-dic 08:00 COL upthrust
   3697.67 sobre máximos iguales 3687–3690 → caída a 3666, +4.7R desde el 50% de la mecha). 4 arreglos:
   (1) "zona recorrida" (v17.12) descartaba zonas a las que el precio se ACERCABA (>10 p): ahora solo si el precio
       ya la tocó en las últimas ~12 h y se alejó >10. La SHORT 3698–3706 estuvo muerta de 21:00 a 07:45 COL.
   (2) MAPA DE LIQUIDEZ: techo/piso del rango M15 8 h con 3 toques → push 🧲 de referencia (ambas direcciones).
   (3) 🧹 BARRIDA PROFUNDA (en prueba, $50): vela M15 barre techo/piso del rango ≥15% de su altura, mecha ≥60%,
       cierra adentro → LIMIT en 50% de la mecha, SL mecha ±~1, T1 2R / T2 3R / T3 5R. NO depende del sesgo H1
       (upthrust/spring siempre van contra la pierna previa). Backtest 23-may→17-dic (20,000 M15): barridas
       cortas <15% 270 casos −0.21R/trade; ≥15%+mecha≥60% 19 casos 47%G a 3R, +0.89R/trade.
   (4) Lateral (v17.9) exigía barrida sobre la zona Y sesgo H1 a favor → un SHORT tras upthrust era imposible.
       Ahora una barrida profunda reciente del rango en la dirección del trade también habilita la zona.
   CAMBIO v17.22 (2026-12-17): (1) push del doble suelo/techo APAGADO (se calcula en silencio y queda en
   signal.json). Backtest 26 oct–17 dic, 136 rupturas: −0.08R/trade; 67 retests: −0.19R/trade; entradas al azar
   con la misma geometría: −0.02R → sin ventaja. Los +1.7R/+3.6R de 7–16 dic eran muestra chica.
   (2) CONTEXTO PROFESIONAL en cada ENTRAR (solo información, NO bloquea): rango M15 8h y tercio (Al Brooks:
   en rango 80% de rupturas fallan, comprar abajo/vender arriba), ⚠️LATERAL, vela M15 de señal (cierre a favor/
   en contra, mecha en contra = absorción), 🔄Spring/Upthrust Wyckoff (barrida del rango que cierra adentro).
   No bloquea porque en la simulación 30 nov–17 dic (60 trades ENTRAR, −0.05R/trade) ninguna regla dio una
   diferencia confiable (±0.3R por grupo). Se guarda en signal.json para medir con trades reales.
   CAMBIO v17.21 (2026-12-16): doble suelo/techo en 2 avisos — RUPTURA (entrada parcial, SL tras el extremo)
   y RETEST del cuello (entrada principal, SL a mitad de figura). Backtest retest: 7G/4P +3.6R/11.
   CAMBIO v17.20 (2026-12-16): 👀🧪 DOBLE SUELO/TECHO EN PRUEBA — push propio con entrada, SL y objetivo medido.
   CAMBIO v17.19 (2026-12-16): zonas flip → entrada en el borde cercano (SHORT=zl, LONG=zh), SL = borde lejano ±4.
   CAMBIO v17.18 (2026-12-16): muestra 🔄FLIP rN en el push cuando la zona viene de role reversal/breaker
   (zonas calculadas por zonas_calc.py en la Action auto-zonas).
   CAMBIO v17.17 (2026-12-16): dispatch de auto-zonas en CADA corrida = heartbeat (cada ejecucion real del
   monitor deja un run workflow_dispatch en GitHub) + zonas cada 30 min. Costo: 3 creditos clave GitHub/corrida.
   CAMBIO v17.16 (2026-12-16): (1) PDH/PDL/Asia se leen de macro_contexto (antes 0 → sin puntos ni niveles);
   (2) POTENCIAL: niveles reales de liquidez en la direccion del trade; push muestra 1:1, T2, T3 y potencial en R;
   🚀 si potencial >=5R y a favor de H4 (runner T3 valido). No cambia la decision de ENTRAR.
   CAMBIO v17.15 (2026-12-15): Make fuera del sistema — se quita la lectura de m5_signal.json (PASO 4);
   umbral de zonas viejas 90 -> 50 min (con corridas :02/:32 las zonas se renuevan ~cada hora).
   CAMBIO v17.14 (2026-12-15): antiguedad del CHoCH M5 = primera vela que rompio el swing (antes: la ultima que cerro
   mas alla, lo que hacia ver 'fresco' un CHoCH viejo); CHoCH en contra mas reciente invalida al anterior. Ventana entrada 12v.
   CAMBIO v17.13 (2026-12-15): lotes = $100 de riesgo (0.10 lotes por 10 de SL, min 0.01) + push muestra ~$;
   si zones.json tiene >90 min, dispara la GitHub Action auto-zonas (cron de GitHub no confiable).
   CAMBIO v17.12 (2026-12-10): (1) zona descartada si el precio ya paso >10 mas alla del borde lejano; (2) tope de riesgo 30 (20 si zona >35).
   Motivo: SHORT 3725.46 con SL 3826.56 (riesgo 101) desde zona 3760-3816 ya recorrida. Sin tope en el codigo.
   CAMBIO v17.11 (2026-12-10): gh_get lee por raw.githubusercontent.com (repo publico) sin token; fallback API si hay GH_TOKEN.
   Motivo: el clasificador del modo auto bloqueaba el comando con credenciales; ahora el comando solo necesita TD_KEY.
   CAMBIO v17.9 (2026-12-09): el filtro de lateralización v17.8 ya NO termina el script.
   En mercado lateral solo se evalúa una zona si hubo barrida de liquidez en ESA zona y el sesgo H1
   va en la misma dirección (sweep_reversal contra H1 NO exenta). Motivo: el 2026-12-09 el filtro
   v17.8 calló todo el día (rango H1 35-48) incluyendo la barrida de 3750 bajo la zona LONG.
   CAMBIO v17.10 (2026-12-09): el tipo de zona se lee de la clave 'type' de zones.json (la que escribe
   AUTO-ZONAS); antes solo leia 'tipo' (inexistente) y adivinaba por posicion del precio vs punto medio.
   (v17.7 = news_impact.json + ventanas HARD_BLOCK)
   CAMBIOS v17.7 (news_impact.json + ventana pre-evento):
   1. news_impact.json: nuevo archivo en GitHub con impacto esperado por categoría
   2. HARD_BLOCK ventana reducida a ±30 min (antes era ±120 min pre-evento)
   3. Aviso temprano: HARD_BLOCK entre 30-120 min → push ⏰ sin bloquear
   4. Contexto noticias en push: 📰NFP~250pips cuando evento en ±30 min
   5. red_hard muestra qué evento bloqueó: 🚫NFP(en 15min)
"""
import json, subprocess, base64, sys
import os
FIX={'1','6','7'}  # v17.25 activos: 1 CHoCH real + jerarquía M15 | 6 flip solo 1.er retest | 7 dirección por desplazamiento M15.
# Probados y descartados (replay 17 d): 2 judas estricto (-0.18R), 3 EQL barrido (-0.07R), 4 bloqueo upthrust (-0.06R), 5 H4 cerrado (-0.10R).
from datetime import datetime, timezone, timedelta

# ── CREDENCIALES ──────────────────────────────────────────────────
TD_KEY = os.environ.get("TD_KEY", "")
GH_TOKEN = os.environ.get("GH_TOKEN", "")
GH_REPO = os.environ.get("GH_REPO", "dialejabuca-dotcom/xauusd-autozone1")

def gh_get(path):
    # v17.11: lectura por URL publica raw (repo publico, sin token). Cache-buster evita CDN viejo.
    # Fallback: API con token si GH_TOKEN existe y raw falla.
    try:
        r = subprocess.run(['curl','-s','-f','--max-time','20',
            f'https://raw.githubusercontent.com/{GH_REPO}/main/{path}?t={int(datetime.now().timestamp())}'],
            capture_output=True, text=True)
        return json.loads(r.stdout), None
    except Exception:
        if not GH_TOKEN:
            raise
    r = subprocess.run(['curl','-s','-H',f'Authorization: token {GH_TOKEN}',
        f'https://api.github.com/repos/{GH_REPO}/contents/{path}'],
        capture_output=True, text=True)
    d = json.loads(r.stdout)
    return json.loads(base64.b64decode(d['content']).decode()), d['sha']

def gh_put(path, data, sha, msg):
    content = base64.b64encode(json.dumps(data, separators=(',',':')).encode()).decode()
    payload = json.dumps({"message":msg,"content":content,"sha":sha})
    r = subprocess.run(['curl','-s','-X','PUT','-H',f'Authorization: token {GH_TOKEN}',
        '-H','Content-Type: application/json','-d',payload,
        f'https://api.github.com/repos/{GH_REPO}/contents/{path}'],
        capture_output=True, text=True)
    return json.loads(r.stdout)

# ── PASO 1: HORA Y MERCADO ────────────────────────────────────────
now_utc = datetime.strptime(os.environ['SIM_AT'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) if os.environ.get('SIM_AT') else datetime.now(timezone.utc)   # v17.59: simulador
hour_utc = now_utc.hour + now_utc.minute/60
dow = now_utc.weekday()  # 0=lun 6=dom
import mercado as _mk
market_open = _mk.abierto(now_utc)   # v17.44: horario CME metales (ET) + festivos; antes no conocía los festivos

if not market_open:
    print("MERCADO CERRADO - silencio")
    sys.exit(0)

# ── PASO 2: PRECIO Y VELAS ────────────────────────────────────────
import time as _time

def _extra(interval):
    # v17.44: velas de más para cubrir hasta ~100 h de mercado cerrado (festivos) que luego se filtran
    _mn = {'1min': 1, '5min': 5, '15min': 15, '30min': 30, '1h': 60, '4h': 240}.get(interval, 0)
    return int(100 * 60 / _mn) if _mn else 5

def fetch_td(interval, outputsize, retries=3):
    """Fetch Twelve Data con reintentos en 429/error. v14.5"""
    for attempt in range(retries):
        subprocess.run(
            f'curl -s "https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval={interval}&outputsize={min(5000, outputsize + _extra(interval))}&timezone=UTC&apikey={TD_KEY}" > /tmp/td_{interval}.json',
            shell=True)
        d = json.loads(open(f'/tmp/td_{interval}.json').read())
        if 'values' in d:
            return _mk.filtrar(d['values'], interval)[:outputsize]   # v17.44: sin velas de mercado cerrado (se piden de más y se recorta)
        code = d.get('code', 0)
        msg = d.get('message', '')
        if code == 429 or 'limit' in msg.lower():
            wait = 8 * (attempt + 1)
            print(f"TD 429 ({interval}) intento {attempt+1}/{retries} — espera {wait}s")
            _time.sleep(wait)
        else:
            with open('/tmp/monitor_result.json', 'w') as f:
                json.dump({'push_needed': False, 'td_error': msg, 'td_code': code}, f)
            print(f"TD ERROR {code}: {msg}")
            sys.exit(1)
    with open('/tmp/monitor_result.json', 'w') as f:
        json.dump({'push_needed': False, 'td_error': f'429 rate limit tras {retries} intentos'}, f)
    print(f"TD 429 agotado en {interval} — salida silenciosa")
    sys.exit(0)

m5 = fetch_td('5min', 150)   # v17.20: 120 velas (10 h) para construir M15 del doble suelo/techo
# ── v17.54: 🌏 BARRIDA DEL MÍNIMO / MÁXIMO DE ASIA (aprobado por Ale 28-dic: "aplica los 3 puntos") ──
# Rango de Asia = velas M15 de 00:00–07:00 UTC (7 pm–2 am COL). Barrida = primera vela M15 cerrada entre 07:00 y 20:00 UTC que pasa el
# mínimo (máximo) por > $0.30 y CIERRA de vuelta adentro. Se calcula con todas las M5 ya descargadas (sin créditos extra de Twelve Data).
# Backtest limpio abr–dic: como confluencia de la ⚡ → LONG a favor 16 casos +0.31R vs sin 100 casos −0.34R vs en contra 13 casos −0.54R;
# SHORT a favor 15 casos +0.20R vs sin −0.04R vs en contra 11 casos −0.18R. Como entrada propia ver bloque 🌏 más abajo.
# (El patrón viejo 'asia_sweep' de oct, apagado, era otra definición: rango 00:30–04:00 UTC y TP en el otro extremo de Asia.)
asia_sw = {}
try:
    _a5 = sorted([x for x in _mk.filtrar(json.load(open('/tmp/td_5min.json'))['values'], '5min')
                  if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=5) <= now_utc],
                 key=lambda x: x['datetime'])
    _hoy = now_utc.strftime('%Y-%m-%d'); _a15 = {}
    for _x in _a5:
        if _x['datetime'][:10] != _hoy: continue
        _k = _x['datetime'][:14] + '%02d:00' % (int(_x['datetime'][14:16]) // 15 * 15)
        _a15.setdefault(_k, []).append(_x)
    _a15 = [dict(t=k, o=float(g[0]['open']), h=max(float(y['high']) for y in g), l=min(float(y['low']) for y in g), c=float(g[-1]['close']))
            for k, g in sorted(_a15.items()) if len(g) == 3]
    _asia = [b for b in _a15 if int(b['t'][11:13]) < 7]
    if len(_asia) >= 20:
        _alo = min(b['l'] for b in _asia); _ahi = max(b['h'] for b in _asia)
        for _lga, _lv in ((True, _alo), (False, _ahi)):
            for _q, _b5 in enumerate(_a15):
                if not (7 <= int(_b5['t'][11:13]) < 20): continue
                if (_b5['l'] < _lv - 0.3) if _lga else (_b5['h'] > _lv + 0.3):
                    if (_b5['c'] > _lv) if _lga else (_b5['c'] < _lv):
                        asia_sw['LONG' if _lga else 'SHORT'] = dict(t=_b5['t'], nivel=round(_lv, 2), extremo=round(_b5['l'] if _lga else _b5['h'], 2),
                                                                    cierre=round(_b5['c'], 2), ultima=(_q >= len(_a15) - 2))
                    break
    if asia_sw: print('v17.54 barrida de Asia:', asia_sw)
except Exception as _e_as:
    print('barrida de Asia: no disponible', _e_as)
h1 = fetch_td('1h', 30)

# v15.0: H4 — sesgo macro extra (1 fetch adicional)
h4_raw = fetch_td('4h', 10)
h4_raw = h4_raw[1:] if '5' in FIX else h4_raw
h4_closes = [float(v['close']) for v in h4_raw]
h4_highs  = [float(v['high'])  for v in h4_raw]
h4_lows   = [float(v['low'])   for v in h4_raw]

# Sesgo H4: comparar últimos 2 cierres H4 (simple y robusto)
sesgo_h4 = 'NEUTRO'
if len(h4_closes) >= 4:
    # HH/HL = alcista, LH/LL = bajista
    hh = h4_highs[0] > h4_highs[1] and h4_highs[1] > h4_highs[2]
    hl = h4_lows[0] > h4_lows[1] and h4_lows[1] > h4_lows[2]
    lh = h4_highs[0] < h4_highs[1] and h4_highs[1] < h4_highs[2]
    ll = h4_lows[0] < h4_lows[1] and h4_lows[1] < h4_lows[2]
    if (hh or hl) and not (lh or ll): sesgo_h4 = 'ALCISTA'
    elif (lh or ll) and not (hh or hl): sesgo_h4 = 'BAJISTA'
    else: sesgo_h4 = 'NEUTRO'

price_now = float(m5[0]['close'])
m5_opens=[float(v['open']) for v in m5]; m5_highs=[float(v['high']) for v in m5]
m5_lows=[float(v['low']) for v in m5]; m5_closes=[float(v['close']) for v in m5]
h1_opens=[float(v['open']) for v in h1]; h1_highs=[float(v['high']) for v in h1]
h1_lows=[float(v['low']) for v in h1]; h1_closes=[float(v['close']) for v in h1]

# ── PASO 3: ZONAS ─────────────────────────────────────────────────
zones, _ = gh_get('zones.json')
# v17.17: dispara auto-zonas en CADA corrida (heartbeat visible en GitHub Actions + zonas cada 30 min).
# antes v17.13/v17.15: solo si zones.json tenia >50 min, disparar la GitHub Action auto-zonas (su cron no corre confiable).
# Usa la zona actual en esta corrida; la siguiente corrida ya lee zonas frescas. Silencioso si falla.
try:
    _zu = datetime.fromisoformat(str(zones.get('updated','')).replace('Z','+00:00'))
    _zedad = (datetime.now(timezone.utc) - _zu).total_seconds()/60
    if GH_TOKEN:
        _r = subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','--max-time','15','-X','POST',
            '-H',f'Authorization: token {GH_TOKEN}','-H','Accept: application/vnd.github+json',
            '-H','Content-Type: application/json','-d','{"ref":"main"}',
            f'https://api.github.com/repos/{GH_REPO}/actions/workflows/auto-zonas.yml/dispatches'],
            capture_output=True, text=True)
        print(f"HEARTBEAT: zonas {_zedad:.0f} min -> dispatch auto-zonas: HTTP {_r.stdout}")
except Exception as _e:
    print(f"zonas edad: no se pudo evaluar ({_e})")
sesgo_semanal = zones.get('sesgo_semanal', 'AMBIGUO')

# v15.0: PDH/PDL y Asian range desde zones.json
# v17.16: la GitHub Action guarda estos niveles dentro de 'macro_contexto' (no en la raíz) → antes quedaban en 0
_mc = zones.get('macro_contexto', {}) or {}
pdh = float(zones.get('pdh') or _mc.get('pdh') or 0)
pdl = float(zones.get('pdl') or _mc.get('pdl') or 0)
asian_high = float(zones.get('asian_high') or _mc.get('asian_high') or 0)
asian_low  = float(zones.get('asian_low') or _mc.get('asian_low') or 0)

# v14.3: DETECTAR EQL, COMPRESIÓN Y JUDAS SWEEP EXTENDIDO
def detectar_eql(lows, ventana=24, tolerancia=5.0):
    """Detecta Equal Lows: acumulación de stops en un nivel"""
    if len(lows) < ventana: return False, 0, 0
    muestra = lows[:ventana]
    min_low = min(muestra)
    toques = sum(1 for l in muestra if abs(l - min_low) <= tolerancia)
    return toques >= 3, toques, min_low

def detectar_compresion(highs, lows, ventana=6, umbral_pips=6.0):
    """Detecta consolidación/acumulación institucional por rango decreciente"""
    if len(highs) < ventana: return False, 0
    rangos = [highs[i] - lows[i] for i in range(1, ventana+1)]
    rango_prom = sum(rangos) / len(rangos)
    return rango_prom <= umbral_pips, round(rango_prom, 1)

def detectar_judas_bajo_zona(lows, closes, zl, ventana=25):
    """Detecta si el precio barrió stops bajo la zona y revirtió"""
    if len(lows) < ventana: return False, 0
    min_low_reciente = min(lows[1:ventana])
    precio_actual = closes[0]
    fue_bajo = min_low_reciente < zl
    revirtio = precio_actual > zl * 0.9985
    return fue_bajo and revirtio, round(zl - min_low_reciente, 1) if fue_bajo else 0

eql_detectado, eql_toques, eql_nivel = detectar_eql(m5_lows)
# v17.0: EQL simétrico — detectar Equal Highs también (acumulación de stops arriba)
eqh_detectado, eqh_toques, eqh_nivel = detectar_eql([-h for h in m5_highs])
eqh_nivel = -eqh_nivel if eqh_detectado else 0

compresion_detectada, rango_prom_m5 = detectar_compresion(m5_highs, m5_lows)

# v17.0: ACUMULACIÓN POR TIEMPO — contar velas consecutivas con rango < 10 pips
def detectar_acumulacion(highs, lows, umbral_pips=10.0):
    """Mide cuántas velas consecutivas están en compresión — cuanto más larga, más cargada"""
    count = 0
    for i in range(1, len(highs)):
        if (highs[i] - lows[i]) <= umbral_pips:
            count += 1
        else:
            break  # solo velas CONSECUTIVAS desde la más reciente
    if count >= 24: return count, 'ACUM2h', 12
    elif count >= 12: return count, 'ACUM1h', 8
    else: return count, '', 0

acum_velas, acum_label, acum_pts = detectar_acumulacion(m5_highs, m5_lows)

# v17.0: zona_precio desde zones.json (PREMIUM / DISCOUNT / NEUTRO)
zona_precio = zones.get('zona_precio', 'NEUTRO')

# ── v17.23: RANGO M15 8h — MAPA DE LIQUIDEZ + BARRIDA PROFUNDA (ambas direcciones, sin sesgo) ──
def _m15_de_m5(m5v):
    # v17.36: solo M5 CERRADAS por hora real (antes se botaba siempre la primera: si Twelve Data aún no publicaba la vela nueva,
    # se perdía la última cerrada y la M15 quedaba incompleta → se usaba la vela de hace 15–30 min; 20-dic 20:30 COL usó la de 20:00)
    c=list(reversed([x for x in m5v if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=5) <= now_utc])); out=[]; i=0
    while i+2 < len(c):
        if int(c[i]['datetime'][14:16]) % 15 == 0:
            g=c[i:i+3]
            if all(int(x['datetime'][14:16]) == int(c[i]['datetime'][14:16])+5*k for k,x in enumerate(g)):
                out.append({'datetime':g[0]['datetime'],'open':float(g[0]['open']),'close':float(g[2]['close']),
                            'high':max(float(x['high']) for x in g),'low':min(float(x['low']) for x in g)})
                i+=3; continue
        i+=1
    return out
liq_alerta = None; barrida = None; barrida_reciente = {}
try:
    _b=_m15_de_m5(m5); _H=[x['high'] for x in _b]; _L=[x['low'] for x in _b]; _C=[x['close'] for x in _b]; _O=[x['open'] for x in _b]
    def _sweep(t):
        """barrida de la vela t contra el rango de las 32 velas previas: dict o None"""
        if t < 32: return None
        hi=max(_H[t-32:t]); lo=min(_L[t-32:t]); rg=hi-lo; p=_C[t]
        if rg < p*0.0022 or rg > p*0.011: return None
        r=(_H[t]-_L[t]) or 1e-9
        for short in (True, False):
            if short and _H[t] > hi+0.3 and _C[t] < hi:
                ext=_H[t]; body=max(_O[t],_C[t]); depth=_H[t]-hi; lvl=hi
            elif (not short) and _L[t] < lo-0.3 and _C[t] > lo:
                ext=_L[t]; body=min(_O[t],_C[t]); depth=lo-_L[t]; lvl=lo
            else: continue
            toques=sum(1 for q in range(t-32,t) if (_H[q]>=hi-rg*0.1 if short else _L[q]<=lo+rg*0.1))
            return dict(tipo='SHORT' if short else 'LONG', hi=hi, lo=lo, rg=rg, lvl=lvl, ext=ext, depth=depth,
                        dr=depth/rg, mecha=abs(ext-body)/r, toques=toques, ce=(ext+body)/2, t=_b[t]['datetime'], p=p)
        return None
    _last=len(_b)-1
    # barrida reciente (≤8 velas) profunda → habilita zonas en lateral (cambio 4)
    for _t in range(max(32,_last-7), _last+1):
        _s=_sweep(_t)
        if _s and _s['dr']>=0.15: barrida_reciente[_s['tipo']]=_s
    # barrida profunda en la ÚLTIMA vela cerrada → señal 🧹 (cambio 3)
    _s=_sweep(_last)
    if _s and _s['dr']>=0.15 and _s['mecha']>=0.6:
        _short=_s['tipo']=='SHORT'; _pad=_s['p']*0.00027
        _sl=_s['ext']+_pad if _short else _s['ext']-_pad; _R=abs(_sl-_s['ce'])
        if _R >= _s['p']*0.0004:
            # v17.33 ENTRADA MIXTA (Ale 22-dic): si la LIMIT 50% mecha queda a <= $5 del precio → A MERCADO con el mismo SL tras el extremo.
            # Backtest 47 barridas abr–dic: LIMIT 62% llenadas, +0.21R/señal a 2R; mixta 87% llenadas, +0.21R/señal a 2R (3R: +0.23 → +0.15).
            # 22-dic 08:30 COL: LIMIT 3571.53 no se llenó (mínimo 3575.64); a mercado 3581.11 llegó a 2R a las 09:46.
            _gap = abs(price_now - _s['ce']); _mkt = _gap <= 5.0
            _e = price_now if _mkt else _s['ce']; _R = abs(_sl - _e)
            _tg=lambda k: _e-k*_R if _short else _e+k*_R
            barrida=dict(_s, entrada=round(_e,2), sl=round(_sl,2), riesgo=round(_R,2),
                         t1=round(_tg(2),2), t2=round(_tg(3),2), t3=round(_tg(5),2),
                         lotes=max(0.01, round(50/(_R*100),2)), mercado=_mkt, limit_50=round(_s['ce'],2), gap=round(_gap,2))
    # mapa de liquidez: la última vela cerrada es el 3.er toque del techo/piso del rango (cambio 2)
    if _last >= 32:
        _w=range(_last-31,_last+1); hi=max(_H[q] for q in _w); lo=min(_L[q] for q in _w); rg=hi-lo; p=_C[_last]
        if p*0.0022 <= rg <= p*0.011:
            th=[q for q in _w if _H[q]>=hi-rg*0.1]; tl=[q for q in _w if _L[q]<=lo+rg*0.1]
            if len(th)==3 and th[-1]==_last and not (_s and _s['tipo']=='SHORT'):
                liq_alerta=dict(lado='techo',tipo='SHORT',zona=(round(hi-rg*0.1,2),round(hi,2)),toques=3,
                                gatillo=round(hi+rg*0.15,2),hi=hi,lo=lo,rg=rg)
            elif len(tl)==3 and tl[-1]==_last and not (_s and _s['tipo']=='LONG'):
                liq_alerta=dict(lado='piso',tipo='LONG',zona=(round(lo,2),round(lo+rg*0.1,2)),toques=3,
                                gatillo=round(lo-rg*0.15,2),hi=hi,lo=lo,rg=rg)
except Exception as _e:
    print('barrida/liquidez: no disponible', _e)

DIST_ZONA_MAX = 15.0   # v17.33
active_zones = []
for z in zones.get('zones', zones if isinstance(zones, list) else []):
    zh = float(z.get('zh', z.get('high', 0)))
    zl = float(z.get('zl', z.get('low', 0)))
    if zh == 0: continue
    # v17.33: distancia en DÓLARES de precio. Antes 1.5%/2% (= $54/$72 con oro en 3600): el 22-dic salió ⚡ SHORT 3684.64 con precio 3604 ($80)
    # y 👀 a $44 y $67. ⚡ ENTRAR 16→22 dic: entrada a <= $5 del precio 12/13 se llenaron; $5–10 6/10; $10–15 1/3; > $15 0/2.
    dist_usd = min(abs(price_now-zh), abs(price_now-zl))
    if zl <= price_now <= zh or dist_usd <= DIST_ZONA_MAX:
        z['zh'] = zh; z['zl'] = zl
        active_zones.append(z)

if not active_zones:
    print("Sin zonas activas — solo se evalúa barrida/liquidez del rango (v17.23)")

# ── PASO 4: (v17.15) eliminado — leía m5_signal.json de Make; Make fuera del sistema.
#    Además, si ese archivo tenía active=true reciente, el monitor salía (exit 2) sin señal.

# ── PASO 5: SESGO H1 ─────────────────────────────────────────────
def swing_highs_crono(highs, ventana=18):
    h = list(reversed(highs[:ventana])); sh = []
    for i in range(1, len(h)-1):
        if h[i]>h[i-1] and h[i]>h[i+1]: sh.append((i, h[i]))
    return list(reversed(sh))

def swing_lows_crono(lows, ventana=18):
    l = list(reversed(lows[:ventana])); sl = []
    for i in range(1, len(l)-1):
        if l[i]<l[i-1] and l[i]<l[i+1]: sl.append((i, l[i]))
    return list(reversed(sl))

sh1_global = swing_highs_crono(h1_highs, min(len(h1_closes),20))
sl1_global = swing_lows_crono(h1_lows, min(len(h1_closes),20))
sesgo_h1 = 'NEUTRO'
patron_mercado_h1 = 'NEUTRO'  # v17.5: patrón Wyckoff/Market Maker
if len(sh1_global)>=2 and len(sl1_global)>=2:
    lh = sh1_global[0][1] < sh1_global[1][1]   # Lower High = bajista
    hl = sl1_global[0][1] > sl1_global[1][1]   # Higher Low = alcista
    ll = sl1_global[0][1] < sl1_global[1][1]   # Lower Low = bajista
    hh = sh1_global[0][1] > sh1_global[1][1]   # Higher High = alcista
    # v17.5: LH+LL = Market Maker Sell Model (distribución bajista)
    #        HH+HL = Market Maker Buy Model (acumulación alcista)
    #        LH+HL o HH+LL = transición/NEUTRO
    if lh and ll:
        sesgo_h1 = 'BAJISTA'
        patron_mercado_h1 = 'SELL_MODEL'   # distribución — solo SHORT
    elif hh and hl:
        sesgo_h1 = 'ALCISTA'
        patron_mercado_h1 = 'BUY_MODEL'    # acumulación — solo LONG
    elif lh and not ll:
        sesgo_h1 = 'BAJISTA'               # LH solo — tendencia bajista iniciando
        patron_mercado_h1 = 'LH_ONLY'
    elif hl and not hh:
        sesgo_h1 = 'ALCISTA'               # HL solo — tendencia alcista iniciando
        patron_mercado_h1 = 'HL_ONLY'
    else:
        sesgo_h1 = 'NEUTRO'
        patron_mercado_h1 = 'NEUTRO'

# ── PASO 5B: PATRONES ────────────────────────────────────────────
def detectar_patrones(m5_opens,m5_highs,m5_lows,m5_closes,h1_highs,h1_lows,price_now,tipo_signal):
    patrones=[]
    def is_bull(i,o,c): return c[i]>o[i]
    def is_bear(i,o,c): return c[i]<o[i]
    def body(i,o,c): return abs(c[i]-o[i])
    def rng(i,h,l): return h[i]-l[i]
    def wick_up(i,h,o,c): return h[i]-max(o[i],c[i])
    def wick_dn(i,l,o,c): return min(o[i],c[i])-l[i]
    SIM=0.0025; n5=len(m5_closes); n1=len(h1_closes)
    sh1=swing_highs_crono(h1_highs,min(n1,20)); sl1=swing_lows_crono(h1_lows,min(n1,20))
    # A1 Doble Techo H1
    if len(sh1)>=2:
        v1,v2=sh1[0][1],sh1[1][1]; diff=abs(v1-v2)/max(v1,v2)
        if diff<SIM and v1<=v2 and price_now<v1*0.999:
            patrones.append({"n":"Doble Techo H1","t":"SHORT","f":"FUERTE","e":-15 if tipo_signal=="LONG" else +12})
    # A2 Doble Suelo H1
    if len(sl1)>=2:
        v1,v2=sl1[0][1],sl1[1][1]; diff=abs(v1-v2)/max(v1,v2)
        if diff<SIM and v1>=v2 and price_now>v1*1.001:
            patrones.append({"n":"Doble Suelo H1","t":"LONG","f":"FUERTE","e":+12 if tipo_signal=="LONG" else -15})
    # A3 Triple Techo H1
    if len(sh1)>=3:
        v1,v2,v3=sh1[0][1],sh1[1][1],sh1[2][1]; d12=abs(v1-v2)/max(v1,v2); d13=abs(v1-v3)/max(v1,v3)
        if d12<SIM and d13<SIM and price_now<min(v1,v2,v3)*0.999:
            patrones.append({"n":"Triple Techo H1","t":"SHORT","f":"MUY_FUERTE","e":-25 if tipo_signal=="LONG" else +20})
    # A4 Triple Suelo H1
    if len(sl1)>=3:
        v1,v2,v3=sl1[0][1],sl1[1][1],sl1[2][1]; d12=abs(v1-v2)/max(v1,v2); d13=abs(v1-v3)/max(v1,v3)
        if d12<SIM and d13<SIM and price_now>max(v1,v2,v3)*1.001:
            patrones.append({"n":"Triple Suelo H1","t":"LONG","f":"MUY_FUERTE","e":+20 if tipo_signal=="LONG" else -25})
    # B1 Martillo M5
    if n5>=1:
        i=1; bdy=body(i,m5_opens,m5_closes); rg=rng(i,m5_highs,m5_lows); wd=wick_dn(i,m5_lows,m5_opens,m5_closes); wu=wick_up(i,m5_highs,m5_opens,m5_closes)
        if rg>0 and wd>=2*bdy and wu<0.3*rg and bdy<0.4*rg:
            patrones.append({"n":"Martillo M5","t":"LONG","f":"FUERTE","e":+10 if tipo_signal=="LONG" else -8})
    # B2 Estrella Fugaz M5
    if n5>=1:
        i=1; bdy=body(i,m5_opens,m5_closes); rg=rng(i,m5_highs,m5_lows); wu=wick_up(i,m5_highs,m5_opens,m5_closes); wd=wick_dn(i,m5_lows,m5_opens,m5_closes)
        if rg>0 and wu>=2*bdy and wd<0.3*rg and bdy<0.4*rg:
            patrones.append({"n":"EstrelaFugaz M5","t":"SHORT","f":"FUERTE","e":-8 if tipo_signal=="LONG" else +10})
    # B3 Engulfing Alcista M5
    if n5>=2:
        if is_bear(2,m5_opens,m5_closes) and is_bull(1,m5_opens,m5_closes) and m5_closes[1]>m5_opens[2] and m5_opens[1]<m5_closes[2]:
            patrones.append({"n":"Engulfing Alc M5","t":"LONG","f":"FUERTE","e":+12 if tipo_signal=="LONG" else -10})
    # B4 Engulfing Bajista M5
    if n5>=2:
        if is_bull(2,m5_opens,m5_closes) and is_bear(1,m5_opens,m5_closes) and m5_opens[1]>m5_closes[2] and m5_closes[1]<m5_opens[2]:
            patrones.append({"n":"Engulfing Baj M5","t":"SHORT","f":"FUERTE","e":-10 if tipo_signal=="LONG" else +12})
    # C1 Hammer H1
    if n1>=1:
        i=1; bdy=body(i,h1_opens,h1_closes); rg=rng(i,h1_highs,h1_lows); wd=wick_dn(i,h1_lows,h1_opens,h1_closes)
        if rg>0 and wd>=2*bdy and bdy<0.4*rg:
            patrones.append({"n":"Hammer H1","t":"LONG","f":"FUERTE","e":+10 if tipo_signal=="LONG" else -8})
    # C2 Bearish Hammer H1
    if n1>=1:
        i=1; bdy=body(i,h1_opens,h1_closes); rg=rng(i,h1_highs,h1_lows); wu=wick_up(i,h1_highs,h1_opens,h1_closes)
        if rg>0 and wu>=2*bdy and bdy<0.4*rg:
            patrones.append({"n":"BearHammer H1","t":"SHORT","f":"FUERTE","e":-8 if tipo_signal=="LONG" else +10})
    # D1 FVG M5 (imbalance)
    if n5>=3:
        for i in range(1,min(n5-1,8)):
            if m5_lows[i-1]>m5_highs[i+1]: patrones.append({"n":"FVG Baj M5","t":"SHORT","f":"MODERADA","e":-5 if tipo_signal=="LONG" else +5})
            if m5_highs[i-1]<m5_lows[i+1]: patrones.append({"n":"FVG Alc M5","t":"LONG","f":"MODERADA","e":+5 if tipo_signal=="LONG" else -5})
    # E1 Momentum Alcista M5
    if n5>=5:
        bulls=sum(1 for i in range(1,6) if m5_closes[i]>m5_opens[i]); bears=sum(1 for i in range(1,6) if m5_closes[i]<m5_opens[i])
        if bulls>=4: patrones.append({"n":"Mom Alc M5","t":"LONG","f":"MODERADA","e":+8 if tipo_signal=="LONG" else -6})
        if bears>=4: patrones.append({"n":"Mom Baj M5","t":"SHORT","f":"MODERADA","e":-6 if tipo_signal=="LONG" else +8})
    # F1 AMD
    if n5>=10:
        rh=max(m5_highs[1:11]); rl=min(m5_lows[1:11]); rr=rh-rl
        if rr>10:
            ih=min(range(10), key=lambda i: abs(m5_highs[i]-rh)); il=min(range(10), key=lambda i: abs(m5_lows[i]-rl))
            if 2<ih<8 and m5_closes[0]<rh-0.5*rr: patrones.append({"n":"AMD Baj","t":"SHORT","f":"FUERTE","e":-10 if tipo_signal=="LONG" else +8})
            if 2<il<8 and m5_closes[0]>rl+0.5*rr: patrones.append({"n":"AMD Alc","t":"LONG","f":"FUERTE","e":+8 if tipo_signal=="LONG" else -10})
    nr50=round(price_now/50)*50; nr100=round(price_now/100)*100
    if abs(price_now-nr50)<3: patrones.append({"n":f"Niv${nr50}","t":"CLAVE","f":"MODERADA","e":0})
    if abs(price_now-nr100)<3: patrones.append({"n":f"Psic${nr100}","t":"CLAVE","f":"FUERTE","e":0})
    score_ajuste=max(-35,min(35,sum(p["e"] for p in patrones)))
    contra=[p for p in patrones if p["t"] not in (tipo_signal,"CUIDADO","CLAVE") and p["f"]=="MUY_FUERTE"]
    patron_bloquea=len(contra)>=2
    return patrones,score_ajuste,patron_bloquea

def fmt_pat(patrones):
    rel=[p for p in patrones if not (p["t"] in ("CLAVE","CUIDADO") and p["f"]=="MODERADA")]
    if not rel: return ""
    orden={"MUY_FUERTE":0,"FUERTE":1,"MODERADA":2}
    rel.sort(key=lambda x:orden.get(x["f"],3))
    return "⚡ "+"|".join(p["n"] for p in rel[:4])

# ── PASO 5C: FILTRO LATERALIZACIÓN ──────────────────────────────
# v17.8: Si el mercado está lateralizando, no hay dirección institucional real.
# Rango H1 últimas 8 velas < 50 pips = mercado en acumulación sin dirección → silencio.
# v17.51 (Ale 27-dic: "¿qué es mercado lateral? definamos eso"): antes era rango 8 h < $50 → activo el 54% de las horas (mediana del
# rango 8 h = $47.8) y bloqueó la ⚡ SHORT 3637.15 / SL 3645.15 (puntaje 163, habría hecho +4R) el 27-dic 20:00 COL.
# Ahora lateral = rango 8 h < $30 (el 10% más quieto) Y ningún cierre H1 de las últimas 8 rompió el rango de las 16 anteriores.
if len(h1_highs) >= 8:
    rango_h1_8v = max(h1_highs[:8]) - min(h1_lows[:8])
    _ruptura_h1 = False
    if len(h1_highs) >= 24:
        _ph, _pl = max(h1_highs[8:24]), min(h1_lows[8:24])
        _ruptura_h1 = any(c > _ph or c < _pl for c in h1_closes[:8])
    lateralizando = rango_h1_8v < 30.0 and not _ruptura_h1
else:
    rango_h1_8v = 0
    lateralizando = False

lateral_activo = lateralizando
if lateralizando:
    print(f"LATERALIZACIÓN: rango H1 8v = {rango_h1_8v:.1f} < 30 y sin ruptura H1 — solo pasa zona con barrida alineada")

# ── PASO 6: KILLZONE ─────────────────────────────────────────────
h=hour_utc
if 1<=h<3.5: kz_pts=10; kz_name="SGE/Asia"
elif 7<=h<10: kz_pts=20; kz_name="London"
elif 10<=h<12: kz_pts=10; kz_name="LondonExt"
elif 12<=h<15:
    kz_pts=20+(10 if 12.5<=h<14 else 0); kz_name="NY"
else: kz_pts=0; kz_name="ACUM"
en_killzone = kz_pts > 0

# ── PASO 7: JUDAS ────────────────────────────────────────────────
rec_max = max(m5_highs[1:20]); rec_min = min(m5_lows[1:20])
judas = (price_now > rec_max*1.001 and m5_closes[0] < m5_opens[0]) or \
        (price_now < rec_min*0.999 and m5_closes[0] > m5_opens[0])
# v17.1: judas_pts se calcula dentro del loop por zona (depende de H1 alineado)
# Aquí solo dejamos judas como bool para uso en push_message
judas_pts = 0  # se asigna dentro del loop

# ── PASO 8: CHoCH ────────────────────────────────────────────────
# v16.0: Cada run saca el MEJOR CHoCH posible con las velas que tiene.
# No espera — el próximo run en 15 min tendrá velas nuevas.
# Frescura gradual: ≤6v=FRESCO(+30) | ≤12v=CONFIRMADO(+20) | ≤24v=PRESENTE(+10)
# validar_estructura = bonus de calidad (+5), nunca requisito para detectar CHoCH.
CHOCH_VENTANA = 24  # 2h de historia M5 — cada run analiza todo lo que tiene

def validar_estructura(tipo, choch_idx):
    inicio=choch_idx; fin=min(choch_idx+8, len(m5_lows)-1)
    if tipo=='LONG':
        sl=[m5_lows[i] for i in range(inicio+1,fin) if i+1<len(m5_lows) and m5_lows[i]<m5_lows[i-1] and m5_lows[i]<m5_lows[i+1]]
        return (len(sl)>=2 and sl[0]>sl[1]), "HL" if (len(sl)>=2 and sl[0]>sl[1]) else "NO_HL"
    else:
        sh=[m5_highs[i] for i in range(inicio+1,fin) if i+1<len(m5_highs) and m5_highs[i]>m5_highs[i-1] and m5_highs[i]>m5_highs[i+1]]
        return (len(sh)>=2 and sh[0]<sh[1]), "LH" if (len(sh)>=2 and sh[0]<sh[1]) else "NO_LH"

# Buscar el CHoCH más reciente (mejor frescura) en la ventana completa
# v17.2 FIX: CHoCH real SMC — el cierre de una vela reciente rompe el swing relevante anterior.
# LONG: buscar swing high en las últimas 24v, luego verificar que el CIERRE de alguna
#        vela POSTERIOR (más reciente = índice menor) superó ese swing high.
# SHORT: buscar swing low en las últimas 24v, luego verificar que el CIERRE de alguna
#        vela posterior bajó de ese swing low.
# La "velas" reportada = distancia desde la vela que rompió (frescura del CHoCH).
choch_short=False; velas_s=99; estr_s=False
for i in range(2, min(len(m5_lows)-1, CHOCH_VENTANA+1)):
    if m5_lows[i]<m5_lows[i-1] and m5_lows[i]<m5_lows[i+1] and ('1' not in FIX or (i+2<len(m5_lows) and i-2>=0 and m5_lows[i]<m5_lows[i-2] and m5_lows[i]<m5_lows[i+2])):  # swing low en i
        for j in range(1, i):  # velas más recientes que el swing
            if m5_closes[j] < m5_lows[i] - (price_now*0.0003 if '1' in FIX else 0):  # cierre rompió el swing low
                choch_short=True; velas_s=max(velas_s if velas_s!=99 else 0, j); estr_s,_=validar_estructura('SHORT',i)
                # v17.14: NO break — seguir hasta la vela más vieja que rompió = momento real del CHoCH
    if choch_short: break

choch_long=False; velas_l=99; estr_l=False
for i in range(2, min(len(m5_highs)-1, CHOCH_VENTANA+1)):
    if m5_highs[i]>m5_highs[i-1] and m5_highs[i]>m5_highs[i+1] and ('1' not in FIX or (i+2<len(m5_highs) and i-2>=0 and m5_highs[i]>m5_highs[i-2] and m5_highs[i]>m5_highs[i+2])):  # swing high en i
        for j in range(1, i):  # velas más recientes que el swing
            if m5_closes[j] > m5_highs[i] + (price_now*0.0003 if '1' in FIX else 0):  # cierre rompió el swing high
                choch_long=True; velas_l=max(velas_l if velas_l!=99 else 0, j); estr_l,_=validar_estructura('LONG',i)
                # v17.14: NO break — seguir hasta la vela más vieja que rompió = momento real del CHoCH
    if choch_long: break

# FIX1b: jerarquía M15 — desplazamiento M15 reciente (≤8 velas) sin cierre posterior más allá de su apertura
desp_m15 = None; desp_info = None; desp_rebote = None
if '1' in FIX or '7' in FIX:
    try:
        _rgs=[_H[q]-_L[q] for q in range(len(_b))]
        for q in range(len(_b)-1, max(len(_b)-(17 if '7' in FIX else 9), 20), -1):
            avg=sum(_rgs[q-20:q])/20; r=_rgs[q]; body=abs(_C[q]-_O[q])
            if r>=1.5*avg and body>=0.6*r:
                d='SHORT' if _C[q]<_O[q] else 'LONG'
                anul = any((_C[k]>_O[q]) if d=='SHORT' else (_C[k]<_O[q]) for k in range(q+1,len(_b)))
                if not anul: desp_m15=d; desp_info=dict(tipo=d, t=_b[q]['datetime'], puntos=round(_C[q]-_O[q],1), apertura=round(_O[q],2))
                # v17.60 (aprobado por Ale 30-dic): un desplazamiento que va CONTRA un movimiento de >= $15 de las 4 h previas es un REBOTE,
                # no una dirección: no bloquea entradas, no anula CHoCH y no manda "🔁 cambio de dirección".
                # Backtest limpio abr–dic (dror.py, mayor movimiento de 4 h u 8 h): entradas contra un rebote 24 casos 50% a 2R +0.50R (+0.36/+0.62)
                # vs contra una dirección real 79 casos −0.01R. Caso: 30-dic 9:45 COL rebote +$21 tras caída de $50 bloqueó el 🔑 SHORT 10:15 (habría dado TP).
                if desp_info and q >= 17:
                    # el movimiento previo más grande entre las últimas 4 h y 8 h (si hay velas): así se ve la caída de $50 del 30-dic
                    _p4 = _C[q-1] - _C[q-17]; _p8 = (_C[q-1] - _C[q-33]) if q >= 33 else _p4
                    _prev4h = _p4 if abs(_p4) >= abs(_p8) else _p8
                    if (d == 'LONG' and _prev4h <= -15) or (d == 'SHORT' and _prev4h >= 15):
                        print(f"v17.60: desplazamiento {d} {_b[q]['datetime']} es un REBOTE (movimiento previo {_prev4h:+.1f}) → no cuenta como dirección")
                        desp_rebote = dict(desp_info, previo_4h=round(_prev4h, 2)); desp_m15 = None; desp_info = None
                break
    except Exception as _e: print('desp_m15', _e)
    if '1' in FIX and desp_m15=='SHORT' and choch_long: choch_long=False; print('FIX1b: CHoCH LONG M5 anulado por desplazamiento bajista M15')
    if '1' in FIX and desp_m15=='LONG' and choch_short: choch_short=False; print('FIX1b: CHoCH SHORT M5 anulado por desplazamiento alcista M15')
# v17.14: CHoCH en contra más reciente invalida al anterior (el último cambio de estructura manda)
choch_invalidado = ''
if choch_short and choch_long:
    if velas_l < velas_s:
        choch_short=False; choch_invalidado=f'SHORT({velas_s}v) invalidado por CHoCH LONG {velas_l}v'
    elif velas_s < velas_l:
        choch_long=False; choch_invalidado=f'LONG({velas_l}v) invalidado por CHoCH SHORT {velas_s}v'
if choch_invalidado: print('CHoCH:', choch_invalidado)

# Frescura gradual — siempre el mejor CHoCH disponible en este run
# choch_*_fresco = True → score +30 (velas ≤6)
# choch_*_confirmado = True → score +20 (velas ≤12)
# choch_*_presente = True → score +10 (velas ≤24)
choch_short_fresco    = choch_short and velas_s <= 6
choch_short_confirmado = choch_short and not choch_short_fresco and velas_s <= 12
choch_short_presente  = choch_short and not choch_short_fresco and not choch_short_confirmado

choch_long_fresco     = choch_long and velas_l <= 6
choch_long_confirmado  = choch_long and not choch_long_fresco and velas_l <= 12
choch_long_presente   = choch_long and not choch_long_fresco and not choch_long_confirmado

# ── PASO 9: RED FOLDER v17.7 ─────────────────────────────────────
try:
    cal, _ = gh_get('ff_calendar.json')
    eventos = cal.get('events', [])
except:
    eventos = []

# v17.7: leer news_impact.json para contexto de impacto esperado
try:
    ni_data, _ = gh_get('news_impact.json')
    ni_cats = ni_data.get('categories', {})
except:
    ni_cats = {}

HARD_BLOCK=['NFP','CPI','FOMC']
# v17.35 (22-dic): + PCE / ingreso personal, confianza del consumidor y solicitudes de desempleo (solo ⚠️, no bloquean).
# Porqué: el 22-dic el 🔺 SHORT 3589.03 tocó SL 09:44 COL en la subida previa a la confianza del consumidor (10:00 COL), que no estaba en el calendario.
WARNING_CATS=['PPI','GDP','ISM_MANUFACTURERO','ISM_SERVICIOS','JOLTS','ADP','RETAIL_SALES','PCE','INGRESO_PERSONAL','CONFIANZA_CONSUMIDOR','DESEMPLEO']
red_hard = False; warnings = []; aviso_temprano = []; news_ctx = []
red_hard_ev = None  # evento que causa el HARD_BLOCK
for ev in eventos:
    try:
        ev_dt = datetime.fromisoformat(f"{ev['date']}T{ev['time']}:00+00:00")
        diff_min = (ev_dt - now_utc).total_seconds()/60
        cat = ev.get('category','')
        # v17.7: ventanas por categoría desde news_impact.json (promedio profesional)
        # FOMC: 30 min pre + 90 min post | NFP/CPI: 15 min pre + 60 min post
        ni = ni_cats.get(cat, {})
        pre_min  = ni.get('pre_block_min', 15)   # default 15 min si no está definido
        post_min = ni.get('post_block_min', 60)  # default 60 min si no está definido
        if cat in HARD_BLOCK:
            # diff_min > 0 = evento en el futuro, diff_min < 0 = evento ya pasó
            if -post_min <= diff_min <= pre_min:
                red_hard = True
                if red_hard_ev is None:
                    mins_str = f"en {int(diff_min)}min" if diff_min > 0 else f"hace {int(-diff_min)}min"
                    red_hard_ev = f"{cat}({mins_str})"
            # aviso temprano: entre pre_min y 120 min antes del evento
            elif pre_min < diff_min <= 120:
                aviso_temprano.append(f"⏰{cat}en{int(diff_min)}min")
        elif cat in WARNING_CATS:
            if -120 <= diff_min <= 30:
                warnings.append(cat)
        # contexto de impacto para evento en ventana de bloqueo activa
        if cat in ni_cats and -post_min <= diff_min <= pre_min:
            pips_ref = ni.get('avg_pips_15min') or ni.get('avg_pips_30min') or ni.get('avg_pips_60min','?')
            if pips_ref:
                news_ctx.append(f"{cat}~{pips_ref}pips")
    except: pass
warn_msg = "⚠️ "+",".join(set(warnings)) if warnings else ""
aviso_msg = " ".join(aviso_temprano) if aviso_temprano else ""
# v17.7: mensaje de contexto de noticias para push
news_ctx_msg = " 📰"+"|".join(news_ctx) if news_ctx else ""

# ── PASO 10: SCORE Y DECISIÓN ────────────────────────────────────
best_signal = None
bloqueadas_log = []   # v17.50: entradas que una regla frenó (se miden y se reportan cada día)
best_score = -999

# v17.0: OVERLAP detector — precio dentro de zonas SHORT y LONG simultáneamente
tipos_en_precio = set()
for z in active_zones:
    zh = float(z.get('zh', 0)); zl = float(z.get('zl', 0))
    if zl <= price_now <= zh:
        tipos_en_precio.add(z.get('tipo', z.get('type', 'SHORT' if price_now > (zh+zl)/2 else 'LONG')))
overlap_activo = 'SHORT' in tipos_en_precio and 'LONG' in tipos_en_precio

for z in active_zones:
    zh = z['zh']; zl = z['zl']; zone_size = zh - zl
    if z.get('origen') == 'doble': continue   # v17.20: doble suelo/techo va por su propio camino (👀 en prueba)
    tipo = z.get('tipo', z.get('type', 'SHORT' if price_now > (zh+zl)/2 else 'LONG'))
    _flip_flag = f"🔄FLIP r{z.get('retests',0)}" if z.get('origen')=='flip' else ''  # v17.18 role reversal / breaker

    # v17.12: zona ya recorrida — el precio ya pasó >10 más allá del borde lejano: no es punto de entrada
    # v17.23: solo si el precio YA tocó la zona (últimas ~12 h de M5) y se alejó >10. Si se está acercando, sigue viva.
    _tocada = any(h >= zl for h in m5_highs[1:]) if tipo == 'SHORT' else any(l <= zh for l in m5_lows[1:])
    if _tocada and ((tipo == 'SHORT' and price_now < zl - 10) or (tipo == 'LONG' and price_now > zh + 10)):
        continue
    # v17.12: invalidación documentada en el skill (SHORT: precio > zh*1.005 | LONG: precio < zl*0.995)
    if (tipo == 'SHORT' and price_now > zh * 1.005) or (tipo == 'LONG' and price_now < zl * 0.995):
        continue

    # v17.0: Judas simétrico — SHORT también detecta barrida arriba de zona
    if tipo == 'LONG':
        judas_bajo_zona, pips_bajo = detectar_judas_bajo_zona(m5_lows, m5_closes, zl)
        if '2' in FIX and judas_bajo_zona:
            _m=min(range(1,25), key=lambda q: m5_lows[q])
            if not any(m5_lows[q] >= zl for q in range(_m+1, min(_m+13, len(m5_lows)))): judas_bajo_zona=False; pips_bajo=0
        judas_sobre_zona = False; pips_sobre = 0
    else:
        judas_bajo_zona = False; pips_bajo = 0
        # SHORT: precio fue arriba de zh y volvió = barrida de BSL (Buy Side Liquidity)
        max_high_reciente = max(m5_highs[1:25]) if len(m5_highs) >= 25 else max(m5_highs[1:])
        precio_actual_close = m5_closes[0]
        judas_sobre_zona = max_high_reciente > zh and precio_actual_close < zh * 1.0015
        if '2' in FIX and judas_sobre_zona:
            _m=max(range(1,25), key=lambda q: m5_highs[q])
            if not any(m5_highs[q] <= zh for q in range(_m+1, min(_m+13, len(m5_highs)))): judas_sobre_zona=False; pips_sobre=0
        pips_sobre = round(max_high_reciente - zh, 1) if judas_sobre_zona else 0

    patrones, score_pat, patron_bloquea = detectar_patrones(
        m5_opens, m5_highs, m5_lows, m5_closes, h1_highs, h1_lows, price_now, tipo)
    pat_line = fmt_pat(patrones)

    score = 0
    dist_pct = min(abs(price_now-zh)/zh, abs(price_now-zl)/zl)
    if zl<=price_now<=zh: score+=35
    elif dist_pct<=0.003: score+=20
    elif dist_pct<=0.015: score+=10
    elif dist_pct<=0.020 and eql_detectado: score+=8

    # Sesgo H1 + semanal
    if (tipo=='LONG' and sesgo_h1=='ALCISTA') or (tipo=='SHORT' and sesgo_h1=='BAJISTA'): score+=20
    if (tipo=='LONG' and sesgo_semanal=='ALCISTA') or (tipo=='SHORT' and sesgo_semanal=='BAJISTA'): score+=10

    # v15.0: H4 sesgo — +15 si alineado, -10 si contra
    h4_alineado = (tipo=='LONG' and sesgo_h4=='ALCISTA') or (tipo=='SHORT' and sesgo_h4=='BAJISTA')
    h4_contra   = (tipo=='LONG' and sesgo_h4=='BAJISTA') or (tipo=='SHORT' and sesgo_h4=='ALCISTA')
    if h4_alineado:   score += 15
    elif h4_contra:   score -= 10

    # v17.0: PREMIUM/DISCOUNT penalización — Move B aprendizaje
    # LONG en zona PREMIUM (precio arriba del 50% del rango diario) con H1 BAJISTA = zona de distribución
    # SHORT en zona DISCOUNT con H1 ALCISTA = zona de acumulación — ambos contra el flujo institucional
    premium_disc_pen = 0
    if tipo == 'LONG' and zona_precio == 'PREMIUM' and sesgo_h1 == 'BAJISTA':
        premium_disc_pen = -15
        score += premium_disc_pen
    elif tipo == 'SHORT' and zona_precio == 'DISCOUNT' and sesgo_h1 == 'ALCISTA':
        premium_disc_pen = -15
        score += premium_disc_pen

    # v17.0: OVERLAP — penalización cuando hay zonas contradictorias en el mismo precio
    overlap_pen = 0
    if overlap_activo:
        overlap_pen = -10
        score += overlap_pen

    # CHoCH scoring gradual — el MEJOR disponible en este run
    choch = choch_short_fresco if tipo=='SHORT' else choch_long_fresco
    choch_confirmado = choch_short_confirmado if tipo=='SHORT' else choch_long_confirmado
    choch_presente   = choch_short_presente   if tipo=='SHORT' else choch_long_presente
    velas = velas_s if tipo=='SHORT' else velas_l
    estr  = estr_s  if tipo=='SHORT' else estr_l
    if choch:            score += 30  # ≤6 velas: FRESCO — entrada limpia
    elif choch_confirmado: score += 20  # ≤12 velas: CONFIRMADO — estructura establecida
    elif choch_presente:   score += 10  # ≤24 velas: PRESENTE — señal débil, próximo run puede mejorar
    # Bonus estructura HL/LH validada (+5) — calidad, no requisito
    if (choch or choch_confirmado) and estr: score += 5

    # v17.1: Judas condicional por H1 — sweep válido solo si HTF alineado
    # Si H1 va contra la zona, el sweep puede ser continuación, no trampa
    if judas:
        h1_alineado_judas = (tipo=='LONG' and sesgo_h1=='ALCISTA') or (tipo=='SHORT' and sesgo_h1=='BAJISTA')
        if h1_alineado_judas:
            judas_pts = 20   # Judas confirmado: HTF + sweep = institucional
        else:
            judas_pts = 5    # Sweep existió pero H1 contra = débil, puede ser continuación
            # Se marca en flags para que Ale vea la advertencia
    else:
        judas_pts = 0
    score+=kz_pts; score+=judas_pts; score+=score_pat

    # v15.0: PDH/PDL confluencia — si zona está cerca de PDH (SHORT) o PDL (LONG)
    pdh_pts = 0; pdl_pts = 0
    if pdh > 0 and tipo == 'SHORT':
        dist_pdh = abs(zh - pdh) / pdh
        if dist_pdh <= 0.003:   pdh_pts = 15  # zona exactamente en PDH
        elif dist_pdh <= 0.008: pdh_pts = 10  # zona cerca de PDH
        if pdh_pts > 0: score += pdh_pts
    if pdl > 0 and tipo == 'LONG':
        dist_pdl = abs(zl - pdl) / pdl
        if dist_pdl <= 0.003:   pdl_pts = 15  # zona exactamente en PDL
        elif dist_pdl <= 0.008: pdl_pts = 10  # zona cerca de PDL
        if pdl_pts > 0: score += pdl_pts

    # v15.0: Asian range — ruptura de rango en KZ = confluencia institucional
    asian_pts = 0
    asian_break_msg = ""
    if asian_high > 0 and asian_low > 0:
        # LONG: precio fue a asian_low, ahora recupera → Judas de sesión Asia completado
        if tipo == 'LONG' and price_now < asian_high and price_now > asian_low * 0.998:
            if min(m5_lows[1:10]) < asian_low:  # tocó abajo del rango asiático
                asian_pts = 12
                asian_break_msg = "🌙AsiaBreak"
        # SHORT: precio fue a asian_high, ahora rechaza → Judas de sesión Asia completado
        if tipo == 'SHORT' and price_now > asian_low and price_now < asian_high * 1.002:
            if max(m5_highs[1:10]) > asian_high:
                asian_pts = 12
                asian_break_msg = "🌙AsiaBreak"
        # London KZ rompiendo por encima de asian_high en LONG = breakout de sesión = +8
        if tipo == 'LONG' and en_killzone and kz_name in ('London','NY') and price_now > asian_high:
            asian_pts = max(asian_pts, 8)
            asian_break_msg = "🌙AsiaHigh"
        # London KZ rompiendo por debajo de asian_low en SHORT
        if tipo == 'SHORT' and en_killzone and kz_name in ('London','NY') and price_now < asian_low:
            asian_pts = max(asian_pts, 8)
            asian_break_msg = "🌙AsiaLow"
    # v17.54: el bonus viejo de Asia (v15, +12/+8, nunca medido) se reemplaza por la barrida de Asia medida: +15 a favor / −15 en contra
    asian_pts = 0; asian_break_msg = ""
    _opu_a = 'SHORT' if tipo == 'LONG' else 'LONG'
    if asia_sw.get(tipo):
        asian_pts = 15; asian_break_msg = f"🌏Asia{'Low' if tipo=='LONG' else 'High'}barrida✅"
    elif asia_sw.get(_opu_a):
        asian_pts = -15; asian_break_msg = "🌏Asia⚠️contra"
    score += asian_pts

    # v14.3+v17.0: BONUS EQL/EQH + Compresión + Judas Sweep + Acumulación por tiempo
    eql_bonus = 0
    eql_flags = []
    if _flip_flag: eql_flags.append(_flip_flag)
    # EQL (Equal Lows) → LONG setup | EQH (Equal Highs) → SHORT setup — simétrico
    if '3' in FIX:
        if eql_detectado and tipo == 'LONG':
            if min(m5_lows[1:7]) < eql_nivel - 0.3 and price_now > eql_nivel: eql_bonus += 15; eql_flags.append(f"EQL×{eql_toques}barrido")
            elif zl-5 <= eql_nivel <= zh+3: score -= 15; eql_flags.append("⚠️EQL sin barrer en la entrada")
        if eqh_detectado and tipo == 'SHORT':
            if max(m5_highs[1:7]) > eqh_nivel + 0.3 and price_now < eqh_nivel: eql_bonus += 15; eql_flags.append(f"EQH×{eqh_toques}barrido")
            elif zl-3 <= eqh_nivel <= zh+5: score -= 15; eql_flags.append("⚠️EQH sin barrer en la entrada")
    else:
        if eql_detectado and tipo == 'LONG':
            eql_bonus += 15
            eql_flags.append(f"EQL×{eql_toques}")
        if eqh_detectado and tipo == 'SHORT':
            eql_bonus += 15
            eql_flags.append(f"EQH×{eqh_toques}")
    if compresion_detectada:
        eql_bonus += 10
        eql_flags.append(f"COMP{rango_prom_m5}p")
    # Judas LONG: barrida bajo zona y recuperó
    if judas_bajo_zona and tipo == 'LONG':
        eql_bonus += 10
        eql_flags.append(f"JudasBajo{pips_bajo:.0f}p")
    # Judas SHORT (simétrico v17.0): barrida sobre zona y rechazó
    if judas_sobre_zona and tipo == 'SHORT':
        eql_bonus += 10
        eql_flags.append(f"JudasSobre{pips_sobre:.0f}p")
    # v17.0: Acumulación por tiempo — Move C aprendizaje
    # Aplica LONG (acumulación debajo) y SHORT (distribución arriba)
    if acum_label:
        eql_bonus += acum_pts
        eql_flags.append(f"⏱{acum_label}")
    if asian_break_msg:
        eql_flags.append(asian_break_msg)
    if pdh_pts > 0:
        eql_flags.append(f"PDH{pdh:.0f}")
    if pdl_pts > 0:
        eql_flags.append(f"PDL{pdl:.0f}")
    if overlap_activo:
        eql_flags.append("🔀OVERLAP")
    eql_bonus = min(eql_bonus, 35)  # cap levemente más alto por nuevos bonuses
    score += eql_bonus

    # Thresholds por jerarquía semanal (v14.2+) + H4 (v15.0)
    contra_semanal = (sesgo_semanal != 'AMBIGUO') and (
        (tipo=='LONG'  and sesgo_semanal=='BAJISTA') or
        (tipo=='SHORT' and sesgo_semanal=='ALCISTA')
    )
    h1_alineado_zona = (tipo=='LONG' and sesgo_h1=='ALCISTA') or (tipo=='SHORT' and sesgo_h1=='BAJISTA')
    # v17.4: H1 contra la zona = SKIP directo — el sistema se mueve con el mercado.
    # H1 BAJISTA → solo SHORT. H1 ALCISTA → solo LONG. H1 NEUTRO → evalúa ambos.
    h1_contra_zona = (tipo=='LONG' and sesgo_h1=='BAJISTA') or (tipo=='SHORT' and sesgo_h1=='ALCISTA')
    # v17.6: EXCEPCIÓN SWEEP REVERSAL — si el mercado ya mostró sweep + CHoCH,
    # ignorar h1_contra_zona. El sweep ES el cambio de estructura aunque H1 no lo refleje aún.
    # Trader profesional: sweep confirmado + CHoCH M5 = setup de máxima probabilidad en dirección contraria al H1.
    # choch = fresco ≤6v, choch_confirmado = ≤12v — ambos valen para sweep reversal
    sweep_reversal = (
        (tipo=='LONG'  and judas_bajo_zona  and (choch or choch_confirmado)) or
        (tipo=='SHORT' and judas_sobre_zona and (choch or choch_confirmado))
    )
    if h1_contra_zona and not sweep_reversal:
        continue  # saltar esta zona — no va con la estructura actual del mercado
    # v17.9: EXENCIÓN LATERALIZACIÓN — en mercado lateral solo se evalúa una zona si hubo
    # barrida de liquidez en ESA zona y el sesgo H1 va en la misma dirección de la entrada.
    if lateral_activo:
        _sweep_alineado = (tipo=='LONG' and judas_bajo_zona and sesgo_h1=='ALCISTA') or \
                          (tipo=='SHORT' and judas_sobre_zona and sesgo_h1=='BAJISTA')
        # v17.23: barrida profunda reciente del RANGO en la dirección del trade también vale (sin exigir H1)
        if not _sweep_alineado and tipo in barrida_reciente:
            _sweep_alineado = True
        if not _sweep_alineado:
            # v17.40 (Ale 24-dic): retest de zona FLIP descartado por lateral → SOLO REGISTRO (medir en vivo).
            # Caso: 23-dic 20:00–20:30 COL LONG flip 3603–3607.55 tocado (doble piso 3605.07/3605.63) → +3R sin aviso.
            # Backtest jun–dic: flip LONG 87 casos −0.17R (lateral −0.16 / no lateral −0.18); SHORT 71 casos +0.18R.
            try:
                if z.get('origen') == 'flip':
                    _tq = any(m5_lows[q] <= zh for q in range(1, 4)) if tipo == 'LONG' else any(m5_highs[q] >= zl for q in range(1, 4))
                    if _tq:
                        _e = zh if tipo == 'LONG' else zl; _sl = zl - 4 if tipo == 'LONG' else zh + 4; _R = abs(_e - _sl); _sg = 1 if tipo == 'LONG' else -1
                        if 2 <= _R <= 30:
                            niveles_log.append(dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='flip_lateral', tipo=tipo,
                                entrada=round(_e, 2), sl=round(_sl, 2), tp=round(_e + _sg*2*_R, 2), tp3r=round(_e + _sg*3*_R, 2),
                                limit=True, validez_min=240, riesgo_usd=50, riesgo=round(_R, 2), push=False,
                                vela=f"flip|{tipo}|{zl:.2f}|{zh:.2f}", rango_h1_8v=round(rango_h1_8v, 1), retests=z.get('retests')))
            except Exception as _e_fl:
                print('flip_lateral: no disponible', _e_fl)
            continue
        eql_flags.append(f"↔LATERAL({rango_h1_8v:.0f}p)+SWEEP")
    # Si sweep_reversal activo, sube threshold — es señal de alta probabilidad pero requiere más confirmación
    if h1_contra_zona and sweep_reversal:
        score_entrar_min_sweep_bonus = 10  # se aplica abajo
    if sesgo_semanal == 'AMBIGUO':
        score_entrar_min = 80
    elif contra_semanal and not h1_alineado_zona:
        score_entrar_min = 85
    elif contra_semanal:
        score_entrar_min = 75
    else:
        score_entrar_min = 65
    # v15.0: H4 contra semanal sube threshold +5 (lee mejor el contexto)
    if h4_contra and not contra_semanal:
        score_entrar_min += 5
    # v17.0: OVERLAP sube threshold — zonas contradictorias = menor confianza
    if overlap_activo:
        score_entrar_min += 10
    # v17.6: Sweep reversal contra H1 — requiere +10 extra (alta prob pero H1 aún no confirmó)
    if h1_contra_zona and sweep_reversal:
        score_entrar_min += 10

    # Entrada y SL — precio actual como entrada cuando ya está en movimiento
    if zone_size<=15: entrada=zh if tipo=='SHORT' else zl; sl_calc=zh+8 if tipo=='SHORT' else zl-8
    elif zone_size<=35:
        ote=zh-0.705*zone_size if tipo=='SHORT' else zl+0.295*zone_size
        # v16.0: si precio ya pasó el OTE, entrar al precio actual (no esperar retest)
        entrada = min(price_now, ote) if tipo=='SHORT' else max(price_now, ote)
        sl_calc=zh+8 if tipo=='SHORT' else zl-8
    else:
        entrada=price_now; sl_calc=zh+10 if tipo=='SHORT' else zl-10
    # v17.19: zonas FLIP (role reversal/breaker): el precio rechaza desde el borde CERCANO (el lado roto),
    # no desde el lejano. Entrada en el borde cercano, SL fuera de la zona (+4).
    # Replay 16-dic: entrada en zh (3667.30) no se llenaba a las 6:30/7:15 COL (máximos 3665.0/3663.4).
    if z.get('origen') == 'flip':
        if tipo == 'SHORT': entrada = zl; sl_calc = zh + 4
        else:               entrada = zh; sl_calc = zl - 4
    if abs(entrada - price_now) > DIST_ZONA_MAX:      # v17.33: la entrada tampoco puede quedar a más de $15 del precio
        continue
    riesgo=abs(entrada-sl_calc)
    # v17.12: tope de riesgo (skill: SL max $30; zona MUY AMPLIA >35 max $20). Sin tope = no hay señal.
    _riesgo_max = 20 if zone_size > 35 else 30
    if riesgo > _riesgo_max:
        continue
    # v17.3 FIX: T1 = 1:2 (dos veces el riesgo) — estándar SMC/ICT para zonas AMPLIA y MUY_AMPLIA
    # T1 anterior siempre daba 1:1 porque era entrada±riesgo → RR=1.0 siempre → nunca entraba
    t1=entrada-2*riesgo if tipo=='SHORT' else entrada+2*riesgo
    rr=abs(t1-entrada)/max(riesgo,0.01)
    # v16.0: RR mínimo reducido a 1.5 — no perder el trade por cálculo de entrada
    # Si hay EQL+compresión (setup institucional confirmado) RR mínimo = 1.3
    rr_min = 1.3 if (eql_detectado and compresion_detectada) else 1.5
    rr_ok=rr>=rr_min
    # v17.13: riesgo $100 por trade (cuenta FTMO 100K). XAUUSD: 1 lote = $100 por $1 de precio.
    # 0.10 lotes con SL de 10 = $100. Lote minimo 0.01.
    lotes=max(0.01, round(100/max(riesgo*100,0.01),2))
    riesgo_usd=round(lotes*riesgo*100)
    # v17.16: POTENCIAL — niveles de liquidez reales en la dirección del trade (H1/H4/PDH-PDL/Asia/zonas opuestas)
    _niv = []
    if tipo=='SHORT':
        _niv = [x for x in [pdl, asian_low, min(h4_lows) if h4_lows else 0, min(h1_lows) if h1_lows else 0]
                + [float(zz['zh']) for zz in zones.get('zones',[]) if zz.get('type')=='LONG'] if 0 < x < entrada]
        _niv = sorted(set(round(x,2) for x in _niv), reverse=True)   # del más cercano al más lejano
    else:
        _niv = [x for x in [pdh, asian_high, max(h4_highs) if h4_highs else 0, max(h1_highs) if h1_highs else 0]
                + [float(zz['zl']) for zz in zones.get('zones',[]) if zz.get('type')=='SHORT'] if x > entrada]
        _niv = sorted(set(round(x,2) for x in _niv))
    t_1a1 = entrada - riesgo if tipo=='SHORT' else entrada + riesgo
    _r = lambda x: abs(x-entrada)/max(riesgo,0.01)
    t2_nivel = next((x for x in _niv if _r(x) >= 2), None)
    t3_nivel = _niv[-1] if _niv and _r(_niv[-1]) >= 2 else None
    potencial_r = round(_r(t3_nivel),1) if t3_nivel else round(rr,1)
    alto_potencial = potencial_r >= 5 and h4_alineado

    # Threshold sin CHoCH — EQL+compresión SON la confirmación institucional
    # No necesitan CHoCH encima si el setup ya está completo
    if sesgo_semanal == 'AMBIGUO':
        score_entrar_sin_choch = 90
    elif contra_semanal and not h1_alineado_zona:
        score_entrar_sin_choch = 95
    elif contra_semanal:
        score_entrar_sin_choch = 85
    elif eql_detectado and compresion_detectada:
        # EQL + compresión = confirmación institucional — threshold sin CHoCH más bajo
        score_entrar_sin_choch = 65
    else:
        score_entrar_sin_choch = 75

    # ENTRAR: CHoCH fresco o confirmado (≤12v) cuenta como CHoCH válido para entrada
    # CHoCH presente (≤24v) solo cuenta si score es muy alto (sin_choch_min)
    choch_valido_entrada = choch or choch_confirmado
    puede_entrar = score>=score_entrar_min and rr_ok and not red_hard and not patron_bloquea and (choch_valido_entrada or score>=score_entrar_sin_choch)
    _bloqueo = None   # v17.50: qué regla frenó una ⚡ que ya cumplía puntaje, RR y CHoCH/puntaje
    # v17.28: en LATERAL no se entra sin CHoCH (replay: lateral 38% a 1:1 vs 79% fuera de lateral)
    if puede_entrar and lateral_activo and not choch_valido_entrada:
        puede_entrar = False; _bloqueo = 'sin CHoCH en lateral'; print('v17.28: ENTRAR sin CHoCH en lateral → no')
    if '4' in FIX and puede_entrar:
        try:
            for q in range(len(_b)-8, len(_b)):
                ph=max(_H[q-24:q]); pl=min(_L[q-24:q])
                if tipo=='LONG' and _H[q]>ph and _C[q]<ph and not any(_C[k]>_H[q] for k in range(q+1,len(_b))): puede_entrar=False
                if tipo=='SHORT' and _L[q]<pl and _C[q]>pl and not any(_C[k]<_L[q] for k in range(q+1,len(_b))): puede_entrar=False
            if not puede_entrar: _bloqueo = 'upthrust/spring en contra'; print('FIX4: ENTRAR bloqueado por upthrust/spring en contra')
        except Exception as _e: print('fix4',_e)
    if '7' in FIX and puede_entrar and desp_m15 and desp_m15 != tipo:
        puede_entrar=False; _bloqueo = 'desplazamiento 15m en contra'; print('FIX7: ENTRAR bloqueado — último desplazamiento M15 en contra')
    if '6' in FIX and puede_entrar and z.get('origen')=='flip' and z.get('retests',0)>=1:
        puede_entrar=False; _bloqueo = 'flip con retest previo'; print('FIX6: flip con retest previo → solo ZONA')

    if score > best_score:
        best_score = score
        best_signal = {
            'tipo':tipo,'zh':zh,'zl':zl,'zone_size':zone_size,
            'score':score,'score_entrar_min':score_entrar_min,
            'entrada':entrada,'sl_calc':sl_calc,'riesgo':riesgo,
            't1':t1,'rr':rr,'rr_ok':rr_ok,'lotes':lotes,'riesgo_usd':riesgo_usd,'t_1a1':t_1a1,'t2_nivel':t2_nivel,'t3_nivel':t3_nivel,'potencial_r':potencial_r,'alto_potencial':alto_potencial,'niveles_liq':_niv[:6],
            'choch':choch,'choch_confirmado':choch_confirmado,'choch_presente':choch_presente,
            'choch_valido_entrada':choch_valido_entrada,'velas':velas,'estr':estr,
            'pat_line':pat_line,'puede_entrar':puede_entrar,'bloqueo':_bloqueo,
            'patron_bloquea':patron_bloquea,
            'score_entrar_sin_choch':score_entrar_sin_choch,
            'contra_semanal':contra_semanal,'h1_alineado_zona':h1_alineado_zona,
            # v14.3
            'eql_detectado':eql_detectado,'eql_toques':eql_toques,'eql_nivel':eql_nivel,
            'compresion_detectada':compresion_detectada,'rango_prom_m5':rango_prom_m5,
            'judas_bajo_zona':judas_bajo_zona,'eql_flags':eql_flags,'eql_bonus':eql_bonus,
            # v15.0
            'sesgo_h4':sesgo_h4,'h4_alineado':h4_alineado,'h4_contra':h4_contra,
            'pdh':pdh,'pdl':pdl,'pdh_pts':pdh_pts,'pdl_pts':pdl_pts,
            'asian_high':asian_high,'asian_low':asian_low,'asian_pts':asian_pts,'asian_break_msg':asian_break_msg,
            # v17.0
            'premium_disc_pen':premium_disc_pen,'overlap_pen':overlap_pen,'overlap_activo':overlap_activo,
            'acum_label':acum_label,'acum_velas':acum_velas,
            'eqh_detectado':eqh_detectado,'eqh_toques':eqh_toques,'eqh_nivel':eqh_nivel,
            'judas_sobre_zona':judas_sobre_zona,'pips_sobre':pips_sobre,'zona_precio':zona_precio,
            # v17.6
            'sweep_reversal':sweep_reversal,'h1_contra_zona':h1_contra_zona
        }

def _linea_potencial(s):
    # v17.16: 1:1 | T2 nivel real | T3 runner (solo a favor de H4) | potencial en R
    t2 = f"{s['t2_nivel']:.2f}" if s.get('t2_nivel') else "-"
    t3 = f"{s['t3_nivel']:.2f}" if s.get('t3_nivel') else "-"
    if s.get('alto_potencial'):
        tag = f"🚀 Potencial {s['potencial_r']}R — runner T3 válido (a favor H4)"
    elif s.get('h4_alineado'):
        tag = f"Potencial {s['potencial_r']}R"
    else:
        tag = f"Potencial {s['potencial_r']}R — contra H4: solo T1/T2, sin runner"
    return f"1:1 {s['t_1a1']:.2f} | T2 {t2} | T3 {t3}\n{tag}"

# v17.22: CONTEXTO PROFESIONAL (Brooks rango/tercios, aceptación por cierre y mecha, Wyckoff spring/upthrust)
def _m15_cerradas(m5v):
    # v17.36: solo M5 CERRADAS por hora real (antes se botaba siempre la primera: si Twelve Data aún no publicaba la vela nueva,
    # se perdía la última cerrada y la M15 quedaba incompleta → se usaba la vela de hace 15–30 min; 20-dic 20:30 COL usó la de 20:00)
    c=list(reversed([x for x in m5v if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=5) <= now_utc])); out=[]; i=0
    while i+2 < len(c):
        if int(c[i]['datetime'][14:16]) % 15 == 0:
            g=c[i:i+3]
            if all(int(x['datetime'][14:16]) == int(c[i]['datetime'][14:16])+5*k for k,x in enumerate(g)):
                out.append({'datetime':g[0]['datetime'],'open':float(g[0]['open']),'close':float(g[2]['close']),
                            'high':max(float(x['high']) for x in g),'low':min(float(x['low']) for x in g)})
                i+=3; continue
        i+=1
    return out
def contexto_pro(tipo, entrada):
    try:
        b=_m15_cerradas(m5)
        if len(b) < 33: return None
        Hh=[x['high'] for x in b]; Ll=[x['low'] for x in b]; Cc=[x['close'] for x in b]; Oo=[x['open'] for x in b]
        hi=max(Hh[-32:]); lo=min(Ll[-32:]); rg=hi-lo
        pos=(entrada-lo)/rg if rg else 0.5
        tercio='ALTO' if pos>=2/3 else 'BAJO' if pos<=1/3 else 'MEDIO'
        lg = tipo=='LONG'
        h,l,c,o=Hh[-1],Ll[-1],Cc[-1],Oo[-1]; r=(h-l) or 1e-9
        cierre_favor = ((c-l)/r if lg else (h-c)/r) >= 0.5
        mecha_contra = (h-max(c,o))/r if lg else (min(c,o)-l)/r
        wy=None
        for q in range(len(b)-8, len(b)):
            ph=max(Hh[q-24:q]); pl=min(Ll[q-24:q])
            if Ll[q]<pl and Cc[q]>pl: wy='Spring'
            if Hh[q]>ph and Cc[q]<ph: wy='Upthrust'
        mal_ubicado = (lg and tercio=='ALTO') or ((not lg) and tercio=='BAJO')
        linea = (f"📊 Rango 8h {lo:.0f}–{hi:.0f} ({rg:.0f}p) | tercio {tercio}"
                 + (" ⚠️LATERAL" if lateral_activo else "")
                 + (" ⚠️compra en techo" if (lg and tercio=='ALTO' and lateral_activo) else "")
                 + (" ⚠️venta en piso" if ((not lg) and tercio=='BAJO' and lateral_activo) else "")
                 + f"\nVela 15m: cierre {'a favor ✅' if cierre_favor else 'en contra ⚠️'} | mecha en contra {mecha_contra*100:.0f}%"
                 + (" ⚠️" if mecha_contra>=0.5 else "")
                 + ((f" | 🔄{wy} ✅" if (wy=='Spring')==lg else f" | 🔄{wy} ⚠️contra") if wy else ""))
        return dict(linea=linea, rango_hi=round(hi,2), rango_lo=round(lo,2), tercio=tercio, pos=round(pos,2),
                    cierre_favor=cierre_favor, mecha_contra=round(mecha_contra,2), wyckoff=wy,
                    lateral=bool(lateral_activo), mal_ubicado=mal_ubicado)
    except Exception as _e:
        print('contexto_pro: no disponible', _e); return None
ctx_pro = None

# ── PASO 11: OUTPUT PARA EL TRIGGER ──────────────────────────────
push_needed = False
push_title = ""
push_message = ""

hora_col = (now_utc - timedelta(hours=5)).strftime("%H:%M")

if best_signal:
    s = best_signal
    t = s['tipo']; zh=s['zh']; zl=s['zl']; score=s['score']
    score_min=s['score_entrar_min']; puede=s['puede_entrar']
    rr=s['rr']; lotes=s['lotes']; entrada=s['entrada']; t1=s['t1']
    pat=s.get('pat_line','')
    kz_emoji = "🔥" if kz_pts==20 else "🌅" if kz_pts==10 else "⏳"
    # v17.1: mostrar si Judas fue débil (H1 contra)
    if judas:
        _h1_jud = (s['tipo']=='LONG' and sesgo_h1=='ALCISTA') or (s['tipo']=='SHORT' and sesgo_h1=='BAJISTA')
        judas_str = " 🃏Judas" if _h1_jud else " 🃏Judas⚠️H1"
    else:
        judas_str = ""
    warn_str = f" {warn_msg}" if warn_msg else ""
    # v17.7: mostrar qué evento causa el bloqueo
    red_str = f" 🚫{red_hard_ev}" if red_hard and red_hard_ev else (" 🚫HARD_BLOCK" if red_hard else "")
    eql_flags = s.get('eql_flags', [])
    eql_str = " 📐"+" ".join(eql_flags) if eql_flags else ""
    # v15.0: H4 en push
    h4_str = f" H4:{s['sesgo_h4']}" if s['sesgo_h4'] != 'NEUTRO' else ""
    # v16.0: CHoCH frescura en push — el trader sabe qué tan limpia es la señal
    _velas = s.get('velas', 99)
    if s.get('choch'):           choch_str = f"CHoCH✅{_velas}v"
    elif s.get('choch_confirmado'): choch_str = f"CHoCH🟡{_velas}v"
    elif s.get('choch_presente'):   choch_str = f"CHoCH⬜{_velas}v"
    else:                           choch_str = "CHoCH❌"

    # v17.7: aviso temprano + contexto noticias
    aviso_str = f" {aviso_msg}" if aviso_msg else ""
    news_str = news_ctx_msg if news_ctx_msg else ""
    # v17.5: patrón mercado en push — SELL_MODEL / BUY_MODEL / LH_ONLY / HL_ONLY
    patron_str = ""
    if patron_mercado_h1 == 'SELL_MODEL':   patron_str = " 📉SELL_MODEL"
    elif patron_mercado_h1 == 'BUY_MODEL':  patron_str = " 📈BUY_MODEL"
    elif patron_mercado_h1 == 'LH_ONLY':    patron_str = " 📉LH"
    elif patron_mercado_h1 == 'HL_ONLY':    patron_str = " 📈HL"
    # v17.6: flag sweep reversal en push
    sweep_rev_str = " 🔄SWEEP_REV" if s.get('sweep_reversal') else ""
    ctx_pro = contexto_pro(t, entrada)   # v17.22
    if puede:
        tipo_emoji = "🔴 SHORT" if t=="SHORT" else "🟢 LONG"
        push_needed = True
        # v17.4: título contiene lo esencial — visible directo en pantalla de bloqueo
        # v17.6: si es sweep reversal, título lo indica
        sweep_rev_title = " 🔄" if s.get('sweep_reversal') else ""
        push_title = f"⚡ {tipo_emoji} XAUUSD — ENTRAR"
        push_message = (
            f"{hora_col} COL | Score {score}/{score_min} | {choch_str}{judas_str}{eql_str}{warn_str}{aviso_str}{sweep_rev_str}\n"
            f"Zona: {zl:.0f}–{zh:.0f} | H1:{sesgo_h1}{patron_str}{h4_str} | Sem:{sesgo_semanal}\n"
            f"Entrada: {entrada:.2f} | SL: {s['sl_calc']:.2f} | T1: {t1:.2f}\n"
            + (f"⏰ Precio {price_now:.2f}: si no estás adentro, LIMIT en {entrada:.2f} válida hasta {(now_utc + timedelta(hours=2) - timedelta(hours=5)):%H:%M} COL\n" if abs(price_now - entrada) > 1 else "")
            + f"RR: {rr:.1f}x | Lotes: {lotes} (~${s.get('riesgo_usd',0)}) | KZ: {kz_name}{kz_emoji}\n"
            f"{_linea_potencial(s)}\n"
            + (f"{ctx_pro['linea']}\n" if ctx_pro else "")
            + f"{pat}{news_str}"
        )
    elif score >= 50 and not red_hard:
        push_needed = True
        tipo_emoji = "🔴" if t=="SHORT" else "🟢"
        razon = []
        _sin_choch_min = s.get('score_entrar_sin_choch', 75)
        if not s.get('choch_valido_entrada') and score < _sin_choch_min:
            razon.append(f"{choch_str} (o Score≥{_sin_choch_min})")
        if not rr >= 1.8: razon.append(f"RR {rr:.1f}x<1.8")
        if score < score_min: razon.append(f"Score {score}<{score_min}")
        if s['patron_bloquea']: razon.append("Patrón bloquea")
        razon_str = " | ".join(razon) if razon else "Esperar confirmación"
        push_title = f"👀 {tipo_emoji} ZONA_ALCANZADA {t} — Monitorear"
        push_message = (
            f"{hora_col} COL | Score {score} | {choch_str}{judas_str}{eql_str}{warn_str}{aviso_str}\n"
            f"Zona: {zl:.0f}–{zh:.0f} | Precio: {price_now:.2f}\n"
            f"Esperando: {razon_str}\n"
            f"KZ: {kz_name}{kz_emoji} | H1:{sesgo_h1}{patron_str}{h4_str} | Sem:{sesgo_semanal}\n"
            f"{pat}{news_str}"
        )

# v17.20: 👀 EN PRUEBA — DOBLE SUELO / DOBLE TECHO confirmado (zonas_calc.dobles, ruptura fresca de cuello en M15)
# Backtest 7–16 dic (20 casos, entrada al cierre de la ruptura, SL detrás del extremo ±2, objetivo = altura medida):
# 14 ganadas / 6 perdidas, +1.7R neto. Va aparte de las reglas SMC; no reemplaza una señal ENTRAR normal.
doble_signal = None
def _m15_desde_m5(m5v):
    """Arma velas M15 cerradas (más antigua primero) con las M5 cerradas (m5v[0] es la vela en formación)."""
    # v17.36: solo M5 CERRADAS por hora real (antes se botaba siempre la primera: si Twelve Data aún no publicaba la vela nueva,
    # se perdía la última cerrada y la M15 quedaba incompleta → se usaba la vela de hace 15–30 min; 20-dic 20:30 COL usó la de 20:00)
    c=list(reversed([x for x in m5v if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=5) <= now_utc])); out=[]; i=0
    while i+2 < len(c):
        if int(c[i]['datetime'][14:16]) % 15 == 0:
            g=c[i:i+3]
            if all(int(x['datetime'][14:16]) == int(c[i]['datetime'][14:16])+5*k for k,x in enumerate(g)):
                out.append({'datetime':g[0]['datetime'],'open':g[0]['open'],'close':g[2]['close'],
                            'high':str(max(float(x['high']) for x in g)),'low':str(min(float(x['low']) for x in g))})
                i+=3; continue
        i+=1
    return out
_dobles=[]
try:
    import zonas_calc as _zc
    _m15b=_m15_desde_m5(m5)
    for d in _zc.dobles(_m15b, confirm_win=8):
        alt=abs(d['neck']-d['ext'])
        if not (1.0 < alt <= 35): continue
        lg=d['type']=='LONG'; neck=d['neck']; obj=d['neck']+alt if lg else d['neck']-alt
        slm=neck-alt/2 if lg else neck+alt/2
        ib=[k for k,x in enumerate(_m15b) if x['datetime']==d['t_break']]
        if not ib: continue
        ib=ib[0]; last=len(_m15b)-1
        modo=None
        if ib==last: modo='ruptura'
        else:
            # v17.21: RETEST = primera vela tras la ruptura que toca el cuello y cierra del lado bueno;
            # solo si es la ÚLTIMA cerrada, sin cierre más allá de la mitad de la figura ni objetivo tocado antes.
            ok=True
            for k in range(ib+1,last+1):
                h,l,c=float(_m15b[k]['high']),float(_m15b[k]['low']),float(_m15b[k]['close'])
                if (lg and h>=obj) or (not lg and l<=obj) or (lg and c<=slm) or (not lg and c>=slm): ok=False; break
                toca=(lg and l<=neck and c>neck) or (not lg and h>=neck and c<neck)
                if toca and k<last: ok=False; break
                if toca and k==last: modo='retest'
            if not ok: modo=None
        if modo:
            _dobles.append(dict(type=d['type'], zh=neck if lg else d['ext'], zl=d['ext'] if lg else neck,
                                objetivo=round(obj,2), modo=modo, sl_mitad=round(slm,2)))
except Exception as _e:
    print('dobles: no disponible', _e)
if not push_needed and not red_hard:
    for z in _dobles:
        lg = z['type'] == 'LONG'; neck = z['zh'] if lg else z['zl']; ext = z['zl'] if lg else z['zh']
        obj = z.get('objetivo'); retest = z.get('modo') == 'retest'
        sl_d = z['sl_mitad'] if retest else (ext - 2 if lg else ext + 2)
        if obj is None: continue
        if lg and not (neck <= price_now < obj): continue
        if not lg and not (obj < price_now <= neck): continue
        r_d = abs(price_now - sl_d)
        if r_d <= 0 or r_d > 30: continue
        lotes_d = max(0.01, round(100/(r_d*100), 2))
        doble_signal = dict(modo=z.get('modo'), tipo=z['type'], neck=neck, ext=ext, entrada=round(price_now,2), sl=round(sl_d,2), objetivo=obj,
                            riesgo=round(r_d,2), rr=round(abs(obj-price_now)/r_d,2), lotes=lotes_d)
        doble_signal['silencioso'] = True   # v17.22: push apagado (sin ventaja en 52 días)
        break
        nombre = 'DOBLE SUELO' if lg else 'DOBLE TECHO'
        emoji = '🟢' if lg else '🔴'
        push_needed = True
        etapa = 'RETEST cuello — ENTRADA PRINCIPAL' if retest else 'RUPTURA cuello — ENTRADA PARCIAL'
        push_title = f"👀🧪 {emoji} {nombre} {z['type']} — {etapa}"
        push_message = (
            f"{hora_col} COL | Patrón en prueba (no regla SMC)\n"
            f"{'Suelos' if lg else 'Techos'} {ext:.2f} | Cuello {neck:.2f} roto\n"
            f"Entrada {price_now:.2f} | SL {sl_d:.2f} | Objetivo {obj:.2f}\n"
            f"Riesgo {r_d:.1f} | RR {abs(obj-price_now)/r_d:.2f} | Lotes {lotes_d} (~${round(lotes_d*r_d*100)})\n"
            + (f"SL a mitad de figura | Backtest retest 7–16 dic: 7G/4P (+3.6R/11)" if retest else
             f"Tamaño pequeño; la principal es el retest | Backtest ruptura: 14G/6P (+1.7R/20)")
        )
        break

# v17.23: 🧹 BARRIDA PROFUNDA y 🧲 LIQUIDEZ — se arman al final (respetan HARD_BLOCK)
if barrida and not red_hard:
    b=barrida; sh=b['tipo']=='SHORT'; emo='🔴' if sh else '🟢'
    linea_b = (f"🧹 Barrió {'techo' if sh else 'piso'} {b['lvl']:.2f} por {b['depth']:.1f}p ({b['dr']*100:.0f}% del rango) y cerró adentro | mecha {b['mecha']*100:.0f}% | {b['toques']} toques previos\n"
               + (f"Entrada A MERCADO ahora {b['entrada']:.2f} (la LIMIT 50% mecha {b['limit_50']:.2f} queda a ${b['gap']:.1f}) | SL {b['sl']:.2f}\n" if b.get('mercado') else
                  f"Entrada LIMIT {b['entrada']:.2f} (50% mecha) ⏰ válida hasta {(now_utc + timedelta(minutes=60) - timedelta(hours=5)):%H:%M} COL | SL {b['sl']:.2f}\n") +
               f"T1 {b['t1']:.2f} (2R) | T2 {b['t2']:.2f} (3R) | T3 {b['t3']:.2f} (5R)\n"
               f"Riesgo {b['riesgo']:.1f} | Lotes {b['lotes']} (~$50, en prueba)\n"
               f"Rango 8h {b['lo']:.0f}–{b['hi']:.0f} | Backtest 7 meses: 19 casos, 47% a 3R, +0.89R/trade{(' '+warn_msg) if warn_msg else ''}")
    _entrar = push_needed and 'ENTRAR' in push_title
    if _entrar and ((sh and 'SHORT' in push_title) or ((not sh) and 'LONG' in push_title)):
        push_message += "\n" + linea_b
    else:
        push_needed = True
        push_title = f"🧹 {emo} BARRIDA PROFUNDA {b['tipo']} XAUUSD — en prueba"
        push_message = f"{hora_col} COL | Ruptura falsa del rango ({'upthrust' if sh else 'spring'})\n" + linea_b
elif liq_alerta and not push_needed:
    a=liq_alerta; sh=a['tipo']=='SHORT'
    push_needed = True
    push_title = f"🧲 LIQUIDEZ {'arriba' if sh else 'abajo'} {a['zona'][0]:.0f}–{a['zona'][1]:.0f} ({a['toques']} toques) — referencia"
    push_message = (f"{hora_col} COL | Rango 8h {a['lo']:.2f}–{a['hi']:.2f} ({a['rg']:.0f}p)\n"
                    f"Stops acumulados en el {a['lado']} {a['zona'][0]:.2f}–{a['zona'][1]:.2f}\n"
                    f"Si barre {'≥' if sh else '≤'} {a['gatillo']:.2f} y cierra adentro → posible {a['tipo']} (llega aviso 🧹)\n"
                    f"No entrar en la ruptura: en rango ~80% fallan (Al Brooks)")

# v17.24: 🪤 TRAMPA en prueba — módulo aparte; si falla no afecta al resto del monitor
trampa_estado = None
try:
    import trampa as _tr
    try: _te = json.load(open('signal.json')).get('trampa') or {}
    except Exception: _te = {}
    for _i in range(3):
        _r15 = subprocess.run(['curl','-s','--max-time','20',
            f'https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval=15min&outputsize=520&timezone=UTC&apikey={TD_KEY}'],
            capture_output=True, text=True)
        try:
            _v15 = _mk.filtrar(json.loads(_r15.stdout)['values'], '15min')[:120]; break
        except Exception:
            if _i == 2: raise
            _time.sleep(15)
    _b15 = [dict(t=x['datetime'], h=float(x['high']), l=float(x['low']), c=float(x['close'])) for x in reversed(_v15)]
    _b15 = [x for x in _b15 if datetime.strptime(x['t'], _tr.FMT).replace(tzinfo=timezone.utc) + timedelta(minutes=15) <= now_utc]
    _nuevas, _canc = _tr.procesar(_te, _b15)
    _msg = _tr.mensajes(_te, _nuevas, _canc, senal=best_signal, precio=price_now, ahora=now_utc, bloqueado=red_hard)
    # v17.34 (Ale 22-dic): 🪤 SIN PUSH, solo registro. 714 órdenes abr–dic: 34% llenadas, 34% TP 2R, +0.007R por señal; ningún filtro (semanal, 4h) le da ventaja.
    # El módulo sigue corriendo y guardando signal.json['trampa']['historial']; el diario lo mide como "🪤 Trampa (sin push)".
    try: _tr_estado = json.load(open('patrones.json'))['patrones']['trampa'].get('estado')
    except Exception: _tr_estado = 'registro'
    if _tr_estado in ('registro', 'apagado'):
        if _msg: print('🪤 solo registro (sin push):', _msg[0])
        _msg = None
    trampa_estado = _te
    def _dir_t(tt):
        return 'SHORT' if ('SHORT' in tt or '🔴' in tt) else 'LONG' if ('LONG' in tt or '🟢' in tt) else None
    if _msg and push_needed and _dir_t(_msg[0]) and _dir_t(push_title) and _dir_t(_msg[0]) != _dir_t(push_title):
        print('v17.28: 🪤 en dirección contraria al push principal → no se mezcla:', _msg[0]); _msg = None
    if _msg:
        if push_needed and ('ENTRAR' in push_title or 'BARRIDA' in push_title):
            push_message += "\n——\n" + _msg[0] + "\n" + _msg[1]
        elif push_needed:
            push_message = _msg[1] + "\n——\n" + push_title + "\n" + push_message
            push_title = _msg[0]
        else:
            push_needed = True; push_title, push_message = _msg
except Exception as _e:
    print('trampa: no disponible', type(_e).__name__)

# ── v17.25: PATRONES + DIRECCIÓN + VELAS 15m + registro de la señal ──
def _col_t(t):
    return (datetime.strptime(t[:19], '%Y-%m-%d %H:%M:%S') - timedelta(hours=5)).strftime('%H:%M')
def _velas15():
    try:
        out=[]
        for x in _b[-3:]:
            r=(x['high']-x['low']) or 1e-9; body=abs(x['close']-x['open'])/r
            up=x['close']>=x['open']; pos=(x['close']-x['low'])/r
            cierre='arriba' if pos>=2/3 else 'abajo' if pos<=1/3 else 'medio'
            mu=(x['high']-max(x['open'],x['close']))/r; md=(min(x['open'],x['close'])-x['low'])/r
            mecha=(f", mecha↑{mu*100:.0f}%" if mu>=0.4 else "")+(f", mecha↓{md*100:.0f}%" if md>=0.4 else "")
            out.append(f"{_col_t(x['datetime'])} {'▲' if up else '▼'} cuerpo {body*100:.0f}% cierre {cierre}{mecha}")
        return "🕯 15m: " + " | ".join(out)
    except Exception as _e:
        print('velas15', _e); return ''
try: PATRONES = json.load(open('patrones.json')).get('patrones', {})
except Exception:
    try: PATRONES = gh_get('patrones.json')[0].get('patrones', {})
    except Exception: PATRONES = {}
def _clave_patron(title):
    if 'ENTRAR' in title: return 'zona_choch'
    if title.startswith('🧹'): return 'barrida_profunda'
    if title.startswith('🔑'): return 'nivel_clave'
    if title.startswith('🌏'): return 'barrida_asia'
    if title.startswith('🔄 🟢') or title.startswith('🔄 🔴'): return 'barrida_rango'
    if title.startswith('↩️'): return 'rompimiento_fallido'
    if title.startswith('🔝'): return 'doble_retest'
    if title.startswith('🔻'): return 'upthrust'
    if title.startswith('👤'): return 'hch'
    if title.startswith('🚩'): return 'bandera'
    if title.startswith('🔺'): return 'triangulos'
    if title.startswith('🧲'): return 'liquidez'
    if title.startswith('🪤'): return 'trampa'
    if 'ZONA_ALCANZADA' in title: return 'zona_alcanzada'
    return None
# ── v17.26: CRUCE MACRO (zonas_macro.json: semanal / diario / 4 h) ──
try: MACRO = json.load(open('zonas_macro.json'))
except Exception:
    try: MACRO = gh_get('zonas_macro.json')[0]
    except Exception: MACRO = None
macro_ctx = None
def _record_nivel(nv, sh):
    """v17.32: historial PROPIO del nivel en el papel actual (techo = visitas desde abajo, piso = desde arriba)."""
    tq = [x for x in nv.get('toques', []) if x.get('desde') == ('abajo' if sh else 'arriba') and x.get('resultado') != 'pendiente']
    r = sum(x['resultado'] == 'rechazo' for x in tq); am = sum(x['resultado'] == 'ambos' for x in tq); ru = sum(x['resultado'] == 'ruptura' for x in tq)
    return f"este nivel como {'techo' if sh else 'piso'}: {len(tq)} visitas, {r} rechazos, {am} para ambos lados, {ru} rupturas"
def _macro_cruce(tipo, entrada, tp):
    """Niveles macro en el camino del trade. Bloquea si hay un nivel fuerte (prob >= 0.72) en contra entre la entrada y el TP."""
    if not MACRO or not MACRO.get('niveles'): return None
    a = MACRO.get('atr_h4', 25); lg = tipo == 'LONG'
    obst = []; apoyo = []
    for nv in MACRO['niveles']:
        lo, hi, p = nv['lo'], nv['hi'], nv.get('prob_rechazo', 0)
        if lg:
            if lo <= max(tp, entrada) and hi >= entrada and lo >= entrada - 0.25*a: obst.append(nv)      # techo entre entrada y TP
            if hi >= entrada - 0.5*a and lo <= entrada: apoyo.append(nv)                                  # piso bajo la entrada
        else:
            if hi >= min(tp, entrada) and lo <= entrada and hi <= entrada + 0.25*a: obst.append(nv)
            if lo <= entrada + 0.5*a and hi >= entrada: apoyo.append(nv)
    fuerte = [nv for nv in obst if nv.get('prob_rechazo', 0) >= 0.72]
    dentro = [nv for nv in MACRO['niveles'] if nv['lo'] <= entrada <= nv['hi']]          # v17.28: no etiquetar el mismo nivel como piso y techo
    _ids = {id(nv) for nv in dentro}
    apoyo = [nv for nv in apoyo if id(nv) not in _ids]; obst_txt = [nv for nv in obst if id(nv) not in _ids]
    def _t(nv, rol): return f"{rol} {nv['lo']:.0f}–{nv['hi']:.0f} (~{nv['prob_rechazo']*100:.0f}% promedio; {_record_nivel(nv, rol in ('Techo', 'Resistencia'))})"
    partes = [f"Semanal {MACRO.get('tendencia_semanal','?')} | Diaria {MACRO.get('tendencia_diaria','?')}"]
    if dentro: partes.append(f"📍 Entrada DENTRO del nivel {dentro[0]['lo']:.0f}–{dentro[0]['hi']:.0f} ({dentro[0]['toques_medidos']} toques)")
    if apoyo: partes.append("✅ " + _t(apoyo[0], 'Soporte' if lg else 'Resistencia'))
    if obst_txt: partes.append(("⛔ " if fuerte else "⚠️ ") + _t(obst_txt[0], 'Techo' if lg else 'Piso') + " en el camino")
    return dict(bloquea=bool(fuerte), linea="🏛 Macro: " + " | ".join(partes), obstaculo=(fuerte or obst or [None])[0], apoyo=apoyo[0] if apoyo else None)
if push_needed and 'ENTRAR' in push_title and best_signal:
    macro_ctx = _macro_cruce(best_signal['tipo'], best_signal['entrada'], best_signal['t1'])
    if macro_ctx and macro_ctx['bloquea']:
        print('v17.26 MACRO: ENTRAR bloqueado —', macro_ctx['linea']); push_needed = False
        bloqueadas_log.append(dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='zona_choch', tipo=best_signal['tipo'], entrada=round(best_signal['entrada'], 2),
                                   sl=round(best_signal['sl_calc'], 2), tp=round(best_signal['t1'], 2), limit=abs(best_signal['entrada'] - price_now) > 0.5,
                                   validez_min=120, push=False, bloqueada='macro: nivel 4H fuerte en el camino', riesgo_usd=50,
                                   vela=f"bloq|zona_choch|{best_signal['tipo']}|{round(best_signal['entrada'])}|{now_utc.strftime('%Y-%m-%d %H')}"))
elif push_needed and barrida and push_title.startswith('🧹'):
    macro_ctx = _macro_cruce(barrida['tipo'], barrida['entrada'], barrida['t1'])
if push_needed and macro_ctx:
    push_message += "\n" + macro_ctx['linea']
elif push_needed and MACRO and not macro_ctx:
    push_message += f"\n🏛 Macro: Semanal {MACRO.get('tendencia_semanal','?')} | Diaria {MACRO.get('tendencia_diaria','?')}"

# ── v17.27: 🔑 NIVEL CLAVE (nivel macro 4 h que CAMBIÓ de papel + tendencia semanal + vela 15m que rechaza) ──
# Medido jun→dic 2026 con 1 aviso/nivel cada 4 h: 221 casos, 53% a 1:1, 42% a 2R (+0.27R); SHORT 158: 57% a 1:1, 50% a 2R (+0.49R);
# LONG 63: 43% a 1:1 (sin ventaja aún). Sin cambio de papel: −0.71R a 2R.
nivel_clave = None; niveles_log = []
def _repetido(patron, tipo, lo, horas=4):
    try: _log = json.load(open('senales_log.json'))
    except Exception: _log = []
    for _x in _log[-80:]:
        if _x.get('patron') == patron and _x.get('tipo') == tipo and abs(_x.get('nivel_lo', -1e9) - lo) < 1:
            if (now_utc.replace(tzinfo=None) - datetime.strptime(_x['ts'], '%Y-%m-%d %H:%M:%S')).total_seconds() < horas*3600:
                return True
    return False
try:
    if MACRO and MACRO.get('niveles') and len(_b) >= 12:
        _a = MACRO.get('atr_h4', 25); _tw = MACRO.get('tendencia_semanal'); _i = len(_b) - 1
        for _nv in MACRO['niveles']:
            _lo, _hi = _nv['lo'], _nv['hi']
            _sh = _C[_i-1] < _lo and _H[_i] >= _lo - 0.3*_a and _H[_i] <= _hi + 0.25*_a and _C[_i] < min(_lo, _O[_i])
            _lg = _C[_i-1] > _hi and _L[_i] <= _hi + 0.3*_a and _L[_i] >= _lo - 0.25*_a and _C[_i] > max(_hi, _O[_i])
            # v17.32: rechazo DESDE ADENTRO del techo (el precio entró, se quedó y rechaza). Solo SHORT.
            # Backtest causal M15 6-abr→20-dic: 49 casos, 60% a 1:1, 41% a 2R (+0.22R), 39% a 3R (+0.55R); 1ª mitad +0.33R, 2ª +0.16R.
            # LONG (en pisos): 49 casos, 22% a 2R (−0.33R) → no.
            _vino = min(_C[_i-8:_i-1]) < _lo
            _dentro_prev = _vino and _lo <= _C[_i-1] <= _hi + 0.25*_a and _H[_i] <= _hi + 0.25*_a and max(_C[_i-8:_i]) <= _hi + 0.25*_a
            _rg = _H[_i] - _L[_i]
            _dentro = _dentro_prev and _C[_i] < _O[_i] and _rg > 0 and (_O[_i] - _C[_i]) >= 0.5*_rg and _C[_i] < _lo
            # entrada temprana (1.ª vela bajista dentro del nivel): 131 casos, 36% a 2R (+0.08R) → SOLO REGISTRO, sin push
            _temprana = _dentro_prev and _C[_i] < _O[_i] and _C[_i] < _C[_i-1] and not _dentro
            if _temprana and not _repetido('nivel_dentro_temprana', 'SHORT', _lo):
                _e = _C[_i]; _sl = max(max(_H[_i-8:_i+1]), _hi) + 0.1*_a; _R = _sl - _e
                if 2 <= _R <= 20:
                    niveles_log.append(dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='nivel_dentro_temprana', tipo='SHORT',
                                            entrada=round(_e, 2), sl=round(_sl, 2), tp=round(_e-2*_R, 2), tp1r=round(_e-_R, 2), tp3r=round(_e-3*_R, 2),
                                            limit=False, validez_min=15, riesgo_usd=50, riesgo=round(_R, 2), push=False, nivel_lo=_lo,
                                            vela=_b[_i]['datetime'], record=_record_nivel(_nv, True)))
            if not (_sh or _lg or _dentro): continue
            if _dentro:
                _sh, _lg = True, False; _pat = 'nivel_dentro'
            else:
                _pat = 'nivel_clave'
                if (_sh and _tw != 'BAJISTA') or (_lg and _tw != 'ALCISTA'): continue
                if max(_H[_i-32:_i]) - min(_L[_i-32:_i]) < 1.0*_a: continue   # v17.28: rango 8 h muy estrecho (48% a 1:1)
                if (_sh and not _nv.get('cambio_a_techo')) or (_lg and not _nv.get('cambio_a_piso')): continue
            # 1 aviso por nivel y dirección cada 4 h (senales_log.json lo guarda el watcher)
            if _repetido(_pat, 'SHORT' if _sh else 'LONG', _lo): continue
            _e = _C[_i]; _sw = max(_H[_i-8:_i+1]) if _sh else min(_L[_i-8:_i+1])
            if _dentro: _sw = max(_sw, _hi)                                   # SL sobre el techo completo
            _sl = _sw + 0.1*_a if _sh else _sw - 0.1*_a; _R = abs(_e - _sl)
            if _R < 2 or _R > 20: continue          # regla de Ale: SL normal hasta $20
            _k = (lambda m: round(_e - m*_R, 2)) if _sh else (lambda m: round(_e + m*_R, 2))
            _gap = (_lo - _H[_i]) if _sh else (_L[_i] - _hi)
            nivel_clave = dict(tipo='SHORT' if _sh else 'LONG', entrada=round(_e, 2), sl=round(_sl, 2), riesgo=round(_R, 2),
                               t1=_k(1), t2=_k(2), t3=_k(3), lotes=max(0.01, round(50/(_R*100), 2)),
                               lo=_lo, hi=_hi, historia=_nv.get('historia', ''), prob=_nv.get('prob_rechazo'),
                               antes=round(max(0.0, _gap), 1), t=_b[_i]['datetime'], patron=_pat, record=_record_nivel(_nv, _sh))
            break
except Exception as _e_nc:
    print('nivel_clave:', _e_nc)
if nivel_clave and not red_hard:
    _n = nivel_clave; _shn = _n['tipo'] == 'SHORT'
    # v17.43 (Ale 24-dic, opción b): ⚠️ UBICACIÓN EN CONTRA → mitad del lote + advertencia (NO bloquea).
    # Backtest 🔑 SHORT jun–dic: sin ninguna falla 46 casos +0.57R (mitades +0.67/+0.42) | con alguna falla 78 casos +0.38R (+0.54/+0.24).
    # Caso: 24-dic 09:30 COL 🔑 SHORT 3636.15 vendió en el 5% inferior del rango 8 h y a $2.43 del soporte 4H 3603.83–3633.72 → máx +0.55R.
    _ubic = []
    try:
        _r8h = max(h1_highs[:8]); _r8l = min(h1_lows[:8]); _e0 = _n['entrada']
        if _r8h > _r8l:
            _ps8 = (_e0 - _r8l) / (_r8h - _r8l)
            if (_shn and _ps8 < 0.33) or (not _shn and _ps8 > 0.67):
                _ubic.append(f"{'vende en el piso' if _shn else 'compra en el techo'} del rango 8 h ({_ps8*100:.0f}% de {_r8l:.0f}–{_r8h:.0f})")
        for _nv2 in (MACRO or {}).get('niveles') or []:
            if abs(_nv2.get('lo', 0) - _n['lo']) < 0.5: continue
            if _shn and _e0 - 6 <= _nv2['hi'] <= _e0 + 0.01 or (_shn and _nv2['lo'] <= _e0 <= _nv2['hi']):
                _ubic.append(f"soporte 4H {_nv2['lo']:.0f}–{_nv2['hi']:.0f} a ${max(0, _e0 - _nv2['hi']):.1f}"); break
            if (not _shn) and (_e0 - 0.01 <= _nv2['lo'] <= _e0 + 6 or _nv2['lo'] <= _e0 <= _nv2['hi']):
                _ubic.append(f"techo 4H {_nv2['lo']:.0f}–{_nv2['hi']:.0f} a ${max(0, _nv2['lo'] - _e0):.1f}"); break
        _hh_ = list(reversed(h1_highs[:60])); _hl_ = list(reversed(h1_lows[:60]))
        _sh_ = [_hh_[i] for i in range(2, len(_hh_)-2) if _hh_[i] == max(_hh_[i-2:i+3])]
        _sl_ = [_hl_[i] for i in range(2, len(_hl_)-2) if _hl_[i] == min(_hl_[i-2:i+3])]
        if len(_sh_) >= 2 and len(_sl_) >= 2:
            if _shn and _sh_[-1] > _sh_[-2] and _sl_[-1] > _sl_[-2]: _ubic.append('estructura 1H alcista (HH+HL)')
            if (not _shn) and _sh_[-1] < _sh_[-2] and _sl_[-1] < _sl_[-2]: _ubic.append('estructura 1H bajista (LH+LL)')
    except Exception as _e_ub:
        print('ubicación 🔑:', _e_ub)
    if _ubic:
        _n['lotes'] = max(0.01, round(_n['lotes'] / 2, 2)); _n['ubicacion'] = _ubic
    _linea_n = (f"{'Techo' if _shn else 'Piso'} {_n['lo']:.0f}–{_n['hi']:.0f}: {_n['historia']}\n"
                + (f"El precio entró al techo y la vela 15m rechazó desde adentro (cuerpo bajista >= 50%, cerró bajo {_n['lo']:.2f})\n" if _n['patron'] == 'nivel_dentro' else
                   f"Vela 15m cerró {'abajo' if _shn else 'arriba'} del nivel" + (f" (giró {_n['antes']:.1f}p antes del borde)" if _n['antes'] > 0 else "") + "\n")
                + f"Rechazo ~{(_n['prob'] or 0)*100:.0f}% (promedio de niveles) | {_n['record']}\n"
                f"Semanal {MACRO.get('tendencia_semanal')} | Diaria {MACRO.get('tendencia_diaria')}\n"
                f"Entrada {_n['entrada']:.2f} (a mercado) | SL {_n['sl']:.2f} (${_n['riesgo']:.1f})\n"
                f"T1 {_n['t1']:.2f} (1:1) | T2 {_n['t2']:.2f} (2R) | T3 {_n['t3']:.2f} (3R)\n"
                + (f"⚠️ Ubicación en contra: {' · '.join(_ubic)} → MITAD del lote (con falla: 78 casos +0.38R vs sin falla 46 casos +0.57R)\n" if _ubic else "")
                + f"Lotes {_n['lotes']} (~${'25' if _ubic else '50'}, en prueba) | Backtest: " + ("rechazo desde adentro, 49 casos, 60% a 1:1, 41% a 2R, 39% a 3R (abr–dic)" if _n['patron'] == 'nivel_dentro'
                    else "SHORT 158 casos, 57% a 1:1, 50% a 2R (jun–dic)" if _shn else "⚠️ LONG sin ventaja medida aún: 63 casos, 43% a 1:1"))
    _mismo = push_needed and (('SHORT' in push_title) == _shn) and ('ENTRAR' in push_title or push_title.startswith('🧹'))
    if _mismo:
        push_message += "\n🔑 " + _linea_n
    elif not push_needed or push_title.startswith('👀') or push_title.startswith('🧲') or 'ZONA_ALCANZADA' in push_title:
        push_needed = True
        push_title = f"🔑 {'🔴' if _shn else '🟢'} NIVEL CLAVE {_n['tipo']} XAUUSD — en prueba"
        push_message = f"{hora_col} COL | " + ("Rechazo desde adentro del techo" if _n['patron'] == 'nivel_dentro' else "Nivel que cambió de papel") + "\n" + _linea_n

# ── v17.29–v17.31: FIGURAS CHARTISTAS (figuras_live.py) — solo 👤 HCH SHORT y 🔺 triángulo descendente SHORT mandan entrada; todas se guardan con confluencias ──
# Backtest causal 4-abr→20-dic (M15, mismo código): HCH SHORT 29 casos 55% a 2R (+0.66R), ambas mitades positivas;
# BANDERA LONG 68 casos 43% a 2R (+0.28R; 2ª mitad +0.05R). HCH invertido LONG, bandera SHORT y triángulos: solo referencia.
figura = None; figuras_ref = []; figuras_log = []
try:
    import figuras_live as _fg
    for _i in range(3):
        _rf = subprocess.run(['curl','-s','--max-time','20',
            f'https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval=15min&outputsize=800&timezone=UTC&apikey={TD_KEY}'],
            capture_output=True, text=True)
        try:
            _vf = _mk.filtrar(json.loads(_rf.stdout)['values'], '15min')[:400]; break
        except Exception:
            if _i == 2: raise
            _time.sleep(15)
    _bf = [x for x in reversed(_vf) if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=15) <= now_utc]
    for _f in _fg.detect(_bf):
        try: _f['conf'] = _fg.confluencias(_bf, _f, MACRO)
        except Exception as _ec: _f['conf'] = {}; print('confluencias:', _ec)
        # v17.31: solo HCH SHORT y triángulo descendente SHORT mandan entrada; todas se guardan (figuras_log → senales_log)
        figuras_log.append(dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron=_f['patron'], tipo=_f['tipo'], entrada=_f['entrada'],
                                sl=_f['sl'], tp=_f['t2'], tp1r=_f['t1'], tp3r=_f['t3'], limit=False, validez_min=15, riesgo_usd=50,
                                riesgo=_f['riesgo'], push=bool(_f['push'] and not red_hard), conf=_f['conf'], vela=_f['t']))
        if _f['push']: figura = figura or _f
        else: figuras_ref.append(_f); print('figura guardada sin push:', _f['patron'], _f['entrada'], f"SL ${_f['riesgo']}")
except Exception as _e_fg:
    print('figuras: no disponible', type(_e_fg).__name__, _e_fg)
if figura and not red_hard:
    _f = figura; _shf = _f['tipo'] == 'SHORT'
    # backtest causal M15 4-abr→20-dic 2026 (mismo código), resultado a 2R: casos, % a 2R, R por trade, 1ª mitad / 2ª mitad
    # v17.49: cifras con datos LIMPIOS (sin velas de mercado cerrado) donde se re-corrió el backtest
    _BT = {('HCH','SHORT'): "29 casos, 59% a 2R (+0.76R) | 1ª mitad +1.10R, 2ª +0.58R ✅ (datos limpios)",
           ('HCH','LONG'): "53 casos, 25% a 2R (−0.26R) | 1ª −0.16R, 2ª −0.36R ⚠️ SIN VENTAJA MEDIDA",
           ('BANDERA','LONG'): "45 casos, 51% a 2R (+0.53R) | 1ª +0.57R, 2ª +0.50R ✅ (datos limpios)",
           ('BANDERA','SHORT'): "82 casos, 37% a 2R (+0.10R) | 1ª +0.23R, 2ª −0.02R ⚠️ SIN VENTAJA MEDIDA",
           ('ascendente','LONG'): "50 casos, 32% a 2R (−0.04R) ⚠️ SIN VENTAJA MEDIDA",
           ('ascendente','SHORT'): "170 casos, 39% a 2R (+0.16R) | 1ª +0.37R, 2ª −0.09R ⚠️ se está debilitando",
           ('descendente','LONG'): "103 casos, 30% a 2R (−0.10R) ⚠️ SIN VENTAJA MEDIDA",
           ('descendente','SHORT'): "58 casos, 40% a 2R (+0.19R) | 1ª +0.44R, 2ª −0.03R ⚠️ se está debilitando → MITAD del lote (datos limpios)",
           ('simetrico','LONG'): "70 casos, 40% a 2R (+0.20R) | 1ª +0.33R, 2ª 0.00R ⚠️ se está debilitando",
           ('simetrico','SHORT'): "60 casos, 30% a 2R (−0.10R) ⚠️ SIN VENTAJA MEDIDA"}
    if _f['fig'] == 'HCH':
        _ico = '👤'; _nom = 'HOMBRO-CABEZA-HOMBRO' + (' INVERTIDO' if _f['tipo'] == 'LONG' else '')
        _det = f"Hombro derecho confirmado {'bajo' if _shf else 'sobre'} la cabeza {_f['cabeza']:.2f} | cuello {_f['cuello']:.2f} | altura figura ${_f['altura']:.1f}"
        _bt = _BT[('HCH', _f['tipo'])]
    elif _f['fig'] == 'BANDERA':
        _ico = '🚩'; _nom = 'BANDERA ' + ('ALCISTA' if _f['tipo'] == 'LONG' else 'BAJISTA')
        _det = f"Mástil ${_f['mastil']:.1f} + bandera que no retrocedió más del 50%; cerró {'sobre' if _f['tipo']=='LONG' else 'bajo'} la bandera"
        _bt = _BT[('BANDERA', _f['tipo'])]
    else:
        _ico = '🔺'; _nom = 'TRIÁNGULO ' + _f['subtipo'].upper()
        _det = f"Cierre {'sobre el techo' if _f['tipo']=='LONG' else 'bajo el piso'} del triángulo (techo {_f['techo']:.2f} | piso {_f['piso']:.2f} | altura ${_f['altura']:.1f})"
        _bt = _BT[(_f['subtipo'], _f['tipo'])]
    _bt = "Backtest abr–dic: " + _bt
    _usd_f = 50
    if _f['fig'] == 'TRIANGULO' and _f.get('subtipo') == 'descendente':   # v17.49: se debilita (2ª mitad −0.03R) → mitad del lote
        _f['lotes'] = max(0.01, round(_f['lotes'] / 2, 2)); _usd_f = 25
        for _x in figuras_log:
            if _x.get('vela') == _f['t'] and _x.get('patron') == _f['patron']: _x['riesgo_usd'] = 25
    _linea_f = (f"{_det}\nEntrada {_f['entrada']:.2f} (a mercado) | SL {_f['sl']:.2f} (${_f['riesgo']:.1f})\n"
                f"T1 {_f['t1']:.2f} (1:1) | T2 {_f['t2']:.2f} (2R) | T3 {_f['t3']:.2f} (3R)\n"
                f"Lotes {_f['lotes']} (~${_usd_f}, en prueba) | {_bt}")
    if _f.get('conf'): _linea_f += "\n" + _fg.linea_conf(_f['conf'])
    _dir_push = ('SHORT' if ('SHORT' in push_title or '🔴' in push_title) else 'LONG' if ('LONG' in push_title or '🟢' in push_title) else None) if push_needed else None
    _fuerte = push_needed and ('ENTRAR' in push_title or push_title.startswith('🧹') or push_title.startswith('🔑'))
    if _fuerte and _dir_push == _f['tipo']:
        push_message += f"\n{_ico} " + _linea_f
    elif _fuerte and _dir_push and _dir_push != _f['tipo']:
        print('v17.29: figura en dirección contraria a una entrada ya en el push → no se mezcla')
    else:
        push_needed = True
        push_title = f"{_ico} {'🔴' if _shf else '🟢'} {_nom} {_f['tipo']} XAUUSD — en prueba"
        push_message = f"{hora_col} COL | Figura en 15m (vela {_col_t(_f['t'])} COL)\n" + _linea_f

# ── v17.42: 🔝 DOBLE TECHO / DOBLE PISO EN CONTEXTO — REGISTRO (aprobado por Ale 24-dic) ──
# Ale: "no es solo 1 cosa, es el comportamiento del precio en su contexto". Caso 24-dic: techos 3662.09 (01:15 COL) y 3663.22 (04:00 COL)
# barriendo el techo del nivel 4H 3639.95–3656.77 (antes piso ×5), cuello 3649.37 roto 05:15 COL, retest 3648.70 a las 08:30 → 3632.
# Backtest CAUSAL abr–dic (zonas_calc.dobles, 48 velas M15; 4H solo velas cerradas):
#   SHORT retest del cuello: solo patrón 196 casos +0.18R | + nivel 4H (pivote 30 días a ≤ $8) 119 casos 41% +0.24R (mitades +0.22/+0.25),
#   sin nivel 77 +0.09R | + nivel + barrida del extremo 24 h 19 casos 63% +0.89R | tendencia 4H no suma (+0.16 vs +0.21 sin).
#   LONG (doble piso) pierde en todo: 196 casos −0.20R; a favor de tendencia −0.04R vs en contra −0.32R.
# Se guardan DOS entradas por figura (con y sin push=False): 'doble_ruptura' (mercado al cierre que rompe el cuello) y
# 'doble_retest' (LIMIT en el cuello, 4 h), SL = extremo ∓ $1, 2R, con marcas de contexto. (El backtest cancelaba el retest si antes llegaba a 2R.)
DOBLE_PUSH = True       # v17.43: aprobado por Ale 24-dic ("sí aprueba las 4") — SHORT + nivel 4H, ⭐ con barrida
doble = None
try:
    if '_bf' in dir() and len(_bf) >= 150:
        import zonas_calc as _zc
        _Kd = [x['datetime'] for x in _bf]; _Hd = [float(x['high']) for x in _bf]; _Ld = [float(x['low']) for x in _bf]; _Cd = [float(x['close']) for x in _bf]
        _h4c = None
        for _dd in _zc.dobles(_bf[-48:]):
            if _dd['t_break'] != _Kd[-1]: continue
            _lgd = _dd['type'] == 'LONG'; _ext = _dd['ext']; _neck = _dd['neck']; _ia = _Kd.index(_dd['t_a'])
            if _h4c is None:
                _r4 = subprocess.run(['curl','-s','--max-time','20',
                    f'https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval=4h&outputsize=230&timezone=UTC&apikey={TD_KEY}'], capture_output=True, text=True)
                _v4 = [x for x in reversed(_mk.filtrar(json.loads(_r4.stdout)['values'], '4h'))
                       if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(hours=4) <= now_utc]
                _h4c = ([float(x['high']) for x in _v4][-180:], [float(x['low']) for x in _v4][-180:], [float(x['close']) for x in _v4])
            _H4, _L4, _C4 = _h4c
            _ps = [_H4[i] for i in range(2, len(_H4)-2) if _H4[i] == max(_H4[i-2:i+3])] + [_L4[i] for i in range(2, len(_L4)-2) if _L4[i] == min(_L4[i-2:i+3])]
            _f_nivel = any((_ext-3 <= p <= _ext+8) if _lgd else (_ext-8 <= p <= _ext+3) for p in _ps)
            _pre = (_Ld if _lgd else _Hd)[max(0, _ia-96):_ia]
            _f_barr = bool(_pre) and ((_ext < min(_pre)) if _lgd else (_ext > max(_pre)))
            _sma = sum(_C4[-30:]) / max(1, len(_C4[-30:]))
            _f_tend = (_C4[-1] > _sma) if _lgd else (_C4[-1] < _sma)
            _mv = _Cd[_ia] - _Cd[max(0, _ia-48)]; _f_venia = (_mv < 0) if _lgd else (_mv > 0)
            _ctx = dict(nivel4h=_f_nivel, barrida=_f_barr, tendencia4h=_f_tend, venia_en_contra=_f_venia,
                        techo_a=_dd['t_a'], techo_b=_dd['t_b'], extremo=round(_ext, 2), cuello=round(_neck, 2))
            _tipo = _dd['type']; _sg = 1 if _lgd else -1; _sl = _ext - 1 if _lgd else _ext + 1
            for _pat, _e, _lim, _val in (('doble_ruptura', _Cd[-1], False, 15), ('doble_retest', _neck, True, 240)):
                _R = abs(_e - _sl)
                if not (2 <= _R <= 25): continue
                _push = bool(DOBLE_PUSH and _pat == 'doble_retest' and not _lgd and _f_venia and not red_hard)   # v17.49: venía subiendo (datos limpios 110 casos +0.45R) en vez de nivel 4H (106 casos +0.25R, 1ª mitad +0.05R)
                _ent = dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron=_pat, tipo=_tipo, entrada=round(_e, 2), sl=round(_sl, 2),
                            tp=round(_e + _sg*2*_R, 2), tp1r=round(_e + _sg*_R, 2), tp3r=round(_e + _sg*3*_R, 2), limit=_lim, validez_min=_val,
                            riesgo_usd=50, riesgo=round(_R, 2), push=False, ctx=_ctx, vela=f"doble|{_pat}|{_tipo}|{_dd['t_a']}|{_dd['t_b']}")
                if _push: doble = _ent
                else: niveles_log.append(_ent)
            print('v17.42 doble', _tipo, _ctx)
except Exception as _e_db:
    print('doble en contexto: no disponible', _e_db)

# ── v17.43: 🎣 BARRIDA + CIERRE DE VUELTA (swing failure) — SOLO REGISTRO (aprobado por Ale 24-dic) ──
# Caso: 24-dic vela 04:00 COL subió a 3663.22 (sobre el techo previo 3662.08 y el nivel 4H 3656.77) y cerró 3660.60 de vuelta → SHORT +9R hasta el cierre.
# Backtest abr–dic: SHORT 260 casos +0.13R | + nivel 4H 162 +0.17R | + nivel + venía subiendo > $15 en 12 h 76 casos +0.26R pero mitades +0.46/+0.03
# (se debilita) → se registra con contexto y foto para que los hallazgos digan qué contexto la hace fuerte. LONG 315 casos −0.07R; LONG sin nivel 115 +0.15R.
try:
    if '_bf' in dir() and len(_bf) >= 150:
        _Ks = [x['datetime'] for x in _bf]; _Hs = [float(x['high']) for x in _bf]; _Ls = [float(x['low']) for x in _bf]; _Cs = [float(x['close']) for x in _bf]
        _j = len(_bf) - 1
        for _lgs in (False, True):
            _a, _b2 = _j - 48, _j - 2
            _pv = [i for i in range(_a+2, _b2-1) if (_Ls[i] == min(_Ls[i-2:i+3]) if _lgs else _Hs[i] == max(_Hs[i-2:i+3]))]
            if not _pv: continue
            _p = min(_pv, key=lambda i: _Ls[i]) if _lgs else max(_pv, key=lambda i: _Hs[i]); _lv = _Ls[_p] if _lgs else _Hs[_p]
            _ex = min(_Ls[_j-1], _Ls[_j]) if _lgs else max(_Hs[_j-1], _Hs[_j])
            _sw = (_ex < _lv - 0.3) if _lgs else (_ex > _lv + 0.3)
            _bk = (_Cs[_j] > _lv) if _lgs else (_Cs[_j] < _lv)
            _pr = any((_Ls[q] < _lv - 0.3) if _lgs else (_Hs[q] > _lv + 0.3) for q in range(_p+1, _j-1))
            if not (_sw and _bk) or _pr: continue
            _e = _Cs[_j]; _sl = _ex - 1 if _lgs else _ex + 1; _R = abs(_e - _sl)
            if not (2 <= _R <= 20): continue
            _mv = _Cs[_j] - _Cs[_j-48]; _sg = 1 if _lgs else -1
            _niv_s = None
            try:
                _niv_s = any(((_ex - 3 <= n['lo'] <= _ex + 8) or (_ex - 3 <= n['hi'] <= _ex + 8)) if _lgs else ((_ex - 8 <= n['hi'] <= _ex + 3) or (_ex - 8 <= n['lo'] <= _ex + 3))
                             for n in (MACRO or {}).get('niveles') or [])
            except Exception: pass
            niveles_log.append(dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='barrida_cierre', tipo='LONG' if _lgs else 'SHORT',
                entrada=round(_e, 2), sl=round(_sl, 2), tp=round(_e + _sg*2*_R, 2), tp1r=round(_e + _sg*_R, 2), tp3r=round(_e + _sg*3*_R, 2),
                limit=False, validez_min=15, riesgo_usd=50, riesgo=round(_R, 2), push=False, vela=f"sfp|{'L' if _lgs else 'S'}|{_Ks[_j]}",
                ctx=dict(nivel_barrido=round(_lv, 2), vela_nivel=_Ks[_p], extremo=round(_ex, 2), nivel4h=_niv_s,
                         venia_en_contra=(_mv < -15) if _lgs else (_mv > 15), movimiento_12h=round(_mv, 2))))
            print('v17.43 barrida_cierre', 'LONG' if _lgs else 'SHORT', _e, _sl)
except Exception as _e_sfp:
    print('barrida_cierre: no disponible', _e_sfp)

# ── v17.54: 🌏 BARRIDA DE ASIA como ENTRADA (aprobado por Ale 28-dic) ──
# Backtest limpio abr–dic (entrada al cierre de la vela de la barrida, SL mecha ∓ $1, 2R):
#   LONG (barre el mínimo de Asia) 44 casos +0.09R; con confluencia = dirección 15m NO en contra O mínimo sobre un nivel 4H (±$3):
#   30 casos, 50% a 2R, +0.50R (mitades +0.40 / +0.60) → PUSH. Sin esa confluencia (dirección 15m en contra) 21 casos −0.29R → registro.
#   SHORT (barre el máximo de Asia) 51 casos −0.18R, ninguna confluencia positiva en las dos mitades → SOLO REGISTRO (marcador propio).
# Caso que lo motivó: 28-dic 8:30 COL barrió el mínimo de Asia 3585.38 hasta 3582.43 y cerró de vuelta 3593.50; subió a 3600.62.
asia_ent = None
try:
    for _ta, _sa in asia_sw.items():
        if not _sa.get('ultima'): continue
        _vela_a = f"asia|{_ta}|{_sa['t']}"
        try: _ya = any(x.get('vela') == _vela_a for x in json.load(open('senales_log.json'))[-200:])
        except Exception: _ya = False
        if _ya: continue
        _lga = _ta == 'LONG'; _e = price_now; _sl = _sa['extremo'] - 1 if _lga else _sa['extremo'] + 1; _R = abs(_e - _sl)
        if not (2 <= _R <= 20) or ((_e <= _sl) if _lga else (_e >= _sl)): continue
        _sg = 1 if _lga else -1
        _n4 = False
        try: _n4 = any(abs(n['lo'] - _sa['nivel']) <= 3 or abs(n['hi'] - _sa['nivel']) <= 3 for n in (MACRO or {}).get('niveles') or [])
        except Exception: pass
        _dcon = bool(desp_info) and desp_info['tipo'] != _ta
        _conf = (not _dcon) or _n4
        _ent = dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='barrida_asia', tipo=_ta, entrada=round(_e, 2), sl=round(_sl, 2),
                    tp=round(_e + _sg*2*_R, 2), tp1r=round(_e + _sg*_R, 2), tp3r=round(_e + _sg*3*_R, 2), limit=False, validez_min=15,
                    riesgo_usd=50, riesgo=round(_R, 2), push=False, vela=_vela_a,
                    ctx=dict(nivel_asia=_sa['nivel'], extremo=_sa['extremo'], cierre=_sa['cierre'], vela_barrida=_sa['t'],
                             nivel4h=_n4, dir15_contra=_dcon, confluencia=_conf))
        if _lga and _conf and not red_hard: asia_ent = _ent
        else: niveles_log.append(_ent)
        print('v17.54 🌏', _ta, 'push' if asia_ent is _ent else 'registro', _ent['entrada'], _ent['sl'], 'conf', _conf)
except Exception as _e_ae:
    print('🌏 barrida de Asia (entrada): no disponible', _e_ae)
if asia_ent:
    _a = asia_ent; _cx = asia_ent['ctx']
    _linea_a = (f"Barrió el mínimo de Asia {_cx['nivel_asia']:.2f} (sesión 7 pm–2 am COL) hasta {_cx['extremo']:.2f} y la vela de 15m cerró de vuelta arriba en {_cx['cierre']:.2f}\n"
                f"Confluencia: dirección 15m {'en contra ⚠️' if _cx['dir15_contra'] else 'no va en contra ✅'} | nivel 4H {'✅' if _cx['nivel4h'] else '—'}\n"
                f"Entrada {_a['entrada']:.2f} (a mercado) | SL {_a['sl']:.2f} (${_a['riesgo']:.1f}, debajo de la mecha)\n"
                f"T1 {_a['tp1r']:.2f} (1:1) | T2 {_a['tp']:.2f} (2R) | T3 {_a['tp3r']:.2f} (3R) | Lotes {max(0.01, round(50/(_a['riesgo']*100), 2))} (~$50, en prueba)\n"
                f"Backtest abr–dic (datos limpios): barrida del mínimo de Asia con esta confluencia 30 casos, 50% a 2R (+0.50R) | 1ª +0.40R, 2ª +0.60R")
    _fuerte_a = push_needed and _prio(push_title) >= 3 if '_prio' in dir() else push_needed and ('ENTRAR' in push_title or push_title[:1] in ('🔑', '🧹', '👤', '🚩', '🔺', '🔝', '🔻'))
    _dir_a = ('SHORT' if ('SHORT' in push_title or '🔴' in push_title) else 'LONG' if ('LONG' in push_title or '🟢' in push_title) else None) if push_needed else None
    if _fuerte_a and _dir_a == 'LONG':
        push_message += "\n🌏 BARRIDA DE ASIA: " + _linea_a; niveles_log.append(dict(_a, push=False, nota='confirmó otra entrada LONG del mismo push'))
    elif _fuerte_a and _dir_a == 'SHORT':
        print('v17.54: 🌏 LONG contra una entrada SHORT ya en el push → registro'); niveles_log.append(dict(_a, push=False, nota='push ya tenía un SHORT'))
    else:
        push_needed = True
        push_title = "🌏 🟢 BARRIDA DE ASIA LONG XAUUSD — en prueba"
        push_message = f"{hora_col} COL | Toma de liquidez debajo del mínimo de Asia\n" + _linea_a

# ── v17.55: 🔄 BARRIDA DEL RANGO DE ACUMULACIÓN + SWITCH (aprobado por Ale 29-dic: "SI ESO ME GUSTA APLICAR!!! … en ambos sentidos") ──
# Contexto: desplazamiento 15m vigente (desp_info). Rango = velas M15 cerradas desde la siguiente al desplazamiento hasta la anterior (>= 6 velas,
# ancho <= $15). Barrida = la última M15 cerrada pasa el extremo CONTRARIO al desplazamiento por > $0.30 y cierra de vuelta adentro →
# entrada a favor del desplazamiento, a mercado, SL $3 más allá de la mecha, T1 1R | T2 2R | T3 3R.
# Backtest limpio abr–dic (rango_sweep2.py): SHORT 23 casos, 70% a 2R, +1.09R (mitades +1.10 / +1.08).
# LONG 24 casos, 33% a 2R, 0.00R (+0.25 / −0.25): Ale pidió push en los dos sentidos → sale con push "en prueba" y su marcador decide.
# Caso que lo motivó: 29-dic ⚡ LONG 3587.87 (05:30 COL) → caída 3601→3585 (desplazamiento SHORT) → rango 3587.17–3596.73 →
# 8:30 COL mecha a 3599.32 y cierre 3590.88 → SHORT habría dado 2R 9:30, 3R 10:15, +4.3R al mínimo 3549.37. El sistema solo dijo "🛑 asegura tu LONG".
rango_ent = None
try:
    if desp_info and '_bf' in dir() and len(_bf) >= 30:
        _Kr = [x['datetime'] for x in _bf]; _Hr = [float(x['high']) for x in _bf]; _Lr = [float(x['low']) for x in _bf]; _Cr = [float(x['close']) for x in _bf]
        _j = len(_bf) - 1
        if desp_info['t'] in _Kr:
            _q = _Kr.index(desp_info['t'])
            if _j - _q - 1 >= 6:
                _rh = max(_Hr[_q+1:_j]); _rl = min(_Lr[_q+1:_j]); _W = _rh - _rl
                _lgr = desp_info['tipo'] == 'LONG'; _lv = _rl if _lgr else _rh
                _sw = (_Lr[_j] < _lv - 0.3 and _Cr[_j] > _lv) if _lgr else (_Hr[_j] > _lv + 0.3 and _Cr[_j] < _lv)
                _vela_r = f"rango|{desp_info['tipo']}|{_Kr[_j]}"
                try: _yar = any(x.get('vela') == _vela_r for x in json.load(open('senales_log.json'))[-200:])
                except Exception: _yar = False
                if _sw and _W <= 15 and not _yar:
                    _ex = _Lr[_j] if _lgr else _Hr[_j]; _e = price_now; _sl = _ex - 3 if _lgr else _ex + 3; _R = abs(_e - _sl); _sg = 1 if _lgr else -1
                    if 2 <= _R <= 22 and ((_e > _sl) if _lgr else (_e < _sl)):
                        _tr = desp_info['tipo']
                        _ent = dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='barrida_rango', tipo=_tr, entrada=round(_e, 2), sl=round(_sl, 2),
                                    tp=round(_e + _sg*2*_R, 2), tp1r=round(_e + _sg*_R, 2), tp3r=round(_e + _sg*3*_R, 2), limit=False, validez_min=15,
                                    riesgo_usd=(50 if _lgr else 100), riesgo=round(_R, 2), push=False, vela=_vela_r,   # v17.56: LONG a mitad de lote (Ale 29-dic)
                                    ctx=dict(rango_hi=round(_rh, 2), rango_lo=round(_rl, 2), ancho=round(_W, 2), velas_rango=_j - _q - 1,
                                             extremo=round(_ex, 2), cierre=round(_Cr[_j], 2), mecha=round((min(float(_bf[_j]['open']), _Cr[_j]) - _ex) if _lgr else (_ex - max(float(_bf[_j]['open']), _Cr[_j])), 2),
                                             desplazamiento=desp_info['t'], vela_barrida=_Kr[_j]))
                        if not red_hard: rango_ent = _ent
                        else: niveles_log.append(_ent)
                        print('v17.55 🔄 barrida del rango', _tr, _ent['entrada'], _ent['sl'], 'ancho', round(_W, 2))
except Exception as _e_rg:
    print('🔄 barrida del rango: no disponible', _e_rg)
if rango_ent:
    _a = rango_ent; _cx = rango_ent['ctx']; _lgr = _a['tipo'] == 'LONG'
    _linea_r = (f"Rango de acumulación {_cx['rango_lo']:.2f}–{_cx['rango_hi']:.2f} (${_cx['ancho']:.1f}, {_cx['velas_rango']} velas de 15m) después del desplazamiento {_a['tipo']} de las {_col_t(_cx['desplazamiento'])} COL\n"
                f"Toma de liquidez: mecha de ${_cx['mecha']:.1f} hasta {_cx['extremo']:.2f} ({'debajo del piso' if _lgr else 'encima del techo'}) y cierre de vuelta adentro en {_cx['cierre']:.2f}\n"
                f"Entrada {_a['entrada']:.2f} (a mercado) | SL {_a['sl']:.2f} (${_a['riesgo']:.1f}, $3 {'debajo' if _lgr else 'encima'} de la mecha)\n"
                f"T1 {_a['tp1r']:.2f} (1:1) | T2 {_a['tp']:.2f} (2R) | T3 {_a['tp3r']:.2f} (3R) | "
                + (f"Lotes {max(0.01, round(50/(_a['riesgo']*100), 2))} — ⚠️ MITAD DE LOTE (~$50): LONG con menos probabilidad en el historial, trabájalo con precaución\n" if _lgr else
                   f"Lotes {max(0.01, round(100/(_a['riesgo']*100), 2))} (~$100)\n")
                + ("Backtest abr–dic (datos limpios): SHORT 23 casos, 70% a 2R (+1.09R) | 1ª +1.10R, 2ª +1.08R ✅" if not _lgr else
                   "Backtest abr–dic (datos limpios): LONG 24 casos, 33% a 2R (0.00R) — en prueba por pedido de Ale, el marcador en vivo decide"))
    _fuerte_r = push_needed and ('ENTRAR' in push_title or push_title[:1] in ('🔑', '🧹', '👤', '🚩', '🔺', '🔝', '🔻', '🌏'))
    _dir_r = ('SHORT' if ('SHORT' in push_title or '🔴' in push_title) else 'LONG' if ('LONG' in push_title or '🟢' in push_title) else None) if push_needed else None
    if _fuerte_r and _dir_r == _a['tipo']:
        push_message += "\n🔄 BARRIDA DEL RANGO: " + _linea_r; niveles_log.append(dict(_a, push=False, nota='confirmó otra entrada del mismo push'))
    else:
        if _fuerte_r: print('v17.55: 🔄 reemplaza una entrada contraria en el push:', push_title); niveles_log.append(dict(_a, push=False, nota='push tenía entrada contraria', reemplazo=push_title[:60]))
        push_needed = True
        push_title = f"🔄 {'🟢' if _lgr else '🔴'} BARRIDA DEL RANGO {_a['tipo']} XAUUSD — en prueba"
        push_message = f"{hora_col} COL | El precio tomó liquidez y volvió al rango: la dirección {_a['tipo']} sigue\n" + _linea_r

# ── v17.59: ↩️ ROMPIMIENTO FALLIDO de piso/techo con varios toques (aprobado por Ale 30-dic: "si aplicalo") ──
# Piso = banda de $1.50 con más toques (>= 3) dentro de los $8 más bajos de las 48 velas M15 previas (reclaim2.py). Rompimiento = vela que CIERRA debajo del piso − $0.30.
# Recuperación = en 1–3 velas una vela CIERRA otra vez arriba del piso → entrada a mercado, SL = extremo del rompimiento − $1, T1 1R | T2 2R | T3 3R.
# Espejo para techos (SHORT). Backtest limpio abr–dic (reclaim2.py, banda): SHORT 125 casos 42% a 2R +0.25R (−0.11 / +0.54);
# LONG 182 casos 25% −0.26R (−0.20 / −0.31) → LONG a MITAD de lote (~$50) por pedido de Ale; SHORT ~$100.
# Caso: 29-dic piso 3539 con 12 toques (M5), rompe a 3534.32/3533.04, 20:30 COL vela envolvente 3535→3548.56, sube a 3571.54.
# Guarda las últimas 12 velas M5 del caso en ctx para medir en vivo si la entrada temprana en 5 min funciona mejor.
fallido_ent = None
try:
    if '_bf' in dir() and len(_bf) >= 60:
        _Hf = [float(x['high']) for x in _bf]; _Lf = [float(x['low']) for x in _bf]; _Cf = [float(x['close']) for x in _bf]; _Kf = [x['datetime'] for x in _bf]
        _j = len(_bf) - 1
        for _lgf in (True, False):
            if fallido_ent: break
            for _k in (1, 2, 3):
                _i = _j - _k
                _w = range(_i - 48, _i)
                # banda de $1.50 con más toques dentro de los $8 más bajos (altos): una mecha suelta más abajo no esconde el piso real
                _xs = [_Lf[q] for q in _w] if _lgf else [_Hf[q] for q in _w]; _ext0 = min(_xs) if _lgf else max(_xs); _lv, _toq = None, 0
                for _x in [x for x in _xs if ((x <= _ext0 + 8) if _lgf else (x >= _ext0 - 8))]:
                    _tq = [y for y in _xs if ((_x <= y <= _x + 1.5) if _lgf else (_x - 1.5 <= y <= _x))]
                    if len(_tq) > _toq: _lv, _toq = (min(_tq) if _lgf else max(_tq)), len(_tq)
                _rompe = (_Cf[_i] < _lv - 0.3) if _lgf else (_Cf[_i] > _lv + 0.3)
                _antes = (_Cf[_i-1] < _lv - 0.3) if _lgf else (_Cf[_i-1] > _lv + 0.3)
                _sigue = all(((_Cf[q] <= _lv) if _lgf else (_Cf[q] >= _lv)) for q in range(_i + 1, _j))
                _vuelve = (_Cf[_j] > _lv) if _lgf else (_Cf[_j] < _lv)
                if _toq >= 3 and _rompe and not _antes and _sigue and _vuelve:
                    _ex = min(_Lf[_i:_j+1]) if _lgf else max(_Hf[_i:_j+1]); _sl = _ex - 1 if _lgf else _ex + 1
                    _e = price_now; _R = abs(_e - _sl); _sg = 1 if _lgf else -1; _ta = 'LONG' if _lgf else 'SHORT'
                    _vela_f = f"fallido|{_ta}|{_Kf[_j]}"
                    try: _yaf = any(x.get('vela') == _vela_f for x in json.load(open('senales_log.json'))[-200:])
                    except Exception: _yaf = False
                    print('v17.59 ↩️ rompimiento fallido', _ta, 'nivel', round(_lv, 2), 'toques', _toq, 'R', round(_R, 2), 'ya' if _yaf else '')
                    if _yaf or not (2 <= _R <= 20) or ((_e <= _sl) if _lgf else (_e >= _sl)): break
                    try: _m5c = [{k: x[k] for k in ('datetime', 'open', 'high', 'low', 'close')} for x in m5[:12]]
                    except Exception: _m5c = []
                    _ent = dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='rompimiento_fallido', tipo=_ta, entrada=round(_e, 2), sl=round(_sl, 2),
                                tp=round(_e + _sg*2*_R, 2), tp1r=round(_e + _sg*_R, 2), tp3r=round(_e + _sg*3*_R, 2), limit=False, validez_min=15,
                                riesgo_usd=(50 if _lgf else 100), riesgo=round(_R, 2), push=False, vela=_vela_f,
                                ctx=dict(nivel=round(_lv, 2), toques=_toq, extremo=round(_ex, 2), velas_fuera=_k, rompio=_Kf[_i], recupero=_Kf[_j],
                                         cierre=round(_Cf[_j], 2), m5=_m5c))
                    if not red_hard: fallido_ent = _ent
                    else: niveles_log.append(_ent)
                    break
except Exception as _e_rf:
    print('↩️ rompimiento fallido: no disponible', _e_rf)
if fallido_ent:
    _a = fallido_ent; _cx = fallido_ent['ctx']; _lgf = _a['tipo'] == 'LONG'
    _linea_f = (f"{'Piso' if _lgf else 'Techo'} {_cx['nivel']:.2f} con {_cx['toques']} toques (15m). Rompió a las {_col_t(_cx['rompio'])} COL hasta {_cx['extremo']:.2f} "
                f"(barrió los SL) y a las {_col_t(_cx['recupero'])} COL volvió a cerrar {'arriba' if _lgf else 'abajo'} en {_cx['cierre']:.2f}\n"
                f"Entrada {_a['entrada']:.2f} (a mercado) | SL {_a['sl']:.2f} (${_a['riesgo']:.1f}, $1 {'debajo' if _lgf else 'encima'} de la barrida)\n"
                f"T1 {_a['tp1r']:.2f} (1:1) | T2 {_a['tp']:.2f} (2R) | T3 {_a['tp3r']:.2f} (3R) | "
                + (f"Lotes {max(0.01, round(50/(_a['riesgo']*100), 2))} — ⚠️ MITAD DE LOTE (~$50): LONG con menos probabilidad en el historial, trabájalo con precaución\n" if _lgf else
                   f"Lotes {max(0.01, round(100/(_a['riesgo']*100), 2))} (~$100)\n")
                + ("Backtest ago–dic (velas de 5 min limpias): SHORT 73 casos, 52% a 2R (+0.56R) | 1ª +0.74R, 2ª +0.30R | a 3R +0.81R ✅" if not _lgf else
                   "Backtest abr–dic (datos limpios): LONG 182 casos, 25% a 2R (−0.26R) — ⚠️ en prueba por pedido de Ale, el marcador decide"))
    _fuerte_f = push_needed and ('ENTRAR' in push_title or push_title[:1] in ('🔑', '🧹', '👤', '🚩', '🔺', '🔝', '🔻', '🌏', '🔄'))
    _dir_f = ('SHORT' if ('SHORT' in push_title or '🔴' in push_title) else 'LONG' if ('LONG' in push_title or '🟢' in push_title) else None) if push_needed else None
    if _fuerte_f and _dir_f == _a['tipo']:
        push_message += "\n↩️ ROMPIMIENTO FALLIDO: " + _linea_f; niveles_log.append(dict(_a, push=False, nota='confirmó otra entrada del mismo push'))
    else:
        if _fuerte_f: niveles_log.append(dict(_a, push=False, nota='push tenía entrada contraria', reemplazo=push_title[:60]))
        push_needed = True
        push_title = f"↩️ {'🟢' if _lgf else '🔴'} ROMPIMIENTO FALLIDO {_a['tipo']} XAUUSD — en prueba"
        push_message = f"{hora_col} COL | El precio rompió un {'piso' if _lgf else 'techo'} de varios toques, barrió los SL y volvió\n" + _linea_f

if doble and not red_hard:
    _d = doble; _cx = _d['ctx']; _star = ' ⭐' if _cx.get('barrida') else ''
    _vh = (now_utc + timedelta(minutes=240) - timedelta(hours=5)).strftime('%H:%M')
    def _cuando(t):   # v17.45: si el techo no es de hoy, se muestra el día (el 27-dic los techos eran del jueves 24)
        _c = datetime.strptime(t, '%Y-%m-%d %H:%M:%S') - timedelta(hours=5); _hoy = (now_utc - timedelta(hours=5)).date()
        return _c.strftime('%H:%M') if _c.date() == _hoy else ['lun','mar','mié','jue','vie','sáb','dom'][_c.weekday()] + _c.strftime(' %d %H:%M')
    _linea_d = (f"Techos {_cx['extremo']:.2f} ({_cuando(_cx['techo_a'])} y {_cuando(_cx['techo_b'])} COL) | cuello {_cx['cuello']:.2f} roto con cierre {_Cd[-1]:.2f}\n"
                f"Contexto: venía subiendo antes de los techos ✅ | nivel 4H {'✅' if _cx['nivel4h'] else '—'} | barrida del extremo {'✅' if _cx['barrida'] else '—'} | tendencia 4H {'a favor' if _cx['tendencia4h'] else 'en contra'}\n"
                f"LIMIT {_d['entrada']:.2f} (retest del cuello) | SL {_d['sl']:.2f} (${_d['riesgo']:.1f})\n"
                f"T1 {_d['tp1r']:.2f} (1:1) | T2 {_d['tp']:.2f} (2R) | T3 {_d['tp3r']:.2f} (3R)\n"
                f"⏰ LIMIT válida hasta {_vh} COL (4 h) | Lotes {max(0.01, round(50/(_d['riesgo']*100), 2))} (~$50, en prueba)\n"
                f"Backtest abr–dic (datos limpios): venía subiendo 110 casos, 48% a 2R (+0.45R) | 1ª +0.29R, 2ª +0.61R ✅" + (" | con barrida: 25 casos, 48% a 2R (+0.44R)" if _star else ""))
    _fuerte_d = push_needed and ('ENTRAR' in push_title or push_title[:1] in ('🔑', '🧹', '👤', '🚩', '🔺'))
    _dirp = ('SHORT' if ('SHORT' in push_title or '🔴' in push_title) else 'LONG' if ('LONG' in push_title or '🟢' in push_title) else None) if push_needed else None
    if _fuerte_d and _dirp == 'SHORT':
        push_message += "\n🔝 DOBLE TECHO" + _star + ": " + _linea_d; niveles_log.append(dict(_d, push=True))
    elif _fuerte_d and _dirp == 'LONG':
        print('v17.43: doble techo SHORT contra una entrada LONG ya en el push → no se mezcla'); niveles_log.append(dict(_d, push=False))
    else:
        push_needed = True
        push_title = f"🔝 🔴 DOBLE TECHO SHORT XAUUSD{_star} — LIMIT en retest del cuello"
        push_message = f"{hora_col} COL | Doble techo en 15m después de una subida\n" + _linea_d

# ── v17.47: 🔻 UPTHRUST / 🔺 SPRING EN NIVEL 4H (Wyckoff + confirmación de cierre de Bulkowski) — aprobado por Ale 27-dic ("sí sube las 3 a GitHub") ──
# El precio rompe un techo (soporte) 4H —pivote de los últimos 30 días— entre $1 y $25, y la última vela de 15m es la PRIMERA que cierra de vuelta
# abajo (arriba) del nivel. Entrada a mercado, SL $1 más allá del extremo de la ruptura (8 velas), 2R.
# Backtest abr–dic M15 (spring.py): con niveles 4H LIMPIOS (sin velas de mercado cerrado) SHORT upthrust 351 casos 38% +0.14R (mitades +0.05/+0.25);
# con niveles sucios daba 445 casos +0.24R → no pasa con claridad: queda en REGISTRO (UPTHRUST_PUSH=False) hasta que Ale decida con los números corregidos.
# LONG spring (limpio) 457 casos 26% −0.23R (mitades −0.23/−0.22) → SOLO REGISTRO (el detector de régimen del domingo avisa si empieza a ganar).
# Caso que lo motivó: 27-dic el precio rompió el soporte 4H 3628–3631, bajó a 3615.83 sin poder seguir y cerró de vuelta encima a las 19:56–19:59 COL.
UPTHRUST_PUSH = False
upthrust = None
try:
    if '_bf' in dir() and len(_bf) >= 40:
        _Ku = [x['datetime'] for x in _bf]; _Hu = [float(x['high']) for x in _bf]; _Lu = [float(x['low']) for x in _bf]; _Cu = [float(x['close']) for x in _bf]
        _j = len(_bf) - 1
        _r4u = subprocess.run(['curl', '-s', '--max-time', '20',
            f'https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval=4h&outputsize=230&timezone=UTC&apikey={TD_KEY}'], capture_output=True, text=True)
        _v4u = [x for x in reversed(_mk.filtrar(json.loads(_r4u.stdout)['values'], '4h'))
                if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(hours=4) <= now_utc][-180:]
        _hh4 = [float(x['high']) for x in _v4u]; _ll4 = [float(x['low']) for x in _v4u]
        _sup = [_ll4[i] for i in range(2, len(_ll4)-2) if _ll4[i] == min(_ll4[i-2:i+3])]
        _res = [_hh4[i] for i in range(2, len(_hh4)-2) if _hh4[i] == max(_hh4[i-2:i+3])]
        for _lgu, _lvls in ((True, _sup), (False, _res)):
            for _lv in _lvls:
                if _lgu:
                    if not (_Cu[_j-1] < _lv < _Cu[_j]): continue
                    _ex = min(_Lu[_j-8:_j+1])
                    if not (1 <= _lv - _ex <= 25): continue
                else:
                    if not (_Cu[_j-1] > _lv > _Cu[_j]): continue
                    _ex = max(_Hu[_j-8:_j+1])
                    if not (1 <= _ex - _lv <= 25): continue
                _e = price_now; _sl = _ex - 1 if _lgu else _ex + 1; _R = abs(_e - _sl)
                if not (2 <= _R <= 20): break
                _sg = 1 if _lgu else -1; _tp_ = 'LONG' if _lgu else 'SHORT'
                _ent = dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='spring' if _lgu else 'upthrust', tipo=_tp_,
                            entrada=round(_e, 2), sl=round(_sl, 2), tp=round(_e + _sg*2*_R, 2), tp1r=round(_e + _sg*_R, 2), tp3r=round(_e + _sg*3*_R, 2),
                            limit=False, validez_min=15, riesgo_usd=50, riesgo=round(_R, 2), push=False, vela=f"ut|{_tp_}|{_Ku[_j]}",
                            ctx=dict(nivel=round(_lv, 2), extremo=round(_ex, 2), ruptura=round(abs(_lv - _ex), 2), vela_cierre=_Ku[_j], cierre=round(_Cu[_j], 2)))
                if UPTHRUST_PUSH and (not _lgu) and not red_hard: upthrust = _ent
                else: niveles_log.append(_ent)
                print('v17.47', _ent['patron'], _ent['entrada'], _ent['sl'], 'nivel', round(_lv, 2))
                break
except Exception as _e_ut:
    print('upthrust/spring: no disponible', _e_ut)
if upthrust:
    _u = upthrust; _cu = _u['ctx']
    _linea_u = (f"Rompió el techo 4H {_cu['nivel']:.2f} hasta {_cu['extremo']:.2f} (${_cu['ruptura']:.1f}) y la vela 15m de las {_col_t(_cu['vela_cierre'])} COL cerró de vuelta abajo en {_cu['cierre']:.2f}\n"
                f"Entrada {_u['entrada']:.2f} (a mercado) | SL {_u['sl']:.2f} (${_u['riesgo']:.1f})\n"
                f"T1 {_u['tp1r']:.2f} (1:1) | T2 {_u['tp']:.2f} (2R) | T3 {_u['tp3r']:.2f} (3R)\n"
                f"Lotes {max(0.01, round(50/(_u['riesgo']*100), 2))} (~$50, en prueba) | Backtest abr–dic: 445 casos, 41% a 2R (+0.24R) | 1ª +0.15R, 2ª +0.34R ✅")
    _fu = push_needed and ('ENTRAR' in push_title or push_title[:1] in ('🔑', '🧹', '👤', '🚩', '🔺', '🔝'))
    _du = ('SHORT' if ('SHORT' in push_title or '🔴' in push_title) else 'LONG' if ('LONG' in push_title or '🟢' in push_title) else None) if push_needed else None
    if _fu and _du == 'SHORT':
        push_message += "\n🔻 UPTHRUST: " + _linea_u; niveles_log.append(dict(_u, push=True)); upthrust = None
    elif _fu and _du == 'LONG':
        niveles_log.append(_u); upthrust = None
    else:
        push_needed = True
        push_title = "🔻 🔴 UPTHRUST SHORT XAUUSD — falsa ruptura de techo 4H"
        push_message = f"{hora_col} COL | Wyckoff: rompió el techo 4H y no pudo quedarse arriba\n" + _linea_u

# ── v17.36: 🎯 ACERCÁNDOSE A UN NIVEL FUERTE (aprobado por Ale; pendiente desde el 18-dic) ──
# Aviso de preparación (NO es entrada): el precio está a <= $5 del borde de un nivel macro fuerte, del lado desde el que reacciona.
# Fuerte = prob >= 0.72 o cambió de papel. Una vez por nivel cada 2 h (coordinador, prioridad 1). Se mide en avisos_log.json.
acercamiento = None
try:
    if not push_needed and MACRO and MACRO.get('niveles'):
        _cand = []
        for _nv in MACRO['niveles']:
            _lo, _hi = _nv['lo'], _nv['hi']
            _fuerte = (_nv.get('prob_rechazo') or 0) >= 0.72
            if price_now < _lo and _lo - price_now <= 5.0 and (_fuerte or _nv.get('cambio_a_techo')):
                _cand.append(('SHORT', _lo - price_now, _nv))
            elif price_now > _hi and price_now - _hi <= 5.0 and (_fuerte or _nv.get('cambio_a_piso')):
                _cand.append(('LONG', price_now - _hi, _nv))
        if _cand:
            _d, _dist, _nv = min(_cand, key=lambda x: x[1]); _sh = _d == 'SHORT'
            acercamiento = dict(tipo=_d, lo=_nv['lo'], hi=_nv['hi'], distancia=round(_dist, 2), prob=_nv.get('prob_rechazo'))
            push_needed = True
            push_title = f"🎯 {'🔴' if _sh else '🟢'} ACERCÁNDOSE a {'techo' if _sh else 'piso'} {_nv['lo']:.0f}–{_nv['hi']:.0f} — posible {_d} (todavía NO entrar)"
            push_message = (f"{hora_col} COL | Precio {price_now:.2f}, a ${_dist:.1f} del {'techo' if _sh else 'piso'} {_nv['lo']:.2f}–{_nv['hi']:.2f}\n"
                            f"Rechazo ~{(_nv.get('prob_rechazo') or 0)*100:.0f}% (promedio de niveles) | {_record_nivel(_nv, _sh)}\n"
                            f"Historia: {_nv.get('historia', '')[:120]}\n"
                            f"Semanal {MACRO.get('tendencia_semanal')} | Diaria {MACRO.get('tendencia_diaria')}\n"
                            f"Prepárate: la entrada (🔑) sale solo si una vela de 15 min rechaza el nivel. Si lo atraviesa con cierre, no hay {_d}.")
except Exception as _e_ac:
    print('🎯 acercamiento: no disponible', _e_ac)

# ── v17.28: COORDINADOR DE SEÑALES (todos los módulos) + VIERNES ──
# 18-dic 12:15–14:00 COL: 6 pushes en 2 h sobre la misma zona (🪤 SHORT, ⚡ SHORT ×2 con un 🪤 LONG adentro, 👀 ×3).
aviso = None
def _dir_de(tt):
    return 'SHORT' if ('SHORT' in tt or '🔴' in tt) else 'LONG' if ('LONG' in tt or '🟢' in tt) else None
def _sl_ya_tocado(ts_aviso, direc):
    """v17.48: ¿la(s) entrada(s) con push registradas en senales_log en ese minuto ya tocaron su SL (velas M5 cerradas)?"""
    try:
        _sl0 = [x for x in json.load(open('senales_log.json'))[-120:]
                if x.get('push', True) is not False and x.get('tipo') == direc and x.get('ts', '')[:16] == ts_aviso[:16] and x.get('sl')]
        if not _sl0: return False
        _t0 = datetime.strptime(ts_aviso[:19], '%Y-%m-%d %H:%M:%S')
        _bs = [b for b in m5 if datetime.strptime(b['datetime'], '%Y-%m-%d %H:%M:%S') >= _t0
               and datetime.strptime(b['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=5) <= now_utc]
        for x in _sl0:
            _sl = float(x['sl'])
            if any((float(b['high']) >= _sl) if direc == 'SHORT' else (float(b['low']) <= _sl) for b in _bs): return True
        return False
    except Exception as _e_slt:
        print('coordinador: no se pudo revisar SL', _e_slt); return False

def _registrar_bloqueo(regla):
    """v17.50: guarda la entrada del push que una regla acaba de frenar (para medir si la regla ayuda o cuesta)."""
    try:
        _t = push_title; _e = None
        if ('ENTRAR' in _t) and best_signal:
            _e = dict(patron='zona_choch', tipo=best_signal['tipo'], entrada=round(best_signal['entrada'], 2), sl=round(best_signal['sl_calc'], 2),
                      tp=round(best_signal['t1'], 2), limit=abs(best_signal['entrada'] - price_now) > 0.5, validez_min=120)
        elif _t.startswith('🔑') and nivel_clave:
            _e = dict(patron=nivel_clave.get('patron', 'nivel_clave'), tipo=nivel_clave['tipo'], entrada=nivel_clave['entrada'], sl=nivel_clave['sl'],
                      tp=nivel_clave['t2'], tp1r=nivel_clave['t1'], tp3r=nivel_clave['t3'], limit=False, validez_min=15)
        elif _t.startswith('🧹') and barrida:
            _e = dict(patron='barrida_profunda', tipo=barrida['tipo'], entrada=barrida['entrada'], sl=barrida['sl'], tp=barrida['t1'],
                      limit=not barrida.get('mercado'), validez_min=60)
        elif _t[:1] in ('👤', '🚩', '🔺') and figura:
            _e = dict(patron=figura['patron'], tipo=figura['tipo'], entrada=figura['entrada'], sl=figura['sl'], tp=figura['t2'],
                      tp1r=figura['t1'], tp3r=figura['t3'], limit=False, validez_min=15)
            for _x in figuras_log:
                if _x.get('vela') == figura.get('t') and _x.get('patron') == figura['patron']: _x['push'] = False; _x['bloqueada'] = regla
        elif _t.startswith('🔝') and doble:
            _e = {k: v for k, v in doble.items() if k in ('patron', 'tipo', 'entrada', 'sl', 'tp', 'tp1r', 'tp3r', 'limit', 'validez_min')}
        elif _t.startswith('↩️') and fallido_ent:
            _e = {k: v for k, v in fallido_ent.items() if k in ('patron', 'tipo', 'entrada', 'sl', 'tp', 'tp1r', 'tp3r', 'limit', 'validez_min')}
        elif _t.startswith('🔄') and rango_ent:
            _e = {k: v for k, v in rango_ent.items() if k in ('patron', 'tipo', 'entrada', 'sl', 'tp', 'tp1r', 'tp3r', 'limit', 'validez_min')}
        elif _t.startswith('🌏') and asia_ent:
            _e = {k: v for k, v in asia_ent.items() if k in ('patron', 'tipo', 'entrada', 'sl', 'tp', 'tp1r', 'tp3r', 'limit', 'validez_min')}
        elif _t.startswith('🔻') and upthrust:
            _e = {k: v for k, v in upthrust.items() if k in ('patron', 'tipo', 'entrada', 'sl', 'tp', 'tp1r', 'tp3r', 'limit', 'validez_min')}
        if _e:
            _e.update(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), push=False, bloqueada=regla, riesgo_usd=50, titulo=_t[:70],
                      vela=f"bloq|{_e['patron']}|{_e['tipo']}|{round(_e['entrada'])}|{now_utc.strftime('%Y-%m-%d %H')}")
            if not (_t[:1] in ('👤', '🚩', '🔺')): bloqueadas_log.append(_e)
            print('v17.50 entrada bloqueada guardada:', regla, _e['patron'], _e['tipo'], _e['entrada'])
    except Exception as _e_rb:
        print('registrar bloqueo:', _e_rb)

def _prio(tt):
    if tt.startswith('🔻') or tt.startswith('🔝') or tt.startswith('🔑') or 'ENTRAR' in tt or tt.startswith('🧹') or tt.startswith('👤') or tt.startswith('🚩') or tt.startswith('🔺') or tt.startswith('🌏') or tt.startswith('🔄 🟢') or tt.startswith('🔄 🔴') or tt.startswith('↩️'): return 3
    if tt.startswith('🪤') and 'CANCELA' not in tt: return 2
    if tt.startswith('👀') or 'ZONA_ALCANZADA' in tt or tt.startswith('🧲') or tt.startswith('🎯'): return 1
    return 0
def _ancla():
    if push_title.startswith('🔑') and nivel_clave: return nivel_clave['entrada']
    if push_title.startswith('🔝') and doble: return doble['entrada']
    if push_title.startswith('🔻') and upthrust: return upthrust['entrada']
    if push_title.startswith('🧹') and barrida: return barrida['entrada']
    if push_title.startswith('🌏') and asia_ent: return asia_ent['entrada']
    if push_title.startswith('🔄') and rango_ent: return rango_ent['entrada']
    if push_title.startswith('↩️') and fallido_ent: return fallido_ent['entrada']
    if push_title.startswith('🎯') and acercamiento: return acercamiento['lo'] if acercamiento['tipo'] == 'SHORT' else acercamiento['hi']
    if (push_title.startswith('👤') or push_title.startswith('🚩') or push_title.startswith('🔺')) and figura: return figura['entrada']
    if best_signal and ('ENTRAR' in push_title or 'ZONA_ALCANZADA' in push_title): return best_signal['entrada']
    return price_now
_ahora_col = now_utc - timedelta(hours=5)
if push_needed:
    _d, _p, _x = _dir_de(push_title), _prio(push_title), _ancla()
    aviso = dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), dir=_d, prio=_p, ancla=round(_x, 2), titulo=push_title[:60])
    # viernes: después de las 15:00 COL no hay entradas nuevas (cierre 17:00 COL)
    if _ahora_col.weekday() == 4 and _ahora_col.hour >= 15 and _p >= 2:
        print('v17.28: viernes >= 15:00 COL → sin entradas nuevas:', push_title); _registrar_bloqueo('viernes después de las 3 pm'); push_needed = False
    elif _p >= 1 and _d:
        try: _av = json.load(open('avisos_log.json'))
        except Exception: _av = []
        for _y in reversed(_av[-60:]):
            _age = (now_utc.replace(tzinfo=None) - datetime.strptime(_y['ts'], '%Y-%m-%d %H:%M:%S')).total_seconds()
            if _age > 2*3600: break
            # v17.62 (Ale 31-dic): NO CAMBIAR DE IDEA CADA HORA. 30-dic 15:30→20:30 COL salieron LONG, SHORT, LONG, SHORT, LONG en la misma
            # zona (4 de 5 a SL). Una entrada contraria a un aviso de entrada de las últimas 2 h (a <= $20) solo sale si (a) es un SWITCH
            # 🔄/↩️ (el precio tomó liquidez y volvió), o (b) la entrada del aviso anterior ya tocó su SL.
            if _p >= 2 and _y.get('dir') and _y.get('dir') != _d and _y.get('prio', 0) >= 2 and abs(_y.get('ancla', 0) - _x) <= 20:
                if push_title.startswith('🔄') or push_title.startswith('↩️') or _sl_ya_tocado(_y['ts'], _y['dir']):
                    push_message = (f"⚠️ CAMBIO DE DIRECCIÓN: hace {int(_age//60)} min el sistema avisó {_y['dir']} en esta zona; ahora ve {_d}.\n") + push_message
                else:
                    print('v17.62 coordinador: aviso contrario', _y['dir'], 'hace', int(_age//60), 'min sigue vigente →', push_title)
                    _registrar_bloqueo(f"no cambiar de idea: aviso {_y['dir']} hace {int(_age//60)} min sigue vigente")
                    push_needed = False
                break
            if abs(_y.get('ancla', 0) - _x) > 10: continue        # otra zona ($10 de precio)
            if _y.get('dir') == _d and _y.get('prio', 0) >= _p:
                # v17.48 (Ale 27-dic): si la entrada de ese aviso YA TOCÓ SL, la nueva entrada en la misma dirección SÍ sale (reentrada).
                # Caso: 27-dic 20:30 COL 🔑 SHORT 3625.93 / SL 3645.46 callado porque el 👤 HCH SHORT de las 18:45 (SL 3641.89, tocado 20:05) estaba en la misma zona.
                if _sl_ya_tocado(_y['ts'], _d):
                    print('v17.48 coordinador: el aviso de hace', int(_age//60), 'min ya tocó SL → la reentrada sale:', push_title); continue
                print('v17.28 coordinador: ya se avisó esta zona/dirección hace', int(_age//60), 'min →', push_title)
                if _p >= 2: _registrar_bloqueo(f'coordinador: misma zona avisada hace {int(_age//60)} min')
                push_needed = False; break
            if _y.get('dir') and _y.get('dir') != _d and _y.get('prio', 0) >= 2:
                push_message = (f"⚠️ CAMBIO DE DIRECCIÓN: hace {int(_age//60)} min el sistema avisó {_y['dir']} en esta zona; ahora ve {_d}.\n") + push_message
                break
    if push_needed and _ahora_col.weekday() == 4 and _p >= 2:
        push_message += "\n⏳ Viernes: el mercado cierra 17:00 COL. Hueco de fin de semana típico $1 (máx $11.9 en 30 semanas); un SL en breakeven exacto puede saltar."
# v17.37 (Ale 23-dic: "a mí me sirve que me salga la entrada"): avisos de referencia (👀 zona, 🧲 liquidez, 🎯 acercándose) SIN PUSH.
# Se guardan en avisos_log.json con silencioso=true. El 23-dic llegaron 10 pushes hasta las 10:30 COL y 6 eran 🎯/🧲.
# ── v17.52: NO SALEN ENTRADAS CONTRA LA DIRECCIÓN 15m (aprobado por Ale 27-dic) ──
# Backtest limpio abr–dic (🔑, 👤, 🔺, 🚩): contra el desplazamiento 15m vigente 103 casos +0.11R (mitades +0.14/+0.08);
# a favor 93 casos +0.45R (+0.73/+0.19); sin desplazamiento 150 casos +0.24R. → las de contra quedan en registro con 'bloqueada'.
# EXCEPCIÓN 🧹 barrida profunda: es un patrón de giro (siempre va contra el desplazamiento previo): contra 24 señales +0.33R/señal
# vs a favor 11 señales +0.27R → bloquearla quitaría entradas que ganan.
if push_needed and _prio(push_title) >= 2 and desp_info and not push_title.startswith('🧹') and not push_title.startswith('🌏') and not push_title.startswith('↩️'):   # 🌏 trae su propio filtro; ↩️ es de giro (v17.59) de dirección (v17.54)
    _dd = _dir_de(push_title)
    if _dd and _dd != desp_info['tipo']:
        print('v17.52: entrada contra la dirección 15m →', push_title)
        _registrar_bloqueo(f"contra la dirección 15m ({desp_info['tipo']} desde {_col_t(desp_info['t'])} COL)")
        push_needed = False
# ── v17.62: FILTRO DE CALIDAD (aprobado por Ale 31-dic: "prefiero 1 o 2 entradas al día que se vayan a take profit") ──
# Solo mandan push los patrones con ventaja medida en datos limpios abr–dic a 2R: >= +0.25R por trade y AMBAS mitades positivas
# (o resultado real fuerte). El resto se guarda en registro con 'bloqueada' = 'filtro de calidad' y el diario muestra qué habría pasado,
# así ninguna oportunidad se pierde de vista y el detector del domingo propone reactivar lo que gane en vivo.
CALIDAD = {
    ('nivel_clave', 'SHORT'): '🔑 SHORT 163 casos 50% a 2R +0.25R (+0.27/+0.22); 🔑 desde adentro real 3/3 TP',
    ('barrida_rango', 'SHORT'): '🔄 SHORT 23 casos 70% a 2R +1.09R (+1.10/+1.08)',
    ('hch', 'SHORT'): '👤 HCH SHORT 29 casos 55% a 2R +0.76R (+1.10/+0.58)',
    ('bandera', 'LONG'): '🚩 bandera LONG 45 casos 51% a 2R +0.53R (+0.57/+0.50)',
    ('doble_retest', 'SHORT'): '🔝 doble techo venía subiendo 110 casos 48% a 2R +0.45R (+0.29/+0.61)',
    ('barrida_asia', 'LONG'): '🌏 Asia LONG con confluencia 30 casos 50% a 2R +0.50R (+0.40/+0.60)',
    ('barrida_profunda', 'LONG'): '🧹 barrida profunda 35 señales +0.31R/señal (LONG 18 +0.39R)',
    ('barrida_profunda', 'SHORT'): '🧹 barrida profunda 35 señales +0.31R/señal',
    ('rompimiento_fallido', 'SHORT'): '↩️ SHORT velas M5 limpias ago–dic: 73 casos 52% a 2R +0.56R (+0.74/+0.30), a 3R +0.81R',
}
if push_needed and _prio(push_title) >= 2:
    _kc = (_clave_patron(push_title), _dir_de(push_title))
    if _kc not in CALIDAD:
        print('v17.62 filtro de calidad: sin ventaja medida →', _kc, push_title)
        _registrar_bloqueo(f"filtro de calidad ({_kc[0]} {_kc[1]} sin ventaja medida)")
        push_needed = False
aviso_silencioso = None
if push_needed and _prio(push_title) == 1:
    aviso_silencioso = dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), dir=_dir_de(push_title), prio=1, ancla=round(_ancla(), 2),
                            titulo=push_title[:80], silencioso=True)
    print('aviso de referencia guardado sin push:', push_title)
    push_needed = False
if not push_needed: aviso = None

# ── v17.33: ✅ AVISO CUANDO SE LLENA UNA LIMIT (Ale 22-dic: la 🪤 SHORT 3604.48 se llenó 09:44 COL y no había forma de saberlo) ──
llenadas_aviso = []
try:
    try: _le = json.load(open('limites_estado.json'))
    except Exception: _le = {'avisadas': []}
    _ya = set(_le.get('avisadas', []))
    _abiertas = []
    try: _slog = json.load(open('senales_log.json'))
    except Exception: _slog = []
    for _x in _slog[-60:]:
        if _x.get('limit') and _x.get('push', True) is not False:
            _t0 = datetime.strptime(_x['ts'], '%Y-%m-%d %H:%M:%S')
            _abiertas.append(dict(id=f"{_x['patron']}|{_x['ts']}", nombre={'zona_choch': '⚡', 'barrida_profunda': '🧹'}.get(_x['patron'], _x['patron']),
                                  tipo=_x['tipo'], entrada=float(_x['entrada']), sl=float(_x['sl']), tp=_x.get('tp'), desde=_t0,
                                  hasta=_t0 + timedelta(minutes=int(_x.get('validez_min', 120)))))
    try: _tre = json.load(open('signal.json')).get('trampa') or {}
    except Exception: _tre = {}
    for _o in ([] if (PATRONES.get('trampa') or {}).get('estado', 'registro') in ('registro', 'apagado') else list((_tre.get('lados') or {}).values()) + list(_tre.get('historial', []))[-6:]):
        try: _c0 = datetime.strptime(_o['creada'], '%Y-%m-%d %H:%M:%S')
        except Exception: continue
        _abiertas.append(dict(id=f"trampa|{_o['creada']}|{_o['lado']}", nombre='🪤', tipo='LONG' if _o['lado'] == 1 else 'SHORT',
                              entrada=float(_o['entrada']), sl=float(_o['sl']), tp=_o.get('t1'), desde=_c0 + timedelta(minutes=15), hasta=_c0 + timedelta(hours=2, minutes=15)))
    _ahora = now_utc.replace(tzinfo=None)
    for _a in _abiertas:
        if _a['id'] in _ya or _ahora - _a['hasta'] > timedelta(minutes=30) or _ahora < _a['desde']:
            continue
        for _v in reversed([x for x in m5 if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=5) <= now_utc]):   # M5 cerradas
            _tv = datetime.strptime(_v['datetime'], '%Y-%m-%d %H:%M:%S')
            if _tv + timedelta(minutes=5) <= _a['desde'] or _tv > _a['hasta']:
                continue
            if float(_v['low']) <= _a['entrada'] <= float(_v['high']):
                _sg = 1 if _a['tipo'] == 'LONG' else -1; _R = abs(_a['entrada'] - _a['sl'])
                # v17.46 (Ale 27-dic): el 27-dic 20:00 COL llegó "✅ SE LLENÓ tu LIMIT SHORT 3628.84" con el precio subiendo $15 y la dirección ya en LONG
                _giro_l = bool(desp_info) and desp_info['tipo'] != _a['tipo']
                llenadas_aviso.append((f"⚠️ SE LLENÓ EN CONTRA tu LIMIT {_a['nombre']} {_a['tipo']} {_a['entrada']:.2f} ({_col_t(_v['datetime'])} COL): la dirección 15m ya giró a {desp_info['tipo']} — NO la tomes; si ya está puesta, ciérrala o cancélala | "
                                       if _giro_l else f"✅ SE LLENÓ tu LIMIT {_a['nombre']} {_a['tipo']} {_a['entrada']:.2f} ({_col_t(_v['datetime'])} COL) | ")
                                      + f"SL {_a['sl']:.2f} | 1R {_a['entrada'] + _sg*_R:.2f} | 2R {_a['entrada'] + _sg*2*_R:.2f} | precio ahora {price_now:.2f}")
                _ya.add(_a['id']); break
    _le['avisadas'] = list(_ya)[-200:]
    limites_estado = _le
except Exception as _e_ll:
    limites_estado = None; print('aviso de LIMIT llenada: no disponible', _e_ll)
if llenadas_aviso:
    if push_needed:
        push_message = "\n".join(llenadas_aviso) + "\n——\n" + push_message
    else:
        push_needed = True
        push_title = llenadas_aviso[0].split(' (')[0]
        push_message = f"{hora_col} COL\n" + "\n".join(llenadas_aviso) + "\nYa estás adentro: no la vuelvas a poner."

senal_log = None
direccion = (dict(desp_info, texto=f"{desp_info['tipo']} — desplazamiento 15m {_col_t(desp_info['t'])} COL ({desp_info['puntos']:+.1f}p), vigente mientras no cierre {'sobre' if desp_info['tipo']=='SHORT' else 'bajo'} {desp_info['apertura']:.2f}") if desp_info else None)
if push_needed:
    _k = _clave_patron(push_title)
    if _k == 'nivel_clave' and nivel_clave and nivel_clave.get('patron') == 'nivel_dentro': _k = 'nivel_dentro'
    _p = PATRONES.get(_k, {}) if _k else {}
    if _p.get('estado') == 'apagado':
        print('patrones.json: patrón apagado → sin push:', _k); _registrar_bloqueo(f'patrón apagado ({_k})'); push_needed = False
    else:
        _ls = []
        if _p:
            _real = _p.get('real') or {}
            _rr = f" | real: {_real.get('cerrados',0)} trades, {_real.get('pct_tp',0)}% TP" if _real.get('cerrados') else ""
            _ls.append(f"📘 Patrón: {_p.get('nombre', _k)} — {_p.get('estado','?')} | {_p.get('resumen_datos','')}{_rr}")
        _ls.append("🧭 Dirección: " + (direccion['texto'] if direccion else "libre (sin desplazamiento 15m vigente en 4 h)"))
        try:   # v17.54: barrida de Asia de hoy como contexto (a favor / en contra de la entrada)
            _da = _dir_de(push_title)
            for _ta, _sa in asia_sw.items():
                _c = datetime.strptime(_sa['t'], '%Y-%m-%d %H:%M:%S') - timedelta(hours=5)
                _ls.append(f"🌏 Barrida de Asia: {'mínimo' if _ta=='LONG' else 'máximo'} {_sa['nivel']:.2f} barrido a las {_c.strftime('%H:%M')} COL (hasta {_sa['extremo']:.2f}) → "
                           + ("a favor ✅" if _ta == _da else "en contra ⚠️" if _da else _ta))
        except Exception as _e_al: print('línea Asia', _e_al)
        _v = _velas15()
        if _v: _ls.append(_v)
        push_message += "\n" + "\n".join(_ls)
        _ts = now_utc.strftime('%Y-%m-%d %H:%M:%S')
        if _k == 'zona_choch' and best_signal:
            bs = best_signal
            senal_log = dict(ts=_ts, patron=_k, tipo=bs['tipo'], entrada=round(bs['entrada'],2), sl=round(bs['sl_calc'],2),
                             tp=round(bs['t1'],2), limit=abs(bs['entrada']-price_now) > 0.5, validez_min=120, riesgo_usd=_p.get('riesgo_usd',100))
        elif _k in ('nivel_clave', 'nivel_dentro') and nivel_clave:
            senal_log = dict(ts=_ts, patron=nivel_clave.get('patron', _k), tipo=nivel_clave['tipo'], entrada=nivel_clave['entrada'], sl=nivel_clave['sl'],
                             tp=nivel_clave['t1'], tp2r=nivel_clave['t2'], tp3r=nivel_clave['t3'], nivel_lo=nivel_clave['lo'], limit=False, validez_min=15, riesgo_usd=_p.get('riesgo_usd',50))
            if nivel_clave.get('ubicacion'): senal_log['ubicacion'] = nivel_clave['ubicacion']; senal_log['riesgo_usd'] = 25
        elif _k == 'rompimiento_fallido' and fallido_ent:
            senal_log = {k: v for k, v in fallido_ent.items() if k != 'push'}; senal_log['ts'] = _ts
        elif _k == 'barrida_rango' and rango_ent:
            senal_log = {k: v for k, v in rango_ent.items() if k != 'push'}; senal_log['ts'] = _ts
        elif _k == 'barrida_asia' and asia_ent:
            senal_log = {k: v for k, v in asia_ent.items() if k != 'push'}; senal_log['ts'] = _ts
        elif _k == 'upthrust' and upthrust:
            senal_log = {k: v for k, v in upthrust.items() if k != 'push'}; senal_log['ts'] = _ts
        elif _k == 'doble_retest' and doble:
            senal_log = {k: v for k, v in doble.items() if k != 'push'}; senal_log['ts'] = _ts
        # v17.31: las figuras se registran por 'figuras_log' (todas, con y sin push), no aquí
        elif _k == 'barrida_profunda' and barrida:
            senal_log = dict(ts=_ts, patron=_k, tipo=barrida['tipo'], entrada=barrida['entrada'], sl=barrida['sl'],
                             tp=barrida['t1'], tp3r=barrida['t2'], tp5r=barrida['t3'], limit=not barrida.get('mercado'), validez_min=60, riesgo_usd=_p.get('riesgo_usd',50))

# ── v17.38: CONCIENCIA DE TRADE ABIERTO (aprobado por Ale 23-dic) ──
# Trade abierto = entrada con push de las últimas 12 h (senales_log, push != False) llenada y sin SL ni T3 = 3R (M5 cerradas;
# Ale deja correr hasta T3: el 23-dic el 🔑 SHORT llegó a 2R 08:47 y a 3R 10:18).
# Misma dirección → la nueva entrada NO sale (queda en registro con push=False); una sola línea "➕ CONFIRMA" por trade.
# Dirección contraria → la entrada sale con "⚠️ Tienes un SHORT/LONG abierto…" arriba.
# Caso que lo motivó: 23-dic ⚡ SHORT LIMIT 3590.74 (09:00 COL) con el 🔑 SHORT 3603.07 ya en +2R; 🧹 LONG 10:30 con dos SHORT abiertos.
trade_abierto = None
try:
    if push_needed and _prio(push_title) >= 2:
        _cerr = sorted([x for x in m5 if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=5) <= now_utc],
                       key=lambda x: x['datetime'])
        try: _slg = json.load(open('senales_log.json'))
        except Exception: _slg = []
        _ahora = now_utc.replace(tzinfo=None); _abiertos = []
        for _x in _slg[-80:]:
            if _x.get('push', True) is False: continue
            _t0 = datetime.strptime(_x['ts'], '%Y-%m-%d %H:%M:%S')
            if _ahora - _t0 > timedelta(hours=12): continue
            _lg = _x['tipo'] == 'LONG'; _e = float(_x['entrada']); _sl = float(_x['sl']); _R = abs(_e - _sl)
            if _R <= 0: continue
            _tp2 = _e + 3*_R if _lg else _e - 3*_R          # T3
            _bars = [b for b in _cerr if datetime.strptime(b['datetime'], '%Y-%m-%d %H:%M:%S') + timedelta(minutes=5) > _t0]
            _lleno = not _x.get('limit'); _cerrado = False; _hora_lleno = _t0
            for b in _bars:
                _tb = datetime.strptime(b['datetime'], '%Y-%m-%d %H:%M:%S'); _h = float(b['high']); _l = float(b['low'])
                if not _lleno:
                    if _tb > _t0 + timedelta(minutes=int(_x.get('validez_min', 120))): break
                    if _l <= _e <= _h: _lleno = True; _hora_lleno = _tb
                    else: continue
                if (_l <= _sl) if _lg else (_h >= _sl): _cerrado = True; break
                if (_h >= _tp2) if _lg else (_l <= _tp2): _cerrado = True; break
            if _lleno and not _cerrado:
                _abiertos.append(dict(id=f"{_x['patron']}|{_x['ts']}", tipo=_x['tipo'], entrada=_e, sl=_sl, ts=_x['ts'],
                                      r=round(((price_now - _e) if _lg else (_e - price_now)) / _R, 2)))
        _dnew = _dir_de(push_title)
        _mismo = [a for a in _abiertos if a['tipo'] == _dnew]; _contra = [a for a in _abiertos if a['tipo'] != _dnew]
        if _mismo:
            a = _mismo[-1]; trade_abierto = dict(a, relacion='misma')
            if senal_log: senal_log['push'] = False; senal_log['nota'] = 'callada: trade abierto en la misma dirección'; senal_log['bloqueada'] = 'trade abierto en la misma dirección'
            for _f in figuras_log:
                if _f.get('push'): _f['push'] = False; _f['nota'] = 'callada: trade abierto en la misma dirección'
            try: _le2 = limites_estado if limites_estado is not None else json.load(open('limites_estado.json'))
            except Exception: _le2 = {}
            _conf = set(_le2.get('confirmadas', []))
            print('v17.38: entrada nueva en la misma dirección de un trade abierto → no sale:', push_title)
            if a['id'] in _conf:
                push_needed = False
            else:
                _conf.add(a['id']); _le2['confirmadas'] = list(_conf)[-200:]; limites_estado = _le2
                _tit_orig = push_title
                push_title = f"➕ CONFIRMA tu {a['tipo']} de las {_col_t(a['ts'])} COL (va {a['r']:+.1f}R)"
                push_message = (f"{hora_col} COL | Nueva señal {_tit_orig.split(' XAUUSD')[0]} en la misma dirección.\n"
                                f"Tu {a['tipo']} desde {a['entrada']:.2f} (SL {a['sl']:.2f}) sigue abierto, precio {price_now:.2f}. No hace falta entrar de nuevo.")
        elif _contra:
            a = _contra[-1]; trade_abierto = dict(a, relacion='contraria')
            if (push_title.startswith('🔄') and rango_ent) or (push_title.startswith('↩️') and fallido_ent):   # v17.55/59: SWITCH — la dirección cambió contra el trade abierto
                _nt = (rango_ent if push_title.startswith('🔄') else fallido_ent)['tipo']
                _en = (rango_ent if push_title.startswith('🔄') else fallido_ent)
                push_title = f"🔄 ENTRADA {_nt} {_en['entrada']:.2f} (SL {_en['sl']:.2f}) — CIERRA tu {a['tipo']}"
                push_message = (f"🔄 CIERRA tu {a['tipo']} de las {_col_t(a['ts'])} COL ({a['entrada']:.2f}, va {a['r']:+.1f}R): el precio tomó liquidez y la dirección es {_nt}.\n"
                                + push_message)
            else:
              push_message = (f"⚠️ Tienes un {a['tipo']} abierto desde las {_col_t(a['ts'])} COL ({a['entrada']:.2f}, {a['r']:+.1f}R): esta señal va en contra.\n"
                            + push_message)
except Exception as _e_ta:
    print('trade abierto: no disponible', _e_ta)

# ── v17.46: 🔁 CAMBIO DE DIRECCIÓN CON TRADE ABIERTO + 🛑 PISO/TECHO AGUANTANDO + registro triple piso/techo (Ale 27-dic: "quiero 3 cosas que vas a implementar ahora") ──
# Caso 27-dic: 👤 HCH SHORT 3627.40 (18:45 COL); el precio tocó 3615.83 / 3617.48 / 3617.42 (19:00–19:40) sin poder bajar más y subió a 3635.30 (19:59).
# El sistema leyó esos 3 toques como "🧲 LIQUIDEZ abajo" (objetivo del SHORT), giró a LONG a las 20:00 y aun así avisó "SE LLENÓ tu LIMIT SHORT".
# Datos (abr–dic): triple piso LONG M15 89 casos −0.43R (con nivel 4H 38 casos −0.53R); triple techo SHORT 87 casos +0.28R (2ª mitad −0.02R)
# → NO es entrada con aviso: se REGISTRA con foto para medir en vivo. Lo que sí cambia: el sistema DICE lo que está pasando (giro, piso que aguanta).
giro_aviso = None; aguante = {}
try:
    try: _le3 = limites_estado if limites_estado is not None else json.load(open('limites_estado.json'))
    except Exception: _le3 = {}
    _giros = set(_le3.get('giros', []))
    # 1) piso / techo aguantando en 15m (3 velas tocan la misma banda de $3.50 sin romperla, precio a <= $8)
    _bq = [b for b in (_b15 if '_b15' in dir() else [])][-12:]
    if len(_bq) >= 6:
        for _lgq in (True, False):
            _ext = min(b['l'] for b in _bq) if _lgq else max(b['h'] for b in _bq)
            _toc = [i for i, b in enumerate(_bq) if ((b['l'] <= _ext + 3.5) if _lgq else (b['h'] >= _ext - 3.5))]
            _gq = []; _pv = None
            for i in _toc:
                if _pv is None or i > _pv + 1: _gq.append(i)
                _pv = i
            _d = (price_now - _ext) if _lgq else (_ext - price_now)
            if len(_toc) >= 3 and -0.5 <= _d <= 8:
                aguante['LONG' if _lgq else 'SHORT'] = dict(extremo=round(_ext, 2), banda=[round(_ext, 2), round(_ext + 3.5, 2)] if _lgq else [round(_ext - 3.5, 2), round(_ext, 2)],
                                                           toques=len(_toc), dist=round(_d, 2), desde=_bq[_toc[0]]['t'])
            # registro (definición probada: 3 grupos de toques, el 3º es la última vela y cierra con rechazo)
            _u = _bq[-1]; _rg = (_u['h'] - _u['l']) or 1e-9
            _rech = ((_u['c'] - _u['l']) / _rg >= 0.5) if _lgq else ((_u['h'] - _u['c']) / _rg >= 0.5)
            if len(_gq) >= 3 and _gq[-1] == len(_bq) - 1 and _rech:
                _sl = _ext - 1 if _lgq else _ext + 1; _R = abs(price_now - _sl); _sg = 1 if _lgq else -1
                if 2 <= _R <= 15:
                    niveles_log.append(dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='triple_piso' if _lgq else 'triple_techo', tipo='LONG' if _lgq else 'SHORT',
                        entrada=round(price_now, 2), sl=round(_sl, 2), tp=round(price_now + _sg*2*_R, 2), tp1r=round(price_now + _sg*_R, 2), tp3r=round(price_now + _sg*3*_R, 2),
                        limit=False, validez_min=15, riesgo_usd=50, riesgo=round(_R, 2), push=False, vela=f"triple|{'L' if _lgq else 'S'}|{_u['t']}",
                        ctx=dict(extremo=round(_ext, 2), toques=len(_gq), desde=_bq[_gq[0]]['t'])))
    # 2) trades abiertos (con aviso, últimas 12 h, llenados, sin SL ni 3R)
    _cerr3 = sorted([x for x in m5 if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=5) <= now_utc],
                    key=lambda x: x['datetime'])
    try: _slg3 = json.load(open('senales_log.json'))
    except Exception: _slg3 = []
    _ah3 = now_utc.replace(tzinfo=None); _ab3 = []
    for _x in _slg3[-80:]:
        if _x.get('push', True) is False or _x.get('mercado_cerrado'): continue
        _t0 = datetime.strptime(_x['ts'], '%Y-%m-%d %H:%M:%S')
        if _ah3 - _t0 > timedelta(hours=12): continue
        _lg = _x['tipo'] == 'LONG'; _e = float(_x['entrada']); _sl = float(_x['sl']); _R = abs(_e - _sl)
        if _R <= 0: continue
        _lleno = not _x.get('limit'); _cerrado = False
        for b in [b for b in _cerr3 if datetime.strptime(b['datetime'], '%Y-%m-%d %H:%M:%S') + timedelta(minutes=5) > _t0]:
            _tb = datetime.strptime(b['datetime'], '%Y-%m-%d %H:%M:%S'); _h = float(b['high']); _l = float(b['low'])
            if not _lleno:
                if _tb > _t0 + timedelta(minutes=int(_x.get('validez_min', 120))): break
                if _l <= _e <= _h: _lleno = True
                else: continue
            if ((_l <= _sl) if _lg else (_h >= _sl)) or ((_h >= _e + 3*_R) if _lg else (_l <= _e - 3*_R)): _cerrado = True; break
        if _lleno and not _cerrado:
            _ab3.append(dict(id=f"{_x['patron']}|{_x['ts']}", tipo=_x['tipo'], entrada=_e, sl=_sl, ts=_x['ts'],
                             r=round(((price_now - _e) if _lg else (_e - price_now)) / _R, 2)))
    # 3) avisos: el precio dice otra cosa que tu trade abierto (una vez por trade y por motivo)
    for a in reversed(_ab3):
        _opu = 'LONG' if a['tipo'] == 'SHORT' else 'SHORT'
        if desp_info and desp_info['tipo'] == _opu and ('giro|' + a['id']) not in _giros:
            giro_aviso = (f"🔁 CAMBIO DE DIRECCIÓN 15m → {_opu} ({_col_t(desp_info['t'])} COL, {desp_info['puntos']:+.1f}p) | "
                          f"tu {a['tipo']} de las {_col_t(a['ts'])} COL desde {a['entrada']:.2f} va {a['r']:+.2f}R (precio {price_now:.2f}, SL {a['sl']:.2f}) — revisa si lo cierras o lo proteges")
            _giros.add('giro|' + a['id']); break
        _ag = aguante.get(_opu)
        if _ag and ('aguante|' + a['id']) not in _giros:
            giro_aviso = (f"🛑 {'PISO' if _opu == 'LONG' else 'TECHO'} AGUANTANDO {_ag['banda'][0]:.2f}–{_ag['banda'][1]:.2f} ({_ag['toques']} toques desde las {_col_t(_ag['desde'])} COL) | "
                          f"tu {a['tipo']} de las {_col_t(a['ts'])} COL desde {a['entrada']:.2f} va {a['r']:+.2f}R (precio {price_now:.2f}, SL {a['sl']:.2f}) — el precio no logra "
                          f"{'bajar' if a['tipo'] == 'SHORT' else 'subir'} más: considera asegurar o cerrar")
            _giros.add('aguante|' + a['id']); break
    _le3['giros'] = list(_giros)[-200:]; limites_estado = _le3
    if giro_aviso:
        if push_needed:
            push_message = giro_aviso + "\n——\n" + push_message
        else:
            push_needed = True; push_title = giro_aviso.split(' | ')[0] + (" — tu trade va en contra" if giro_aviso.startswith('🔁') else " — asegura tu trade"); push_message = f"{hora_col} COL | " + giro_aviso
    # 4) línea en cualquier aviso nuevo que va contra un piso/techo que está aguantando
    if push_needed:
        _dp = 'SHORT' if ('SHORT' in push_title or '🔴' in push_title) else 'LONG' if ('LONG' in push_title or '🟢' in push_title) else None
        _ag = aguante.get('LONG') if _dp == 'SHORT' else aguante.get('SHORT') if _dp == 'LONG' else None
        if _ag and not push_title.startswith('🛑'):
            push_message += (f"\n🛑 Ojo: {'piso' if _dp == 'SHORT' else 'techo'} aguantando {_ag['banda'][0]:.2f}–{_ag['banda'][1]:.2f} "
                             f"({_ag['toques']} toques desde las {_col_t(_ag['desde'])} COL) a ${_ag['dist']:.1f} — esta entrada va contra un {'piso' if _dp == 'SHORT' else 'techo'} que no se ha roto")
except Exception as _e_gi:
    print('cambio de dirección / aguante: no disponible', _e_gi)

# ── v17.40: FLIP CON CONFIRMACIÓN — SOLO REGISTRO (aprobado por Ale 24-dic: "sí haz el registro") ──
# Zona FLIP (zones.json) tocada en su borde cercano; en las 4 velas M15 siguientes una vela CIERRA más allá del extremo de la vela del toque
# (LONG: cierre > máximo de la vela del toque) sin tocar el SL de la zona. Entrada = ese cierre; SL = extremo desde el toque ∓ $1; TP 2R.
# Backtest jun–dic (réplica de zonas_calc): SHORT 52 casos 44% TP +0.33R (mitades +0.41/+0.29); LONG 54 casos −0.28R. Puede ser azar → se mide en vivo.
try:
    _bb = [b for b in (_b15 if '_b15' in dir() else [])][-8:]
    if len(_bb) >= 3:
        for z in zones.get('zones', []):
            if z.get('origen') != 'flip': continue
            _tp_ = z.get('type'); _zh = float(z['zh']); _zl = float(z['zl']); _lg = _tp_ == 'LONG'
            _ec = _zh if _lg else _zl; _slz = _zl - 4 if _lg else _zh + 4
            _u = _bb[-1]
            for _k in range(len(_bb) - 2, max(-1, len(_bb) - 6), -1):     # toque 1–4 velas antes de la última cerrada
                _t = _bb[_k]
                if not ((_t['l'] <= _ec) if _lg else (_t['h'] >= _ec)): continue
                _mid = _bb[_k+1:]
                if any((b['l'] <= _slz) if _lg else (b['h'] >= _slz) for b in _mid): break
                if any((b['c'] > _t['h']) if _lg else (b['c'] < _t['l']) for b in _mid[:-1]): break   # la confirmación debe ser la última vela
                if not ((_u['c'] > _t['h']) if _lg else (_u['c'] < _t['l'])): break
                _ext = min([_t['l']] + [b['l'] for b in _mid]) if _lg else max([_t['h']] + [b['h'] for b in _mid])
                _e = _u['c']; _sl = _ext - 1 if _lg else _ext + 1; _R = abs(_e - _sl); _sg = 1 if _lg else -1
                if 2 <= _R <= 30:
                    niveles_log.append(dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='flip_confirmacion', tipo=_tp_,
                        entrada=round(_e, 2), sl=round(_sl, 2), tp=round(_e + _sg*2*_R, 2), tp3r=round(_e + _sg*3*_R, 2),
                        limit=False, validez_min=15, riesgo_usd=50, riesgo=round(_R, 2), push=False,
                        vela=f"flipc|{_tp_}|{_zl:.2f}|{_zh:.2f}", zona=[_zl, _zh], toque=_t['t'], confirmacion=_u['t'], retests=z.get('retests')))
                break
except Exception as _e_fc:
    print('flip_confirmacion: no disponible', _e_fc)

# ── v17.39: INTERMERCADO EN EL HISTORIAL (aprobado por Ale 23-dic: "pruébalo y empecemos a añadir en el historial") ──
# Solo registro, NO cambia pushes. A cada entrada registrada (senal_log, figuras_log, niveles_log) se le añade:
#  eurusd: cambio % del EUR/USD desde la 1ª vela 15m del día UTC hasta la última 15m cerrada; favor/contra/neutro (±0.10%).
#          EUR/USD sube = dólar débil = a favor del LONG.  Backtest abr–dic (457 trades): SIN ventaja (🔑 SHORT favor +0.24R vs contra +0.29R).
#  tip:    cierre del ETF TIP del día hábil anterior vs su media de 20 días; TIP bajo la media = rendimientos reales subiendo = a favor del SHORT.
#          Backtest SHORT: favor +0.39R (n=216) vs contra +0.10R (n=128), ambas mitades positivas; LONG sin ventaja. Se mide en vivo antes de usarlo.
# 2 créditos Twelve Data solo en las corridas que tienen algo que registrar.
intermercado = None
try:
    if senal_log or figuras_log or niveles_log:
        def _td(sym, itv, n):
            _r = subprocess.run(['curl','-s','--max-time','20',
                f'https://api.twelvedata.com/time_series?symbol={sym}&interval={itv}&outputsize={n}&timezone=UTC&apikey={TD_KEY}'],
                capture_output=True, text=True)
            return list(reversed(_mk.filtrar(json.loads(_r.stdout)['values'], itv)))
        intermercado = {}
        try:
            _eu = [x for x in _td('EUR%2FUSD', '15min', 110)
                   if datetime.strptime(x['datetime'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) + timedelta(minutes=15) <= now_utc]
            _hoy = now_utc.strftime('%Y-%m-%d'); _d = [x for x in _eu if x['datetime'][:10] == _hoy]
            if _d:
                _ch = (float(_d[-1]['close']) / float(_d[0]['open']) - 1) * 100
                intermercado['eurusd'] = dict(cambio_pct=round(_ch, 3), precio=float(_d[-1]['close']), desde=_d[0]['datetime'], hasta=_d[-1]['datetime'])
        except Exception as _e1: print('intermercado EUR/USD no disponible', _e1)
        try:
            _tp = [x for x in _td('TIP', '1day', 30) if x['datetime'][:10] < now_utc.strftime('%Y-%m-%d')][-20:]
            if len(_tp) == 20:
                _c = float(_tp[-1]['close']); _m = sum(float(x['close']) for x in _tp) / 20
                intermercado['tip'] = dict(cierre=_c, sma20=round(_m, 3), dia=_tp[-1]['datetime'], sobre_media=_c > _m)
        except Exception as _e2: print('intermercado TIP no disponible', _e2)
        def _estado_im(tipo):
            lg = tipo == 'LONG'; o = {}
            if 'eurusd' in intermercado:
                ch = intermercado['eurusd']['cambio_pct']
                o['eurusd'] = 'neutro' if abs(ch) < 0.10 else ('favor' if (ch > 0) == lg else 'contra')
                o['eurusd_pct'] = ch
            if 'tip' in intermercado:
                o['tip'] = 'favor' if intermercado['tip']['sobre_media'] == lg else 'contra'
            return o
        for _x in ([senal_log] if senal_log else []) + list(figuras_log) + list(niveles_log):
            if _x and _x.get('tipo') in ('LONG', 'SHORT'): _x['im'] = _estado_im(_x['tipo'])
except Exception as _e_im:
    print('intermercado: no disponible', _e_im)

# ── v17.50: ENTRADAS BLOQUEADAS → registro (Ale 27-dic: la ⚡ SHORT 3637.15 / SL 3645.15 de las 20:00 COL, puntaje 163, se frenó
# por 'sin CHoCH en lateral' y habría ido a +4R; "de nada sirven las mediciones internas si no me las reportas").
# Cada bloqueo queda en senales_log con push=False y 'bloqueada'=<regla>; diario.py lo mide con velas de 1 min y lo reporta cada día.
try:
    if best_signal and best_signal.get('bloqueo') and not best_signal.get('puede_entrar') and not red_hard:
        bloqueadas_log.append(dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), patron='zona_choch', tipo=best_signal['tipo'], entrada=round(best_signal['entrada'], 2),
                                   sl=round(best_signal['sl_calc'], 2), tp=round(best_signal['t1'], 2), limit=abs(best_signal['entrada'] - price_now) > 0.5,
                                   validez_min=120, push=False, bloqueada=best_signal['bloqueo'], riesgo_usd=50, score=best_signal.get('score'),
                                   vela=f"bloq|zona_choch|{best_signal['tipo']}|{round(best_signal['zl'])}|{round(best_signal['zh'])}|{now_utc.strftime('%Y-%m-%d')}|{now_utc.hour // 2}"))
    niveles_log.extend(bloqueadas_log)
except Exception as _e_bl:
    print('entradas bloqueadas:', _e_bl)

# ── v17.41: FOTO DEL MERCADO en cada entrada registrada (aprobado por Ale 24-dic: "sí aplica así") ──
# Objetivo de Ale: guardar con detalle suficiente para descubrir hallazgos que no estábamos buscando (revisión semanal).
# Cero créditos extra: todo sale de datos que esta corrida ya tiene. Se añade 'foto' a senal_log, figuras_log y niveles_log.
foto = None
try:
    _todas = ([senal_log] if senal_log else []) + list(figuras_log) + list(niveles_log)
    if _todas:
        _M = MACRO or {}
        _col = now_utc - timedelta(hours=5); _hu = now_utc.hour
        _ses = ('Asia' if _hu < 7 else 'Londres' if _hu < 12 else 'Londres+NY' if _hu < 16 else 'NY' if _hu < 21 else 'cierre/reapertura')
        # estructura 1H con pivotes (2 velas a cada lado), cronológico
        _hh = list(reversed(h1_highs[:60])); _hl = list(reversed(h1_lows[:60]))
        _psh = [_hh[i] for i in range(2, len(_hh)-2) if _hh[i] == max(_hh[i-2:i+3])]
        _psl = [_hl[i] for i in range(2, len(_hl)-2) if _hl[i] == min(_hl[i-2:i+3])]
        _est = ('HH' if _psh[-1] > _psh[-2] else 'LH') + '+' + ('HL' if _psl[-1] > _psl[-2] else 'LL') if len(_psh) >= 2 and len(_psl) >= 2 else None
        _r8h = max(h1_highs[:8]); _r8l = min(h1_lows[:8])
        _niv = None
        try:
            _nvs = [n for n in (_M.get('niveles') or []) if n.get('lo') and n.get('hi')]
            if _nvs:
                _n = min(_nvs, key=lambda n: 0 if n['lo'] <= price_now <= n['hi'] else min(abs(price_now-n['lo']), abs(price_now-n['hi'])))
                _niv = dict(lo=_n['lo'], hi=_n['hi'], papel=_n.get('papel'), prob_rechazo=_n.get('prob_rechazo'), toques=_n.get('toques_medidos'),
                            rechazos=_n.get('rechazos'), cambio_a_techo=_n.get('cambio_a_techo'), cambio_a_piso=_n.get('cambio_a_piso'),
                            dist=round(0 if _n['lo'] <= price_now <= _n['hi'] else min(abs(price_now-_n['lo']), abs(price_now-_n['hi'])), 2))
        except Exception: pass
        _ev = None
        for _x in eventos:
            try:
                _dm = (datetime.fromisoformat(f"{_x['date']}T{_x['time']}:00+00:00") - now_utc).total_seconds()/60
                if -120 <= _dm <= 1440 and (_ev is None or abs(_dm) < abs(_ev['min'])): _ev = dict(cat=_x.get('category'), min=round(_dm))
            except Exception: pass
        _v3 = [dict(t=b['t'], h=round(b['h'],2), l=round(b['l'],2), c=round(b['c'],2)) for b in (_b15[-3:] if '_b15' in dir() else [])]
        foto = dict(
            hora_col=_col.strftime('%H:%M'), dia=['lun','mar','mié','jue','vie','sáb','dom'][_col.weekday()], sesion=_ses, kz=kz_name,
            precio=round(price_now, 2),
            sesgo_h1=sesgo_h1, sesgo_h4=sesgo_h4, sesgo_semanal=sesgo_semanal,
            tend_diaria=_M.get('tendencia_diaria'), tend_semanal=_M.get('tendencia_semanal'),
            dir_15m=desp_info['tipo'] if desp_info else None, estructura_1h=_est,
            d_pdh=round(price_now-pdh, 2) if pdh else None, d_pdl=round(price_now-pdl, 2) if pdl else None,
            d_asia_hi=round(price_now-asian_high, 2) if asian_high else None, d_asia_lo=round(price_now-asian_low, 2) if asian_low else None,
            rango8h=round(_r8h-_r8l, 1), pos8h=round((price_now-_r8l)/(_r8h-_r8l), 2) if _r8h > _r8l else None,
            zona_precio=zona_precio, lateral=lateral_activo, atr_h4=_M.get('atr_h4'),
            nivel4h=_niv,
            eql=eql_toques if eql_detectado else 0, eqh=eqh_toques if eqh_detectado else 0,
            compresion=round(rango_prom_m5, 1) if compresion_detectada else None, judas=judas,
            barrida_reciente=sorted(barrida_reciente.keys()), liq_alerta=(liq_alerta or {}).get('lado'),
            noticia=_ev, red_hard=red_hard, warn=bool(warn_msg),
            velas15=_v3,
            trade_abierto=(trade_abierto or {}).get('relacion'))
        for _x in _todas:
            if not _x: continue
            _f = dict(foto)
            try:
                _R = abs(float(_x['entrada']) - float(_x['sl'])); _f['riesgo'] = round(_R, 2)
                if foto.get('atr_h4'): _f['riesgo_atr'] = round(_R / float(foto['atr_h4']), 2)
                _f['d_entrada'] = round(float(_x['entrada']) - price_now, 2)
            except Exception: pass
            if _x is senal_log and best_signal and _x.get('patron') == 'zona_choch':
                _f['senal'] = dict(score=best_signal.get('score'), choch=best_signal.get('choch'), origen=None, flags=best_signal.get('eql_flags'))
            _x['foto'] = _f
except Exception as _e_ft:
    print('foto: no disponible', _e_ft)

result = {
    'intermercado': intermercado,
    'bloqueadas': bloqueadas_log,
    'giro_aviso': giro_aviso, 'aguante': aguante,
    'foto': foto,
    'trampa_estado': trampa_estado,
    'senal_log': senal_log,
    'macro': macro_ctx,
    'nivel_clave': nivel_clave,
    'figura': figura,
    'figuras_ref': figuras_ref,
    'figuras_log': figuras_log,
    'trade_abierto': trade_abierto,
    'aviso_silencioso': aviso_silencioso,
    'acercamiento': acercamiento,
    'latencia': (lambda _bb: dict(ts=now_utc.strftime('%Y-%m-%d %H:%M:%S'), m15=_bb[-1]['datetime'] if _bb else None,
                 retraso_min=round((now_utc.replace(tzinfo=None) - datetime.strptime(_bb[-1]['datetime'], '%Y-%m-%d %H:%M:%S') - timedelta(minutes=15)).total_seconds()/60, 1) if _bb else None,
                 m5_ultima=m5[0]['datetime'] if m5 else None))(_b if '_b' in dir() else []),
    'limites_estado': limites_estado,
    'niveles_log': niveles_log,
    'aviso': aviso,
    'direccion': direccion,
    'push_needed': push_needed,
    'push_title': push_title,
    'push_message': push_message,
    'price_now': price_now,
    'sesgo_h1': sesgo_h1,
    'sesgo_h4': sesgo_h4,
    'hora_utc': now_utc.strftime("%H:%M"),
    'kz_name': kz_name,
    'kz_pts': kz_pts,
    'en_killzone': en_killzone,
    'judas': judas,
    'lateral_activo': lateral_activo,
    'rango_h1_8v': round(rango_h1_8v, 1),
    'red_hard': red_hard,
    'warn_msg': warn_msg,
    'signal': best_signal,
    'doble_signal': doble_signal,
    'contexto_pro': ctx_pro,
    'barrida': barrida,
    'liq_alerta': liq_alerta,
    'timestamp': now_utc.isoformat()
}

with open('/tmp/monitor_result.json', 'w') as f:
    json.dump(result, f)

print(json.dumps(result))

