"""Shared model for the Better Station paper: running times, walkers, train streams, trips."""
import json, math, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import ListedColormap, BoundaryNorm
import os
sys.path[:0] = ['.', '..']
from boston_data import S, P, hav

rng = np.random.default_rng(7)
L = json.load(open('lines.json' if os.path.exists('lines.json') else '../lines.json'))
MI = 1609.344
ACC, DWELL = 1.0, 30.0
RED, ORA, GRN, BLU, GRY = '#DA291C', '#ED8B00', '#00843D', '#003DA5', '#7c878e'
plt.rcParams.update({'font.family': 'serif', 'mathtext.fontset': 'cm', 'font.size': 9,
                     'axes.spines.top': False, 'axes.spines.right': False, 'savefig.bbox': 'tight'})
OUT = {}

# ---------------------------------------------------------------- running-time model
def segT(d, v):
    return d/v + v/ACC if d >= v*v/ACC else 2*math.sqrt(d/ACC)

def off(line, a, b, dwell=DWELL):
    st, sg, v = L[line]['stops'], L[line]['seg_m'], L[line]['v_mph']*0.44704
    i, j = sorted((st.index(a), st.index(b)))
    return sum(segT(sg[k], v) + dwell for k in range(i, j))/60

def e2e(line): st = L[line]['stops']; return off(line, st[0], st[-1])
def cyc(line): return 2*e2e(line) + 10.0

# ---------------------------------------------------------------- walking
V0, VSD = 1.34, 0.37          # Daamen & Hoogendoorn free-speed distribution
from boston_data import ROUTES, route_len
ORIG = {'mit': '77 Massachusetts Ave (MIT)', 'ne': "Polcari's Coffee, 105 Salem St", 'bb': None}
WALK = {}
for (o_, s_), pts in ROUTES.items():
    d0 = hav(pts[0], pts[-1]); d = route_len(pts); WALK[(o_, s_)] = (d0, d/d0, d)
def wmin(o, s, v): return WALK[(o, s)][2]/v/60
def walkers(n):
    v = rng.normal(V0, VSD, 3*n); v = v[(v > 0.6) & (v < 2.4)][:n]; return v

# ---------------------------------------------------------------- headways and streams
H = {'red': 6.0, 'orange': 6.0, 'green': 8.0}
NR = round((cyc('Red (Ashmont)') + cyc('Red (Braintree)'))/2/H['red'])
NO = round(cyc('Orange')/H['orange'])
NG = {b: round(cyc('Green '+b)/H['green']) for b in 'BCDE'}

def stream(n, Hd, model, N=12, sig=1.5, K=40, ph=None):
    """n x K array of a stream's passing times at its reference stop (minutes from departure)."""
    if model == 'random':
        C = N*Hd; u = rng.uniform(0, C, (n, N))
        A = np.concatenate([u + m*C for m in range(-1, int(120/C)+2)], 1)
    else:
        p = rng.uniform(0, Hd, (n, 1)) if ph is None else np.broadcast_to(np.asarray(ph, float).reshape(-1, 1), (n, 1))
        A = p + Hd*np.arange(-3, K)[None, :]
        if model == 'jitter': A = A + rng.normal(0, sig, A.shape)
    return A

def merged(n, Hd, m, model, Ns, sig=1.5):
    """m branches of headway Hd sharing a trunk; clockwork = interleaved."""
    if model == 'clock': return stream(n, Hd/m, 'clock')
    return np.concatenate([stream(n, Hd, model, N=Ns[i], sig=sig) for i in range(m)], 1)

def first(A, t, o=0.0):
    t = np.broadcast_to(np.asarray(t, float), (A.shape[0],))
    return np.where(A + o >= t[:, None] - 1e-9, A, np.inf).min(1)

# ---------------------------------------------------------------- offsets used
o = dict(KC=off('Red (Ashmont)', 'Kendall/MIT', 'Central'), KD=off('Red (Ashmont)', 'Kendall/MIT', 'Harvard'),
         KP=off('Red (Ashmont)', 'Kendall/MIT', 'Park Street'),
         NH=off('Green E', 'North Station', 'Haymarket'), NG=off('Green E', 'North Station', 'Government Center'),
         NC=off('Green E', 'North Station', 'Copley'), GC=off('Green B', 'Government Center', 'Copley'),
         PC=off('Green E', 'Park Street', 'Copley'), HyC=off('Green D', 'Hynes Convention Center', 'Copley'),
         HB=off('Orange', 'Haymarket', 'Back Bay'))
TRANSFER = 2.0   # Red -> Green at Park Street, platform to platform

# ---------------------------------------------------------------- scenarios
def mit_davis(v, model, sig=1.5, A=None):
    n = len(v); A = stream(n, H['red'], model, N=NR, sig=sig) if A is None else A
    return {'Kendall/MIT': first(A, wmin('mit', 'Kendall/MIT', v)) + o['KD'],
            'Central': first(A, wmin('mit', 'Central', v), o['KC']) + o['KD']}

def ne_copley(v, model, sig=1.5, DE=None, BC=None, OR=None):
    n = len(v)
    DE = merged(n, H['green'], 2, model, [NG['D'], NG['E']], sig) if DE is None else DE
    BC = merged(n, H['green'], 2, model, [NG['B'], NG['C']], sig) if BC is None else BC
    OR = stream(n, H['orange'], model, N=NO, sig=sig) if OR is None else OR
    w = lambda s: wmin('ne', s, v)
    return {'North Station': first(DE, w('North Station')) + o['NC'],
            'Haymarket': first(DE, w('Haymarket'), o['NH']) + o['NC'],
            'Government Center': np.minimum(first(DE, w('Government Center'), o['NG']) + o['NC'],
                                            first(BC, w('Government Center')) + o['GC']),
            'Orange to Back Bay': first(OR, w('Haymarket')) + o['HB'] + WALK[('bb', 'Copley Place')][2]/v/60}

def mit_copley(v, model, sig=1.5, RS=None, PK=None, HY=None):
    """MIT -> Copley."""
    n = len(v)
    RS = stream(n, H['red'], model, N=NR, sig=sig) if RS is None else RS
    PK = merged(n, H['green'], 4, model, [NG[b] for b in 'BCDE'], sig) if PK is None else PK
    HY = merged(n, H['green'], 3, model, [NG[b] for b in 'BCD'], sig) if HY is None else HY
    tk = first(RS, wmin('mit', 'Kendall/MIT', v)) + o['KP'] + TRANSFER
    return {'Kendall, Red + Green': first(PK, tk) + o['PC'],
            'Hynes, Green inbound': first(HY, wmin('mit', 'Hynes Convention Center', v)) + o['HyC'],
            'Walk the whole way': wmin('mit', 'Copley (walk)', v)}

def summarize(res):
    k = list(res); M = np.vstack([res[x] for x in k]); m = M.min(0); win = M <= m + 1e-6; c = win.sum(0)
    return {x: dict(mean=float(M[i].mean()), p90=float(np.quantile(M[i], .9)),
                    strict=float((win[i] & (c == 1)).mean()), tie=float((win[i] & (c > 1)).mean()))
            for i, x in enumerate(k)}

