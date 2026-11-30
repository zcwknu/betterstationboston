# analysis

Everything the paper computes, in the order `run_all.py` runs it. Each script runs inside `analysis/output/`, which holds the intermediate files.

| Step | Script | Writes | What it does |
|---|---|---|---|
| — | `boston_data.py` | — | Station coordinates (MBTA GTFS), line stop patterns, hand-traced walking routes (lat/lon polylines). |
| — | `model.py` | — | Shared model, imported by every script. Segment running time `segT` (accelerate, cruise, brake, 30 s dwell); offsets between stations; walker speeds `walkers()` ~ N(1.34, 0.37²) truncated to [0.6, 2.4] m/s; train streams `stream()` for the three models (`clock`, `jitter`, `random`); merged branches `merged()`; boarding rule `first()`; the three worked examples `mit_davis` (MIT → Harvard), `ne_copley` (North End → Copley), `mit_copley` (MIT → Copley). |
| 1 | `make_tables.py` | `results.json`, `tab_*.tex` | Monte Carlo over walkers and train timings for each example and train model; raw rows for the Red Line and line-parameter tables. |
| 2 | `make_figures.py` | `fig_spacetime.pdf`, `fig_jitter.pdf`, `fig_envelope.pdf`, `figs.json` | Figures 1, 2 and 4. Estimates the a + b/v coefficients and crossing speeds. Also writes a figure no longer in the paper (`fig_mit_davis.pdf`) and the slow-train and Government Center checks (`tab_slow.tex`, `tab_gc.tex`). |
| 3 | `make_map_figure.py` | `fig_maps.pdf` | Figure 3: the three trips on a simplified map. |
| 4 | `make_variability.py` | `var.json`, `fig_variability.pdf` | How much trip time varies when only the trains vary vs only the walker; the harmonic-speed example quoted in the text. |
| 5 | `make_paper_tables.py` | `../paper/tables/*.tex` | Appendix tables A1–A3 as complete LaTeX table environments. |

`run_all.py` then copies the four figures into `../paper/figures/`.

The random seed is fixed in `model.py` (`np.random.default_rng(7)`), so results are reproducible.
