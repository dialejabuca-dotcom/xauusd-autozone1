"""DIARIO XAUUSD v1 (2026-12-20, pedido de Ale): verificación diaria de CADA entrada enviada + diagnóstico (loop de ingeniería).

Corre dentro del watcher (GitHub Actions, sin créditos de Claude), una vez por día:
  Lun–Jue en la primera corrida >= 17:00 COL, Vie >= 16:30 COL (los lectores del viernes terminan 16:47). FORZAR=1 para probar.
Fuente de entradas:
  - senales_log.json: entradas con push (⚡ zona_choch, 🔑 nivel_clave / nivel_dentro, 🧹 barrida_profunda, 👤/🔺 figuras con push=True).
    Las de push=False (figuras de referencia, entrada temprana) se evalúan igual pero NO suman al resultado del día.
  - signal.json['trampa']: 🪤 historial + órdenes vivas (LIMIT válida 8 velas M15 desde 'creada').
Simulación con velas de 1 MINUTO de Twelve Data (UTC, 5000 velas ≈ 3.5 días, 1 crédito):
  - Llegada del push = primer lector programado después del aviso (:02/:32 todos los días de mercado; :17/:47 Lun–Vie 6–16 COL;
    Dom 17–23 COL; Vie hasta 16 COL). Ale entra en ese minuto.
  - A mercado: entra al precio de apertura del minuto de llegada (deslizamiento vs precio del aviso queda registrado).
  - LIMIT: se llena si el precio toca la entrada entre la llegada y el vencimiento.
  - Desde el llenado, minuto a minuto: SL, 1R, 2R, 3R (si SL y objetivo caen en el mismo minuto cuenta SL). Resultado principal = 2R.
  - Si no llega a 2R ni a SL: se cierra a las 24 h o el viernes 16:55 COL (lo que pase primero) al precio de ese minuto.
  - $: $10 por cada $1 de precio (0.10 lotes) → ganancia/pérdida en dólares por trade.
Diagnóstico por entrada (para mejorar el sistema): llegó tarde, ya se había movido a favor (entrada tardía), SL y después TP (SL ajustado /
  entrada temprana), casi TP (llegó a >= 80% del objetivo y terminó en SL), no se llenó, aviso sobrescrito antes de que el lector lo leyera.
Salidas en el repo: diario_resultados.json (todas las entradas, se actualizan las abiertas), diario_resultados.csv (Excel/Sheets),
  diario_analisis.md (resumen del día + 7 días + hallazgos), diario_estado.json; y el push "📊 DIARIO XAUUSD" en signal.json.
"""
import json, os, subprocess, csv, time
import mercado as _mk
from datetime import datetime, timedelta, timezone

FMT = '%Y-%m-%d %H:%M:%S'
AHORA = datetime.now(timezone.utc).replace(tzinfo=None)
COL = AHORA - timedelta(hours=5)
FORZAR = os.environ.get('FORZAR') == '1'
TD_KEY = os.environ.get('TD_KEY', '')
USD_POR_DOLAR = 10.0            # Ale: $100 por cada $10 de precio
OBJ_PRINCIPAL = 2               # su mínimo 1:2
MAX_DIAS_ABIERTA = 3
TRAMPA_SIN_PUSH_DESDE = '2026-12-22 17:10:00'   # UTC


def cargar(f, d):
    try:
        return json.load(open(f))
    except Exception:
        return d


def toca_correr(est):
    if FORZAR:
        return True
    hoy = COL.strftime('%Y-%m-%d')
    if est.get('ultima_fecha') == hoy:
        return False
    wd = COL.weekday()          # 0 lunes … 6 domingo
    if wd <= 3:
        return 17 <= COL.hour <= 22
    if wd == 4:
        return (COL.hour == 16 and COL.minute >= 30) or 17 <= COL.hour <= 22
    return False


def lectores_despues(t_utc):
    """Hora UTC del primer lector programado después del aviso (lo que tarda el push en llegarle a Ale)."""
    t = t_utc + timedelta(seconds=30)
    for k in range(0, 24 * 60):
        c = (t + timedelta(minutes=k)).replace(second=0)
        col = c - timedelta(hours=5); wd = col.weekday(); h = col.hour; m = col.minute
        ok = False
        if m in (2, 32):
            ok = (wd <= 3) or (wd == 4 and h <= 16) or (wd == 6 and h >= 17)
        if m in (17, 47):
            ok = wd <= 4 and 6 <= h <= 16
        if ok and c > t_utc:
            return c
    return None


def velas_m1():
    for i in range(3):
        r = subprocess.run(['curl', '-s', '--max-time', '30',
                            f'https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval=1min&outputsize=5000&timezone=UTC&apikey={TD_KEY}'],
                           capture_output=True, text=True)
        try:
            import mercado as _mk
            v = _mk.filtrar(json.loads(r.stdout)['values'], '1min')   # v17.44
            return [dict(t=datetime.strptime(x['datetime'], FMT), o=float(x['open']), h=float(x['high']), l=float(x['low']), c=float(x['close']))
                    for x in reversed(v)]
        except Exception:
            time.sleep(15)
    return []


def entradas():
    out = []
    for s in cargar('senales_log.json', []):
        try:
            t = datetime.strptime(s['ts'], FMT)
        except Exception:
            continue
        if s.get('mercado_cerrado') or not _mk.abierto(t): continue   # v17.44: entradas con mercado cerrado no cuentan
        out.append(dict(id=f"{s['patron']}|{s['ts']}", patron=s['patron'], tipo=s['tipo'], aviso_utc=t, entrada=float(s['entrada']),
                        sl=float(s['sl']), objetivo_aviso=s.get('tp'), limit=bool(s.get('limit')), validez_min=int(s.get('validez_min', 15)),
                        push=s.get('push', True) is not False, extra={k: s[k] for k in ('conf', 'record', 'vela', 'im', 'foto', 'ctx', 'bloqueada', 'score') if k in s}))
    # entradas del 16–17 dic reconstruidas del historial de signal.json (antes de que existiera senales_log)
    for s in cargar('entradas_historicas.json', []):
        t = datetime.strptime(s['ts'], FMT)
        out.append(dict(id=f"hist|{s['patron']}|{s['ts']}", patron=s['patron'], tipo=s['tipo'], aviso_utc=t, entrada=float(s['entrada']),
                        sl=float(s['sl']), objetivo_aviso=s.get('tp'), limit=bool(s.get('limit')), validez_min=int(s.get('validez_min', 15)),
                        push=True, extra={'n_pushes': s.get('n_pushes', 1)}))
    tr = cargar('signal.json', {}).get('trampa') or {}
    vistos = set()
    for h in list(tr.get('historial', [])) + list((tr.get('lados') or {}).values()):
        try:
            cre = datetime.strptime(h['creada'], FMT)
        except Exception:
            continue
        if not _mk.abierto(cre): continue   # v17.44
        key = (h['creada'], h['lado'], h['entrada'])
        if key in vistos:
            continue
        vistos.add(key)
        tipo = 'LONG' if h['lado'] == 1 else 'SHORT'
        aviso = cre + timedelta(minutes=15)          # la vela 'creada' cierra 15 min después; el monitor la ve en esa corrida
        out.append(dict(id=f"trampa|{h['creada']}|{tipo}", patron='trampa', tipo=tipo, aviso_utc=aviso, entrada=float(h['entrada']),
                        sl=float(h['sl']), objetivo_aviso=h.get('t1'), limit=True, validez_min=120, vence_utc=cre + timedelta(hours=2),
                        push=h['creada'] < TRAMPA_SIN_PUSH_DESDE, extra={}))     # v17.34: desde el 22-dic 12:10 COL la 🪤 es solo registro
    return out


def sobrescrito(e, todas, llegada):
    """Otro aviso con push entre este aviso y el lector que lo iba a leer → Ale pudo no recibirlo."""
    return any(o is not e and o['push'] and e['aviso_utc'] < o['aviso_utc'] < llegada for o in todas)


def simular(e, m1):
    lg = e['tipo'] == 'LONG'; sg = 1 if lg else -1
    R = abs(e['entrada'] - e['sl'])
    r = dict(riesgo_precio=round(R, 2))
    llegada = lectores_despues(e['aviso_utc'])
    r['llegada_utc'] = llegada.strftime(FMT) if llegada else None
    r['minutos_hasta_llegada'] = round((llegada - e['aviso_utc']).total_seconds() / 60, 1) if llegada else None
    if not llegada or R <= 0:
        r['estado'] = 'sin_datos'; return r
    idx = [i for i, b in enumerate(m1) if b['t'] >= llegada]
    if not idx:
        r['estado'] = 'pendiente'; return r
    i0 = idx[0]
    if m1[i0]['t'] - llegada > timedelta(minutes=30):
        r['estado'] = 'sin_datos'; return r
    px_llegada = m1[i0]['o']
    r['precio_llegada'] = round(px_llegada, 2)
    r['movido_a_favor_al_llegar'] = round(sg * (px_llegada - e['entrada']), 2)      # + = el precio ya se fue a favor (llegó tarde)
    # llenado
    if e['limit']:
        fin = llegada + timedelta(minutes=e['validez_min'])
        if e.get('vence_utc'): fin = min(fin, e['vence_utc'])          # 🪤: válida 8 velas M15 desde su vela
        fill = None
        for i in range(i0, len(m1)):
            b = m1[i]
            if b['t'] > fin:
                break
            if b['l'] <= e['entrada'] <= b['h']:
                fill = i; break
        if fill is None:
            r['estado'] = 'sin_llenar' if (len(m1) and m1[-1]['t'] > fin) else 'orden_viva'
            return r
        px = e['entrada']
    else:
        fill = i0; px = px_llegada
        if sg * (px - e['sl']) <= 0:                     # al llegar el push el precio ya estaba más allá del SL
            r.update(estado='SL_antes_de_llegar', llenado_utc=m1[i0]['t'].strftime(FMT), precio_entrada=round(px, 2), r_resultado=-1.0)
            r['usd'] = round(-abs(px - e['sl']) * USD_POR_DOLAR, 2)
            return r
    r['llenado_utc'] = m1[fill]['t'].strftime(FMT); r['precio_entrada'] = round(px, 2)
    Rr = abs(px - e['sl'])                                # riesgo real desde el precio de entrada
    obj = {m: e['entrada'] + sg * m * R for m in (1, 2, 3)}
    hits = {}; mfe = 0.0; mae = 0.0; sl_t = None
    t_fill = m1[fill]['t']
    vie = t_fill + timedelta(days=(4 - (t_fill - timedelta(hours=5)).weekday()) % 7)
    vie = vie.replace(hour=21, minute=55, second=0)              # viernes 16:55 COL: se cierra antes del fin de semana
    limite = min(t_fill + timedelta(hours=24), vie if vie > t_fill else t_fill + timedelta(hours=24))
    # v17.43 (Ale 24-dic): cierres anticipados por festivo (CME metales) — se cierra ahí, como el viernes
    festivo = None
    for _cf in CIERRES_FESTIVOS:
        _c = datetime.strptime(_cf, FMT).replace(tzinfo=t_fill.tzinfo) - timedelta(minutes=5)
        if t_fill < _c < limite: limite = _c; festivo = _c; break
    ult_px = px
    for i in range(fill, len(m1)):
        b = m1[i]
        if b['t'] >= limite:
            break
        ult_px = b['c']
        fav = sg * ((b['h'] if lg else b['l']) - px); con = sg * (px - (b['l'] if lg else b['h']))
        sl_hit = (b['l'] <= e['sl'] + SPREAD_SL) if lg else (b['h'] >= e['sl'] - SPREAD_SL)   # v17.53: margen de spread del bróker
        if sl_hit and sl_t is None:
            sl_t = b['t']
            mae = max(mae, abs(px - e['sl']))             # si en el mismo minuto tocó SL y objetivo → cuenta SL (peor caso)
            break
        mfe = max(mfe, fav); mae = max(mae, con)
        for m in (1, 2, 3):
            if m not in hits and ((b['h'] >= obj[m]) if lg else (b['l'] <= obj[m])):
                hits[m] = b['t']
        if 3 in hits:
            break
    r['mfe_precio'] = round(mfe, 2); r['mae_precio'] = round(mae, 2)
    for m in (1, 2, 3):
        r[f't{m}_utc'] = hits[m].strftime(FMT) if m in hits else None
    r['sl_utc'] = sl_t.strftime(FMT) if sl_t else None
    if OBJ_PRINCIPAL in hits:
        r['estado'] = 'TP'; dist = abs(obj[OBJ_PRINCIPAL] - px)
        r['r_resultado'] = round(dist / R, 2); r['usd'] = round(dist * USD_POR_DOLAR, 2)
        r['minutos_hasta_resultado'] = round((hits[OBJ_PRINCIPAL] - m1[fill]['t']).total_seconds() / 60)
    elif sl_t:
        r['estado'] = 'SL'; r['r_resultado'] = round(-Rr / R, 2); r['usd'] = round(-Rr * USD_POR_DOLAR, 2)
        r['minutos_hasta_resultado'] = round((sl_t - m1[fill]['t']).total_seconds() / 60)
        r['toco_1R_antes_del_SL'] = 1 in hits
        # ¿después del SL el precio fue al objetivo 2R en las 8 h siguientes? → SL ajustado o entrada temprana
        for b in m1[m1.index(next(x for x in m1 if x['t'] == sl_t)) + 1:]:
            if b['t'] - sl_t > timedelta(hours=8):
                break
            if (b['h'] >= obj[OBJ_PRINCIPAL]) if lg else (b['l'] <= obj[OBJ_PRINCIPAL]):
                r['tp_despues_del_sl'] = b['t'].strftime(FMT); break
    elif m1[-1]['t'] >= limite:
        r['estado'] = 'cierre_festivo' if festivo else ('cierre_viernes' if limite == vie else 'cerrada_24h')
        r['cierre_utc'] = limite.strftime(FMT); r['precio_cierre'] = round(ult_px, 2)
        r['r_resultado'] = round(sg * (ult_px - px) / R, 2); r['usd'] = round(sg * (ult_px - px) * USD_POR_DOLAR, 2)
    else:
        r['estado'] = 'abierta'; r['r_flotante'] = round(sg * (m1[-1]['c'] - px) / R, 2); r['usd_flotante'] = round(sg * (m1[-1]['c'] - px) * USD_POR_DOLAR, 2)
    return r


def diagnostico(e, r):
    d = []
    if r.get('minutos_hasta_llegada') and r['minutos_hasta_llegada'] > 20:
        d.append(f"push llegó {r['minutos_hasta_llegada']:.0f} min después del aviso")
    R = r.get('riesgo_precio') or 0
    mv = r.get('movido_a_favor_al_llegar')
    if mv is not None and R and not e['limit'] and mv >= 0.5 * R:
        d.append(f"ENTRADA TARDÍA: al llegar el precio ya iba ${mv:.1f} a favor ({mv / R:.1f}R)")
    if mv is not None and R and not e['limit'] and mv <= -0.5 * R:
        d.append(f"al llegar el precio iba ${-mv:.1f} en contra ({-mv / R:.1f}R)")
    if r.get('estado') == 'SL' and r.get('tp_despues_del_sl'):
        d.append(f"SL y DESPUÉS fue a 2R ({r['tp_despues_del_sl'][11:16]} UTC): SL muy ajustado o entrada temprana")
    if r.get('estado') == 'SL' and r.get('toco_1R_antes_del_SL'):
        d.append("tocó 1R antes del SL: con breakeven en 1R no se perdía")
    if r.get('estado') in ('cerrada_24h', 'cierre_viernes', 'cierre_festivo') and r.get('t1_utc'):
        d.append("tocó 1R y no llegó a 2R antes del cierre")
    if r.get('estado') == 'SL' and R and r.get('mfe_precio', 0) >= 0.8 * OBJ_PRINCIPAL * R:
        d.append("casi TP: llegó a >= 80% del objetivo y terminó en SL")
    if r.get('estado') == 'TP' and R and r.get('mae_precio', 0) >= 0.8 * R:
        d.append(f"TP pero casi SL: fue ${r['mae_precio']:.1f} en contra (entrada temprana)")
    if r.get('estado') == 'sin_llenar':
        d.append("LIMIT no se llenó")
    if r.get('estado') == 'SL_antes_de_llegar':
        d.append("cuando llegó el push el precio ya había pasado el SL")
    if e.get('sobrescrito'):
        d.append("⚠️ otro aviso lo reemplazó antes de que el lector lo leyera: puede que no te haya llegado")
    return d


# v17.35 (22-dic): ETAPAS — un patrón se mide por versión. Una entrada anterior a un cambio importante se marca "(antes de …)"
# y queda separada en el marcador; las propuestas de pausar se basan solo en la etapa actual.
ETAPAS = {
    'zona_choch': [('2026-12-17 23:30:00', 'v17.25/26: CHoCH real, dirección por desplazamiento, macro'),
                   ('2026-12-22 16:40:00', 'v17.33: zonas a <= $15')],
    'barrida_profunda': [('2026-12-22 16:40:00', 'v17.33: entrada mixta')],
}
INACTIVOS = {'doble_suelo_techo', 'trampa'}     # ya no mandan push (apagado 17-dic / solo registro desde 22-dic)
def etapa(patron, aviso_utc):
    cortes = ETAPAS.get(patron, [])
    if not cortes or aviso_utc >= cortes[-1][0]:
        return ''
    sig = next(c for c in cortes if aviso_utc < c[0])
    return f" (antes de {sig[1].split(':')[0]})"


# v17.43: cierres anticipados de CME metales (UTC). 24-dic-2026 13:45 ET; 31-dic cierre normal antes del 1-ene (cerrado); 25-mar-2027 antes de Viernes Santo.
CIERRES_FESTIVOS = _mk.cierres_largos()   # v17.45: una sola lista de festivos, en mercado.py

# v17.53 (Ale 27-dic: "muchas veces cierra antes la entrada por el spread"): el SL cuenta como tocado si el precio llega a $0.50 o menos de él.
SPREAD_SL = 0.50

NOMBRES = { 'upthrust': '🔻 Upthrust (falsa ruptura de techo 4H)', 'spring': '🔺 Spring (falsa ruptura de soporte 4H, registro)', 'triple_piso': '🛑 Triple piso (registro)', 'triple_techo': '🛑 Triple techo (registro)', 'barrida_cierre': '🎣 Barrida + cierre de vuelta', 'barrida_asia': '🌏 Barrida de Asia', 'barrida_rango': '🔄 Barrida del rango', 'rompimiento_fallido': '↩️ Rompimiento fallido', 'doble_techo': '🔝 Doble techo', 'doble_ruptura': '🔝 Doble techo/piso (ruptura del cuello)', 'doble_retest': '🔝 Doble techo/piso (retest del cuello)', 'flip_lateral': '🔄 Flip (descartado por lateral)', 'flip_confirmacion': '🔄 Flip + confirmación','zona_choch': '⚡ Zona+CHoCH', 'nivel_clave': '🔑 Nivel clave', 'nivel_dentro': '🔑 Rechazo desde adentro',
           'barrida_profunda': '🧹 Barrida', 'trampa': '🪤 Trampa', 'doble_suelo_techo': '👀🧪 Doble suelo/techo (apagado 17-dic)', 'nivel_dentro_temprana': '🔑 Entrada temprana'}
def nombre(p):
    if p.startswith('fig_'):
        return ('👤 ' if '_HCH_' in p else '🚩 ' if '_BANDERA_' in p else '🔺 ') + p[4:].replace('_', ' ')
    return NOMBRES.get(p, p)


def resumen(filas):
    cer = [f for f in filas if f.get('estado') in ('TP', 'SL', 'SL_antes_de_llegar', 'cerrada_24h', 'cierre_viernes', 'cierre_festivo')]
    tp = sum(f['estado'] == 'TP' for f in cer); sl = sum(f['estado'] in ('SL', 'SL_antes_de_llegar') for f in cer)
    return dict(entradas=len(filas), llenadas=sum('llenado_utc' in f for f in filas), tp=tp, sl=sl,
                abiertas=sum(f.get('estado') == 'abierta' for f in filas), sin_llenar=sum(f.get('estado') == 'sin_llenar' for f in filas),
                r=round(sum(f.get('r_resultado', 0) for f in cer), 2), usd=round(sum(f.get('usd', 0) for f in cer), 2),
                pct_tp=round(100 * tp / len(cer)) if cer else None)



# ── v17.41: HALLAZGOS ABIERTOS (Ale 24-dic): recorre cada dato de la 'foto' de las entradas cerradas y marca
# cualquier grupo (>= 15 cerradas) que gane o pierda >= 0.15R por trade frente al promedio de su dirección,
# con el mismo signo en las dos mitades del periodo. LONG y SHORT por separado. Son PISTAS para revisar, no reglas.
def _cubo(k, v):
    if v is None or v == []: return None
    if isinstance(v, bool) or isinstance(v, str): return str(v)
    if isinstance(v, list): return ','.join(map(str, v))
    if k in ('d_pdh', 'd_pdl', 'd_asia_hi', 'd_asia_lo', 'd_entrada'):
        return '<-15' if v < -15 else '-15..-5' if v < -5 else '-5..5' if v <= 5 else '5..15' if v <= 15 else '>15'
    if k == 'pos8h': return 'tercio bajo' if v < 0.33 else 'tercio medio' if v <= 0.66 else 'tercio alto'
    if k == 'rango8h': return '<$25' if v < 25 else '$25-50' if v < 50 else '>$50'
    if k == 'riesgo_atr': return '<0.3 ATR' if v < 0.3 else '0.3-0.6 ATR' if v <= 0.6 else '>0.6 ATR'
    if k == 'riesgo': return '<$5' if v < 5 else '$5-10' if v < 10 else '$10-20' if v < 20 else '>$20'
    if k in ('eql', 'eqh'): return '0' if not v else '1-5' if v <= 5 else '>5'
    if k == 'compresion': return 'sí'
    if k == 'hora_col': return f"{v[:2]}h"
    return None


def _dims(f):
    out = {}
    fo = f.get('foto') or {}
    for k, v in fo.items():
        if k in ('velas15', 'precio', 'atr_h4', 'senal'): continue
        if k == 'nivel4h' and isinstance(v, dict):
            out['nivel4h.papel'] = v.get('papel')
            if v.get('dist') is not None: out['nivel4h.dist'] = 'dentro' if v['dist'] == 0 else '<=$5' if v['dist'] <= 5 else '>$5'
            if v.get('prob_rechazo') is not None: out['nivel4h.prob'] = '>=0.7' if v['prob_rechazo'] >= 0.7 else '<0.7'
            out['nivel4h.cambio_papel'] = str(bool(v.get('cambio_a_techo') or v.get('cambio_a_piso')))
            continue
        if k == 'noticia':
            out['noticia'] = 'ninguna 24h' if not v else (f"{v.get('cat')} <=60min" if abs(v.get('min', 9999)) <= 60 else 'evento 1-24h')
            continue
        c = _cubo(k, v)
        if c is not None: out[k] = c
    for k, v in (f.get('im') or {}).items():
        if k in ('eurusd', 'tip'): out['im.' + k] = v
    for k, v in (f.get('ctx') or {}).items():
        if isinstance(v, bool): out['ctx.' + k] = str(v)
    out['patron'] = f.get('patron')
    return out


def hallazgos_abiertos(filas, min_n=15, lift=0.15):
    cer = [f for f in filas if f.get('foto') and f.get('estado') in ('TP', 'SL', 'SL_antes_de_llegar', 'cerrada_24h', 'cierre_viernes', 'cierre_festivo') and f.get('r_resultado') is not None]
    res = []
    for dr in ('LONG', 'SHORT'):
        g = sorted([f for f in cer if f['tipo'] == dr], key=lambda f: f['aviso_utc'])
        if len(g) < 2 * min_n: continue
        base = sum(f['r_resultado'] for f in g) / len(g); mitad = g[len(g) // 2]['aviso_utc']
        grupos = {}
        for f in g:
            for k, v in _dims(f).items(): grupos.setdefault((k, v), []).append(f)
        for (k, v), xs in grupos.items():
            if len(xs) < min_n or len(xs) == len(g): continue
            r = sum(f['r_resultado'] for f in xs) / len(xs)
            a = [f['r_resultado'] for f in xs if f['aviso_utc'] < mitad]; b = [f['r_resultado'] for f in xs if f['aviso_utc'] >= mitad]
            if not a or not b: continue
            la = sum(a) / len(a) - base; lb = sum(b) / len(b) - base
            if abs(r - base) >= lift and la * lb > 0 and (la > 0) == (r > base):
                res.append(dict(dir=dr, dato=k, valor=v, n=len(xs), tp=sum(f['estado'] == 'TP' for f in xs), r_por_trade=round(r, 2),
                                base=round(base, 2), diferencia=round(r - base, 2), mitad1=round(sum(a) / len(a), 2), n1=len(a),
                                mitad2=round(sum(b) / len(b), 2), n2=len(b)))
    res.sort(key=lambda h: -abs(h['diferencia']) * h['n'] ** 0.5)
    return dict(actualizado=AHORA.strftime(FMT), cerradas_con_foto=len(cer), regla=f'>= {min_n} cerradas, |diferencia| >= {lift}R, mismo signo en ambas mitades',
                hallazgos=res[:30])

def main():
    est = cargar('diario_estado.json', {})
    if not toca_correr(est):
        print('diario: no toca'); return
    if (AHORA - timedelta(hours=5)).strftime('%Y-%m-%d') in _mk.DIAS_SIN_MERCADO and not os.environ.get('FORZAR'):
        print('diario: día sin mercado (festivo) — no corre'); return   # v17.44
    sig = cargar('signal.json', {})
    u = sig.get('ultima_senal') or {}
    try:
        if u.get('ts') and (AHORA - datetime.strptime(u['ts'][:19], '%Y-%m-%dT%H:%M:%S')).total_seconds() < 180 and not FORZAR:
            print('diario: el monitor acaba de mandar una señal; espero a la próxima corrida para no taparla'); return
    except Exception:
        pass
    m1 = velas_m1()
    if not m1:
        print('diario: sin velas M1'); return
    previo = {f['id']: f for f in cargar('diario_resultados.json', {}).get('entradas', [])}
    todas = entradas()
    desde = m1[0]['t']
    filas = []
    for e in sorted(todas, key=lambda x: x['aviso_utc']):
        old = previo.get(e['id'])
        if old and old.get('estado') in ('TP', 'SL', 'sin_llenar', 'SL_antes_de_llegar', 'cerrada_24h', 'cierre_viernes', 'cierre_festivo', 'sin_datos'):
            filas.append(old); continue
        if e['aviso_utc'] < desde:                       # fuera de las velas M1 disponibles
            if old: filas.append(old)
            continue
        if e['aviso_utc'] > AHORA:
            continue
        llegada = lectores_despues(e['aviso_utc'])
        e['sobrescrito'] = bool(llegada) and e['push'] and sobrescrito(e, todas, llegada)
        r = simular(e, m1)
        f = dict(id=e['id'], patron=e['patron'], nombre=nombre(e['patron']), tipo=e['tipo'], push=e['push'],
                 aviso_utc=e['aviso_utc'].strftime(FMT), aviso_col=(e['aviso_utc'] - timedelta(hours=5)).strftime('%Y-%m-%d %H:%M'),
                 entrada_aviso=e['entrada'], sl=e['sl'], limit=e['limit'], objetivo_aviso=e['objetivo_aviso'], **r, **e['extra'])
        f['diagnostico'] = diagnostico(e, r)
        filas.append(f)
    for f in filas:
        f['etapa'] = etapa(f['patron'], f['aviso_utc'])
        f['nombre'] = nombre(f['patron'])
    filas.sort(key=lambda f: f['aviso_utc'])
    # "hoy" = desde el corte anterior (17:00 COL del día hábil anterior; el lunes incluye la apertura del domingo)
    hoy_ini = (COL.replace(hour=17, minute=0, second=0, microsecond=0) - timedelta(days=3 if COL.weekday() == 0 else 1)) + timedelta(hours=5)
    con_push = [f for f in filas if f['push']]
    dia = [f for f in con_push if datetime.strptime(f['aviso_utc'], FMT) >= hoy_ini]
    sem = [f for f in con_push if datetime.strptime(f['aviso_utc'], FMT) >= AHORA - timedelta(days=7)]
    res_dia = resumen(dia); res_sem = resumen(sem)
    por = {}
    for f in con_push:
        por.setdefault(f['patron'] + f.get('etapa', ''), []).append(f)
    acum = {p: resumen(v) for p, v in por.items()}
    # hallazgos (loop de ingeniería): conteo de diagnósticos en 7 días
    from collections import Counter
    cnt = Counter()
    for f in sem:
        if f.get('etapa'): continue
        for d in f.get('diagnostico', []):
            k = d.split(':')[0].split(' (')[0]
            cnt[(f['patron'], k)] += 1
    hallazgos = [f"{nombre(p)}: {k} ×{n}" for (p, k), n in cnt.most_common(8)]
    out = dict(actualizado=AHORA.strftime(FMT), reglas=dict(usd_por_dolar=USD_POR_DOLAR, objetivo_principal=f'{OBJ_PRINCIPAL}R', velas='1 minuto Twelve Data UTC',
               mismo_minuto='cuenta SL', llegada='primer lector programado después del aviso'),
               dia=dict(desde_utc=hoy_ini.strftime(FMT), **res_dia), semana=res_sem, acumulado_por_patron=acum, hallazgos_7d=hallazgos, entradas=filas)
    json.dump(out, open('diario_resultados.json', 'w'), ensure_ascii=False, indent=1)
    # ── MARCADOR POR PATRÓN: enviadas vs funcionaron (se acumula; una foto por día en 'historial') ──
    def _marca(lst):
        env = len(lst); lle = sum('llenado_utc' in f for f in lst)
        cer = [f for f in lst if f.get('estado') in ('TP', 'SL', 'SL_antes_de_llegar', 'cerrada_24h', 'cierre_viernes', 'cierre_festivo')]
        tp = sum(f['estado'] == 'TP' for f in cer); sl = sum(f['estado'] in ('SL', 'SL_antes_de_llegar') for f in cer)
        r = round(sum(f.get('r_resultado', 0) for f in cer), 2)
        m = dict(enviadas=env, llenadas=lle, pct_llenadas=round(100 * lle / env) if env else None,
                 sin_llenar=sum(f.get('estado') == 'sin_llenar' for f in lst), abiertas=sum(f.get('estado') == 'abierta' for f in lst),
                 cerradas=len(cer), tp=tp, sl=sl, pct_tp=round(100 * tp / len(cer)) if cer else None,
                 r_total=r, r_por_trade=round(r / len(cer), 2) if cer else None, usd=round(sum(f.get('usd', 0) for f in cer), 2),
                 primera=min(f['aviso_col'] for f in lst) if lst else None, ultima=max(f['aviso_col'] for f in lst) if lst else None)
        av = []
        if env >= 6 and m['pct_llenadas'] is not None and m['pct_llenadas'] < 25: av.append(f"casi nunca se llena ({lle} de {env})")
        if len(cer) >= 8 and m['r_por_trade'] is not None and m['r_por_trade'] < -0.2: av.append(f"pierde ({m['r_por_trade']:+.2f}R por trade en {len(cer)})")
        if len(cer) >= 8 and m['r_por_trade'] is not None and m['r_por_trade'] >= 0.3: av.append(f"funciona ({m['pct_tp']}% TP, {m['r_por_trade']:+.2f}R por trade)")
        if len(cer) < 8: av.append(f"pocos casos cerrados ({len(cer)}), seguir midiendo")
        m['estado'] = ' · '.join(av)
        return m
    grupos = {}
    for f in filas:
        grupos.setdefault((f['patron'] + f.get('etapa', ''), f['push']), []).append(f)
    marc = cargar('marcador_patrones.json', {})
    tabla = {}
    for (pat, push), lst in sorted(grupos.items()):
        _base = pat.split(' (antes de')[0]; _et = pat[len(_base):]
        tabla[pat + ('' if push else ' (sin push)')] = dict(nombre=nombre(_base) + _et, push=push, etapa_actual=(not _et) and _base not in INACTIVOS, **_marca(lst))
    def _clave_p(f): return f['patron'] + ('' if f['push'] else ' (sin push)')
    por_dia, por_sem = {}, {}
    for f in filas:
        d0 = datetime.strptime(f['aviso_col'], '%Y-%m-%d %H:%M')
        dia_k = d0.strftime('%Y-%m-%d')
        sem_k = (d0 - timedelta(days=(d0.weekday() + 1) % 7)).strftime('%Y-%m-%d')   # semana de trading: domingo apertura → viernes
        por_dia.setdefault(dia_k, {}).setdefault(_clave_p(f), []).append(f)
        por_sem.setdefault(sem_k, {}).setdefault(_clave_p(f), []).append(f)
    def _corto(lst):
        m = _marca(lst); return {k: m[k] for k in ('enviadas', 'llenadas', 'sin_llenar', 'abiertas', 'tp', 'sl', 'r_total', 'usd')}
    vista_dia = {k: {pp: _corto(l) for pp, l in sorted(v.items())} for k, v in sorted(por_dia.items())}
    vista_sem = {('semana del ' + k): {pp: _corto(l) for pp, l in sorted(v.items())} for k, v in sorted(por_sem.items())}
    for vista in (vista_dia, vista_sem):
        for k, v in vista.items():
            conp = [x for pp, x in v.items() if not pp.endswith('(sin push)')]
            v['TOTAL (con push)'] = {c: round(sum(x[c] for x in conp), 2) for c in ('enviadas', 'llenadas', 'sin_llenar', 'abiertas', 'tp', 'sl', 'r_total', 'usd')}
    hist = marc.get('historial', [])
    hoy_s = COL.strftime('%Y-%m-%d')
    hist = [h for h in hist if h.get('fecha') != hoy_s] + [dict(fecha=hoy_s, tabla={k: {x: v[x] for x in ('enviadas', 'llenadas', 'tp', 'sl', 'r_total')} for k, v in tabla.items()})]
    json.dump(dict(actualizado=AHORA.strftime(FMT), explicacion='enviadas = avisos con push; llenadas = se ejecutó la entrada; TP = llegó a 2R; SL; r_por_trade sobre cerradas. "(sin push)" = se registra pero no te llega.',
                   desde=min(f['aviso_col'] for f in filas) if filas else None, patrones=tabla, por_semana=vista_sem, por_dia=vista_dia,
                   historial=hist[-400:]), open('marcador_patrones.json', 'w'), ensure_ascii=False, indent=1)

    cols = ['aviso_col', 'nombre', 'tipo', 'push', 'entrada_aviso', 'sl', 'riesgo_precio', 'limit', 'llegada_utc', 'precio_llegada', 'movido_a_favor_al_llegar',
            'llenado_utc', 'precio_entrada', 'estado', 'r_resultado', 'usd', 'r_flotante', 'usd_flotante', 't1_utc', 't2_utc', 't3_utc', 'sl_utc',
            'minutos_hasta_resultado', 'mfe_precio', 'mae_precio', 'tp_despues_del_sl', 'diagnostico']
    with open('diario_resultados.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for f in filas:
            w.writerow({**f, 'diagnostico': ' | '.join(f.get('diagnostico', []))})
    # resumen legible
    L = [f"# Diario XAUUSD — {COL:%Y-%m-%d} (corte {COL:%H:%M} COL)", '',
         f"**Hoy** (desde {(hoy_ini - timedelta(hours=5)):%a %H:%M} COL): {res_dia['entradas']} entradas · ✅ {res_dia['tp']} TP · ❌ {res_dia['sl']} SL · ⏳ {res_dia['abiertas']} abiertas · {res_dia['sin_llenar']} sin llenar · {res_dia['r']:+.2f}R · ${res_dia['usd']:+,.0f}",
         f"**7 días:** {res_sem['entradas']} entradas · ✅ {res_sem['tp']} · ❌ {res_sem['sl']} · {res_sem['r']:+.2f}R · ${res_sem['usd']:+,.0f}" + (f" · {res_sem['pct_tp']}% TP" if res_sem['pct_tp'] is not None else ''), '',
         '## Entradas de hoy', '']
    for f in [x for x in filas if datetime.strptime(x['aviso_utc'], FMT) >= hoy_ini]:
        L.append(f"- {f['aviso_col'][11:]} COL {f['nombre']} {f['tipo']}{'' if f['push'] else ' (sin push)'} | entrada {f['entrada_aviso']} SL {f['sl']} → **{f.get('estado')}** "
                 + (f"{f.get('r_resultado', f.get('r_flotante', 0)):+.2f}R ${f.get('usd', f.get('usd_flotante', 0)):+,.0f}" if f.get('estado') not in ('sin_llenar', 'orden_viva', 'pendiente') else '')
                 + ('' if not f.get('diagnostico') else ' — ' + '; '.join(f['diagnostico'])))
    L += ['', '## Hallazgos 7 días (para mejorar el sistema)', ''] + [f"- {h}" for h in hallazgos] + ['', '## Acumulado por patrón (con push)', '']
    for p, a in sorted(acum.items()):
        L.append(f"- {nombre(p.split(' (antes de')[0]) + p[len(p.split(' (antes de')[0]):]}: {a['entradas']} entradas, {a['tp']} TP / {a['sl']} SL, {a['r']:+.2f}R, ${a['usd']:+,.0f}")
    L += ['', '## Por semana (todas las entradas con push)', '', '| Semana (dom→vie) | Enviadas | Llenadas | Sin llenar | TP | SL | Abiertas | R | $ |', '|---|---|---|---|---|---|---|---|---|']
    for k, v in vista_sem.items():
        t_ = v['TOTAL (con push)']
        L.append(f"| {k[11:]} | {t_['enviadas']} | {t_['llenadas']} | {t_['sin_llenar']} | {t_['tp']} | {t_['sl']} | {t_['abiertas']} | {t_['r_total']:+.2f} | {t_['usd']:+,.0f} |")
    L += ['', '## Por día (todas las entradas con push)', '', '| Día | Enviadas | Llenadas | Sin llenar | TP | SL | Abiertas | R | $ |', '|---|---|---|---|---|---|---|---|---|']
    for k, v in vista_dia.items():
        t_ = v['TOTAL (con push)']
        L.append(f"| {k} | {t_['enviadas']} | {t_['llenadas']} | {t_['sin_llenar']} | {t_['tp']} | {t_['sl']} | {t_['abiertas']} | {t_['r_total']:+.2f} | {t_['usd']:+,.0f} |")
    L += ['', '## Marcador por patrón (desde el 15-dic: enviadas vs funcionaron)', '',
          '| Patrón | Enviadas | Llenadas | TP | SL | Abiertas | % TP | R por trade | $ | Estado |', '|---|---|---|---|---|---|---|---|---|---|']
    for k, m in tabla.items():
        L.append(f"| {m['nombre']}{'' if m['push'] else ' (sin push)'} | {m['enviadas']} | {m['llenadas']} ({m['pct_llenadas']}%) | {m['tp']} | {m['sl']} | {m['abiertas']} | "
                 f"{m['pct_tp'] if m['pct_tp'] is not None else '-'} | {m['r_por_trade'] if m['r_por_trade'] is not None else '-'} | {m['usd']:+,.0f} | {m['estado']} |")
    # v17.41: hallazgos abiertos (pistas automáticas a partir de la foto de cada entrada)
    try:
        _ha = hallazgos_abiertos(filas)
        json.dump(_ha, open('hallazgos_abiertos.json', 'w'), ensure_ascii=False, indent=1)
        L += ['', f"## Hallazgos abiertos ({_ha['cerradas_con_foto']} entradas cerradas con foto · {_ha['regla']})", '']
        if _ha['hallazgos']:
            L += ['| Dir | Dato | Valor | Casos | TP | R/trade | Promedio dir | Diferencia | 1ª mitad | 2ª mitad |', '|---|---|---|---|---|---|---|---|---|---|']
            for h in _ha['hallazgos']:
                L.append(f"| {h['dir']} | {h['dato']} | {h['valor']} | {h['n']} | {h['tp']} | {h['r_por_trade']:+.2f} | {h['base']:+.2f} | {h['diferencia']:+.2f} | {h['mitad1']:+.2f} ({h['n1']}) | {h['mitad2']:+.2f} ({h['n2']}) |")
        else:
            L.append('- Todavía no hay suficientes entradas cerradas con foto (se necesitan >= 30 por dirección).')
    except Exception as _e_ha:
        print('hallazgos abiertos: error', _e_ha)
    # v17.39: intermercado (EUR/USD intradía y TIP diario) — solo registro, se mide antes de usarlo como confluencia
    L += ['', '## Intermercado (desde 23-dic, todas las entradas cerradas con y sin push)', '',
          '| Dirección | Filtro | Estado | Cerradas | TP | SL | R por trade |', '|---|---|---|---|---|---|---|']
    _cer = [f for f in filas if f.get('im') and f.get('estado') in ('TP', 'SL', 'SL_antes_de_llegar', 'cerrada_24h', 'cierre_viernes', 'cierre_festivo') and f.get('r_resultado') is not None]
    for _dir in ('SHORT', 'LONG'):
        for _fil, _nom in (('tip', 'TIP (tasas reales)'), ('eurusd', 'EUR/USD (dólar)')):
            for _est in ('favor', 'contra', 'neutro'):
                _g = [f for f in _cer if f['tipo'] == _dir and f['im'].get(_fil) == _est]
                if not _g: continue
                L.append(f"| {_dir} | {_nom} | {_est} | {len(_g)} | {sum(f['estado'] == 'TP' for f in _g)} | {sum(f['estado'] in ('SL', 'SL_antes_de_llegar') for f in _g)} | {sum(f['r_resultado'] for f in _g) / len(_g):+.2f} |")
    if not _cer: L.append('| — | — | sin entradas cerradas todavía | 0 | | | |')
    open('diario_analisis.md', 'w').write('\n'.join(L) + '\n')
    # push del día
    ICON = {'TP': '✅ TP 2R', 'SL': '❌ SL', 'SL_antes_de_llegar': '❌ SL (antes de llegar el push)', 'abierta': '⏳ abierta',
            'sin_llenar': '⌛ no se llenó', 'orden_viva': '⌛ LIMIT viva', 'cerrada_24h': '🔒 cerrada 24 h', 'cierre_viernes': '🔒 cierre viernes', 'cierre_festivo': '🔒 cierre festivo',
            'pendiente': '… pendiente', 'sin_datos': '? sin datos'}
    DIAS = ['lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom']
    lineas = [f"Corte {COL:%H:%M} COL · velas de 1 min · $10 por $1 de precio", '']
    for n, f in enumerate(dia, 1):
        lg = f['tipo'] == 'LONG'; R = f.get('riesgo_precio') or abs(f['entrada_aviso'] - f['sl']); sg = 1 if lg else -1
        t_av = datetime.strptime(f['aviso_col'], '%Y-%m-%d %H:%M')
        cuando = t_av.strftime('%H:%M') if t_av.date() == COL.date() else f"{DIAS[t_av.weekday()]} {t_av:%H:%M}"
        nom = f['nombre'].replace(' SHORT', '').replace(' LONG', '').replace('TRIANGULO', 'Triángulo')
        est_ = f.get('estado'); rr = f.get('r_resultado', f.get('r_flotante')); usd = f.get('usd', f.get('usd_flotante'))
        res = ICON.get(est_, est_) + (f" {rr:+.2f}R (${usd:+,.0f})" if rr is not None and est_ not in ('sin_llenar', 'orden_viva') else '')
        lineas.append(f"{n}. {f['tipo']} {cuando} COL {nom}{' LIMIT' if f.get('limit') else ''}")
        lineas.append(f"   E {f['entrada_aviso']:.2f} | SL {f['sl']:.2f} | T1 {f['entrada_aviso'] + sg * R:.2f} | T2 {f['entrada_aviso'] + sg * 2 * R:.2f}")
        lineas.append(f"   → {res}" + (f" · {f['diagnostico'][0]}" if f.get('diagnostico') and est_ != 'sin_llenar' else ''))
    if not dia:
        lineas.append('Sin entradas enviadas hoy.')
    # v17.50 (Ale 27-dic): entradas que una regla FRENÓ y qué habría pasado — se leen cada día
    try:
        # v17.58 (Ale 29-dic): la misma entrada (dirección + entrada + SL) frenada en varias corridas se cuenta UNA vez
        def _llave_bq(f): return (f['tipo'], round(f['entrada_aviso'], 1), round(f['sl'], 1))
        def _regla(txt): return txt.split(':')[0].split(' (')[0].strip()   # sin la hora: «contra la dirección 15m (LONG desde 23:…)» → una sola regla
        _vis = set(); _bq = []
        for f in filas:
            if f.get('bloqueada') and datetime.strptime(f['aviso_utc'], FMT) >= hoy_ini - timedelta(hours=24) and _llave_bq(f) not in _vis:
                _vis.add(_llave_bq(f)); _bq.append(f)
        if _bq:
            lineas.append(''); lineas.append(f"🚫 Bloqueadas (últimas 24 h): {len(_bq)}")
            for f in _bq[-8:]:
                _t = datetime.strptime(f['aviso_col'], '%Y-%m-%d %H:%M'); _cu = _t.strftime('%H:%M') if _t.date() == COL.date() else f"{DIAS[_t.weekday()]} {_t:%H:%M}"
                _es = f.get('estado'); _rr = f.get('r_resultado', f.get('r_flotante'))
                lineas.append(f"• {f['tipo']} {_cu} COL {f['nombre'].replace(' (sin push)', '')} E {f['entrada_aviso']:.2f} SL {f['sl']:.2f} — frenada por «{f['bloqueada']}» → "
                              + ICON.get(_es, str(_es)) + (f" {_rr:+.2f}R" if _rr is not None and _es not in ('sin_llenar', 'orden_viva') else ''))
            _cb = [f for f in _bq if f.get('r_resultado') is not None]
            if _cb:
                lineas.append(f"   Si hubieran salido: {sum(f['r_resultado'] for f in _cb):+.2f}R en {len(_cb)} cerradas ({sum(f['estado'] == 'TP' for f in _cb)} TP / {sum(f['estado'] in ('SL', 'SL_antes_de_llegar') for f in _cb)} SL)")
        out['bloqueadas_24h'] = [{k: f.get(k) for k in ('aviso_col', 'nombre', 'tipo', 'entrada_aviso', 'sl', 'bloqueada', 'estado', 'r_resultado')} for f in _bq]
        # marcador por regla (todo el historial de bloqueos)
        _reg = {}; _vis2 = set()
        for f in filas:
            if f.get('bloqueada') and f.get('r_resultado') is not None:
                if _llave_bq(f) in _vis2: continue
                _vis2.add(_llave_bq(f))
                _k = _regla(f['bloqueada'])
                _m = _reg.setdefault(_k, dict(cerradas=0, tp=0, sl=0, r=0.0)); _m['cerradas'] += 1; _m['r'] = round(_m['r'] + f['r_resultado'], 2)
                _m['tp'] += f['estado'] == 'TP'; _m['sl'] += f['estado'] in ('SL', 'SL_antes_de_llegar')
        out['marcador_reglas'] = _reg
        if _reg:
            lineas.append('🚫 Marcador de reglas (lo que frenaron, desde el 27-dic): ' + ' | '.join(f"{k}: {m['cerradas']} cerradas, {m['tp']} TP/{m['sl']} SL, {m['r']:+.1f}R" for k, m in _reg.items()))
        json.dump(out, open('diario_resultados.json', 'w'), ensure_ascii=False, indent=1)
    except Exception as _e_bq:
        print('bloqueadas:', _e_bq)
    lineas.append('')
    # v17.36: ¿el monitor usó la vela de 15 min al día? (retraso <= 5 min = al día)
    try:
        _lat = [l for l in cargar('latencia_log.json', []) if l.get('retraso_min') is not None and datetime.strptime(l['ts'], FMT) >= AHORA - timedelta(hours=24)]
        if _lat:
            _ok = sum(l['retraso_min'] <= 5 for l in _lat)
            lineas.append(f"⏱ Velas 15m al día: {_ok}/{len(_lat)} corridas ({100*_ok/len(_lat):.0f}%) · retraso máx {max(l['retraso_min'] for l in _lat):.0f} min")
            out['latencia_24h'] = dict(corridas=len(_lat), al_dia=_ok, retraso_max=max(l['retraso_min'] for l in _lat))
            json.dump(out, open('diario_resultados.json', 'w'), ensure_ascii=False, indent=1)
    except Exception as _e:
        print('latencia:', _e)
    lineas.append(f"7 días: ✅ {res_sem['tp']} TP · ❌ {res_sem['sl']} SL · {res_sem['r']:+.2f}R · ${res_sem['usd']:+,.0f}")
    _al = [f"{m['nombre']}: {m['estado'].split(' · ')[0]}" for m in tabla.values() if m['push'] and m.get('etapa_actual') and m['estado'] and not m['estado'].startswith('pocos casos')]
    lineas.append('📋 Marcador (versión actual): ' + ' | '.join(f"{m['nombre']} {m['enviadas']} env/{m['llenadas']} llen/{m['tp']} TP/{m['sl']} SL" for m in tabla.values() if m['push'] and m.get('etapa_actual')))
    if _al:
        lineas.append('⚠️ ' + ' | '.join(_al))
    titulo = f"📊 DIARIO XAUUSD — hoy ✅ {res_dia['tp']} TP / ❌ {res_dia['sl']} SL / ⏳ {res_dia['abiertas']} ({res_dia['r']:+.1f}R, ${res_dia['usd']:+,.0f})"
    sig['ultima_senal'] = dict(ts=AHORA.strftime('%Y-%m-%dT%H:%M:%SZ'), title=titulo, message='\n'.join(lineas))
    json.dump(sig, open('signal.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    est['ultima_fecha'] = COL.strftime('%Y-%m-%d'); est['ultima_corrida_utc'] = AHORA.strftime(FMT)
    json.dump(est, open('diario_estado.json', 'w'))
    print(titulo); print('\n'.join(lineas))


if __name__ == '__main__':
    main()
