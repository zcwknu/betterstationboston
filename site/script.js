{
const D = __DATA__;
// Optional: a free CARTO basemap key from https://carto.com/basemaps/apikey enables the "Streets (CARTO)" and "Light"
// map styles. Leave it empty and the page uses standard OpenStreetMap tiles, which need no key.
const CARTO_KEY = '';
const ACC = 1.0, NSIM = 1500;
const COL = {Red: '#DA291C', Orange: '#ED8B00', Green: '#00843D', Blue: '#003DA5'};
const BUSFAM = new Set();   // no bus services in the current network
const famName = f => f + ' Line';
const PAL = ['#DA291C', '#00843D', '#003DA5', '#ED8B00', '#7B2D8E', '#0F7C8C', '#8A6D3B', '#B5179E'];
const DEF = {base: CARTO_KEY ? 'voyager' : 'osm', v: 1.34, model: 'clock', sig: 1.5, hR: 6, hO: 6, hG: 8, hB: 5, xf: 2, dw: 30, det: 1.15};
const st = Object.assign({}, DEF);
const pins = {A: null, B: null}, names = {A: null, B: null};   // names: from address search, shown in the steps
let mode = 'A', routes = [], sel = 0, expanded = false;
const $ = id => document.getElementById(id);
const fmt = (x, d = 1) => (Math.round(x*10**d)/10**d).toFixed(d);

// ---------- geometry
const LAT0 = 42.355, LON0 = -71.08, KX = Math.cos(LAT0*Math.PI/180)*111320, KY = 110570;
const prj = p => [(p[1] - LON0)*KX, -(p[0] - LAT0)*KY];
const unprj = (x, y) => [LAT0 - y/KY, LON0 + x/KX];
const hav = (a, b) => {const r = Math.PI/180, dl = (b[0] - a[0])*r, dn = (b[1] - a[1])*r;
  const h = Math.sin(dl/2)**2 + Math.cos(a[0]*r)*Math.cos(b[0]*r)*Math.sin(dn/2)**2; return 2*6371000*Math.asin(Math.sqrt(h));};
// Charles River centreline, mouth to Watertown, drawn through the listed crossings (approximate)
const RIVER = [[42.3672,-71.0520],[42.3688,-71.0565],[42.3689,-71.0600],[42.3686,-71.0614],[42.3689,-71.0640],[42.3685,-71.0670],[42.3671,-71.0691],
  [42.3645,-71.0718],[42.3617,-71.0745],[42.3585,-71.0820],[42.3560,-71.0870],[42.3542,-71.0911],[42.3528,-71.1000],[42.3525,-71.1106],
  [42.3560,-71.1150],[42.3614,-71.1167],[42.3642,-71.1170],[42.3685,-71.1181],[42.3690,-71.1215],[42.3705,-71.1280],[42.3717,-71.1331],
  [42.3695,-71.1400],[42.3650,-71.1450],[42.3617,-71.1472],[42.3589,-71.1617],[42.3620,-71.1740],[42.3647,-71.1856]];
// Walkable crossings (road bridges with sidewalks and footbridges); highway-only and rail-only crossings excluded
const BRIDGES = [['Charlestown Bridge',[42.3689,-71.0600]],['New Charles River Dam',[42.3686,-71.0614]],['Charles River Dam Bridge (Museum of Science)',[42.3671,-71.0691]],
  ['Longfellow Bridge',[42.3617,-71.0745]],['Harvard Bridge',[42.3542,-71.0911]],['BU Bridge',[42.3525,-71.1106]],['River Street Bridge',[42.3614,-71.1167]],
  ['Western Avenue Bridge',[42.3642,-71.1170]],['Weeks Footbridge',[42.3685,-71.1181]],['Anderson Memorial Bridge',[42.3690,-71.1215]],['Eliot Bridge',[42.3717,-71.1331]],
  ['Arsenal Street Bridge',[42.3617,-71.1472]],['North Beacon Street Bridge',[42.3589,-71.1617]],['Watertown Bridge',[42.3647,-71.1856]]];
const RIVP = RIVER.map(prj);
function cross(a, b, c, d) {
  const o = (p, q, r) => Math.sign((q[0] - p[0])*(r[1] - p[1]) - (q[1] - p[1])*(r[0] - p[0]));
  return o(a, b, c)*o(a, b, d) < 0 && o(c, d, a)*o(c, d, b) < 0;
}
function crossesRiver(a, b) {const A = prj(a), B = prj(b); for (let i = 0; i < RIVP.length - 1; i++) if (cross(A, B, RIVP[i], RIVP[i + 1])) return true; return false;}
const WCACHE = new Map();
function walk(a, b) {
  const k = a.join() + '|' + b.join();
  if (WCACHE.has(k)) return WCACHE.get(k);
  let r;
  if (!crossesRiver(a, b)) r = {d: hav(a, b), pts: [a, b]};
  else { let best = null;
    for (const [nm, br] of BRIDGES) { const d = hav(a, br) + hav(br, b); if (!best || d < best.d) best = {d, pts: [a, br, b], bridge: nm}; }
    r = best; }
  WCACHE.set(k, r); return r;
}
const wd = w => w.d*st.det;                      // street metres
const wt = w => wd(w)/(st.v*60);                // minutes

// ---------- network
const STN = D.stations, PAT = D.patterns;
const FAM = {};
for (const p in PAT) (FAM[PAT[p].fam] = FAM[PAT[p].fam] || []).push(p);
const famOn = f => true;
const RAIL = new Set(Object.values(PAT).filter(P => !BUSFAM.has(P.fam)).flatMap(P => P.stops));
const nodes = [], NI = {};
for (const f in FAM) for (const p of FAM[f]) for (const s of PAT[p].stops) { const k = s + '|' + f; if (!(k in NI)) { NI[k] = nodes.length; nodes.push({s, f}); } }
const MULTI = new Set(Object.keys(STN).filter(s => Object.keys(FAM).filter(f => (s + '|' + f) in NI).length > 1));
const segT = (d, v) => d >= v*v/ACC ? d/v + v/ACC : 2*Math.sqrt(d/ACC);
// headway of one service pattern (minutes); the Red Line trunk is shared by two branches, each at 2·H_R
const Hp = p => { const f = PAT[p].fam; return f === 'Red' ? 2*st.hR : f === 'Orange' ? st.hO : f === 'Green' ? st.hG : st.hB; };
function EW(m, H) { const Hm = H/m;
  if (st.model === 'clock') return Hm/2;
  if (st.model === 'jitter') return Math.min(Hm/2 + st.sig*st.sig/Hm, Hm*12/13);
  return Hm*12/13; }
function gauss() { let u = 1 - Math.random(), v = Math.random(); return Math.sqrt(-2*Math.log(u))*Math.cos(2*Math.PI*v); }
function sampleWait(m, H) { const Hm = H/m;
  if (st.model === 'clock') return Math.random()*Hm;
  if (st.model === 'random') return -Math.log(1 - Math.random())*Hm*12/13;
  const ph = Math.random()*Hm; let best = Infinity;
  for (let k = -4; k < 14; k++) { const t = ph + k*Hm + gauss()*st.sig; if (t >= 0 && t < best) best = t; }
  return best; }

let ADJ = [];
function build() {
  const N = nodes.length; ADJ = Array.from({length: 2*N}, () => []);
  const cum = {};
  // rail: accelerate-cruise-brake plus dwell ω; buses: one average street speed that already includes stops
  for (const p in PAT) { const P = PAT[p], c = [0]; P.seg.forEach((d, i) => c.push(c[i] + (P.avg ? d/P.avg : segT(d, P.v) + st.dw)/60)); cum[p] = c; }
  for (const f in FAM) { if (!famOn(f)) continue;
    const legs = new Map();
    for (const p of FAM[f]) { const S = PAT[p].stops, c = cum[p];
      for (let i = 0; i < S.length; i++) for (let j = 0; j < S.length; j++) { if (i === j) continue;
        const k = S[i] + '>' + S[j]; let L = legs.get(k);
        if (!L) { L = {from: S[i], to: S[j], pats: [], ride: Math.abs(c[j] - c[i]), seq: (i < j ? S.slice(i, j + 1) : S.slice(j, i + 1).reverse())}; legs.set(k, L); }
        L.pats.push(p); } }
    for (const L of legs.values()) {
      // services sharing a leg merge: combined headway 1/Σ(1/H_p), i.e. H/m for m equal branches
      const m = L.pats.length, Hm = 1/L.pats.reduce((a, p) => a + 1/Hp(p), 0), w = EW(1, Hm);
      const lab = [...new Set(L.pats.map(p => PAT[p].label).filter(Boolean))].join('/');
      const e = {type: 'ride', f, lab, from: L.from, to: L.to, m, Hm, wait: w, ride: L.ride, seq: L.seq, stops: L.seq.length - 1};
      const x = NI[L.from + '|' + f], y = NI[L.to + '|' + f];
      ADJ[x].push({to: y + N, c: w + L.ride, e}); ADJ[x + N].push({to: y + N, c: w + L.ride, e});
    }
  }
  for (const s of MULTI) { const ids = Object.keys(FAM).filter(f => famOn(f) && (s + '|' + f) in NI).map(f => NI[s + '|' + f]);
    for (const a of ids) for (const b of ids) if (a !== b) ADJ[a + N].push({to: b + N, c: st.xf, e: {type: 'xfer', s, f1: nodes[a].f, f2: nodes[b].f}}); }
  const names = Object.keys(STN);
  for (let i = 0; i < names.length; i++) for (let j = 0; j < names.length; j++) { if (i === j) continue;
    const a = STN[names[i]], b = STN[names[j]]; if (hav(a, b) > 650) continue; const w = walk(a, b);
    for (const fa in FAM) for (const fb in FAM) { const x = NI[names[i] + '|' + fa], y = NI[names[j] + '|' + fb];
      if (x === undefined || y === undefined) continue;
      ADJ[x + N].push({to: y + N, c: wt(w), e: {type: 'walk', from: names[i], to: names[j], w}}); } }
}
function dijkstra(init) {
  const n = ADJ.length, dist = init.slice(), prev = new Array(n).fill(null), done = new Uint8Array(n);
  for (;;) { let u = -1, best = Infinity;
    for (let i = 0; i < n; i++) if (!done[i] && dist[i] < best) { best = dist[i]; u = i; }
    if (u < 0) break; done[u] = 1;
    for (const ed of ADJ[u]) { const nd = dist[u] + ed.c; if (nd < dist[ed.to] - 1e-12) { dist[ed.to] = nd; prev[ed.to] = {u, e: ed.e}; } } }
  return {dist, prev};
}
function trace(prev, k) { const out = []; while (prev[k]) { out.unshift(prev[k].e); k = prev[k].u; } return {steps: out, start: k}; }

function makeRoute(steps, startNode, endNode) {
  const A = pins.A, B = pins.B;
  const N = nodes.length, s0 = nodes[startNode % N].s, s1 = nodes[endNode % N].s;
  const full = [{type: 'walk', from: 'start', to: s0, w: walk(A, STN[s0])}].concat(steps, [{type: 'walk', from: s1, to: 'end', w: walk(STN[s1], B)}]);
  let a = 0, b = 0;
  for (const s of full) { if (s.type === 'walk') b += wd(s.w); else if (s.type === 'ride') a += s.wait + s.ride; else a += st.xf; }
  const rides = full.filter(s => s.type === 'ride');
  return {steps: full, a, b, first: rides.length ? rides[0].from : null, lines: rides.map(r => famName(r.f, r.lab)), sig: full.map(s => s.type + (s.from || s.s) + (s.to || '')).join('/')};
}
function solve() {
  WCACHE.clear(); build();
  const A = pins.A, B = pins.B, vmin = st.v*60, n = nodes.length;
  const toB = nodes.map(nd => wd(walk(STN[nd.s], B))/vmin);
  const fromA = nodes.map(nd => wd(walk(A, STN[nd.s]))/vmin);
  const cand = [...new Set(nodes.map(nd => nd.s))].map(s => ({s, d: wd(walk(A, STN[s]))})).sort((x, y) => x.d - y.d).filter(o => o.d <= 4000).slice(0, 12);
  const list = [];
  const finish = (res) => { let k = -1, best = Infinity;
    for (let i = 0; i < n; i++) { const t = res.dist[i + n] + toB[i]; if (t < best) { best = t; k = i + n; } }
    if (k < 0) return; const tr = trace(res.prev, k);
    if (!tr.steps.some(s => s.type === 'ride')) return;
    list.push(makeRoute(tr.steps, tr.start, k)); };
  const pad = new Array(n).fill(Infinity);
  finish(dijkstra(fromA.concat(pad)));
  for (const c of cand) { const init = nodes.map((nd, i) => nd.s === c.s ? fromA[i] : Infinity).concat(pad); finish(dijkstra(init)); }
  const direct = walk(A, B);
  list.push({steps: [{type: 'walk', from: 'start', to: 'end', w: direct}], a: 0, b: wd(direct), first: null, lines: [], sig: 'walk'});
  const dAB = wd(direct);
  const seen = new Set(), uniq = [];
  for (const r of list) { if (seen.has(r.sig)) continue;
    if (r.first && wd(walk(A, STN[r.first])) >= dAB - 200) continue;      // would walk past the destination to board
    seen.add(r.sig); uniq.push(r); }
  for (const r of uniq) { r.E = r.a + r.b/vmin; const xs = [];
    for (let i = 0; i < NSIM; i++) { let t = r.b/vmin;
      for (const s of r.steps) { if (s.type === 'ride') t += sampleWait(1, s.Hm) + s.ride; else if (s.type === 'xfer') t += st.xf; }
      xs.push(t); }
    xs.sort((p, q) => p - q); r.p10 = xs[Math.floor(.1*NSIM)]; r.p90 = xs[Math.floor(.9*NSIM)]; }
  uniq.sort((p, q) => p.E - q.E);
  const byFirst = new Set(), keep = [];
  for (const r of uniq) { const key = (r.first || 'walk') + '|' + (r.lines[0] || ''); if (byFirst.has(key)) continue; byFirst.add(key); keep.push(r); if (keep.length >= 9) break; }
  if (!keep.some(r => !r.first)) keep.push(uniq.find(r => !r.first));
  keep.sort((p, q) => p.E - q.E);
  keep.forEach((r, i) => r.col = r.first ? PAL[i % PAL.length] : 'var(--walk)');
  return keep;
}

// ---------- map view
const svg = $('map'), box = $('mapbox');
const view = {x: 0, y: 0, s: 0.12};
function fit(b) { const W = box.clientWidth, H = box.clientHeight; const p0 = prj([b[0], b[1]]), p1 = prj([b[2], b[3]]);
  view.x = (p0[0] + p1[0])/2; view.y = (p0[1] + p1[1])/2; view.s = Math.min(W/Math.abs(p1[0] - p0[0]), H/Math.abs(p1[1] - p0[1]))*.92; }
const toS = p => { const q = prj(p); return [(q[0] - view.x)*view.s + box.clientWidth/2, (q[1] - view.y)*view.s + box.clientHeight/2]; };
const toW = (sx, sy) => unprj((sx - box.clientWidth/2)/view.s + view.x, (sy - box.clientHeight/2)/view.s + view.y);
const KEY = new Set(['Alewife','Davis','Harvard','Central','Kendall/MIT','Park Street','Downtown Crossing','South Station','JFK/UMass','Ashmont','Braintree','Oak Grove','Sullivan Square','North Station','Haymarket','Government Center','Back Bay','Ruggles','Forest Hills','Copley','Kenmore','Lechmere','Union Square','Medford/Tufts','Boston College','Cleveland Circle','Riverside','Heath Street','Hynes Convention Center','Arlington','Chinatown','Community College','Wellington','Quincy Center','Fenway','Brigham Circle','Wonderland','Airport','Maverick','Aquarium','Bowdoin','Nubian']);
const STOPON = s => Object.values(PAT).some(P => famOn(P.fam) && P.stops.includes(s));
// ---------- OpenStreetMap tiles (Web Mercator); drawn under the SVG
const tilesEl = $('tiles'), TILE = new Map(); let tilesOK = false, tileErr = 0;
const t2lon = (x, z) => x/2**z*360 - 180;
const t2lat = (y, z) => { const n = Math.PI - 2*Math.PI*y/2**z; return 180/Math.PI*Math.atan(Math.sinh(n)); };
const lon2t = (lo, z) => (lo + 180)/360*2**z;
const lat2t = (la, z) => { const r = la*Math.PI/180; return (1 - Math.log(Math.tan(r) + 1/Math.cos(r))/Math.PI)/2*2**z; };
const isDark = () => { const t = document.documentElement.dataset.theme; return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; };
function tileURL(z, x, y, r2) {
  if (st.base === 'osm') return `https://tile.openstreetmap.org/${z}/${x}/${y}.png`;
  const style = isDark() ? 'dark_all' : (st.base === 'light' ? 'light_all' : 'rastertiles/voyager');
  return `https://basemaps.cartocdn.com/${style}/${z}/${x}/${y}${r2}.png?key=${encodeURIComponent(CARTO_KEY)}`;
}
function drawTiles() {
  const on = st.base && st.base !== 'none'; $('attr').hidden = !on; $('cartoAttr').hidden = st.base === 'osm';
  if (tilesEl.dataset.base !== st.base || tilesEl.dataset.dark !== String(isDark())) { tilesEl.innerHTML = ''; TILE.clear(); tilesEl.dataset.base = st.base; tilesEl.dataset.dark = String(isDark()); }
  if (!on) return;
  const W = box.clientWidth, H = box.clientHeight;
  const z = Math.max(10, Math.min(19, Math.round(Math.log2(156543.03*Math.cos(LAT0*Math.PI/180)*view.s))));
  const r2 = (window.devicePixelRatio || 1) > 1 ? '@2x' : '';
  const nw = toW(0, 0), se = toW(W, H);
  const x0 = Math.floor(lon2t(nw[1], z)), x1 = Math.floor(lon2t(se[1], z)), y0 = Math.floor(lat2t(nw[0], z)), y1 = Math.floor(lat2t(se[0], z));
  const want = new Set();
  if ((x1 - x0 + 1)*(y1 - y0 + 1) > 120) return;
  for (let x = x0; x <= x1; x++) for (let y = y0; y <= y1; y++) {
    const k = `${z}/${x}/${y}`; want.add(k);
    let im = TILE.get(k);
    if (!im) { im = new Image(); im.alt = ''; im.decoding = 'async'; im.draggable = false;
      im.onload = () => { if (!tilesOK) { tilesOK = true; $('tilemsg').hidden = true; draw(); } };
      im.onerror = () => { im.style.visibility = "hidden"; tileErr++; if (!tilesOK && tileErr > 3) $('tilemsg').hidden = false; };
      im.src = tileURL(z, x, y, r2); TILE.set(k, im); tilesEl.appendChild(im); }
    const a = toS([t2lat(y, z), t2lon(x, z)]), c = toS([t2lat(y + 1, z), t2lon(x + 1, z)]);
    im.style.left = a[0].toFixed(1) + 'px'; im.style.top = a[1].toFixed(1) + 'px';
    im.style.width = (c[0] - a[0] + .6).toFixed(1) + 'px'; im.style.height = (c[1] - a[1] + .6).toFixed(1) + 'px';
  }
  for (const [k, im] of TILE) if (!want.has(k)) { im.remove(); TILE.delete(k); }
}
function pl(pts) { return pts.map(p => toS(p).map(v => v.toFixed(1)).join(',')).join(' '); }
function draw() {
  drawTiles();
  const W = box.clientWidth, H = box.clientHeight; let h = '';
  if (!(st.base !== 'none' && tilesOK)) h += `<polyline points="${pl(RIVER)}" fill="none" stroke="var(--water)" stroke-width="${Math.max(5, 170*view.s)}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const order = Object.keys(PAT).sort((a, b) => BUSFAM.has(PAT[b].fam) - BUSFAM.has(PAT[a].fam));
  for (const p of order) { const P = PAT[p]; if (!famOn(P.fam)) continue; const bus = BUSFAM.has(P.fam);
    h += `<polyline points="${pl(P.stops.map(s => STN[s]))}" fill="none" stroke="${COL[P.fam]}" stroke-width="${bus ? 2.2 : view.s > .2 ? 4 : 3}" ${bus ? 'stroke-dasharray="7 3"' : ''} stroke-linejoin="round" stroke-linecap="round" opacity="${routes.length ? .45 : .9}"/>`; }
  const r = routes[sel];
  if (r) for (const s of r.steps) {
    if (s.type === 'walk') h += `<polyline points="${pl(s.w.pts)}" fill="none" stroke="var(--walk)" stroke-width="3" stroke-dasharray="6 5" stroke-linecap="round"/>`;
    else if (s.type === 'ride') { const pts = pl(s.seq.map(x => STN[x]));
      h += `<polyline points="${pts}" fill="none" stroke="var(--bg)" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><polyline points="${pts}" fill="none" stroke="${COL[s.f]}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>`; } }
  const showAll = view.s > .16, used = new Set(r ? r.steps.flatMap(s => [s.from, s.to, s.s]).filter(Boolean) : []);
  let lab = '';
  for (const s in STN) { const [x, y] = toS(STN[s]); if (x < -20 || y < -20 || x > W + 20 || y > H + 20) continue;
    const busOnly = !RAIL.has(s); if (busOnly && !used.has(s) && (view.s < .1 || !STOPON(s))) continue;
    const big = (MULTI.has(s) && !busOnly) || used.has(s);
    h += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${big ? 4.5 : busOnly ? 2.2 : 3}" fill="var(--bg)" stroke="var(--ink)" stroke-width="${big ? 1.6 : 1.1}"><title>${s}</title></circle>`;
    if ((showAll && (!busOnly || view.s > .3)) || used.has(s) || (KEY.has(s) && view.s > .07)) lab += `<text x="${(x + 7).toFixed(1)}" y="${(y - 6).toFixed(1)}" font-size="${used.has(s) ? 12.5 : 11}" font-weight="${used.has(s) ? 600 : 400}" fill="var(--ink)" stroke="var(--bg)" stroke-width="3.5" paint-order="stroke" font-family="Verdana,Tahoma,sans-serif">${s.replace(' Convention Center', '').replace('/West End', '')}</text>`; }
  h += lab;
  for (const k of ['A', 'B']) if (pins[k]) { const [x, y] = toS(pins[k]);
    h += `<g transform="translate(${x.toFixed(1)},${y.toFixed(1)})"><path d="M0 0 L-7 -14 A10 10 0 1 1 7 -14 Z" fill="${k === 'A' ? 'var(--ink)' : 'var(--accent)'}" stroke="var(--bg)" stroke-width="1.5"/><text x="0" y="-17.5" text-anchor="middle" font-size="12" font-weight="700" fill="var(--bg)" font-family="Verdana,Tahoma,sans-serif">${k}</text></g>`; }
  const sb = 500*view.s; h += `<g transform="translate(14,${H - 18})"><line x1="0" x2="${sb.toFixed(1)}" y1="0" y2="0" stroke="var(--ink)" stroke-width="2"/><text x="${(sb/2).toFixed(1)}" y="-6" text-anchor="middle" font-size="11" fill="var(--ink)" font-family="Verdana,Tahoma,sans-serif">500 m</text></g>`;
  svg.innerHTML = h;
}

// ---------- results
function stepHTML(s, i, n) {
  if (s.type === 'walk') { const to = s.to === 'end' ? (names.B || 'your destination') : s.to, fr = s.from === 'start' ? 'start' : s.from;
    const via = s.w.bridge ? ` over the ${s.w.bridge}` : '';
    return `<li style="--c:var(--walk)"><span class="t">${fmt(wt(s.w))} min</span>Walk ${Math.round(wd(s.w))} m to ${to}${via}<small>${i === 0 && s.to === 'end' ? 'No train at all.' : ''}</small></li>`; }
  if (s.type === 'xfer') return `<li style="--c:var(--mute)"><span class="t">${fmt(st.xf)} min</span>Change to the ${famName(s.f2)} at ${s.s}</li>`;
  const Hm = s.Hm, veh = BUSFAM.has(s.f) ? 'bus' : 'train', br = s.m > 1 ? `${s.m} services share this stretch, so a ${veh} every ${fmt(Hm)} min` : `a ${veh} every ${fmt(Hm)} min`;
  const f = st.model === 'clock' ? `H/2 = ${fmt(Hm)}/2` : st.model === 'jitter' ? `H/2 + σ²/H = ${fmt(Hm/2)} + ${fmt(st.sig*st.sig/Hm, 2)}` : `≈ H·N/(N+1) = ${fmt(Hm)}·12/13`;
  return `<li style="--c:${COL[s.f]}"><span class="t">${fmt(s.wait + s.ride)} min</span>${famName(s.f, s.lab)} from ${s.from} to ${s.to}<small>expected wait ${f} = ${fmt(s.wait)} min (${br}); ride ${fmt(s.ride)} min, ${s.stops} stop${s.stops > 1 ? 's' : ''}${BUSFAM.has(s.f) ? ' in street traffic' : ''}</small></li>`;
}
function label(r, inline) { if (!r.first) return inline ? 'walking the whole way' : 'On foot'; const n = r.first.replace(' Convention Center', '');
  return routes.filter(y => y.first === r.first).length > 1 ? `${n} (${r.lines[0]})` : n; }
function render() {
  const res = $('result'), stp = $('steps'), alts = $('alts');
  if (!pins.A || !pins.B) { routes = []; res.innerHTML = `<p class="empty">${pins.A ? 'Now place the end pin.' : 'Place both pins to see the best route.'}</p>`; stp.innerHTML = ''; alts.innerHTML = ''; $('curve').innerHTML = ''; $('altsBox').hidden = $('curveBox').hidden = true; draw(); return; }
  routes = solve(); if (sel >= routes.length) sel = 0;
  $('altsBox').hidden = $('curveBox').hidden = false; show(); }
function show() {
  const res = $('result'), stp = $('steps'), alts = $('alts');
  if (!routes.length) return;
  const nShow = expanded ? routes.length : Math.min(3, routes.length); if (sel >= nShow) sel = 0;
  const best = routes[0], r = routes[sel];
  const walkR = routes.find(x => !x.first);
  let verdict = best.first ? `Walk to ${best.first} and take the ${best.lines[0]}.` : 'Walk the whole way.';
  if (best.first && routes[1]) verdict += ` It beats ${label(routes[1], true)} by ${fmt(routes[1].E - best.E)} min on average.`;
  if (!best.first && routes[1]) verdict += ` The best train, from ${label(routes[1])}, is ${fmt(routes[1].E - best.E)} min slower.`;
  let sw = '';
  if (routes[1]) { const x = best, y = routes[1];
    if (Math.abs(x.b - y.b) > 1 && (x.a - y.a)*(x.b - y.b) < 0) { const vc = (y.b - x.b)/(60*(x.a - y.a));
      if (vc > 0.3 && vc < 4) sw = ` ${y.first ? label(y) : 'Walking the whole way'} becomes the better bet if you walk ${y.b > x.b ? 'faster' : 'slower'} than ${vc.toFixed(2)} m/s, where the two lines on the speed chart cross.`; } }
  res.innerHTML = `<div class="big"><b>${fmt(r.E)} min</b><span>${sel === 0 ? 'expected, door to door' : 'expected, via ' + label(r)}</span></div><p class="verdict">${verdict}</p><p class="note">${fmt(r.p10)} to ${fmt(r.p90)} min on 8 trips in 10. Walking the whole way: ${fmt(walkR.E)} min.${sw}</p>`;
  stp.innerHTML = r.steps.map((s, i) => stepHTML(s, i, r.steps.length)).join('');
  const vis = routes.slice(0, nShow);
  const lo = Math.min(...vis.map(x => x.p10)), hi = Math.max(...vis.map(x => x.p90)), sc = x => ((x - lo)/(hi - lo || 1))*100;
  alts.innerHTML = vis.map((x, i) => `<button class="alt" data-i="${i}" aria-pressed="${i === sel}"><span class="sw" style="background:${x.col}"></span><span>${label(x)}<br><small style="color:var(--mute)">${x.first ? [...new Set(x.lines)].join(' + ') : 'walk'}</small></span><span class="tr"><span class="r" style="left:${sc(x.p10)}%;width:${Math.max(1, sc(x.p90) - sc(x.p10))}%"></span><span class="m" style="left:calc(${sc(x.E)}% - 1.5px);background:${x.col}"></span></span><span class="n">${fmt(x.E)}</span></button>`).join('')
    + (routes.length > 3 ? `<button class="more" id="more" type="button" aria-expanded="${expanded}">${expanded ? '&#9650; Show the top 3 only' : `&#9660; Show ${routes.length - 3} more option${routes.length - 3 > 1 ? 's' : ''}`}</button>` : '');
  $('altsH').textContent = expanded || routes.length <= 3 ? `Every station worth walking to (${routes.length})` : `Top 3 of ${routes.length} options`;
  drawCurve(); draw(); save();
}
function drawCurve() {
  const s = $('curve'), W = s.clientWidth, H = s.clientHeight; if (!W) return; if (!routes.length) { s.innerHTML = ''; return; }
  const L = 40, R = 10, T = 10, B = 30, v0 = .6, v1 = 2.4;
  const f = (x, v) => x.a + x.b/(v*60);
  const vis = routes.slice(0, expanded ? routes.length : 3);
  let ys = []; for (const x of vis) for (let v = v0; v <= v1 + 1e-9; v += .05) ys.push(f(x, v));
  ys.sort((a, b) => a - b); const y0 = Math.floor(ys[0]/5)*5, y1 = Math.min(Math.ceil(ys[Math.floor(ys.length*.85)]/5)*5 + 5, Math.ceil(ys.at(-1)/5)*5);
  const X = v => L + (v - v0)/(v1 - v0)*(W - L - R), Y = y => T + (1 - (y - y0)/(y1 - y0))*(H - T - B);
  let h = `<rect x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}" fill="none" stroke="var(--ink)" stroke-width=".8"/>`;
  h += `<clipPath id="cp"><rect x="${L}" y="${T}" width="${W - L - R}" height="${H - T - B}"/></clipPath><g clip-path="url(#cp)">`;
  vis.forEach((x, i) => { let d = ''; for (let v = v0; v <= v1 + 1e-9; v += .02) d += (d ? 'L' : 'M') + X(v).toFixed(1) + ',' + Y(f(x, v)).toFixed(1);
    h += `<path d="${d}" fill="none" stroke="${x.col}" stroke-width="${i === sel ? 2.6 : 1.4}"/>`; });
  h += `<line x1="${X(st.v)}" x2="${X(st.v)}" y1="${T}" y2="${H - B}" stroke="var(--ink)" stroke-width="1" stroke-dasharray="2 3"/></g>`;
  for (let v = .8; v <= 2.4; v += .4) h += `<line x1="${X(v)}" x2="${X(v)}" y1="${H - B}" y2="${H - B - 4}" stroke="var(--ink)"/><text x="${X(v)}" y="${H - B + 14}" text-anchor="middle">${v.toFixed(1)}</text>`;
  const stepY = (y1 - y0) > 30 ? 10 : 5;
  for (let y = y0; y <= y1; y += stepY) h += `<line x1="${L}" x2="${L + 4}" y1="${Y(y)}" y2="${Y(y)}" stroke="var(--ink)"/><text x="${L - 6}" y="${Y(y) + 4}" text-anchor="end">${y}</text>`;
  h += `<text x="${(L + W - R)/2}" y="${H - 2}" text-anchor="middle">walking speed (m/s)</text><text transform="translate(11,${(T + H - B)/2}) rotate(-90)" text-anchor="middle">minutes</text>`;
  s.innerHTML = h;
}

// ---------- controls
const out = {v: () => `${st.v.toFixed(2)} m/s · ${(st.v*2.237).toFixed(1)} mph`, sig: () => `${st.sig} min`, hR: () => `${st.hR} min`, hO: () => `${st.hO} min`, hG: () => `${st.hG} min`, hB: () => `${st.hB} min`, xf: () => `${st.xf} min`, dw: () => `${st.dw} s`, det: () => `× ${st.det.toFixed(2)}`};
function syncCtl() { $('basemap').value = st.base || DEF.base; for (const k in out) { $(k).value = st[k]; $(k + 'O').textContent = out[k](); }
  for (const b of $('model').children) b.setAttribute('aria-pressed', b.dataset.m === st.model); $('sigC').hidden = st.model !== 'jitter'; }
let raf = 0; const update = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => { syncCtl(); render(); }); };
for (const k in out) $(k).addEventListener('input', e => { st[k] = +e.target.value; update(); });
$('model').addEventListener('click', e => { const m = e.target.dataset.m; if (m) { st.model = m; update(); } });
$('reset').addEventListener('click', () => { Object.assign(st, DEF); update(); });
$('mode').addEventListener('click', e => { const m = e.target.dataset.m; if (m) setMode(m); });
function setMode(m) { mode = m; for (const b of $('mode').children) b.setAttribute('aria-pressed', b.dataset.m === m);
  $('hint').textContent = m === 'A' ? 'Tap the map to place the start pin.' : 'Tap the map to place the end pin.'; }
$('alts').addEventListener('click', e => { if (e.target.closest('#more')) { expanded = !expanded; show(); return; }
  const b = e.target.closest('.alt'); if (b) { sel = +b.dataset.i; show(); } });
if (!CARTO_KEY) for (const o of [...$('basemap').options]) if (o.value === 'voyager' || o.value === 'light') o.remove();
$('basemap').addEventListener('change', e => { st.base = e.target.value; tilesOK = false; tileErr = 0; save(); draw(); });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => draw());
// address search (OpenStreetMap Nominatim), limited to the Boston area
$('search').addEventListener('submit', async e => { e.preventDefault(); const q = $('q').value.trim(), hits = $('hits'); if (!q) return;
  hits.hidden = false; hits.innerHTML = '<button type="button" disabled>Searching…</button>';
  try {
    const url = 'https://nominatim.openstreetmap.org/search?format=jsonv2&limit=6&bounded=1&viewbox=-71.27,42.45,-70.98,42.19&q=' + encodeURIComponent(q);
    const r = await fetch(url, {headers: {'Accept': 'application/json'}}); const js = await r.json();
    if (!js.length) { hits.innerHTML = '<button type="button" disabled>No match in the Boston area.</button>'; return; }
    hits.innerHTML = js.map((x, i) => `<button type="button" data-i="${i}">${x.display_name.split(',').slice(0, 3).join(',')}</button>`).join('');
    hits.onclick = ev => { const bt = ev.target.closest('button[data-i]'); if (!bt) return; const x = js[+bt.dataset.i];
      placePin([+x.lat, +x.lon], true, x.display_name.split(',')[0]); hits.hidden = true; };
  } catch (err) { hits.innerHTML = '<button type="button" disabled>Search needs an internet connection; it may be blocked in this preview.</button>'; }
});
document.addEventListener('click', e => { if (!e.target.closest('#search')) $('hits').hidden = true; });
$('locate').addEventListener('click', () => {
  if (!navigator.geolocation) { $('hint').textContent = 'Location is not available in this browser.'; return; }
  navigator.geolocation.getCurrentPosition(p => { const m = mode; setMode('A'); placePin([p.coords.latitude, p.coords.longitude], true, 'your location'); if (m === 'B') setMode('B'); },
    () => { $('hint').textContent = 'Location was not shared, or is blocked here. Tap the map instead.'; }, {enableHighAccuracy: true, timeout: 8000});
});
function placePin(ll, center, name) { pins[mode] = ll; names[mode] = name || null; sel = 0;
  if (center) { const q = prj(ll); view.x = q[0]; view.y = q[1]; view.s = Math.max(view.s, .35); }
  setMode(mode === 'A' ? 'B' : 'A'); render(); }
$('zin').addEventListener('click', () => { view.s = Math.min(8, view.s*1.4); draw(); });
$('zout').addEventListener('click', () => { view.s /= 1.4; draw(); });

// pan / zoom / place
const ptrs = new Map(); let drag = null, pinch = null;
let pinDrag = null;
svg.addEventListener('pointerdown', e => { svg.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.offsetX, e.offsetY]);
  if (ptrs.size === 1) { for (const k of ['A', 'B']) if (pins[k]) { const [x, y] = toS(pins[k]); if (Math.hypot(e.offsetX - x, e.offsetY - (y - 14)) < 18) { pinDrag = k; return; } }
    drag = {x: e.offsetX, y: e.offsetY, vx: view.x, vy: view.y, moved: false}; }
  if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch = {d: Math.hypot(a[0] - b[0], a[1] - b[1]), s: view.s}; drag = null; } });
svg.addEventListener('pointermove', e => { if (!ptrs.has(e.pointerId)) return; ptrs.set(e.pointerId, [e.offsetX, e.offsetY]);
  if (pinDrag) { pins[pinDrag] = toW(e.offsetX, e.offsetY); names[pinDrag] = null; draw(); return; }
  if (pinch && ptrs.size === 2) { const [a, b] = [...ptrs.values()]; view.s = pinch.s*Math.hypot(a[0] - b[0], a[1] - b[1])/pinch.d; draw(); return; }
  if (drag) { const dx = e.offsetX - drag.x, dy = e.offsetY - drag.y; if (Math.hypot(dx, dy) > 4) drag.moved = true;
    if (drag.moved) { view.x = drag.vx - dx/view.s; view.y = drag.vy - dy/view.s; draw(); } } });
svg.addEventListener('pointerup', e => { ptrs.delete(e.pointerId);
  if (pinDrag) { pinDrag = null; sel = 0; render(); return; }
  if (drag && !drag.moved && !pinch) placePin(toW(e.offsetX, e.offsetY), false);
  if (ptrs.size < 2) pinch = null; drag = null; });
svg.addEventListener('pointercancel', e => { ptrs.delete(e.pointerId); drag = null; pinch = null; pinDrag = null; });
svg.addEventListener('wheel', e => { e.preventDefault(); const k = Math.exp(-e.deltaY*.0015), before = toW(e.offsetX, e.offsetY);
  view.s = Math.min(8, Math.max(.01, view.s*k)); const after = toW(e.offsetX, e.offsetY), pb = prj(before), pa = prj(after);
  view.x += pb[0] - pa[0]; view.y += pb[1] - pa[1]; draw(); }, {passive: false});
new ResizeObserver(() => { draw(); drawCurve(); }).observe(box);
new ResizeObserver(() => drawCurve()).observe($('curve'));

function save() { try { localStorage.setItem('bsa', JSON.stringify({pins, st})); } catch (e) {}
  if (location.hash) history.replaceState(null, '', location.pathname + location.search); }   // a shared link is used once, then the page remembers the trip itself
function load() { try { const o = JSON.parse(localStorage.getItem('bsa') || 'null'); if (o) { Object.assign(st, o.st || {}); delete st.tiles; if (!st.base || (!CARTO_KEY && (st.base === 'voyager' || st.base === 'light'))) st.base = DEF.base; if (o.pins) Object.assign(pins, o.pins); return true; } } catch (e) {} return false; }

fit([42.335, -71.125, 42.385, -71.02]);
load(); fromHash();
$('clear').addEventListener('click', () => { pins.A = pins.B = null; names.A = names.B = null; sel = 0; setMode('A'); render(); save(); });
// speed presets: Joie walks slow, Brendan walks fast
$('presets').addEventListener('click', e => { const b = e.target.closest('button[data-v]'); if (b) { st.v = +b.dataset.v; update(); } });
// shareable link: #a=lat,lon&b=lat,lon&v=1.34&m=clock
function link() { const f = p => p.map(x => x.toFixed(5)).join(',');
  return location.href.split('#')[0] + '#' + new URLSearchParams({a: f(pins.A), b: f(pins.B), v: st.v.toFixed(2), m: st.model}).toString(); }
$('share').addEventListener('click', async () => { if (!pins.A || !pins.B) { $('hint').textContent = 'Place both pins first, then copy the link.'; return; }
  const url = link(); history.replaceState(null, '', url);
  try { await navigator.clipboard.writeText(url); $('hint').textContent = 'Link copied. Anyone who opens it sees this trip at this walking speed.'; }
  catch (e) { $('hint').textContent = 'Copy this link from the address bar: ' + url; } });
function fromHash() { const q = new URLSearchParams(location.hash.slice(1)); const p = k => (q.get(k) || '').split(',').map(Number);
  const a = p('a'), b = p('b'); if (a.length !== 2 || b.length !== 2 || a.some(isNaN) || b.some(isNaN)) return false;
  pins.A = a; pins.B = b; names.A = names.B = null;
  if (q.get('v') && !isNaN(+q.get('v'))) st.v = Math.min(2.4, Math.max(0.6, +q.get('v')));
  if (['clock', 'jitter', 'random'].includes(q.get('m'))) st.model = q.get('m');
  fit([Math.min(a[0], b[0]) - .004, Math.min(a[1], b[1]) - .006, Math.max(a[0], b[0]) + .004, Math.max(a[1], b[1]) + .006]); return true; }
syncCtl(); setMode(pins.A && !pins.B ? 'B' : 'A'); render();
}
