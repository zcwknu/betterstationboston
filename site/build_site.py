"""Assemble the single-file GitHub Pages site (../index.html) from the pieces in this folder.

    head.html   <head> with all CSS (the 2005-style look)
    body.html   page markup: map, controls, results panel, math notes
    script.js   routing model, Monte Carlo spread, map drawing, tiles, search
    data.json   stations, line patterns, walkable Charles River bridges (inlined at __DATA__)

    python3 build_site.py            # writes ../index.html
"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
h, b, s, d = (open(os.path.join(here, f)).read() for f in ('head.html', 'body.html', 'script.js', 'data.json'))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'index.html')
open(out, 'w').write(h + b + '<script>' + s.replace('__DATA__', d) + '</script>\n</body>\n</html>\n')
print('wrote', os.path.normpath(out))
