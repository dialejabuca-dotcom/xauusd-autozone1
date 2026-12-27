"""v17.44 (Ale 27-dic): FILTRO DE MERCADO CERRADO.
Twelve Data sigue entregando precios de XAU/USD con el mercado cerrado (24-dic 18:45 UTC → 27-dic 23:00 UTC: velas planas
en 3639.7 con picos falsos). Eso dejó 0 zonas, PDH/PDL/Asia falsos y 11 entradas de registro con mercado cerrado.
Regla (hora de Nueva York, sigue el horario de verano): cerrado viernes >= 17:00 ET hasta domingo 18:00 ET, pausa diaria
17:00–18:00 ET y festivos de CME metales. Uso: filtrar(values, '15min') sobre la lista 'values' de Twelve Data (UTC)."""
import json, sys
from datetime import datetime, timedelta, timezone
try:
    from zoneinfo import ZoneInfo
    _NY = ZoneInfo('America/New_York')
except Exception:
    _NY = None
FMT = '%Y-%m-%d %H:%M:%S'
# Cierres festivos completos (UTC): [inicio, fin)
# Fuente: calendario 2027 de CME Globex para oro (GC), horas CT convertidas a UTC (CST = UTC-6, CDT = UTC-5 del 14-mar al 7-nov-2027).
# Pausas cortas (MLK, Presidentes, Memorial, 4-jul, Labor Day, Acción de Gracias): halt 13:30 CT → reabre 17:00 CT el mismo día.
FESTIVOS = [('2026-12-24 18:45:00', '2026-12-27 23:00:00'),   # Navidad 2026 (cierre 13:45 ET)
            ('2026-12-31 22:00:00', '2027-01-03 23:00:00'),   # Año Nuevo 2027 (1-ene cerrado)
            ('2027-01-18 19:30:00', '2027-01-18 23:00:00'),   # Martin Luther King (pausa)
            ('2027-02-15 19:30:00', '2027-02-15 23:00:00'),   # Día de los Presidentes (pausa)
            ('2027-03-25 21:00:00', '2027-03-28 22:00:00'),   # Viernes Santo (26-mar cerrado)
            ('2027-05-31 18:30:00', '2027-05-31 22:00:00'),   # Memorial Day (pausa)
            ('2027-06-18 17:00:00', '2027-06-20 22:00:00'),   # Juneteenth (cierre 12:00 CT del viernes)
            ('2027-07-05 18:30:00', '2027-07-05 22:00:00'),   # 4 de julio observado (pausa)
            ('2027-09-06 18:30:00', '2027-09-06 22:00:00'),   # Labor Day (pausa)
            ('2027-11-25 19:30:00', '2027-11-25 23:00:00'),   # Acción de Gracias (pausa)
            ('2027-11-26 19:45:00', '2027-11-28 23:00:00'),   # viernes después de Acción de Gracias (cierre 13:45 CT)
            ('2027-12-23 22:00:00', '2027-12-26 23:00:00')]   # Navidad observada 2027 (24-dic cerrado)
DIAS_SIN_MERCADO = {'2026-12-25', '2027-01-01', '2027-03-26', '2027-12-24'}


def cierres_largos(horas_min=6):
    """Inicios (UTC, texto) de los cierres de más de `horas_min` horas: ahí el diario cierra las entradas abiertas."""
    return [a for a, b in FESTIVOS if (_utc(b) - _utc(a)).total_seconds() >= horas_min * 3600]


def _utc(dt):
    if isinstance(dt, str):
        dt = datetime.strptime(dt[:19] if len(dt) > 10 else dt + ' 00:00:00', FMT)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def abierto(dt):
    u = _utc(dt)
    for a, b in FESTIVOS:
        if _utc(a) <= u < _utc(b): return False
    ny = u.astimezone(_NY) if _NY else u - timedelta(hours=5)
    wd, h = ny.weekday(), ny.hour
    if wd == 5: return False                      # sábado
    if wd == 4 and h >= 17: return False          # viernes desde 17:00 ET
    if wd == 6 and h < 18: return False           # domingo antes de 18:00 ET
    if wd in (0, 1, 2, 3) and h == 17: return False   # pausa diaria 17–18 ET
    return True


def filtrar(values, interval):
    """Quita velas que empiezan con el mercado cerrado. Velas diarias: quita sábados, domingos y días sin mercado."""
    out = []
    for x in values:
        t = x.get('datetime', '')
        if interval in ('1day', '1week', '1month'):
            d = _utc(t)
            if d.weekday() >= 5 or t[:10] in DIAS_SIN_MERCADO: continue
            out.append(x)
        elif abierto(t):
            out.append(x)
    return out


if __name__ == '__main__':
    # python3 mercado.py archivo.json:intervalo ...  → reescribe 'values' filtrados (auto-zonas.yml)
    for arg in sys.argv[1:]:
        p = arg.split(':'); f, itv = p[0], p[1]; keep = int(p[2]) if len(p) > 2 else None
        d = json.load(open(f))
        if 'values' in d:
            n0 = len(d['values']); d['values'] = filtrar(d['values'], itv)[:keep] if keep else filtrar(d['values'], itv)
            json.dump(d, open(f, 'w'))
            print(f'mercado.py {f}: {n0} → {len(d["values"])} velas (mercado abierto)')
