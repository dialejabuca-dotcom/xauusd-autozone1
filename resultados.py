"""📊 RESULTADO SEMANAL REAL (v17.25) — corre en el WATCHER después del monitor.

Cuándo: el primer run del domingo desde las 22:00 UTC (17:00 COL, apertura del mercado), una vez por semana.
También con FORZAR=1 (prueba manual).

Qué hace:
 1. Lee senales_log.json (cada señal que el sistema mandó: patrón, LONG/SHORT, entrada, SL, TP) de los últimos 7 días
    y el historial de la 🪤 trampa (signal.json['trampa']['historial']).
 2. Baja las velas M5 reales de Twelve Data (1 crédito) y simula cada señal tal como llegó:
    LIMIT → se llena solo si el precio toca la entrada dentro de su validez; luego gana si toca TP antes que SL
    (si ambos en la misma vela de 5 min cuenta como SL, criterio conservador). Máximo 24 h abierta.
 3. Escribe resultados.json (semana + acumulado por patrón), actualiza patrones.json['patrones'][x]['real'] y
    APAGA un patrón con >=15 trades cerrados y menos de -0.20R por trade (queda anotado el porqué).
 4. Deja el push en signal.json['ultima_senal'] para que la tarea de Claude lo mande.
"""
import json, os, subprocess, sys
from datetime import datetime, timedelta, timezone

FMT = '%Y-%m-%d %H:%M:%S'
AHORA = datetime.now(timezone.utc)
TD_KEY = os.environ.get('TD_KEY', '')
FORZAR = os.environ.get('FORZAR') == '1'


def cargar(path, defecto):
    try:
        return json.load(open(path))
    except Exception:
        return defecto


def toca_correr(res):
    if FORZAR:
        return True
    if not (AHORA.weekday() == 6 and AHORA.hour >= 22):
        return False
    if res.get('ultima_semana') == AHORA.strftime('%Y-%m-%d'):
        return False
    try:   # si el monitor acaba de mandar una señal en este mismo run, el reporte espera al siguiente (15 min)
        u = cargar('signal.json', {}).get('ultima_senal', {})
        if AHORA - datetime.strptime(u.get('ts', ''), '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc) < timedelta(minutes=3):
            return False
    except Exception:
        pass
    return True


def velas_m5():
    r = subprocess.run(['curl', '-s', '--max-time', '30',
                        f'https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval=5min&outputsize=2300&timezone=UTC&apikey={TD_KEY}'],
                       capture_output=True, text=True)
    import mercado as _mk
    v = _mk.filtrar(json.loads(r.stdout)['values'], '5min')   # v17.44
    return [dict(t=datetime.strptime(x['datetime'], FMT).replace(tzinfo=timezone.utc),
                 h=float(x['high']), l=float(x['low']), c=float(x['close'])) for x in reversed(v)]


def simular(s, m5):
    """Devuelve (estado, R): estado en TP / SL / sin_llenar / abierta."""
    t0 = datetime.strptime(s['ts'], FMT).replace(tzinfo=timezone.utc)
    lg = s['tipo'] == 'LONG'; e, sl, tp = s['entrada'], s['sl'], s['tp']
    R = abs(e - sl)
    if R <= 0:
        return 'sin_llenar', 0.0
    barras = [b for b in m5 if b['t'] >= t0]
    if not barras:
        return 'abierta', 0.0
    fill = None
    if s.get('limit'):
        lim = t0 + timedelta(minutes=s.get('validez_min', 120))
        for i, b in enumerate(barras):
            if b['t'] > lim:
                break
            if b['l'] <= e <= b['h']:
                fill = i; break
        if fill is None:
            return 'sin_llenar', 0.0
    else:
        fill = 0
    for j, b in enumerate(barras[fill:fill + 288]):
        if (lg and b['l'] <= sl + 0.50) or ((not lg) and b['h'] >= sl - 0.50):   # v17.53: margen de spread $0.50 (Ale 27-dic)
            return 'SL', -1.0
        if j > 0 or not s.get('limit'):
            if (lg and b['h'] >= tp) or ((not lg) and b['l'] <= tp):
                return 'TP', round(abs(tp - e) / R, 2)
    if len(barras) - fill < 288:
        return 'abierta', 0.0
    ult = barras[min(fill + 287, len(barras) - 1)]['c']
    return 'cerrada_24h', round(((ult - e) if lg else (e - ult)) / R, 2)


def main():
    res = cargar('resultados.json', {})
    if not toca_correr(res):
        print('resultados: no toca (solo domingo >=22:00 UTC, una vez por semana)')
        return
    log = cargar('senales_log.json', [])
    sig = cargar('signal.json', {})
    pats = cargar('patrones.json', {})
    desde = AHORA - timedelta(days=7)
    import mercado as _mk
    semana = [s for s in log if datetime.strptime(s['ts'], FMT).replace(tzinfo=timezone.utc) >= desde
              and not s.get('mercado_cerrado') and _mk.abierto(s['ts'])]   # v17.44: sin entradas de mercado cerrado
    m5 = velas_m5() if semana else []
    por = {}
    detalle = []
    for s in semana:
        est, r = simular(s, m5)
        _pk = s['patron'] + ('|sinpush' if s.get('push') is False else '')   # v17.44: lo que no te llegó va aparte y no suma al TOTAL
        p = por.setdefault(_pk, dict(senales=0, llenadas=0, tp=0, sl=0, sin_llenar=0, abiertas=0, r=0.0))
        p['senales'] += 1
        if est == 'sin_llenar': p['sin_llenar'] += 1
        elif est == 'abierta': p['abiertas'] += 1; p['llenadas'] += 1
        else:
            p['llenadas'] += 1; p['r'] = round(p['r'] + r, 2)
            if est == 'TP': p['tp'] += 1
            elif est == 'SL': p['sl'] += 1
        detalle.append(dict(s, resultado=est, r=r))
    # 🪤 trampa: ya trae su resultado en R
    for h in (sig.get('trampa') or {}).get('historial', []):
        try:
            cerr = datetime.strptime(h['cerrada'], FMT).replace(tzinfo=timezone.utc)
        except Exception:
            continue
        if cerr < desde:
            continue
        _k_tr = 'trampa' if h.get('creada', '') < '2026-12-22 17:10:00' else 'trampa_registro'   # v17.34: sin push desde 22-dic
        p = por.setdefault(_k_tr, dict(senales=0, llenadas=0, tp=0, sl=0, sin_llenar=0, abiertas=0, r=0.0))
        p['senales'] += 1; rr = h.get('resultado')
        if rr == 'sin_llenar': p['sin_llenar'] += 1
        else:
            p['llenadas'] += 1; rr = float(rr); p['r'] = round(p['r'] + rr, 2)
            if rr >= 2.0: p['tp'] += 1
            elif rr <= -1.0: p['sl'] += 1
    # acumulado + patrones.json
    acum = res.get('acumulado', {})
    apagados = []
    for k, p in por.items():
        a = acum.setdefault(k, dict(senales=0, llenadas=0, tp=0, sl=0, sin_llenar=0, r=0.0))
        for f in ('senales', 'llenadas', 'tp', 'sl', 'sin_llenar'):
            a[f] += p[f]
        a['r'] = round(a['r'] + p['r'], 2)
        cerr = a['tp'] + a['sl']
        a['cerrados'] = cerr
        a['pct_tp'] = round(100 * a['tp'] / cerr) if cerr else 0
        a['r_por_trade'] = round(a['r'] / cerr, 2) if cerr else 0
        pp = pats.get('patrones', {}).get(k)
        if k.endswith('|sinpush'): continue
        if k.startswith('fig_'):            # v17.31: figuras → patrones.json['patrones'][hch|bandera|triangulos]['real_por_tipo'][k]
            base = 'hch' if '_HCH_' in k else 'bandera' if '_BANDERA_' in k else 'triangulos'
            bp = pats.get('patrones', {}).get(base)
            if bp is not None:
                bp.setdefault('real_por_tipo', {})[k] = dict(a, actualizado=AHORA.strftime('%Y-%m-%d'))
            continue
        if pp is not None:
            pp['real'] = dict(a, actualizado=AHORA.strftime('%Y-%m-%d'))
            if cerr >= 15 and a['r_por_trade'] < -0.20 and pp.get('estado') in ('activo', 'en_prueba'):
                pp['estado'] = 'apagado'
                pp['apagado_por'] = f"resultado real {AHORA:%Y-%m-%d}: {cerr} trades, {a['pct_tp']}% TP, {a['r_por_trade']:+.2f}R/trade"
                apagados.append(pp.get('nombre', k))
    res.update(ultima_semana=AHORA.strftime('%Y-%m-%d'), semana=dict(desde=desde.strftime(FMT), hasta=AHORA.strftime(FMT),
               por_patron=por, detalle=detalle), acumulado=acum)
    json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1)
    if pats:
        json.dump(pats, open('patrones.json', 'w'), ensure_ascii=False, indent=2)
    # push
    nombres = {k: v.get('nombre', k) for k, v in pats.get('patrones', {}).items()}
    _extra_nom = {'barrida_cierre': '🎣 Barrida + cierre de vuelta', 'barrida_asia': '🌏 Barrida de Asia', 'barrida_rango': '🔄 Barrida del rango', 'rompimiento_fallido': '↩️ Rompimiento fallido', 'doble_ruptura': '🔝 Doble techo/piso (ruptura)', 'doble_retest': '🔝 Doble techo/piso (retest)',
                  'flip_lateral': '🔄 Flip (descartado por lateral)', 'upthrust': '🔻 Upthrust', 'spring': '🔺 Spring', 'triple_piso': '🛑 Triple piso', 'triple_techo': '🛑 Triple techo', 'flip_confirmacion': '🔄 Flip + confirmación'}
    for k in list(por) + list(acum):
        if k.endswith('|sinpush'):
            _b = k[:-8]
            _nb = _extra_nom.get(_b) or nombres.get(_b) or (('👤 ' if '_HCH_' in _b else '🚩 ' if '_BANDERA_' in _b else '🔺 ') + _b[4:].replace('_', ' ') if _b.startswith('fig_') else _b)
            nombres[k] = _nb.replace(' (sin push)', '') + ' (sin push)'; continue
        if k in _extra_nom: nombres[k] = _extra_nom[k]
        if k == 'trampa_registro':
            nombres[k] = '🪤 Trampa (sin push)'
        if k == 'nivel_dentro_temprana':
            nombres[k] = '🔑 entrada temprana dentro del techo (sin push)'
        if k == 'nivel_dentro':
            nombres[k] = '🔑 rechazo desde adentro del techo'
        if k.startswith('fig_'):
            nombres[k] = ('👤 ' if '_HCH_' in k else '🚩 ' if '_BANDERA_' in k else '🔺 ') + k[4:].replace('_', ' ') + \
                         ('' if k in ('fig_HCH_SHORT', 'fig_TRIANGULO_descendente_SHORT') else ' (sin push)')
    lineas = [f"Semana {desde:%d-%b} → {AHORA:%d-%b} (velas reales Twelve Data)"]
    tot_tp = tot_sl = 0; tot_r = 0.0
    for k, p in sorted(por.items()):
        if not nombres.get(k, '').endswith('(sin push)'):
            tot_tp += p['tp']; tot_sl += p['sl']; tot_r += p['r']
        lineas.append(f"{nombres.get(k, k)}: {p['senales']} señales | {p['llenadas']} llenadas | ✅ {p['tp']} TP | ❌ {p['sl']} SL"
                      f" | {p['sin_llenar']} sin llenar | {p['r']:+.1f}R")
    if not por:
        lineas.append("Sin señales registradas esta semana.")
    lineas.append(f"TOTAL: ✅ {tot_tp} TP | ❌ {tot_sl} SL | {tot_r:+.1f}R")
    for k, a in sorted(acum.items()):
        if a.get('cerrados'):
            lineas.append(f"Acumulado {nombres.get(k, k)}: {a['cerrados']} trades, {a['pct_tp']}% TP, {a['r_por_trade']:+.2f}R/trade")
    if apagados:
        lineas.append("⛔ Apagado por datos reales: " + ", ".join(apagados))
    # v17.50: marcador semanal de cada regla que bloquea entradas (lo calcula diario.py en diario_resultados.json['marcador_reglas'])
    try:
        _mr = json.load(open('diario_resultados.json')).get('marcador_reglas') or {}
        if _mr:
            lineas.append('🚫 Reglas que frenaron entradas (si hubieran salido): ' + ' | '.join(f"{k}: {m['cerradas']} cerradas, {m['tp']} TP/{m['sl']} SL, {m['r']:+.1f}R" for k, m in _mr.items()))
            for k, m in _mr.items():
                if m['cerradas'] >= 10 and m['r'] > 0:
                    lineas.append(f"   ⚠️ La regla «{k}» está frenando entradas que habrían ganado ({m['r']:+.1f}R en {m['cerradas']}): ¿la quitamos?")
    except Exception as _e_mr:
        print('marcador de reglas:', _e_mr)
    # v17.45: DETECTOR DE CAMBIO DE RÉGIMEN (aprobado por Ale 27-dic). Mira las últimas 4 semanas del diario (velas de 1 min, sin mercado cerrado),
    # patrón por patrón y dirección. Encender: está en registro (sin push) y tiene >= 15 cerradas, >= +0.30R por trade y positivo en ambas mitades.
    # Revisar/apagar: manda push y tiene >= 15 cerradas, <= -0.20R por trade y negativo en ambas mitades. Solo PROPONE: Ale aprueba en el chat.
    try:
        _dr = json.load(open('diario_resultados.json')).get('entradas', [])
        _lim = (AHORA - timedelta(days=28)).strftime(FMT)
        _cer = [f for f in _dr if f.get('aviso_utc', '') >= _lim and f.get('r_resultado') is not None
                and f.get('estado') in ('TP', 'SL', 'SL_antes_de_llegar', 'cerrada_24h', 'cierre_viernes', 'cierre_festivo')]
        _gr = {}
        for f in _cer:
            _gr.setdefault((f.get('patron'), f.get('tipo'), bool(f.get('push'))), []).append(f)
        _reg = []
        for (_pt, _ti, _pu), xs in _gr.items():
            if len(xs) < 15: continue
            xs = sorted(xs, key=lambda f: f['aviso_utc']); _m = len(xs) // 2
            _r = sum(f['r_resultado'] for f in xs) / len(xs)
            _a = sum(f['r_resultado'] for f in xs[:_m]) / _m; _b = sum(f['r_resultado'] for f in xs[_m:]) / (len(xs) - _m)
            _tp = round(100 * sum(f['estado'] == 'TP' for f in xs) / len(xs))
            _nm = (xs[-1].get('nombre') or _pt).replace(' (sin push)', '')
            if not _pu and _r >= 0.30 and _a > 0 and _b > 0:
                _reg.append(dict(accion='encender', patron=_pt, tipo=_ti, n=len(xs), pct_tp=_tp, r=round(_r, 2), m1=round(_a, 2), m2=round(_b, 2),
                                 linea=f"🔄 Posible cambio de mercado: {_nm} {_ti} (hoy en registro) ganó en 4 semanas — {len(xs)} casos, {_tp}% TP, {_r:+.2f}R por trade (mitades {_a:+.2f} / {_b:+.2f}). ¿Lo activo?"))
            if _pu and _r <= -0.20 and _a < 0 and _b < 0:
                _reg.append(dict(accion='revisar', patron=_pt, tipo=_ti, n=len(xs), pct_tp=_tp, r=round(_r, 2), m1=round(_a, 2), m2=round(_b, 2),
                                 linea=f"⚠️ {_nm} {_ti} (con aviso) pierde en 4 semanas — {len(xs)} casos, {_tp}% TP, {_r:+.2f}R por trade (mitades {_a:+.2f} / {_b:+.2f}). ¿Lo apago o bajo el lote?"))
        res['regimen'] = dict(actualizado=AHORA.strftime(FMT), propuestas=_reg)
        json.dump(res, open('resultados.json', 'w'), ensure_ascii=False, indent=1)
        if _reg:
            lineas += [x['linea'] for x in _reg]
        else:
            lineas.append(f"🔄 Cambio de mercado: ningún patrón cambió lo suficiente en 4 semanas ({len(_cer)} entradas cerradas revisadas).")
    except Exception as _e_rg:
        print('detector de régimen: error', _e_rg)
    # v17.41: hallazgos abiertos (pistas de la foto de cada entrada, calculadas por diario.py)
    try:
        _ha = json.load(open('hallazgos_abiertos.json'))
        if _ha.get('hallazgos'):
            lineas.append(f"🔎 Hallazgos abiertos ({_ha.get('cerradas_con_foto')} cerradas con foto) — pistas, no reglas:")
            for h in _ha['hallazgos'][:3]:
                lineas.append(f"• {h['dir']} con {h['dato']} = {h['valor']}: {h['n']} casos, {h['r_por_trade']:+.2f}R vs {h['base']:+.2f}R promedio (mitades {h['mitad1']:+.2f} / {h['mitad2']:+.2f})")
        else:
            lineas.append(f"🔎 Hallazgos abiertos: aún pocos casos con foto ({_ha.get('cerradas_con_foto', 0)} cerradas).")
    except Exception:
        pass
    titulo = f"📊 RESULTADO SEMANAL XAUUSD — {tot_tp} TP / {tot_sl} SL ({tot_r:+.1f}R)"
    sig['ultima_senal'] = dict(ts=AHORA.strftime('%Y-%m-%dT%H:%M:%SZ'), title=titulo, message="\n".join(lineas))
    json.dump(sig, open('signal.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(titulo); print("\n".join(lineas))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('resultados: error', type(e).__name__, e)
        sys.exit(0)
