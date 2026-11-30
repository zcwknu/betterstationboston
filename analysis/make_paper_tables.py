"""Write the three appendix tables of the paper as complete LaTeX table environments.

Inputs (written by make_tables.py, in the working directory):
    tab_red.tex      rows of the Red Line segment table
    tab_lines.tex    rows of the line-parameter table
    results.json     population simulation results for the three worked examples
Output: <outdir>/red_line.tex, line_parameters.tex, trip_results.tex
"""
import json, os, sys

outdir = sys.argv[1] if len(sys.argv) > 1 else '../paper/tables'
os.makedirs(outdir, exist_ok=True)

def table(name, colspec, header, body, caption, label, extra=''):
    tex = (f"\\begin{{table}}[htbp]\n\\centering\n\\small\n{extra}\\begin{{tabular}}{{{colspec}}}\n\\toprule\n{header}\\\\\n"
           f"\\midrule\n{body.strip()}\n\\bottomrule\n\\end{{tabular}}\n\\caption{{{caption}}}\n\\label{{{label}}}\n\\end{{table}}\n")
    open(os.path.join(outdir, name), 'w').write(tex)

table('red_line.tex', 'lrrrrr',
      r"Segment & mi & m & Cum.\ mi & $t(d)$ (min) & Cum.\ (min)",
      open('tab_red.tex').read(),
      r"Red Line segments, from Alewife southward. Times include a 30~s dwell. The trunk ends at JFK/UMass, followed by the Ashmont branch; the Braintree branch is listed separately.",
      'tab:red')

table('line_parameters.tex', 'lrrrrrrr',
      r"Line & Stations & Miles & Avg.\ mph & $v_c$ mph & $H$ & $N$ impl. & $N$ publ.",
      open('tab_lines.tex').read(),
      r"Line parameters. $H$ (min) is the assumed peak headway per service \cite{wikired, wikigreen}. $N$ implied is the round-trip time, with 5~min layovers, divided by $H$. $^\ast$Green central subway \cite{transitmatters2025}; surface running times are rough. $^\dagger$All Green branches together \cite{wikigreen}.",
      'tab:lines', extra='\\setlength{\\tabcolsep}{4pt}\n')

# Trip results: for each model, mean time, share of trips the option is strictly fastest, and share it ties for fastest.
# Within a trip, the "wins" column plus the trips that ended in a tie (counted once) add to 100%.
R = json.load(open('results.json'))
names = {'mit_davis': r'MIT $\to$ Harvard', 'ne_copley': r'North End $\to$ Copley', 'mit_copley': r'MIT $\to$ Copley'}
rows = []
for sc, title in names.items():
    opts = list(R[sc]['clock']['pop'])
    for i, opt in enumerate(opts):
        c, r = R[sc]['clock']['pop'][opt], R[sc]['random']['pop'][opt]
        rows.append(f"{title if i == 0 else ''} & {opt} & {c['mean']:.1f} & {100*c['strict']:.1f} & {100*c['tie']:.1f} & {r['mean']:.1f} & {100*r['strict']:.1f} & {100*r['tie']:.1f} \\\\")
    rows.append('\\midrule')
table('trip_results.tex', 'llrrrrrr',
      r" & & \multicolumn{3}{c}{Clockwork trains} & \multicolumn{3}{c}{Randomly placed trains}\\" "\n"
      r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}" "\n"
      r"Trip & Option & Mean & Wins \% & Ties \% & Mean & Wins \% & Ties \%",
      '\n'.join(rows[:-1]),
      r"Outcome over $4\times10^4$ simulated trips per example, with walking speeds drawn from the population distribution. Mean trip time in minutes. ``Wins'' is the share of trips on which the option is strictly the fastest; ``Ties'' is the share on which it shares the fastest time with another option, nearly always because both catch the same train. Within a trip, the wins of all options plus the tied trips (counted once) add to 100\%; for MIT $\to$ Harvard, for example, Kendall wins 40\% of trips outright and the other 60\% are ties, which are the most common outcome of the argument and the least satisfying, since both friends arrive together and both claim victory.",
      'tab:results')
print('wrote tables to', outdir)
