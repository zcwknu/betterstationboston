"""Figures for the Better Station paper: crisp, annotation-free style."""
from model import *
import json
from scipy.stats import norm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

# ------------------------------------------------------------------ style
plt.rcdefaults()
plt.rcParams.update({
    'font.family': 'serif', 'font.serif': ['cmr10', 'DejaVu Serif'], 'mathtext.fontset': 'cm',
    'axes.formatter.use_mathtext': True, 'axes.unicode_minus': False,
    'font.size': 9, 'axes.labelsize': 9, 'xtick.labelsize': 8, 'ytick.labelsize': 8,
    'axes.linewidth': .6, 'lines.linewidth': 1.1,
    'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True,
    'xtick.major.size': 3, 'ytick.major.size': 3, 'xtick.minor.size': 1.6, 'ytick.minor.size': 1.6,
    'xtick.major.width': .6, 'ytick.major.width': .6, 'xtick.minor.visible': True, 'ytick.minor.visible': True,
    'axes.spines.top': True, 'axes.spines.right': True, 'savefig.bbox': 'tight', 'savefig.pad_inches': .02,
    'legend.frameon': False, 'legend.fontsize': 7, 'legend.handlelength': 2.0, 'legend.columnspacing': 1.2, 'legend.handletextpad': .5})
TW = 6.5                      # \textwidth in inches
INK, TIE = 'k', '#e4e4e4'
C_K, C_C, C_H, C_G, C_O, C_N, C_W = RED, BLU, GRN, BLU, ORA, '#8c8c8c', '#5a5a5a'
FIG = {}

def plabel(ax, s, x=.03, y=.95, color='k'):
    ax.text(x, y, s, transform=ax.transAxes, ha='left', va='top', fontsize=9, color=color)

vK, vC = wmin('mit', 'Kendall/MIT', V0), wmin('mit', 'Central', V0)
dKC, Hr = o['KC'], H['red']

# ------------------------------------------------------------------ Fig 1: space-time diagram
def spacetime(ax, k_dep):
    yK, yC, yO, yTop = 0.0, 1.53, -0.85, 2.35
    run = dKC - DWELL/60; up = run*(yTop - yC)/(yC - yK)
    for t0 in np.arange(k_dep - 3*Hr, 30, Hr):
        ax.plot([t0 - .5, t0, t0 + run, t0 + run + .5, t0 + run + .5 + up], [yK, yK, yC, yC, yTop], color='0.72', lw=.8, zorder=1)
    ax.plot([0, vK], [yO, yK], ls=(0, (3, 1.5)), color=C_K, lw=1.1)
    ax.plot([0, vC], [yO, yC], ls=(0, (3, 1.5)), color=C_C, lw=1.1)
    tK = k_dep + Hr*np.ceil((vK - k_dep)/Hr - 1e-9)
    dep_C = k_dep + run + .5 + Hr*np.arange(-3, 6); tC = dep_C[dep_C >= vC][0]
    ax.plot([vK, tK], [yK, yK], color=C_K, lw=3.2, alpha=.35, solid_capstyle='butt')
    ax.plot([vC, tC], [yC, yC], color=C_C, lw=3.2, alpha=.35, solid_capstyle='butt')
    ax.plot([tK, tK + run, tK + run + .5, tK + run + .5 + up], [yK, yC, yC, yTop], color=C_K, lw=1.6)
    ax.plot([tC, tC + up], [yC, yTop], color=C_C, lw=1.6, ls=(0, (2, 1.5)) if abs(tC - (tK + run + .5)) < 1e-6 else '-')
    ax.plot([vK, vC], [yK, yC], 'o', ms=3, color='k', zorder=5)
    ax.set_yticks([yO, yK, yC]); ax.set_ylim(yO - .12, yTop); ax.set_xlim(0, 24)
    ax.set_xlabel(r'$t$ (min)'); ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
fig, axs = plt.subplots(1, 2, figsize=(TW, 2.25), sharey=True, gridspec_kw=dict(wspace=.06))
spacetime(axs[0], 12.4 - 2*Hr); spacetime(axs[1], 10.6 - 2*Hr)
axs[0].set_yticklabels([r'$P$', r'$S_1$', r'$S_2$'])
plabel(axs[0], '(a)'); plabel(axs[1], '(b)')
fig.legend(handles=[Line2D([], [], color=C_K, ls=(0, (3, 1.5)), label=r'walk to $S_1$'), Line2D([], [], color=C_C, ls=(0, (3, 1.5)), label=r'walk to $S_2$'),
                    Line2D([], [], color='0.5', lw=3.2, alpha=.35, label='waiting on platform'), Line2D([], [], color='k', lw=1.6, label='ride'),
                    Line2D([], [], color='0.72', lw=.8, label='northbound trains')], ncol=5, loc='upper center', bbox_to_anchor=(.5, 1.07))
fig.savefig('fig_spacetime.pdf'); plt.close(fig)

# ------------------------------------------------------------------ Fig 2: MIT -> Davis phase map
ny, nx = 300, 300
vs = np.linspace(0.6, 2.8, ny); phs = (np.arange(nx) + .5)/nx*Hr
VV, PP = np.meshgrid(vs, phs, indexing='ij')
r = mit_davis(VV.ravel(), 'clock', A=stream(VV.size, Hr, 'clock', ph=PP.ravel()))
Dm = np.sign(np.round((r['Central'] - r['Kendall/MIT']).reshape(ny, nx), 6))
vstar = (WALK[('mit', 'Central')][2] - WALK[('mit', 'Kendall/MIT')][2])/(dKC*60)
fig = plt.figure(figsize=(TW*.72, 2.5)); gs = fig.add_gridspec(1, 2, width_ratios=[6, .8], wspace=.03)
ax = fig.add_subplot(gs[0])
ax.pcolormesh(phs, vs, Dm, cmap=ListedColormap([C_C, TIE, C_K]), vmin=-1.5, vmax=1.5, shading='auto', rasterized=True)
ax.axhline(V0, color='k', lw=.7, ls=(0, (4, 2))); ax.axhline(vstar, color='k', lw=.7, ls=(0, (1, 1.5)))
ax.set_xlabel(r'$\varphi$ (min)'); ax.set_ylabel(r'$v$ (m s$^{-1}$)'); ax.set_xlim(0, Hr); ax.set_ylim(.6, 2.8)
axd = fig.add_subplot(gs[1], sharey=ax); dd = norm.pdf(vs, V0, VSD)
axd.fill_betweenx(vs, 0, dd, color='0.82', lw=0); axd.plot(dd, vs, color='0.35', lw=.6)
axd.axhline(V0, color='k', lw=.7, ls=(0, (4, 2))); axd.axhline(vstar, color='k', lw=.7, ls=(0, (1, 1.5)))
axd.set_xlim(0, dd.max()*1.1); axd.tick_params(labelleft=False, labelbottom=False, bottom=False, top=False, which='both')
axd.set_xlabel(r'$f_V$')
ax.legend(handles=[Patch(color=TIE, label='same train'), Patch(color=C_K, label='Kendall one train earlier'), Patch(color=C_C, label='Central one train earlier'),
                   Line2D([], [], color='k', lw=.7, ls=(0, (4, 2)), label=r'typical walker $\bar v$'), Line2D([], [], color='k', lw=.7, ls=(0, (1, 1.5)), label=r'threshold $v^\ast$')],
          ncol=3, loc='upper center', bbox_to_anchor=(.55, 1.25))
fig.savefig('fig_mit_davis.pdf'); plt.close(fig)

# ------------------------------------------------------------------ Fig 3: expected time vs speed (the envelope)
# every option's conditional mean is a_j + b_j / v  (stationary trains independent of the walker)
TRIPS = {
 'davis': (mit_davis, [('Kendall/MIT', WALK[('mit', 'Kendall/MIT')][2], C_K), ('Central', WALK[('mit', 'Central')][2], C_C)]),
 'necop': (ne_copley, [('North Station', WALK[('ne', 'North Station')][2], C_N), ('Haymarket', WALK[('ne', 'Haymarket')][2], C_H),
                       ('Government Center', WALK[('ne', 'Government Center')][2], C_G),
                       ('Orange to Back Bay', WALK[('ne', 'Haymarket')][2] + WALK[('bb', 'Copley Place')][2], C_O)]),
 'mitcop': (mit_copley, [('Kendall, Red + Green', WALK[('mit', 'Kendall/MIT')][2], C_K),
                         ('Hynes, Green inbound', WALK[('mit', 'Hynes Convention Center')][2], C_H),
                         ('Walk the whole way', WALK[('mit', 'Copley (walk)')][2], C_W)])}
AB = {}
for trip, (fn, opts) in TRIPS.items():
    for model in ['clock', 'random']:
        res = fn(np.full(300000, V0), model)
        AB[(trip, model)] = [(name, float(res[name].mean() - b/(60*V0)), b, c) for name, b, c in opts]
# separability check at two other speeds
chk = {}
for model in ['clock', 'random']:
    for v1 in [0.9, 2.0]:
        res = mit_copley(np.full(200000, v1), model)
        chk[f'{model}_{v1}'] = {n: (float(res[n].mean()), a + b/(60*v1)) for n, a, b, c in AB[('mitcop', model)]}
FIG['separability'] = chk

def crossings(ab, lo=.6, hi=2.8):
    vg = np.linspace(lo, hi, 4001); M = np.array([a + b/(60*vg) for _, a, b, _ in ab]); best = M.argmin(0)
    out = []
    for i in range(1, len(vg)):
        if best[i] != best[i - 1]:
            j, k = best[i - 1], best[i]; aj, bj = ab[j][1], ab[j][2]; ak, bk = ab[k][1], ab[k][2]
            vx = (bk - bj)/(60*(aj - ak)); out.append((ab[j][0], ab[k][0], vx, aj + bj/(60*vx)))
    return out, vg, M, best

fig, axs = plt.subplots(2, 3, figsize=(TW, 3.9), sharex=True, gridspec_kw=dict(wspace=.32, hspace=.08))
FIG['envelope'] = {}
for c, trip in enumerate(['davis', 'necop', 'mitcop']):
    for rr, model in enumerate(['clock', 'random']):
        ax = axs[rr, c]; ab = AB[(trip, model)]; cr, vg, M, best = crossings(ab)
        for q, (name, a, b, col) in enumerate(ab):
            ax.plot(vg, M[q], color=col, lw=1.1)
        env = M.min(0)
        for q in range(len(ab)):
            m = best == q
            if m.any(): ax.fill_between(vg, 0, env, where=m, color=ab[q][3], alpha=.13, lw=0)
        for (_, _, vx, tx) in cr:
            ax.plot([vx], [tx], 'o', ms=3.2, mfc='white', mec='k', mew=.8, zorder=6); ax.axvline(vx, color='k', lw=.5, ls=(0, (1, 1.5)))
        lo_y = env.min() - 2; hi_y = min(M[:, 0].max(), env.max() + 22)
        ax.set_ylim(lo_y, hi_y); ax.set_xlim(.6, 2.8)
        if rr == 1: ax.set_xlabel(r'$v$ (m s$^{-1}$)')
        if c == 0: ax.set_ylabel(r'$\mathbb{E}[T_j\mid V=v]$ (min)')
        plabel(ax, '(%s)' % 'abcdef'[rr*3 + c], x=.82)
        FIG['envelope'][f'{trip}_{model}'] = dict(ab=[(n, a, b) for n, a, b, _ in ab], cross=[(x, y, v, t) for x, y, v, t in cr])
fig.align_ylabels(axs[:, 0])
SHORT = {'Kendall/MIT': 'Kendall', 'Central': 'Central', 'North Station': 'North Station', 'Haymarket': 'Haymarket', 'Government Center': 'Gov. Center',
         'Orange to Back Bay': 'Orange via Back Bay', 'Kendall, Red + Green': 'Kendall (Red + Green)', 'Hynes, Green inbound': 'Hynes (Green)', 'Walk the whole way': 'on foot'}
for c, trip in enumerate(['davis', 'necop', 'mitcop']):
    hs = [Line2D([], [], color=col, lw=1.1, label=SHORT[n]) for n, a, b, col in AB[(trip, 'clock')]]
    axs[0, c].legend(handles=hs, ncol=2, loc='lower center', bbox_to_anchor=(.5, 1.0), fontsize=6.5, columnspacing=.8, handlelength=1.4)
    axs[0, c].set_title(['MIT to Harvard', 'North End to Copley', 'MIT to Copley'][c], fontsize=9, pad=30 if c else 18)
hs = [Line2D([], [], marker='o', ls='', ms=3.2, mfc='white', mec='k', label='switching speed'), Patch(color='0.6', alpha=.3, label='best option (shaded)')]
fig.legend(handles=hs, ncol=2, loc='lower center', bbox_to_anchor=(.5, -.06))
for rr, lab in enumerate(['clockwork', 'randomly placed']):
    axs[rr, 2].yaxis.set_label_position('right'); axs[rr, 2].set_ylabel(lab, rotation=270, labelpad=11)
fig.savefig('fig_envelope.pdf'); plt.close(fig)

# ------------------------------------------------------------------ Fig 4: gaps and waits
fig, axs = plt.subplots(1, 2, figsize=(TW, 2.1), gridspec_kw=dict(wspace=.25, width_ratios=[1.2, 1]))
ax = axs[0]; r_ = np.random.default_rng(3)
rows = [np.arange(0, 48, 6.0) + 1.0, np.sort(np.arange(0, 48, 6.0) + 1.0 + r_.normal(0, 1.5, 8)), np.sort(r_.uniform(0, 48, 8))]
cols3 = ['k', C_O, C_C]
for i, t in enumerate(rows):
    y = 2 - i; t = t[(t > 0) & (t < 46)]
    ax.hlines(y, 0, 46, color='0.75', lw=.6); ax.vlines(t, y - .28, y + .28, color=cols3[i], lw=1.3)
ax.set_xlim(0, 46); ax.set_ylim(-.6, 2.6); ax.set_yticks([2, 1, 0]); ax.set_yticklabels([r'$\mathcal{M}_C$', r'$\mathcal{M}_J$', r'$\mathcal{M}_R$'])
ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator()); ax.set_xlabel(r'$t$ (min)'); plabel(ax, '(a)', y=1.12)
ax = axs[1]
for m, col in [('clock', 'k'), ('jitter', C_O), ('random', C_C)]:
    w = first(stream(300000, 6.0, m, N=12, sig=1.5), 0.0)
    h, b = np.histogram(w, bins=np.linspace(0, 18, 91), density=True); cc = .5*(b[1:] + b[:-1])
    ax.plot(cc, h, color=col, lw=1.1); ax.axvline(w.mean(), color=col, lw=.6, ls=(0, (3, 1.5)))
    FIG[f'wait_{m}'] = float(w.mean())
ax.set_xlim(0, 18); ax.set_ylim(0, .22); ax.set_xlabel(r'$W$ (min)'); ax.set_ylabel(r'$f_W$'); plabel(ax, '(b)', x=.04)
ax.legend(handles=[Line2D([], [], color='k', label=r'clockwork $\mathcal{M}_C$'), Line2D([], [], color=C_O, label=r'jittered $\mathcal{M}_J$'),
                   Line2D([], [], color=C_C, label=r'random $\mathcal{M}_R$'), Line2D([], [], color='0.4', lw=.6, ls=(0, (3, 1.5)), label=r'mean $\mathbb{E}[W]$')], loc='upper right')
fig.savefig('fig_jitter.pdf'); plt.close(fig)

# ------------------------------------------------------------------ Fig 5: random running time (numbers for text + phase map)
def rand_delta(sig_d, nn=200000):
    ph = rng.uniform(0, Hr, nn); k = np.arange(-4, 12); T = ph[:, None] + Hr*k[None, :]
    d = dKC + rng.normal(0, sig_d, T.shape); TC = T + d
    iK = np.argmax(T >= vK, 1); arrK = T[np.arange(nn), iK] + d[np.arange(nn), iK]
    arrC = np.where(TC >= vC, TC, np.inf).min(1); D = arrC - arrK
    kt = dKC + rng.normal(0, sig_d, nn) - (vC - vK)
    return (D < -1e-9).mean(), (D > 1e-9).mean(), D.mean(), np.minimum(np.clip(kt, 0, None), Hr).mean()/Hr, np.minimum(np.clip(-kt, 0, None), Hr).mean()/Hr
sg = np.array([0, .5, 1, 1.5, 2, 2.5, 3]); R = np.array([rand_delta(s) for s in sg]); FIG['slow'] = R.tolist()

rows = []
for k, sd in enumerate(sg):
    P2, P1, ED, th2, th1 = R[k]
    rows.append(f"{sd:.1f} & {100*th1:.1f} & {100*P1:.1f} & {100*th2:.1f} & {100*P2:.1f} & {ED:.2f} \\\\")
open('tab_slow.tex', 'w').write('\n'.join(rows))

# ------------------------------------------------------------------ Fig 6: Government Center (numbers for text + phase maps)
def gc_vs_sigma(v1, sig, nn=60000):
    v = np.full(nn, v1); m = 'jitter' if sig > 0 else 'clock'
    rr = ne_copley(v, 'clock', DE=stream(nn, H['green']/2, m, sig=sig), BC=stream(nn, H['green']/2, m, sig=sig), OR=stream(nn, H['orange'], m, sig=sig))
    return float((rr['Government Center'] < rr['Haymarket'] - 1e-9).mean()), float(rr['Haymarket'].mean()), float(rr['Government Center'].mean())
sigs = np.linspace(0, 3, 13); GC = {}
for v1 in [V0 - VSD, V0, V0 + VSD]:
    GC[round(v1, 2)] = [gc_vs_sigma(v1, s_) for s_ in sigs]
    GC[f'{round(v1, 2)}_random'] = float((lambda q: (q['Government Center'] < q['Haymarket'] - 1e-9).mean())(ne_copley(np.full(60000, v1), 'random')))
FIG['gc'] = GC

rows = []
for v1, name in [(V0 - VSD, 'Slow'), (V0, 'Typical'), (V0 + VSD, 'Fast')]:
    kap_ = wmin('ne', 'Government Center', v1) - wmin('ne', 'Haymarket', v1) - (o['NG'] - o['NH'])
    closed = max(0.0, min(4.0, 4.0 - kap_))**2/32
    g = GC[round(v1, 2)]
    rows.append(f"{name} ({v1:.2f}) & {kap_:.2f} & {100*closed:.1f} & {100*g[0][0]:.1f} & {100*g[6][0]:.1f} & {100*g[12][0]:.1f} & {100*GC[f'{round(v1, 2)}_random']:.1f} & {g[0][1]:.1f} & {g[0][2]:.1f} \\\\")
open('tab_gc.tex', 'w').write('\n'.join(rows))

json.dump(FIG, open('figs.json', 'w'), indent=1, default=float)
for k, v in FIG['envelope'].items(): print(k, [(n, round(a, 2), round(b)) for n, a, b in v['ab']], [(x, y, round(vv, 3), round(t, 2)) for x, y, vv, t in v['cross']])
print('sep', {k: {n: (round(a, 2), round(b, 2)) for n, (a, b) in v.items()} for k, v in FIG['separability'].items()})
print('waits', FIG['wait_clock'], FIG['wait_jitter'], FIG['wait_random'])
print('gc', {k: (np.round(np.array(v)[[0, 6, 12]], 3).tolist() if isinstance(v, list) else round(v, 3)) for k, v in GC.items()})
