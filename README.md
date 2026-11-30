# betterstationboston

**The Better Station Problem: Revisiting How Pedestrians Choose Between Trains**
Brendan M. Unikewicz and Joie C. Wang

Have you ever had to decide which station to catch a train from, only to end up disagreeing with someone about which station to choose? Trains are well understood. The pedestrian walking to them is not. This repository has the paper, the code behind every number in it, and an interactive map of Boston's MBTA network where you can try the better-station logic yourself.

- **Live map:** `https://<your-username>.github.io/betterstationboston/`
- **Paper (PDF):** [`paper/better_station_paper.pdf`](paper/better_station_paper.pdf)

## Repository layout

```
betterstationboston/
├── index.html              the interactive map (GitHub Pages serves this file; built from site/)
├── .nojekyll               tells GitHub Pages to serve files as-is
│
├── paper/                  the paper, ready to upload to Overleaf as-is
│   ├── main.tex
│   ├── figures/            the four figures (PDF), produced by analysis/
│   ├── tables/             the three appendix tables, produced by analysis/
│   └── better_station_paper.pdf
│
├── analysis/               Python model and simulations (numpy, scipy, matplotlib)
│   ├── run_all.py          ← start here: rebuilds every figure and table in the paper
│   ├── boston_data.py      station coordinates, line patterns, traced walking routes
│   ├── lines.json          per-line stops, segment lengths and calibrated cruise speeds
│   ├── model.py            train running times, the three train models, walkers, the three trips
│   ├── make_tables.py      simulations behind the results table, plus raw table rows
│   ├── make_figures.py     space-time diagram, wait distributions, expected-time curves
│   ├── make_map_figure.py  the map of the three worked examples
│   ├── make_variability.py walking-speed vs train spread (numbers quoted in the text)
│   └── make_paper_tables.py  writes paper/tables/*.tex
│
└── site/                   source of index.html
    ├── head.html           styles
    ├── body.html           page layout and text
    ├── script.js           routing, waiting-time model, Monte Carlo spread, map drawing
    ├── data.json           stations, lines, walkable Charles River bridges
    └── build_site.py       assembles ../index.html
```

## Rebuilding

```bash
cd analysis
python3 run_all.py          # about 30 s; writes paper/figures and paper/tables
python3 run_all.py --pdf    # same, then compiles paper/main.tex (needs pdflatex)

cd ../site
python3 build_site.py       # after editing anything in site/, rebuilds ../index.html
```

Simulations use a fixed random seed, so a rebuild reproduces the paper's numbers exactly.

## Publishing on GitHub Pages

1. Create a repository named `betterstationboston` and upload this folder's contents to its root, including the hidden `.nojekyll` file.
2. In **Settings → Pages**, set **Source** to *Deploy from a branch* and choose `main` and `/ (root)`.
3. The map goes live at `https://<your-username>.github.io/betterstationboston/` a minute later.
4. Put your username into the two `\newcommand` lines near the top of `paper/main.tex` (`\repourl` and `\pagesurl`), so the links in the paper's conclusion point to the right place.

## Notes

- The street map uses OpenStreetMap and CARTO tiles, and address search uses OpenStreetMap Nominatim. Both are free for light, non-commercial use and need an internet connection. Keep the attribution in the map corner.
- Station locations come from the MBTA GTFS stop file. Train service is modelled from assumptions, not live arrivals. This is an unofficial project and is not affiliated with the MBTA.
- This is an incomplete work. Different arrival models, measured headways, real-time countdowns and more MBTA lines are all welcome as contributions.
