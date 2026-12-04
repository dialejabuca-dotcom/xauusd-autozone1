#!/usr/bin/env python3
"""MONITOR XAUUSD v14.2 — ejecutado desde GitHub por scheduled tasks"""
import json, subprocess, base64, sys
import os
from datetime import datetime, timezone, timedelta

# ── CREDENCIALES ──────────────────────────────────────────────────
TD_KEY = os.environ.get("TD_KEY", "")
GH_TOKEN = os.environ.get("GH_TOKEN", "")
GH_REPO = os.environ.get("GH_REPO", "dialejabuca-dotcom/xauusd-autozone1")

def gh_get(path):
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
now_utc = datetime.now(timezone.utc)
hour_utc = now_utc.hour + now_utc.minute/60
dow = now_utc.weekday()  # 0=lun 6=dom
# Sábado = 5 en Python. Mercado: Dom 22h UTC - Vie 22h UTC
market_open = not (dow == 5 or (dow == 4 and hour_utc >= 22) or (dow == 6 and hour_utc < 22))
# Corregir: dom=6 en Python
# Dom(6)>=22 abierto, Sab(5) cerrado, Vie(4)>=22 cerrado
market_open = not (dow == 5 or (dow == 4 and hour_utc >= 22))
if dow == 6:
    market_open = hour_utc >= 22

if not market_open:
    print("MERCADO CERRADO - silencio")
    sys.exit(0)

# ── PASO 2: PRECIO Y VELAS ────────────────────────────────────────
subprocess.run(f'curl -s "https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval=5min&outputsize=40&apikey={TD_KEY}" > /tmp/m5.json', shell=True)
subprocess.run(f'curl -s "https://api.twelvedata.com/time_series?symbol=XAU%2FUSD&interval=1h&outputsize=30&apikey={TD_KEY}" > /tmp/h1.json', shell=True)

m5 = json.loads(open('/tmp/m5.json').read())['values']
h1 = json.loads(open('/tmp/h1.json').read())['values']
price_now = float(m5[0]['close'])
m5_opens=[float(v['open']) for v in m5]; m5_highs=[float(v['high']) for v in m5]
m5_lows=[float(v['low']) for v in m5]; m5_closes=[float(v['close']) for v in m5]
h1_opens=[float(v['open']) for v in h1]; h1_highs=[float(v['high']) for v in h1]
h1_lows=[float(v['low']) for v in h1]; h1_closes=[float(v['close']) for v in h1]

# ── PASO 3: ZONAS ─────────────────────────────────────────────────
zones, _ = gh_get('zones.json')
# v14.2: leer sesgo_semanal desde zones.json
sesgo_semanal = zones.get('sesgo_semanal', 'AMBIGUO')
active_zones = []
for z in zones.get('zones', zones if isinstance(zones, list) else []):
    zh = float(z.get('zh', z.get('high', 0)))
    zl = float(z.get('zl', z.get('low', 0)))
    if zh == 0: continue
    dist = min(abs(price_now-zh)/zh, abs(price_now-zl)/zl)
    if zl <= price_now <= zh or dist <= 0.015:
        z['zh'] = zh; z['zl'] = zl
        active_zones.append(z)

if not active_zones:
    print("Sin zonas activas - silencio")
    sys.exit(0)

# ── PASO 4: SIGNAL ACTIVA ─────────────────────────────────────────
try:
    sig, _ = gh_get('m5_signal.json')
    if sig.get('active'):
        ts = datetime.fromisoformat(sig['timestamp'].replace('Z','+00:00'))
        edad = (now_utc - ts).total_seconds() / 60
        if edad <= 35:
            print(f"SIGNAL ACTIVA ({edad:.0f}min) - re-push y stop")
            # El trigger manejará el push — salida con código especial
            with open('/tmp/signal_activa.json','w') as f:
                json.dump({'activa': True, 'edad': edad, 'signal': sig}, f)
            sys.exit(2)
except:
    pass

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
if len(sh1_global)>=2 and sh1_global[0][1] < sh1_global[1][1]: sesgo_h1 = 'BAJISTA'
if len(sl1_global)>=2 and sl1_global[0][1] > sl1_global[1][1]: sesgo_h1 = 'ALCISTA'
if len(sh1_global)>=2 and len(sl1_global)>=2:
    lh = sh1_global[0][1] < sh1_global[1][1]
    hl = sl1_global[0][1] > sl1_global[1][1]
    if lh and not hl: sesgo_h1 = 'BAJISTA'
    elif hl and not lh: sesgo_h1 = 'ALCISTA'
    else: sesgo_h1 = 'NEUTRO'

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
        vals=[sh1[i][1] for i in range(3)]; diffs=[abs(vals[i]-vals[j])/max(vals[i],vals[j]) for i,j in [(0,1),(1,2),(0,2)]]
        if all(d<SIM for d in diffs): patrones.append({"n":"Triple Techo H1","t":"SHORT","f":"MUY_FUERTE","e":-20 if tipo_signal=="LONG" else +15})
    # A4 Triple Suelo H1
    if len(sl1)>=3:
        vals=[sl1[i][1] for i in range(3)]; diffs=[abs(vals[i]-vals[j])/max(vals[i],vals[j]) for i,j in [(0,1),(1,2),(0,2)]]
        if all(d<SIM for d in diffs): patrones.append({"n":"Triple Suelo H1","t":"LONG","f":"MUY_FUERTE","e":+15 if tipo_signal=="LONG" else -20})
    # A5 CyH H1
    if len(sh1)>=3:
        h1v,h2v,h3v=sh1[2][1],sh1[1][1],sh1[0][1]
        if h2v>h1v*1.001 and h2v>h3v*1.001 and abs(h1v-h3v)/max(h1v,h3v)<0.008:
            patrones.append({"n":"CyH H1","t":"SHORT","f":"MUY_FUERTE","e":-18 if tipo_signal=="LONG" else +14})
    # A6 CyH Invertido H1
    if len(sl1)>=3:
        s1v,s2v,s3v=sl1[2][1],sl1[1][1],sl1[0][1]
        if s2v<s1v*0.999 and s2v<s3v*0.999 and abs(s1v-s3v)/max(s1v,s3v)<0.008:
            patrones.append({"n":"CyH Inv H1","t":"LONG","f":"MUY_FUERTE","e":+14 if tipo_signal=="LONG" else -18})
    # A7 Cuña Ascendente H1
    if len(sh1)>=2 and len(sl1)>=2:
        if sh1[0][1]-sh1[1][1]>0 and sl1[0][1]-sl1[1][1]>(sh1[0][1]-sh1[1][1])*1.3:
            patrones.append({"n":"Cuña Asc H1","t":"SHORT","f":"FUERTE","e":-10 if tipo_signal=="LONG" else +8})
    # A8 Cuña Descendente H1
    if len(sh1)>=2 and len(sl1)>=2:
        if sh1[1][1]-sh1[0][1]>0 and sl1[1][1]-sl1[0][1]>0 and sh1[1][1]-sh1[0][1]>(sl1[1][1]-sl1[0][1])*1.3:
            patrones.append({"n":"Cuña Desc H1","t":"LONG","f":"FUERTE","e":+8 if tipo_signal=="LONG" else -10})
    # A9 MSB H1
    if sl1 and price_now<sl1[0][1]*0.998: patrones.append({"n":"MSB Bajista H1","t":"SHORT","f":"MUY_FUERTE","e":-20 if tipo_signal=="LONG" else +15})
    if sh1 and price_now>sh1[0][1]*1.002: patrones.append({"n":"MSB Alcista H1","t":"LONG","f":"MUY_FUERTE","e":+15 if tipo_signal=="LONG" else -20})
    # B1-B15 Velas M5
    if n5>=3:
        c0,c1,c2=0,1,2; rg0=rng(c0,m5_highs,m5_lows); bd0=body(c0,m5_opens,m5_closes)
        wu0=wick_up(c0,m5_highs,m5_opens,m5_closes); wd0=wick_dn(c0,m5_lows,m5_opens,m5_closes)
        if is_bull(c1,m5_opens,m5_closes) and is_bear(c0,m5_opens,m5_closes) and m5_opens[c0]>=m5_closes[c1] and m5_closes[c0]<=m5_opens[c1]:
            patrones.append({"n":"Bearish Engulfing","t":"SHORT","f":"FUERTE","e":-8 if tipo_signal=="LONG" else +6})
        if is_bear(c1,m5_opens,m5_closes) and is_bull(c0,m5_opens,m5_closes) and m5_opens[c0]<=m5_closes[c1] and m5_closes[c0]>=m5_opens[c1]:
            patrones.append({"n":"Bullish Engulfing","t":"LONG","f":"FUERTE","e":+6 if tipo_signal=="LONG" else -8})
        if rg0>3 and wu0>0.6*rg0 and bd0<0.3*rg0 and wd0<0.1*rg0:
            patrones.append({"n":"Shooting Star","t":"SHORT","f":"MODERADA","e":-6 if tipo_signal=="LONG" else +5})
        if rg0>3 and wd0>0.6*rg0 and bd0<0.3*rg0 and wu0<0.1*rg0:
            patrones.append({"n":"Hammer","t":"LONG","f":"MODERADA","e":+5 if tipo_signal=="LONG" else -6})
        if rg0>4:
            if wu0>0.7*rg0 and wd0<0.15*rg0: patrones.append({"n":"Pin Bar Baj","t":"SHORT","f":"FUERTE","e":-8 if tipo_signal=="LONG" else +7})
            elif wd0>0.7*rg0 and wu0<0.15*rg0: patrones.append({"n":"Pin Bar Alc","t":"LONG","f":"FUERTE","e":+7 if tipo_signal=="LONG" else -8})
        if is_bull(c2,m5_opens,m5_closes) and body(c1,m5_opens,m5_closes)<0.3*body(c2,m5_opens,m5_closes) and is_bear(c0,m5_opens,m5_closes) and body(c0,m5_opens,m5_closes)>0.5*body(c2,m5_opens,m5_closes):
            patrones.append({"n":"Evening Star","t":"SHORT","f":"FUERTE","e":-10 if tipo_signal=="LONG" else +8})
        if is_bear(c2,m5_opens,m5_closes) and body(c1,m5_opens,m5_closes)<0.3*body(c2,m5_opens,m5_closes) and is_bull(c0,m5_opens,m5_closes) and body(c0,m5_opens,m5_closes)>0.5*body(c2,m5_opens,m5_closes):
            patrones.append({"n":"Morning Star","t":"LONG","f":"FUERTE","e":+8 if tipo_signal=="LONG" else -10})
        if all(is_bear(i,m5_opens,m5_closes) for i in [c0,c1,c2]) and m5_closes[c0]<m5_closes[c1]<m5_closes[c2] and all(body(i,m5_opens,m5_closes)>3 for i in [c0,c1,c2]):
            patrones.append({"n":"3 Black Crows","t":"SHORT","f":"MUY_FUERTE","e":-12 if tipo_signal=="LONG" else +10})
        if all(is_bull(i,m5_opens,m5_closes) for i in [c0,c1,c2]) and m5_closes[c0]>m5_closes[c1]>m5_closes[c2] and all(body(i,m5_opens,m5_closes)>3 for i in [c0,c1,c2]):
            patrones.append({"n":"3 White Soldiers","t":"LONG","f":"MUY_FUERTE","e":+10 if tipo_signal=="LONG" else -12})
        if rg0>3 and wu0>0.8*rg0 and bd0<0.05*rg0: patrones.append({"n":"Gravestone Doji","t":"SHORT","f":"FUERTE","e":-8 if tipo_signal=="LONG" else +6})
        if rg0>3 and wd0>0.8*rg0 and bd0<0.05*rg0: patrones.append({"n":"Dragonfly Doji","t":"LONG","f":"FUERTE","e":+6 if tipo_signal=="LONG" else -8})
        if is_bull(c1,m5_opens,m5_closes) and is_bear(c0,m5_opens,m5_closes) and m5_opens[c0]<m5_closes[c1] and m5_closes[c0]>m5_opens[c1]:
            patrones.append({"n":"Bearish Harami","t":"SHORT","f":"MODERADA","e":-5 if tipo_signal=="LONG" else +4})
        if abs(m5_highs[c0]-m5_highs[c1])<0.5 and is_bull(c1,m5_opens,m5_closes) and is_bear(c0,m5_opens,m5_closes):
            patrones.append({"n":"Tweezer Top","t":"SHORT","f":"FUERTE","e":-8 if tipo_signal=="LONG" else +6})
        if abs(m5_lows[c0]-m5_lows[c1])<0.5 and is_bear(c1,m5_opens,m5_closes) and is_bull(c0,m5_opens,m5_closes):
            patrones.append({"n":"Tweezer Bottom","t":"LONG","f":"FUERTE","e":+6 if tipo_signal=="LONG" else -8})
        if m5_highs[c0]>m5_highs[c1] and m5_lows[c0]<m5_lows[c1]:
            if is_bear(c0,m5_opens,m5_closes): patrones.append({"n":"Outside Bar Baj","t":"SHORT","f":"FUERTE","e":-7 if tipo_signal=="LONG" else +6})
            else: patrones.append({"n":"Outside Bar Alc","t":"LONG","f":"FUERTE","e":+6 if tipo_signal=="LONG" else -7})
    # C1-C4 ICT/SMC M5
    sh5=swing_highs_crono(m5_highs,min(n5-1,15)); sl5=swing_lows_crono(m5_lows,min(n5-1,15))
    if len(sh5)>=2:
        for i in range(len(sh5)-1):
            hi,hj=sh5[i][1],sh5[i+1][1]
            if abs(hi-hj)/max(hi,hj)<0.0008:
                if price_now>hj*1.001: patrones.append({"n":"EQH barreados","t":"SHORT","f":"MUY_FUERTE","e":-15 if tipo_signal=="LONG" else +12})
                elif price_now<hj*0.998: patrones.append({"n":"EQH BSL pendiente","t":"CUIDADO","f":"FUERTE","e":-8 if tipo_signal=="LONG" else 0})
                break
    if len(sl5)>=2:
        for i in range(len(sl5)-1):
            li,lj=sl5[i][1],sl5[i+1][1]
            if abs(li-lj)/max(li,lj)<0.0008:
                if price_now<lj*0.999: patrones.append({"n":"EQL barreados","t":"LONG","f":"MUY_FUERTE","e":+12 if tipo_signal=="LONG" else -15})
                elif price_now>lj*1.002: patrones.append({"n":"EQL SSL pendiente","t":"CUIDADO","f":"FUERTE","e":-8 if tipo_signal=="SHORT" else 0})
                break
    if n5>=10:
        rh=max(m5_highs[:10]); rl=min(m5_lows[:10]); rr=rh-rl
        if rr>10:
            ih=m5_highs[:10].index(rh); il=m5_lows[:10].index(rl)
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
judas_pts = 20 if judas else 0

# ── PASO 8: CHoCH ────────────────────────────────────────────────
FRESHNESS_LIMIT=6

def validar_estructura(tipo, choch_idx):
    inicio=choch_idx; fin=min(choch_idx+8, len(m5_lows)-1)
    if tipo=='LONG':
        sl=[m5_lows[i] for i in range(inicio+1,fin) if i+1<len(m5_lows) and m5_lows[i]<m5_lows[i-1] and m5_lows[i]<m5_lows[i+1]]
        return (len(sl)>=2 and sl[0]>sl[1]), "HL" if (len(sl)>=2 and sl[0]>sl[1]) else "NO_HL"
    else:
        sh=[m5_highs[i] for i in range(inicio+1,fin) if i+1<len(m5_highs) and m5_highs[i]>m5_highs[i-1] and m5_highs[i]>m5_highs[i+1]]
        return (len(sh)>=2 and sh[0]<sh[1]), "LH" if (len(sh)>=2 and sh[0]<sh[1]) else "NO_LH"

choch_short=False; velas_s=99; estr_s=False
for i in range(1,min(len(m5_lows)-1,20)):
    if m5_lows[i]<m5_lows[i-1] and m5_lows[i]<m5_lows[i+1] and price_now<m5_lows[i]*0.9995:
        choch_short=True; velas_s=i; estr_s,_=validar_estructura('SHORT',i); break

choch_long=False; velas_l=99; estr_l=False
for i in range(1,min(len(m5_highs)-1,20)):
    if m5_highs[i]>m5_highs[i-1] and m5_highs[i]>m5_highs[i+1] and price_now>m5_highs[i]*1.0005:
        choch_long=True; velas_l=i; estr_l,_=validar_estructura('LONG',i); break

choch_short_fresco = choch_short and velas_s<=FRESHNESS_LIMIT and estr_s
choch_long_fresco  = choch_long  and velas_l<=FRESHNESS_LIMIT and estr_l

# ── PASO 9: RED FOLDER ───────────────────────────────────────────
try:
    cal, _ = gh_get('ff_calendar.json')
    eventos = cal.get('events', [])
except:
    eventos = []

HARD_BLOCK=['NFP','CPI','FOMC']
WARNING_CATS=['PPI','GDP','ISM_MANUFACTURERO','ISM_SERVICIOS','JOLTS','ADP','RETAIL_SALES']
red_hard = False; warnings = []
for ev in eventos:
    try:
        ev_dt = datetime.fromisoformat(f"{ev['date']}T{ev['time']}:00+00:00")
        diff_min = (ev_dt - now_utc).total_seconds()/60
        if -30 <= diff_min <= 120:
            if ev['category'] in HARD_BLOCK: red_hard = True
            elif ev['category'] in WARNING_CATS: warnings.append(ev['category'])
    except: pass
warn_msg = "⚠️ "+",".join(set(warnings)) if warnings else ""

# ── PASO 10: SCORE Y DECISIÓN ────────────────────────────────────
best_signal = None
best_score = -999

for z in active_zones:
    zh = z['zh']; zl = z['zl']; zone_size = zh - zl
    tipo = z.get('tipo', 'SHORT' if price_now > (zh+zl)/2 else 'LONG')
    
    patrones, score_pat, patron_bloquea = detectar_patrones(
        m5_opens, m5_highs, m5_lows, m5_closes, h1_highs, h1_lows, price_now, tipo)
    pat_line = fmt_pat(patrones)
    
    score = 0
    dist_pct = min(abs(price_now-zh)/zh, abs(price_now-zl)/zl)
    if zl<=price_now<=zh: score+=35
    elif dist_pct<=0.003: score+=20
    elif dist_pct<=0.015: score+=10
    # v14.2: +20 si H1 alineado con zona, +10 adicional si semanal también alineado
    if (tipo=='LONG' and sesgo_h1=='ALCISTA') or (tipo=='SHORT' and sesgo_h1=='BAJISTA'): score+=20
    if (tipo=='LONG' and sesgo_semanal=='ALCISTA') or (tipo=='SHORT' and sesgo_semanal=='BAJISTA'): score+=10
    choch = choch_short_fresco if tipo=='SHORT' else choch_long_fresco
    velas = velas_s if tipo=='SHORT' else velas_l
    estr = estr_s if tipo=='SHORT' else estr_l
    if choch: score+=30
    elif (tipo=='SHORT' and choch_short and velas_s<=FRESHNESS_LIMIT) or (tipo=='LONG' and choch_long and velas_l<=FRESHNESS_LIMIT): score+=15
    score+=kz_pts; score+=judas_pts; score+=score_pat
    
    # v14.2: Jerarquía correcta — semanal > H1
    # Contra tendencia = zona opuesta al SEMANAL (no al H1)
    # H1 bajista con semanal alcista = corrección = NO penaliza threshold
    contra_semanal = (sesgo_semanal != 'AMBIGUO') and (
        (tipo=='LONG'  and sesgo_semanal=='BAJISTA') or
        (tipo=='SHORT' and sesgo_semanal=='ALCISTA')
    )
    # H1 alineado con zona pero contra semanal = penalización leve
    h1_alineado_zona = (tipo=='LONG' and sesgo_h1=='ALCISTA') or (tipo=='SHORT' and sesgo_h1=='BAJISTA')
    if sesgo_semanal == 'AMBIGUO':
        score_entrar_min = 80   # Sin sesgo macro definido → cauteloso
    elif contra_semanal and not h1_alineado_zona:
        score_entrar_min = 85   # Zona contra semanal Y H1 también contra → muy difícil
    elif contra_semanal:
        score_entrar_min = 75   # Zona contra semanal pero H1 alineado → normal
    else:
        score_entrar_min = 65   # Con tendencia semanal (H1 alineado o corrección) → fácil
    
    if zone_size<=15: entrada=zh if tipo=='SHORT' else zl; sl_calc=zh+8 if tipo=='SHORT' else zl-8
    elif zone_size<=35:
        ote=zh-0.705*zone_size if tipo=='SHORT' else zl+0.295*zone_size; entrada=ote; sl_calc=zh+8 if tipo=='SHORT' else zl-8
    else: entrada=price_now; sl_calc=zh+10 if tipo=='SHORT' else zl-10
    riesgo=abs(entrada-sl_calc); t1=entrada-riesgo if tipo=='SHORT' else entrada+riesgo
    rr=abs(t1-entrada)/max(riesgo,0.01); rr_ok=rr>=1.8
    lotes=round(10/max(riesgo*100,1),3)
    
    # v14.2: CHoCH es BONUS (+30 pts), no requisito para ENTRAR
    # Sin CHoCH fresco se requiere score más alto según jerarquía semanal
    if sesgo_semanal == 'AMBIGUO':
        score_entrar_sin_choch = 90
    elif contra_semanal and not h1_alineado_zona:
        score_entrar_sin_choch = 95   # Contra todo → casi imposible sin CHoCH
    elif contra_semanal:
        score_entrar_sin_choch = 85
    else:
        score_entrar_sin_choch = 75   # Con tendencia semanal → puede entrar sin CHoCH si score alto
    puede_entrar = score>=score_entrar_min and rr_ok and not red_hard and not patron_bloquea and (choch or score>=score_entrar_sin_choch)
    
    if score > best_score:
        best_score = score
        best_signal = {
            'tipo':tipo,'zh':zh,'zl':zl,'zone_size':zone_size,
            'score':score,'score_entrar_min':score_entrar_min,
            'entrada':entrada,'sl_calc':sl_calc,'riesgo':riesgo,
            't1':t1,'rr':rr,'rr_ok':rr_ok,'lotes':lotes,
            'choch':choch,'velas':velas,'estr':estr,
            'pat_line':pat_line,'puede_entrar':puede_entrar,
            'patron_bloquea':patron_bloquea,
            'score_entrar_sin_choch':score_entrar_sin_choch,
            'contra_semanal':contra_semanal,'h1_alineado_zona':h1_alineado_zona
        }

# ── PASO 11: OUTPUT PARA EL TRIGGER ──────────────────────────────
# Construir push si hay señal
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
    judas_str = " 🃏Judas" if judas else ""
    warn_str = f" {warn_msg}" if warn_msg else ""
    red_str = " 🚫HARD_BLOCK" if red_hard else ""

    if puede:
        # ENTRAR
        tipo_emoji = "🔴 SHORT" if t=="SHORT" else "🟢 LONG"
        push_needed = True
        push_title = f"⚡ {tipo_emoji} XAUUSD — ENTRAR"
        push_message = (
            f"{hora_col} COL | Score {score}/{score_min}{judas_str}{warn_str}\n"
            f"Zona: {zl:.0f}–{zh:.0f} | Sesgo H1: {sesgo_h1}\n"
            f"Entrada: {entrada:.2f} | SL: {s['sl_calc']:.2f} | T1: {t1:.2f}\n"
            f"RR: {rr:.1f}x | Lotes: {lotes} | KZ: {kz_name}{kz_emoji}\n"
            f"{pat}"
        )
    elif score >= 50 and not red_hard:
        # ZONA_ALCANZADA
        push_needed = True
        tipo_emoji = "🔴" if t=="SHORT" else "🟢"
        razon = []
        _sin_choch_min = s.get('score_entrar_sin_choch', 75)
        if not s['choch'] and score < _sin_choch_min: razon.append(f"CHoCH pendiente (o Score≥{_sin_choch_min})")
        if not rr >= 1.8: razon.append(f"RR {rr:.1f}x<1.8")
        if score < score_min: razon.append(f"Score {score}<{score_min}")
        if s['patron_bloquea']: razon.append("Patrón bloquea")
        razon_str = " | ".join(razon) if razon else "Esperar confirmación"
        push_title = f"👀 {tipo_emoji} ZONA_ALCANZADA {t} — Monitorear"
        push_message = (
            f"{hora_col} COL | Score {score}{judas_str}{warn_str}\n"
            f"Zona: {zl:.0f}–{zh:.0f} | Precio: {price_now:.2f}\n"
            f"Esperando: {razon_str}\n"
            f"KZ: {kz_name}{kz_emoji} | H1: {sesgo_h1} | Semanal: {sesgo_semanal}\n"
            f"{pat}"
        )

result = {
    'push_needed': push_needed,
    'push_title': push_title,
    'push_message': push_message,
    'price_now': price_now,
    'sesgo_h1': sesgo_h1,
    'hora_utc': now_utc.strftime("%H:%M"),
    'kz_name': kz_name,
    'kz_pts': kz_pts,
    'en_killzone': en_killzone,
    'judas': judas,
    'red_hard': red_hard,
    'warn_msg': warn_msg,
    'signal': best_signal,
    'timestamp': now_utc.isoformat()
}

with open('/tmp/monitor_result.json', 'w') as f:
    json.dump(result, f)

# Output limpio para el trigger (solo el JSON)
print(json.dumps(result))

