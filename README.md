# betterstationboston

**The Better Station Problem: which station should you walk to?**
Brendan M. Unikewicz and Joie C. Wang. Brendan walks fast; Joie walks slow.

Have you ever had to decide which station to catch a train from, only to end up disagreeing with someone about which station to choose? Trains are well understood. The pedestrian walking to them is not. This repository is a small, reproducible notebook about that question, built around Boston's MBTA.

**Live page:** `https://<your-username>.github.io/betterstationboston/`

The page has two parts:

1. **An interactive map.** Click, or search an address, to place a start and an end anywhere in Boston. Set your walking speed and a train model, and see the three best stations to walk to, ranked by expected door-to-door time, with their spread and the walking speed at which the answer changes. An arrow reveals the rest. The network covers the Red, Orange, Green and Blue Lines. Handy extras: walking-speed presets (Joie walks slow, Brendan walks fast) and **Copy link** to share a trip (the link stores both pins, the speed and the train model).
2. **A write-up**, below the map:
   - *Why this matters*: the motivation and the literature.
   - *The logic, step by step*: Eqs. 1–10, each with the reason it holds and a "Try it" box to test it on the map.
   - *Limitations*.
   - *Data*: distance and running-time tables.
   - *References*.

## Repository layout

```
betterstationboston/
├── index.html              the page GitHub Pages serves (built by site/build_site.py; don't edit by hand)
├── .nojekyll               tells GitHub Pages to serve files as-is
├── assets/
│   └── tables/             HTML data tables inlined into the page
│
├── site/                   source of the page
│   ├── head.html           styles
│   ├── body.html           map, controls and the whole write-up (edit text here)
│   ├── script.js           routing, waiting-time model, Monte Carlo spread, map drawing, tiles, search
│   ├── data_base.json      Red, Orange and Green Line stations and patterns (MBTA GTFS)
│   ├── extra_lines.py      adds the Blue Line, with sources; writes data.json and Table 4
│   ├── data.json           the full network used by the map (generated)
│   └── build_site.py       assembles ../index.html
│
└── analysis/               Python model behind the numbers and tables (numpy, scipy, matplotlib)
    ├── run_all.py          ← start here: reruns the model, rebuilds the data tables, then index.html
    ├── model.py            train running times, the three train models, walkers, the three example trips
    ├── boston_data.py      station coordinates, line patterns, traced walking routes
    ├── lines.json          per-line stops, segment lengths, calibrated cruise speeds
    ├── make_tables.py      Monte Carlo simulations for the examples, raw table rows
    ├── make_figures.py     model checks and figures (kept in analysis/output, not on the page)
    ├── make_map_figure.py  map of the three examples
    ├── make_variability.py walking-speed vs train spread (numbers quoted in the write-up)
    ├── make_web_tables.py  writes assets/tables/*.html
    └── README.md           what each script does, in order
```

## Rebuilding

```bash
cd analysis && python3 run_all.py     # about 30 s; regenerates assets/tables and index.html
cd site && python3 build_site.py      # after editing only the page text, styles or script
```

The simulations use a fixed random seed, so a rebuild reproduces every number on the page.

## Publishing on GitHub Pages

1. Create a repository named `betterstationboston` and upload this folder's contents to its root, including the hidden `.nojekyll` file.
2. In **Settings → Pages**, set **Source** to *Deploy from a branch* and choose `main` and `/ (root)`.
3. The page goes live at `https://<your-username>.github.io/betterstationboston/` a minute later.

## Notes

- The street map uses OpenStreetMap tiles, which need no key, and address search uses OpenStreetMap Nominatim. Both are free for light, non-commercial use and need an internet connection. Keep the attribution in the map corner.
- Optional: CARTO map styles need a free key from <https://carto.com/basemaps/apikey>. Paste it into `const CARTO_KEY = '';` at the top of `site/script.js` and run `python3 site/build_site.py`. The key is visible in the page source, so restrict it to your GitHub Pages domain in CARTO's settings.
- Station locations come from the MBTA GTFS stop file. Train service is modelled from assumptions, not live arrivals. This is an unofficial project and is not affiliated with the MBTA.
- This is an incomplete work. Measured headways, real-time countdowns, more MBTA lines and better walking routes are all welcome contributions. See *Limitations* on the page.
