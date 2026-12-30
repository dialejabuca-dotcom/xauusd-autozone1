"""🧪 SIMULADOR XAUUSD (v17.59, pedido de Ale 30-dic): "nos vamos a devolver en el tiempo … a ver qué lectura le da el sistema
y luego hasta que me dé la entrada". Corre el sistema ACTUAL como si fuera esa hora: cada 15 min, con las velas que existían
en ese momento (sin futuro), recalcula zonas (auto-zonas) + macro + monitor + registro del watcher, y anota lo que habría llegado.
Uso: python3 simular.py "2026-12-29 19:45" "2026-12-29 21:15" [COL|UTC]   (por defecto hora Colombia)
Salida: sim_resultado.json (lo lee la tarea SIMULADOR para mandar los avisos 🧪 al celular). No toca el repo real."""
import sys, os, json, shutil, subprocess, yaml
from datetime import datetime, timedelta
REPO = os.path.dirname(os.path.abspath(__file__))
desde, hasta = sys.argv[1], sys.argv[2]; zona = (sys.argv[3] if len(sys.argv) > 3 else 'COL').upper()
off = timedelta(hours=5) if zona == 'COL' else timedelta(0)
t0 = datetime.strptime(desde, '%Y-%m-%d %H:%M') + off; t1 = datetime.strptime(hasta, '%Y-%m-%d %H:%M') + off
t0 = t0.replace(minute=t0.minute // 15 * 15)
W = '/tmp/sim_repo'
shutil.rmtree(W, ignore_errors=True); shutil.rmtree('/tmp/sim_cache', ignore_errors=True)
shutil.copytree(REPO, W, ignore=shutil.ignore_patterns('.git', 'archivo'))
corte = t0.strftime('%Y-%m-%d %H:%M:%S')
for f in ('senales_log.json', 'avisos_log.json'):          # el pasado que el sistema conocía a esa hora
    try:
        d = json.load(open(f'{W}/{f}')); json.dump([x for x in d if (x.get('ts') or '').replace('T', ' ')[:19] < corte], open(f'{W}/{f}', 'w'))
    except Exception: pass
for f in ('limites_estado.json', 'signal.json'):
    try: os.remove(f'{W}/{f}')
    except Exception: pass
az = yaml.safe_load(open(f'{REPO}/.github/workflows/auto-zonas.yml'))['jobs']
az = [s for j in az.values() for s in j['steps'] if s.get('name', '').startswith(('Fetch price', 'Calculate macro', 'Calculate zones'))]
wt = [s for j in yaml.safe_load(open(f'{REPO}/.github/workflows/watcher.yml'))['jobs'].values() for s in j['steps'] if s.get('name') == 'Actualizar signal.json'][0]['run']
env = dict(os.environ, PATH=f'{W}/sim:' + os.environ['PATH'], SIM_FIN=t1.strftime('%Y-%m-%d %H:%M:%S'), PYTHONDONTWRITEBYTECODE='1')
env.setdefault('TD_KEY', os.environ.get('TD_KEY', ''))
pasos = []; t = t0; ult_z = None
while t <= t1:
    at = t + timedelta(seconds=20); env['SIM_AT'] = at.strftime('%Y-%m-%d %H:%M:%S')
    if ult_z is None or (t - ult_z) >= timedelta(minutes=60):                 # auto-zonas cada hora, como en vivo
        for s in az: subprocess.run(['bash', '-e', '-c', s['run']], cwd=W, env=env, capture_output=True, text=True)
        ult_z = t
    try: os.remove('/tmp/monitor_result.json')
    except Exception: pass
    subprocess.run(['python3', 'macro_zonas.py'], cwd=W, env=env, capture_output=True, text=True)
    m = subprocess.run(['python3', 'monitor.py'], cwd=W, env=env, capture_output=True, text=True, timeout=240)
    subprocess.run(['bash', '-c', wt], cwd=W, env=env, capture_output=True, text=True)
    r = json.load(open('/tmp/monitor_result.json')) if os.path.exists('/tmp/monitor_result.json') else {}
    col = (at - timedelta(hours=5)).strftime('%H:%M')
    lectura = [l for l in m.stdout.splitlines() if any(k in l for k in ('v17.5', 'bloqueo', 'coordinador', 'contra', 'Dirección', 'desplazamiento', 'Traceback', 'Error'))][-8:]
    p = dict(hora_col=col, hora_utc=at.strftime('%Y-%m-%d %H:%M'), precio=r.get('price_now'), push=bool(r.get('push_needed')),
             titulo=r.get('push_title', ''), mensaje=r.get('push_message', ''), bloqueadas=[(b.get('patron'), b.get('tipo'), b.get('entrada'), b.get('bloqueada')) for b in (r.get('bloqueadas') or [])],
             lectura=lectura, error=m.stderr[-400:] if m.returncode else '')
    pasos.append(p)
    print(f"{col} COL precio {p['precio']} | {'PUSH: ' + p['titulo'] if p['push'] else 'sin aviso'}" + (f" | bloqueadas {p['bloqueadas']}" if p['bloqueadas'] else '') + (f" | ERROR {p['error'][-150:]}" if p['error'] else ''))
    t += timedelta(minutes=15)
json.dump(dict(creado=datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'), desde=desde, hasta=hasta, zona=zona, version=open(f'{REPO}/monitor.py').read().split('\n')[0][:80], pasos=pasos),
          open(f'{REPO}/sim_resultado.json', 'w'), ensure_ascii=False, indent=1)
print('sim_resultado.json:', len(pasos), 'pasos,', sum(p['push'] for p in pasos), 'avisos')
