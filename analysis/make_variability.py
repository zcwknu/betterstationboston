"""Walking vs train variability: tab_var.tex, fig_variability.pdf, var.json.
Run after make_figures.py (reads figs.json)."""
from model import *
import os
import json, re
HERE = os.path.dirname(os.path.abspath(__file__))
# reuse the plotting style (rcParams, colours, plabel, TW) defined at the top of make_figures.py
exec(open(os.path.join(HERE, 'make_figures.py')).read().split('# ------------------------------------------------------------------ Fig 1')[0].split('from model import *')[1].split('vK, vC =')[0])
n = 200000
V = walkers(n); iv = 1/V
stats = dict(mean=float(V.mean()), harm=float(1/iv.mean()), sd_iv=float(iv.std()))
print(stats)
# envelope coefficients (b, a_clockwork, a_random) per option, written by make_figures.py
E = json.load(open('figs.json'))['envelope']
env = {}
for trip in ('davis', 'necop', 'mitcop'):
    for (name, ac, b), (_, ar, _) in zip(E[trip + '_clock']['ab'], E[trip + '_random']['ab']):
        env[name] = (int(round(b)), ac, ar)
trips = {'MIT $\\to$ Harvard': (mit_davis, ['Kendall/MIT', 'Central']),
         'North End $\\to$ Copley': (ne_copley, ['North Station', 'Haymarket', 'Government Center', 'Orange to Back Bay']),
         'MIT $\\to$ Copley': (mit_copley, ['Kendall, Red + Green', 'Hynes, Green inbound', 'Walk the whole way'])}
envkey = {'Kendall/MIT': 'Kendall/MIT', 'Central': 'Central', 'North Station': 'North Station', 'Haymarket': 'Haymarket',
          'Government Center': 'Gov.\\ Center (B/C/D/E)', 'Orange to Back Bay': 'Orange via Back Bay',
          'Kendall, Red + Green': 'Kendall, Red + Green', 'Hynes, Green inbound': 'Hynes, Green', 'Walk the whole way': 'On foot'}
rows, out = [], {}
vfix = np.full(60000, V0)
for t, (fn, opts) in trips.items():
    rc, rr = fn(vfix, 'clock'), fn(vfix, 'random')
    # walking-only spread: population speeds, trains frozen at their mean contribution
    for i, k in enumerate(opts):
        b, ac, ar = env[k]
        sw = b*iv.std()/60
        out[k] = dict(b=b, sd_clock=float(rc[k].std()), sd_rand=float(rr[k].std()), sd_walk=float(sw))
        name = envkey[k]
        rows.append(f"{t if i == 0 else ''} & {name} & {b} & {rc[k].std():.2f} & {rr[k].std():.2f} & {sw:.2f} \\\\")
    rows.append('\\midrule')
    # share of walkers whose best option (by a+b/v) differs from the typical walker's
    for model, col in (('clock', 1), ('random', 2)):
        A = np.array([env[k][col] for k in opts]); B = np.array([env[k][0] for k in opts])
        best = np.argmin(A[:, None] + B[:, None]/V[None, :]/60, 0); typ = np.argmin(A + B/V0/60)
        out[f'{t}|{model}'] = dict(typ=opts[typ], share_other=float((best != typ).mean()))
open('tab_var.tex', 'w').write('\n'.join(rows[:-1]) + '\n')
# head start for Kendall vs Central
db = WALK[('mit', 'Central')][2] - WALK[('mit', 'Kendall/MIT')][2]; d = o['KC']
Kw = d - db/V/60
out['KC'] = dict(db=db, delta=d, K_typ=d - db/V0/60, sdK_walk=float(Kw.std()), pKpos=float((Kw > 0).mean()))
# harmonic-speed example: Haymarket vs Gov Center crossing, clockwork
bH, aH, _ = env['Haymarket']; bG, aG, _ = env['Government Center']
vx = (bG - bH)/((aH - aG)*60); out['vx_HG'] = vx
m, s = 2.0, 0.3; vv = rng.normal(m, s, 400000); vv = vv[(vv > .6)]
out['ex'] = dict(m=m, s=s, vh=float(1/np.mean(1/vv)))
out['stats'] = stats
json.dump(out, open('var.json', 'w'), indent=1); print(json.dumps(out, indent=1))

# ------------------------------------------------------------ figure
fig, axs = plt.subplots(1, 2, figsize=(TW, 2.5), gridspec_kw=dict(wspace=.32, width_ratios=[1.25, 1]))
ax = axs[0]
labs = ['Kendall', 'Central', 'North Sta.', 'Haymarket', 'Gov. Ctr.', 'Orange', 'Kendall route', 'Hynes', 'On foot']
keys = trips['MIT $\\to$ Harvard'][1] + trips['North End $\\to$ Copley'][1] + trips['MIT $\\to$ Copley'][1]
y = np.arange(len(keys))[::-1].astype(float); y[:2] += 1; y[:6] += 1
hh = .26
ax.barh(y + hh, [out[k]['sd_clock'] for k in keys], hh, color='0.75', label='trains, clockwork')
ax.barh(y, [out[k]['sd_rand'] for k in keys], hh, color='0.45', label='trains, randomly placed')
ax.barh(y - hh, [out[k]['sd_walk'] for k in keys], hh, color=C_K, label='walking speed')
ax.set_yticks(y); ax.set_yticklabels(labs); ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax.set_xlabel('standard deviation of trip time (min)'); ax.set_xlim(0, None)
ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.0), ncol=3, fontsize=6.5); plabel(ax, '(a)', x=.9)
ax = axs[1]
k = np.linspace(-6, 3, 600)
from scipy.stats import gaussian_kde
kd = gaussian_kde(Kw[:40000])(k)
for sd, ls in ((0.25, '-'), (0.5, '--')):
    ax.plot(k, norm.pdf(k, out['KC']['K_typ'], sd), color='0.35', ls=ls, label=fr'trains, $\sigma_\delta={sd}$ min')
ax.fill_between(k, kd, color=C_K, alpha=.25, lw=0); ax.plot(k, kd, color=C_K, label='walking speed')
ax.axvline(0, color='k', lw=.6, ls=':')
ax.set_xlabel(r'head start of Central, $\tilde K$ (min)'); ax.set_ylabel('density'); ax.set_xlim(-6, 3); ax.set_ylim(0, 1.75)
ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.0), ncol=2, fontsize=6.5); plabel(ax, '(b)', x=.9)
fig.savefig('fig_variability.pdf'); plt.close(fig)
