"""Rebuild every number, table and figure in the paper.

    python3 run_all.py            # simulations + figures + tables, then copies them into ../paper
    python3 run_all.py --pdf      # ...and compiles ../paper/main.tex with pdflatex

Intermediate files (JSON results, table rows, extra figures) go to analysis/output/.
Needs numpy, scipy and matplotlib. Takes a few minutes.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'output')
PAPER = os.path.join(HERE, '..', 'paper')
os.makedirs(OUT, exist_ok=True)
env = dict(os.environ, PYTHONPATH=HERE + os.pathsep + os.environ.get('PYTHONPATH', ''))

def run(script, *args):
    print(f'== {script}', flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, script), *args], cwd=OUT, env=env, check=True)

shutil.copy(os.path.join(HERE, 'lines.json'), OUT)
run('make_tables.py')          # results.json, tab_red.tex, tab_lines.tex, ...
run('make_figures.py')         # fig_spacetime, fig_jitter, fig_envelope (+ extras), figs.json
run('make_map_figure.py')      # fig_maps
run('make_variability.py')     # var.json: walking vs train spread (numbers quoted in the text)
run('make_paper_tables.py', os.path.join(PAPER, 'tables'))

os.makedirs(os.path.join(PAPER, 'figures'), exist_ok=True)
for f in ['fig_spacetime.pdf', 'fig_jitter.pdf', 'fig_maps.pdf', 'fig_envelope.pdf']:
    shutil.copy(os.path.join(OUT, f), os.path.join(PAPER, 'figures', f))
print('figures and tables copied into paper/')

if '--pdf' in sys.argv:
    for _ in range(2):
        subprocess.run(['pdflatex', '-interaction=nonstopmode', 'main.tex'], cwd=PAPER, check=False, stdout=subprocess.DEVNULL)
    print('compiled paper/main.pdf')
