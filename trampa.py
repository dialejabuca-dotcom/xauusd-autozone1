"""🪤 TRAMPA (v17.24, EN PRUEBA) — acumulación → falso rompimiento en un borde → entrada en el borde contrario.

LONG: rango de 8 h (32 velas M15) con >=3 toques en el piso + un falso rompimiento ARRIBA en las últimas 8 h
(vela que pasó el techo y cerró adentro) → LIMIT en piso + 18% del rango, SL en piso − 27% del rango, T1 2R.
SHORT: exactamente al revés (se calcula invirtiendo el signo de los precios).
La limit dura 8 velas (2 h); si no se llena se cancela. Una sola orden o posición por lado.
No toca las señales ENTRAR. Riesgo $50 mientras esté en prueba.
"""
from datetime import datetime, timedelta, timezone

N = 32
ENTRADA, SL, TP_R = 0.18, 0.27, 2.0
MIN_RG, MAX_RG = 0.0022, 0.011
VIDA_ORDEN, VIDA_TRADE = 8, 96
RIESGO_USD = 50
FMT = '%Y-%m-%d %H:%M:%S'


def _espejo(b, s):
    return b if s > 0 else dict(t=b['t'], h=-b['l'], l=-b['h'], c=-b['c'])


def buscar_orden(bars, k, s):
    """Orden nueva al cierre de bars[k] para el lado s (+1 LONG, -1 SHORT), o None. Solo usa velas <= k."""
    if k < 2 * N - 1:
        return None
    b = [_espejo(x, s) for x in bars[k - 2 * N + 1:k + 1]]
    w = b[-N:]
    hi = max(x['h'] for x in w); lo = min(x['l'] for x in w); rg = hi - lo
    px = abs(w[-1]['c'])
    if not MIN_RG * px <= rg <= MAX_RG * px:
        return None
    if sum(x['l'] <= lo + .1 * rg for x in w) < 3 or w[-1]['c'] <= lo + ENTRADA * rg:
        return None
    trampa = None
    for q in range(N, 2 * N):
        p = b[q - N:q]
        ph = max(x['h'] for x in p); pl = min(x['l'] for x in p)
        if b[q]['h'] > ph and b[q]['c'] < ph and MIN_RG * abs(b[q]['c']) <= ph - pl <= MAX_RG * abs(b[q]['c']):
            trampa = b[q]
    if not trampa:
        return None
    e = lo + ENTRADA * rg; sl = lo - SL * rg
    return dict(lado=s, fase='orden', creada=bars[k]['t'], velas=0,
                entrada=round(s * e, 2), sl=round(s * sl, 2), t1=round(s * (e + TP_R * (e - sl)), 2),
                piso_techo=round(s * lo, 2), rango=round(rg, 2),
                trampa_t=trampa['t'], trampa_px=round(s * trampa['h'], 2))


def _avanzar(o, bar):
    """Mueve una orden/posición con una vela cerrada. Devuelve None si sigue viva, o el resultado final."""
    s = o['lado']; x = _espejo(bar, s)
    e, sl, tp = s * o['entrada'], s * o['sl'], s * o['t1']
    o['velas'] += 1
    recien = False
    if o['fase'] == 'orden':
        if x['l'] <= e:
            o['fase'] = 'abierta'; o['llenada'] = bar['t']; o['velas'] = 1; recien = True
        elif o['velas'] >= VIDA_ORDEN:
            return 'sin_llenar'
        else:
            return None
    if x['l'] <= sl:
        return -1.0
    if not recien and x['h'] >= tp:
        return TP_R
    if o['velas'] >= VIDA_TRADE:
        return round((x['c'] - e) / (e - sl), 2)
    return None


def procesar(estado, bars):
    """bars: velas M15 CERRADAS, viejas primero, {t,h,l,c}. Modifica estado; devuelve (nuevas, canceladas)."""
    estado.setdefault('lados', {}); estado.setdefault('historial', [])
    ultimo = estado.get('ultima_vela')
    if ultimo is None:                       # primera corrida: no inventar avisos del pasado
        ks = [len(bars) - 1] if bars else []
    else:
        ks = [k for k, x in enumerate(bars) if x['t'] > ultimo]
    nuevas, canceladas = [], []
    for k in ks:
        for s in (1, -1):
            key = 'LONG' if s > 0 else 'SHORT'
            o = estado['lados'].get(key)
            if o:
                r = _avanzar(o, bars[k])
                if r is None:
                    continue
                if r == 'sin_llenar':
                    canceladas.append(o)
                estado['historial'] = (estado['historial'] + [dict(o, resultado=r, cerrada=bars[k]['t'])])[-300:]
                del estado['lados'][key]
                continue
            o = buscar_orden(bars, k, s)
            if o:
                estado['lados'][key] = o
                nuevas.append(o)
        estado['ultima_vela'] = bars[k]['t']
    vivas = [o for o in nuevas if estado['lados'].get('LONG' if o['lado'] > 0 else 'SHORT') is o and o['fase'] == 'orden']
    return vivas, [o for o in canceladas if not any(o is n for n in nuevas)]


def _col(t):
    return (datetime.strptime(t, FMT) - timedelta(hours=5)).strftime('%H:%M')


def mensajes(estado, nuevas, canceladas, senal=None, precio=None, ahora=None, bloqueado=False):
    """Arma (titulo, cuerpo) o None. `senal` = best_signal del monitor, para marcar la confirmación."""
    ahora = ahora or datetime.now(timezone.utc)
    out = []
    if bloqueado:                            # noticia roja: no dejar limits puestas
        for key, o in list(estado.get('lados', {}).items()):
            if o['fase'] == 'orden':
                if not any(o is n for n in nuevas):
                    out.append((f"🪤 CANCELA la limit {key} {o['entrada']:.2f}", "Hay noticia roja cerca. Quita la orden."))
                del estado['lados'][key]
        nuevas = []
    for o in nuevas:
        lg = o['lado'] > 0; key = 'LONG' if lg else 'SHORT'
        r = abs(o['entrada'] - o['sl']); lotes = max(0.01, round(RIESGO_USD / (r * 100), 2))
        out.append((f"🪤 {'🟢' if lg else '🔴'} {key} XAUUSD — pon LIMIT {o['entrada']:.2f} (en prueba)",
                    f"Trampa {'arriba' if lg else 'abajo'}: falso rompimiento en {o['trampa_px']:.2f} ({_col(o['trampa_t'])} COL)\n"
                    f"{'Buy' if lg else 'Sell'} LIMIT {o['entrada']:.2f} | SL {o['sl']:.2f} | T1 {o['t1']:.2f} (2R)\n"
                    f"Riesgo {r:.1f} | Lotes {lotes} (~${round(lotes * r * 100)})\n"
                    f"{'Piso' if lg else 'Techo'} {o['piso_techo']:.2f} | Rango 8h {o['rango']:.0f}p | ⏰ válida hasta {(datetime.strptime(o['creada'], FMT) + timedelta(hours=2, minutes=15) - timedelta(hours=5)):%H:%M} COL"))
    for o in canceladas:
        key = 'LONG' if o['lado'] > 0 else 'SHORT'
        out.append((f"🪤 CANCELA la limit {key} {o['entrada']:.2f}", "Pasaron 2 h y no se llenó. Quita la orden, no la persigas."))
    # Confirmación: una señal ENTRAR contraria en este borde que después toca su SL
    contr = estado.setdefault('contrarias', [])
    if senal and senal.get('puede_entrar'):
        s = 1 if senal['tipo'] == 'LONG' else -1
        item = dict(lado=s, entrada=round(senal['entrada'], 2), sl=round(senal['sl_calc'], 2), ts=ahora.isoformat())
        if not any(c['lado'] == s and c['entrada'] == item['entrada'] and c['sl'] == item['sl'] for c in contr):
            contr.append(item)
    contr[:] = [c for c in contr if ahora - datetime.fromisoformat(c['ts']) < timedelta(hours=4)][-20:]
    if precio is not None:
        for c in contr:
            if c.get('fallo') or c['lado'] * (precio - c['sl']) > 0:
                continue
            c['fallo'] = True
            key = 'LONG' if c['lado'] < 0 else 'SHORT'
            o = estado.get('lados', {}).get(key)
            if o and abs(c['entrada'] - o['piso_techo']) <= 0.5 * o['rango']:
                otro = 'SHORT' if key == 'LONG' else 'LONG'
                out.append((f"🪤 ✅ Confirmación para el {key}",
                            f"Falló el {otro} de {c['entrada']:.2f} (tocó su SL {c['sl']:.2f}).\n"
                            f"Plan {key}: entrada {o['entrada']:.2f} | SL {o['sl']:.2f} | T1 {o['t1']:.2f}"))
    if not out:
        return None
    return out[0][0], "\n".join([out[0][1]] + [f"——\n{t}\n{m}" for t, m in out[1:]])
