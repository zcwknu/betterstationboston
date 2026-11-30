"""Route maps for the three Boston trips (geographic, schematic river)."""
from model import *
from boston_data import LINES, ROUTES
from matplotlib.lines import Line2D
import matplotlib.patheffects as pe

plt.rcdefaults()
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['cmr10', 'DejaVu Serif'], 'mathtext.fontset': 'cm',
                     'axes.formatter.use_mathtext': True, 'axes.unicode_minus': False, 'font.size': 8,
                     'axes.linewidth': .6, 'savefig.bbox': 'tight', 'savefig.pad_inches': .02})
LAT0 = 42.36
KX, KY = 111.32*np.cos(np.radians(LAT0)), 110.57          # km per degree
def xy(c): return ((c[1] + 71.08)*KX, (c[0] - LAT0)*KY)
LINECOL = {'Red': RED, 'Orange': ORA, 'Green': GRN}
WATER = '#cfe2f3'
# Charles River centreline, west to east (approximate, for orientation only)
RIVER = [(42.3720, -71.1300), (42.3685, -71.1222), (42.3640, -71.1190), (42.3600, -71.1165), (42.3535, -71.1105),
         (42.3527, -71.1000), (42.3545, -71.0915), (42.3580, -71.0830), (42.3617, -71.0748), (42.3672, -71.0700),
         (42.3700, -71.0625), (42.3698, -71.0560), (42.3660, -71.0480)]
C_W = '#5a5a5a'

def base(ax, ext):
    rx, ry = zip(*[xy(p) for p in RIVER])
    ax.plot(rx, ry, color=WATER, lw=9, solid_capstyle='round', zorder=0)
    for name, seq in LINES.items():
        fam = name.split()[0]; pts = np.array([xy(S[s]) for s in seq])
        ax.plot(pts[:, 0], pts[:, 1], color=LINECOL[fam], lw=1.0, alpha=.35, zorder=1)
        ax.plot(pts[:, 0], pts[:, 1], 'o', ms=1.6, color=LINECOL[fam], alpha=.45, zorder=1)
    (x0, y0), (x1, y1) = xy((ext[2], ext[0])), xy((ext[3], ext[1]))
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    sx, sy = x0 + .06*(x1 - x0), y0 + .05*(y1 - y0)
    ax.plot([sx, sx + .5], [sy, sy], color='k', lw=1.2); ax.text(sx + .25, sy + .04*(y1 - y0), '500 m', ha='center', fontsize=6.5)

def ride(ax, line, a, b, col, lw=3.0):
    seq = LINES[line]; i, j = sorted((seq.index(a), seq.index(b)))
    pts = np.array([xy(S[s]) for s in seq[i:j + 1]])
    ax.plot(pts[:, 0], pts[:, 1], color=col, lw=lw, solid_capstyle='round', zorder=3)

def walk(ax, key, col, off=0.0):
    pts = np.array([xy(p) for p in ROUTES[key]]) + off
    ax.plot(pts[:, 0], pts[:, 1], color=col, lw=1.3, ls=(0, (3, 1.6)), zorder=4)

def stn(ax, name, dx=.05, dy=.05, ha='left', va='bottom'):
    x, y = xy(S[name]); ax.plot(x, y, 'o', ms=4.2, mfc='white', mec='k', mew=.8, zorder=5)
    ax.text(x + dx, y + dy, name.replace('/MIT', '').replace(' Convention Center', '').replace('Government Center', 'Gov. Center'),
            fontsize=6.5, ha=ha, va=va, zorder=6, path_effects=[pe.withStroke(linewidth=2.2, foreground='white')])

def origin(ax, c): x, y = xy(c); ax.plot(x, y, '*', ms=9, color='k', mec='white', mew=.5, zorder=7)
def dest(ax, c): x, y = xy(c); ax.plot(x, y, 's', ms=5.5, color='k', mec='white', mew=.5, zorder=7)

fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.75), gridspec_kw=dict(wspace=.05, width_ratios=[1.0, 1.0, 1.25]))
# (a) MIT -> Davis
ax = axs[0]; base(ax, (-71.128, -71.078, 42.350, 42.380))
pm = P['77 Massachusetts Ave (MIT)']
ride(ax, 'Red (Ashmont)', 'Kendall/MIT', 'Harvard', RED)
walk(ax, ('mit', 'Kendall/MIT'), RED); walk(ax, ('mit', 'Central'), BLU)
for s, dx, ha in [('Kendall/MIT', .08, 'left'), ('Central', -.08, 'right')]: stn(ax, s, dx=dx, ha=ha)
origin(ax, pm); dest(ax, S['Harvard']); stn(ax, 'Harvard', dx=.08)
ax.text(.03, .95, '(a)', transform=ax.transAxes, va='top', fontsize=8.5)
# (b) North End -> Copley
ax = axs[1]; base(ax, (-71.087, -71.046, 42.343, 42.372))
pn = P["Polcari's Coffee, 105 Salem St"]; pc = P['Copley Place / Copley Sq']
ride(ax, 'Green E', 'North Station', 'Copley', GRN); ride(ax, 'Orange', 'Haymarket', 'Back Bay', ORA, lw=2.2)
walk(ax, ('ne', 'North Station'), '#8c8c8c'); walk(ax, ('ne', 'Haymarket'), GRN); walk(ax, ('ne', 'Government Center'), BLU)
walk(ax, ('bb', 'Copley Place'), ORA)
stn(ax, 'Haymarket', dx=.07, dy=-.06, va='top')
for s, dx, ha in [('North Station', -.06, 'right'), ('Government Center', -.06, 'right'),
                  ('Park Street', -.06, 'right'), ('Back Bay', -.06, 'right')]: stn(ax, s, dx=dx, ha=ha)
origin(ax, pn); dest(ax, S['Copley']); stn(ax, 'Copley', dx=-.06, dy=.08, ha='right')
ax.text(.03, .95, '(b)', transform=ax.transAxes, va='top', fontsize=8.5)
# (c) MIT -> Copley
ax = axs[2]; base(ax, (-71.104, -71.056, 42.342, 42.368))
ride(ax, 'Red (Ashmont)', 'Kendall/MIT', 'Park Street', RED); ride(ax, 'Green E', 'Park Street', 'Copley', GRN)
ride(ax, 'Green D', 'Hynes Convention Center', 'Copley', GRN)
walk(ax, ('mit', 'Kendall/MIT'), RED); walk(ax, ('mit', 'Hynes Convention Center'), GRN); walk(ax, ('mit', 'Copley (walk)'), C_W, off=np.array([.03, .03]))
for s, dx, ha in [('Kendall/MIT', .06, 'left'), ('Park Street', .06, 'left'), ('Hynes Convention Center', -.06, 'right')]: stn(ax, s, dx=dx, ha=ha)
origin(ax, pm); dest(ax, S['Copley']); stn(ax, 'Copley', dx=.06, dy=-.22)
ax.text(.03, .95, '(c)', transform=ax.transAxes, va='top', fontsize=8.5)
def W(c, l): return Line2D([], [], color=c, lw=1.3, ls=(0, (3, 1.6)), label=l)
def Rd(c, l): return Line2D([], [], color=c, lw=3, label=l)
LG = [[W(RED, 'walk to Kendall'), W(BLU, 'walk to Central')],
      [W('#8c8c8c', 'walk to North Station'), W(GRN, 'walk to Haymarket'), W(BLU, 'walk to Gov. Center'), W(ORA, 'Back Bay to Copley Place')],
      [W(RED, 'walk to Kendall'), W(GRN, 'walk to Hynes'), W(C_W, 'walk to Copley')]]
for ax, hs in zip(axs, LG):
    ax.legend(handles=hs, loc='upper left', bbox_to_anchor=(0, -.02), ncol=1, fontsize=6.3, frameon=False, handlelength=2.4)
fig.canvas.draw(); top = max(a.get_position().y1 for a in axs)
fig.legend(handles=[Line2D([], [], marker='*', ls='', ms=8, color='k', label='origin'), Line2D([], [], marker='s', ls='', ms=5, color='k', label='destination'),
                    Line2D([], [], marker='o', ls='', ms=4, mfc='white', mec='k', label='station used'),
                    Rd(RED, 'Red Line ride'), Rd(GRN, 'Green Line ride'), Rd(ORA, 'Orange Line ride')],
           loc='lower center', bbox_to_anchor=(.5, top - .005), ncol=6, fontsize=6.5, frameon=False, columnspacing=1.0, handlelength=1.8)
fig.savefig('fig_maps.pdf'); plt.close(fig)
print('ok')
