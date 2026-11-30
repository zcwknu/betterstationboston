from model import *
# ---------------------------------------------------------------- run everything
n = 40000
OUT['offsets'] = o; OUT['N'] = dict(red=NR, orange=NO, green=NG)
OUT['walk'] = {f'{a}|{b}': dict(straight=w[0], factor=w[1], route=w[2], min134=w[2]/V0/60) for (a, b), w in WALK.items()}
for name, fn in [('mit_davis', mit_davis), ('ne_copley', ne_copley), ('mit_copley', mit_copley)]:
    OUT[name] = {}
    for model in ['clock', 'jitter', 'random']:
        OUT[name][model] = {'v134': summarize(fn(np.full(n, V0), model)), 'pop': summarize(fn(walkers(n), model))}

# closed forms ------------------------------------------------------------
K134 = o['KC'] - (wmin('mit', 'Central', V0) - wmin('mit', 'Kendall/MIT', V0))
vstar = (WALK[('mit', 'Central')][2] - WALK[('mit', 'Kendall/MIT')][2])/(o['KC']*60)
H1 = H2 = H['green']/2
kap = lambda v: wmin('ne', 'Government Center', v) - wmin('ne', 'Haymarket', v) - (o['NG'] - o['NH'])
def pgc(v):
    k = np.atleast_1d(kap(np.asarray(v, float))); w = (np.arange(2000) + .5)/2000*H1
    out = np.minimum(np.clip(w[None, :] - k[:, None], 0, None), H2).mean(1)/H2
    return out if out.size > 1 else float(out[0])
vgc = (WALK[('ne', 'Government Center')][2] - WALK[('ne', 'Haymarket')][2])/((H1 + o['NG'] - o['NH'])*60)
GCpair = {m: float((lambda r: (r['Government Center'] < r['Haymarket'] - 1e-9).mean())(ne_copley(np.full(n, V0), m))) for m in ['clock','jitter','random']}
OUT['closed'] = dict(GCpair=GCpair, K134=K134, PKendall=-K134/H['red'], vstar=vstar, kappa134=kap(V0), PGC134=float(pgc(V0)), vgc=vgc,
                     frac_fast_vstar=float((walkers(400000) > vstar).mean()), frac_fast_vgc=float((walkers(400000) > vgc).mean()))

# random run-time check (Kendall -> Central with sd sigma per train) ----------
def rand_delta(sig_d, nn=200000):
    Hd = H['red']; ph = rng.uniform(0, Hd, nn); wK = wmin('mit', 'Kendall/MIT', V0); wC = wmin('mit', 'Central', V0)
    k = np.arange(-4, 12); T = ph[:, None] + Hd*k[None, :]; d = o['KC'] + rng.normal(0, sig_d, T.shape)
    TC = T + d  # passing times at Central (per train run time)
    iK = np.argmax(T >= wK, 1); tK = T[np.arange(nn), iK]
    arrK = tK + d[np.arange(nn), iK] + (o['KD'] - o['KC'])
    arrC = np.where(TC >= wC, TC, np.inf).min(1) + (o['KD'] - o['KC'])
    D = arrC - arrK
    Kt = d.mean() * 0 + o['KC'] - (wC - wK)  # nominal
    kt = o['KC'] + rng.normal(0, sig_d, nn) - (wC - wK)
    th2 = np.minimum(np.clip(kt, 0, None), Hd).mean()/Hd; th1 = np.minimum(np.clip(-kt, 0, None), Hd).mean()/Hd
    return dict(sig=sig_d, P2=float((D < -1e-9).mean()), P1=float((D > 1e-9).mean()), ED=float(D.mean()), th2=float(th2), th1=float(th1))
OUT['rand_delta'] = [rand_delta(s) for s in [0, 0.5, 1, 1.5, 2, 3]]

# wait-time models -----------------------------------------------------------
def waits(model, nn=200000, sig=1.5, N=12):
    A = stream(nn, 6.0, model, N=N, sig=sig); return first(A, 0.0)
OUT['wait'] = {m: float(waits(m).mean()) for m in ['clock', 'jitter', 'random']}
OUT['wait_theory_random'] = 6.0*12/13

json.dump(OUT, open('results.json', 'w'), indent=1, default=float)

# ---------------------------------------------------------------- tables (LaTeX snippets)
def red_table():
    rows = []; st = L['Red (Ashmont)']['stops']; sg = L['Red (Ashmont)']['seg_m']; v = L['Red (Ashmont)']['v_mph']*0.44704
    cum = 0.0; cd = 0.0
    for i in range(len(sg)):
        t = (segT(sg[i], v) + DWELL)/60; cum += t; cd += sg[i]
        rows.append(f"{st[i]} -- {st[i+1]} & {sg[i]/MI:.2f} & {sg[i]:,.0f} & {cd/MI:.2f} & {t:.2f} & {cum:.1f} \\\\")
        if st[i+1] == 'JFK/UMass': rows.append('\\midrule')
    rows.append('\\midrule\\multicolumn{6}{l}{\\emph{Braintree branch (cumulative from JFK/UMass)}}\\\\')
    stb = L['Red (Braintree)']['stops']; sgb = L['Red (Braintree)']['seg_m']; j = stb.index('JFK/UMass'); cum = 0.0; cd = 0.0
    for i in range(j, len(sgb)):
        t = (segT(sgb[i], v) + DWELL)/60; cum += t; cd += sgb[i]
        rows.append(f"{stb[i]} -- {stb[i+1]} & {sgb[i]/MI:.2f} & {sgb[i]:,.0f} & {cd/MI:.2f} & {t:.2f} & {cum:.1f} \\\\")
    open('tab_red.tex', 'w').write('\n'.join(rows).replace('&amp;', '&'))
red_table()

def line_table():
    rows = []
    spec = [('Red', 'Red (Ashmont)', '22.05', '6', '20'), ('Red', 'Red (Braintree)', '22.05', '6', ''),
            ('Orange', 'Orange', '20.40', '6', ''), ('Green', 'Green B', '9.8$^\\ast$', '8', '45--62$^\\dagger$'),
            ('Green', 'Green C', '9.8$^\\ast$', '8', ''), ('Green', 'Green D', '9.8$^\\ast$', '8', ''), ('Green', 'Green E', '9.8$^\\ast$', '8', '')]
    for fam, ln, avg, hw, pub in spec:
        d = sum(L[ln]['seg_m'])/MI; nst = len(L[ln]['stops']); vc = L[ln]['v_mph']
        imp = round(cyc(ln)/float(hw))
        lab = ln
        rows.append(f"{lab} & {nst} & {d:.2f} & {avg} & {vc:.1f} & {hw} & {imp} & {pub} \\\\")
    open('tab_lines.tex', 'w').write('\n'.join(rows))
line_table()

def walk_table():
    lab = {'mit': '77 Mass.\\ Ave', 'ne': "Polcari's", 'bb': 'Back Bay station', 'cp': 'Copley station'}
    short = {'Hynes Convention Center': 'Hynes', 'Government Center': 'Gov.\\ Center', 'Copley (walk)': 'Copley (on foot)'}
    rows = []
    for (a, b), (d0, f, d) in WALK.items():
        if 'Yamato' in b: continue
        rows.append(f"{lab[a]} & {short.get(b, b)} & {d0:.0f} & {f:.2f} & {d:.0f} & {d/V0/60:.1f} & {d/(V0-VSD)/60:.1f} & {d/(V0+VSD)/60:.1f} \\\\")
    open('tab_walk.tex', 'w').write('\n'.join(rows))
walk_table()

def result_table():
    rows = []
    names = {'mit_davis': 'MIT $\\to$ Harvard', 'ne_copley': 'North End $\\to$ Copley', 'mit_copley': 'MIT $\\to$ Copley'}
    for sc in ['mit_davis', 'ne_copley', 'mit_copley']:
        first_ = True
        for opt in OUT[sc]['clock']['pop']:
            c = OUT[sc]['clock']['pop'][opt]; r = OUT[sc]['random']['pop'][opt]
            rows.append(f"{names[sc] if first_ else ''} & {opt} & {c['mean']:.1f} & {100*c['strict']:.1f} & {100*c['tie']:.1f} & {r['mean']:.1f} & {r['p90']:.1f} & {100*r['strict']:.1f} \\\\")
            first_ = False
        rows.append('\\midrule')
    open('tab_results.tex', 'w').write('\n'.join(rows[:-1]))
result_table()

