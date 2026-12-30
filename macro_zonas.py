"""🏛 ZONAS MACRO XAUUSD (v17.27: + memoria de cambio de papel y zona de reacción 0.3 ATR antes del borde; v17.26) — contexto semanal / diario / 4 h que alimenta al monitor de 1 h.

Por qué (Ale, 18-dic-2026): el monitor solo veía zonas de 1 h con 60 h de memoria. El nivel 3712–3730
(soporte el 9-dic, roto el 10-dic, techo el 11, 14, 15 y 17-dic con caídas de 55–112 p) no existía para él.
Los traders profesionales hacen análisis top-down (semanal → diario → 4 h → 1 h) y miden la fuerza de un
nivel por sus toques y reacciones previas (Chung & Bellotti, Imperial College: niveles con más rebotes
previos rebotan más, y la probabilidad decae con el tiempo).

Medición propia (H4 oct-2024 → dic-2026, 1 ATR H4 a cada lado, lo que pase primero, desde la vela siguiente):
  nivel al azar 46% rechazo (178) | nivel real (>=2 pivotes H4 en 120 d) 65% (483) | 3–5 toques 69% (196) |
  6+ toques 61% (184) | a favor tendencia diaria 72% (137) | en contra 58% (170) | a favor tendencia semanal 76% (178)
  | coincidir con nivel diario no suma (62%, 322).

Qué hace (corre en zonas-macro.yml cada 4 h y el domingo; 3 créditos Twelve Data por corrida):
  - Baja W1 (300), D1 (400), H4 (900) en UTC.
  - Tendencia semanal (media 10 semanas + pendiente) y diaria (media 20 días + pendiente).
  - Niveles = grupos de pivotes H4 (±5 velas) de los últimos 120 días a <= 0.5 ATR H4; banda ±0.1 ATR.
  - Para cada nivel: cada toque (llegar desde fuera) con su resultado (rechazo / ruptura a 1 ATR), papel actual
    (resistencia si el precio está abajo, soporte si está arriba) y probabilidad de rechazo estimada con los
    números medidos arriba.
  - zonas_macro.json NO se borra: el 'historial' de toques se acumula (se agregan los nuevos, se guardan hasta 2000).
"""
import json, os, subprocess, sys
from datetime import datetime, timedelta, timezone

FMT = '%Y-%m-%d %H:%M:%S'
K_H4 = 5            # pivote H4: máximo/mínimo de ±5 velas (±20 h)
LOOK_H4 = 720       # 120 días de velas H4
BASE = {'azar': 0.46, 'nivel': 0.65, 't35': 0.69, 't6': 0.61, 'fav_d1': 0.72, 'con_d1': 0.58, 'fav_w1': 0.76}


def _td(interval, n, key):
    r = subprocess.run(['curl', '-s', '--max-time', '30',
                        f'https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval={interval}&outputsize={n}&timezone=UTC&apikey={key}'],
                       capture_output=True, text=True)
    import mercado as _mk
    return list(reversed(_mk.filtrar(json.loads(r.stdout)['values'], interval)))   # más antigua primero; v17.44 sin mercado cerrado


def _ohlc(v):
    return ([datetime.strptime(x['datetime'][:19] if len(x['datetime']) > 10 else x['datetime'] + ' 00:00:00', FMT) for x in v],
            [float(x['high']) for x in v], [float(x['low']) for x in v], [float(x['close']) for x in v])


def _atr(H, L, C, i, n=14):
    tr = [max(H[k] - L[k], abs(H[k] - C[k - 1]), abs(L[k] - C[k - 1])) for k in range(max(1, i - n + 1), i + 1)]
    return sum(tr) / len(tr)


def tendencia(C, n, back):
    """ALCISTA / BAJISTA / MIXTA: cierre vs media de n y pendiente de la media (back velas)."""
    if len(C) < n + back + 1:
        return 'MIXTA'
    s = sum(C[-n:]) / n; s0 = sum(C[-n - back:-back]) / n
    return 'ALCISTA' if C[-1] > s and s > s0 else 'BAJISTA' if C[-1] < s and s < s0 else 'MIXTA'


def _resultado(H, L, i, lo, hi, desde_abajo, a):
    for q in range(i + 1, min(i + 19, len(H))):
        if desde_abajo:
            r = L[q] <= lo - a; b = H[q] >= hi + a
        else:
            r = H[q] >= hi + a; b = L[q] <= lo - a
        if r and b: return 'ambos'
        if r: return 'rechazo'
        if b: return 'ruptura'
    return 'pendiente'


def niveles_h4(T, H, L, C, hasta=None):
    """Niveles con datos hasta el índice 'hasta' (incluido). Solo usa pivotes ya confirmados."""
    n = len(H) if hasta is None else hasta + 1
    i = n - 1
    a = _atr(H, L, C, i); tol = 0.5 * a
    piv = []
    for k in range(max(K_H4, i - LOOK_H4), i - K_H4):
        if H[k] == max(H[k - K_H4:k + K_H4 + 1]): piv.append((k, H[k]))
        if L[k] == min(L[k - K_H4:k + K_H4 + 1]): piv.append((k, L[k]))
    piv.sort(key=lambda x: x[1])
    grupos = []; cur = []
    for k, p in piv:
        if cur and p - cur[0][1] > 2 * tol:
            grupos.append(cur); cur = []
        cur.append((k, p))
    if cur: grupos.append(cur)
    out = []
    for g in grupos:
        if len(g) < 2:
            continue
        lo = min(p for _, p in g) - 0.1 * a; hi = max(p for _, p in g) + 0.1 * a
        toques = []
        for j in range(max(3, i - LOOK_H4), i + 1):
            if H[j] >= lo and max(H[j - 3:j]) < lo:
                toques.append(dict(t=T[j].strftime(FMT), desde='abajo', resultado=_resultado(H, L, j, lo, hi, True, _atr(H, L, C, j))))
            elif L[j] <= hi and min(L[j - 3:j]) > hi:
                toques.append(dict(t=T[j].strftime(FMT), desde='arriba', resultado=_resultado(H, L, j, lo, hi, False, _atr(H, L, C, j))))
        out.append(dict(lo=round(lo, 2), hi=round(hi, 2), pivotes=len(g), primer=T[min(k for k, _ in g)].strftime(FMT),
                        ultimo=T[max(k for k, _ in g)].strftime(FMT), toques=toques))
    return out, a


def probabilidad(nv, precio, tend_d1, tend_w1):
    """Papel del nivel ahora y probabilidad de que rechace (según la medición H4 2024–2026)."""
    papel = 'RESISTENCIA' if precio < nv['lo'] else 'SOPORTE' if precio > nv['hi'] else 'DENTRO'
    n = len([x for x in nv['toques'] if x['resultado'] in ('rechazo', 'ruptura')])
    p = BASE['t35'] if 3 <= n <= 5 else BASE['t6'] if n >= 6 else BASE['nivel']
    favor_w = (papel == 'RESISTENCIA' and tend_w1 == 'BAJISTA') or (papel == 'SOPORTE' and tend_w1 == 'ALCISTA')
    favor_d = (papel == 'RESISTENCIA' and tend_d1 == 'BAJISTA') or (papel == 'SOPORTE' and tend_d1 == 'ALCISTA')
    contra_d = (papel == 'RESISTENCIA' and tend_d1 == 'ALCISTA') or (papel == 'SOPORTE' and tend_d1 == 'BAJISTA')
    if favor_w: p = max(p, BASE['fav_w1'])
    elif favor_d: p = max(p, BASE['fav_d1'])
    elif contra_d: p = min(p, BASE['con_d1'])
    rech = sum(1 for x in nv['toques'] if x['resultado'] == 'rechazo')
    return papel, round(p, 2), n, rech, favor_w, favor_d, contra_d


def memoria_papel(nv, precio, a):
    """Cambio de papel (v17.27): un piso roto hacia abajo pasa a ser techo y al revés (role reversal).
    Medido jun→dic 2026 (15m, nivel 4 h, a favor semanal, SL máx $20): nivel que cambió de papel 361 trades 56% a 1:1,
    +0.31R a 2R; sin cambio de papel 31 trades 26% a 1:1, −0.71R a 2R."""
    tq = nv.get('toques', [])
    roto_hacia_abajo = [x['t'] for x in tq if x['desde'] == 'arriba' and x['resultado'] == 'ruptura']   # era piso y se rompió
    roto_hacia_arriba = [x['t'] for x in tq if x['desde'] == 'abajo' and x['resultado'] == 'ruptura']   # era techo y se rompió
    def _d(t): return datetime.strptime(t, FMT).strftime('%d-%b')
    partes = []
    for x in tq[-8:]:
        rol = 'techo' if x['desde'] == 'abajo' else 'piso'
        partes.append(f"{rol} {_d(x['t'])}" + (' ROTO' if x['resultado'] == 'ruptura' else ''))
    return dict(roto_hacia_abajo=roto_hacia_abajo[-3:], roto_hacia_arriba=roto_hacia_arriba[-3:],
                cambio_a_techo=bool(roto_hacia_abajo), cambio_a_piso=bool(roto_hacia_arriba),
                historia=' → '.join(partes),
                reaccion_desde=round(nv['lo'] - 0.3 * a, 2) if precio < nv['lo'] else round(nv['hi'] + 0.3 * a, 2))


def construir(w1, d1, h4):
    """w1/d1/h4: listas Twelve Data más antigua primero. Devuelve el dict de zonas_macro (sin historial acumulado)."""
    Tw, Hw, Lw, Cw = _ohlc(w1); Td, Hd, Ld, Cd = _ohlc(d1); T4, H4, L4, C4 = _ohlc(h4)
    precio = C4[-1]
    tw = tendencia(Cw[:-1], 10, 2)     # solo semanas cerradas
    td = tendencia(Cd[:-1], 20, 5)     # solo días cerrados
    nivs, a = niveles_h4(T4, H4, L4, C4, len(H4) - 2)   # sin la vela H4 en formación
    for nv in nivs:
        nv.update(memoria_papel(nv, precio, a))
        papel, p, n, rech, fw, fd, cd = probabilidad(nv, precio, td, tw)
        nv.update(papel=papel, prob_rechazo=p, toques_medidos=n, rechazos=rech, a_favor_semanal=fw, a_favor_diaria=fd, en_contra_diaria=cd,
                  dist=round(min(abs(precio - nv['lo']), abs(precio - nv['hi'])), 2))
    nivs.sort(key=lambda x: x['dist'])
    return dict(actualizado=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), precio=round(precio, 2),
                atr_h4=round(a, 2), tendencia_semanal=tw, tendencia_diaria=td,
                semana=dict(alto=round(Hw[-1], 2), bajo=round(Lw[-1], 2), alto_ant=round(Hw[-2], 2), bajo_ant=round(Lw[-2], 2)),
                dia=dict(alto_ant=round(Hd[-2], 2), bajo_ant=round(Ld[-2], 2)),
                base_medida=BASE, niveles=nivs[:12])


def acumular(nuevo, viejo):
    """No borra: agrega al historial los toques nuevos de cada nivel (clave = tiempo del toque + banda redondeada)."""
    hist = viejo.get('historial', []) if viejo else []
    vistos = {(h['t'], h['banda']) for h in hist}
    for nv in nuevo['niveles']:
        banda = f"{nv['lo']:.0f}-{nv['hi']:.0f}"
        for tq in nv['toques']:
            k = (tq['t'], banda)
            if k not in vistos and tq['resultado'] != 'pendiente':
                hist.append(dict(tq, banda=banda)); vistos.add(k)
    nuevo['historial'] = sorted(hist, key=lambda h: h['t'])[-2000:]
    nuevo['corridas'] = (viejo.get('corridas', 0) if viejo else 0) + 1
    return nuevo


def toca(viejo):
    if os.environ.get('FORZAR') == '1' or not viejo.get('actualizado'):
        return True
    t = datetime.strptime(viejo['actualizado'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    if os.environ.get('SIM_AT'): return True   # v17.59: en el simulador se recalcula cada paso
    return datetime.now(timezone.utc) - t >= timedelta(hours=4)


def main():
    try:
        viejo0 = json.load(open('zonas_macro.json'))
    except Exception:
        viejo0 = {}
    if not toca(viejo0):
        print('zonas_macro: al día (se recalcula cada 4 h)'); return
    key = os.environ.get('TD_KEY', '')
    w1 = _td('1week', 300, key); d1 = _td('1day', 400, key); h4 = _td('4h', 900, key)
    try:
        viejo = json.load(open('zonas_macro.json'))
    except Exception:
        viejo = {}
    z = acumular(construir(w1, d1, h4), viejo)
    json.dump(z, open('zonas_macro.json', 'w'), ensure_ascii=False, indent=1)
    print(f"zonas_macro: precio {z['precio']} | semanal {z['tendencia_semanal']} | diaria {z['tendencia_diaria']} | "
          f"{len(z['niveles'])} niveles | historial {len(z['historial'])}")
    for nv in z['niveles'][:6]:
        print(f"  {nv['papel']:11s} {nv['lo']}–{nv['hi']} toques {nv['toques_medidos']} rechazos {nv['rechazos']} prob {nv['prob_rechazo']}")


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print('zonas_macro: error', type(e).__name__, e); sys.exit(0)
