// Paper looks, mockups for Kyle to choose from: ?paper=cut,card,mario,fold (any mix). Applied after the look (looks.js).
//  cut   - each sheet (parks, quartier washes, sea-depth bands) is coloured paper with a shadow under its edge and a pale
//          cut edge; the land casts a shadow on the sea, which reads as one sheet lower
//  card  - buildings in card stock (a fibre texture tinted by the quartier wash), roads as strips of kraft paper
//  mario - low cardboard cut-out buildings in flat bright colours with white edges, chunky inked roads
//  fold  - fold creases, worn edges and a vignette over the whole map
//  popup - after the papercraft notes (github.com/xikhar/papercraft, references/look.md): a pale fibrous ground, buildings
//          in fibred card, warm (never grey) shadows thrown sideways and back from a key light on the left, a thin dark
//          contact line where each piece meets the ground, a warm vignette and a tilt-shift blur at the top
window.applyPaper = function (map, modes) {
  const has = m => modes.includes(m), L = id => map.getLayer(id);
  const P = (id, k, v) => { if (L(id)) try { map.setPaintProperty(id, k, v) } catch (e) { console.warn(id, k, e.message) } };
  const style = id => map.getStyle().layers.find(l => l.id === id);
  // scale a paint value; a zoom curve must stay the outermost expression, so scale each of its outputs instead
  const scale = (e, f) => Array.isArray(e) && (e[0] === 'interpolate' || e[0] === 'step') && JSON.stringify(e[2]) === '["zoom"]'
    ? e.map((x, i) => (e[0] === 'interpolate' ? i >= 4 && i % 2 === 0 : i >= 3 && i % 2 === 1) ? ['*', f, x] : x) : ['*', f, e];

  // ---- paper textures, made on demand: 'card-<colour>' and 'kraft'
  function tex(col, n, fib) {
    const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d');
    g.fillStyle = col; g.fillRect(0, 0, n, n);
    let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n * n / 6; i++) { const v = rnd() < .5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},${.03 + rnd() * .05})`; g.fillRect(rnd() * n, rnd() * n, 1, 1) }
    for (let i = 0; i < fib; i++) { g.strokeStyle = `rgba(90,70,40,${.05 + rnd() * .08})`; g.lineWidth = .6; g.beginPath(); const x = rnd() * n, y = rnd() * n, a = rnd() * 6.3, l = 3 + rnd() * 9; g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + 1) * l / 2, y + Math.sin(a + 1) * l / 2, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke() }
    return g.getImageData(0, 0, n, n);
  }
  map.on('styleimagemissing', e => {
    if (map.hasImage(e.id)) return;
    if (e.id.startsWith('card-')) map.addImage(e.id, tex(e.id.slice(5), 64, 26), { pixelRatio: 2 });
    else if (e.id === 'kraft') map.addImage('kraft', tex('#d9be93', 32, 10), { pixelRatio: 2 });
  });

  // ---- cut paper: a shadow copy under each sheet, and a pale cut edge on top
  if (has('cut')) {
    const sheet = (id, dx, dy, a) => {
      const s = style(id); if (!s || s.type !== 'fill') return;
      const base = { source: s.source, ...(s['source-layer'] ? { 'source-layer': s['source-layer'] } : {}), ...(s.filter ? { filter: s.filter } : {}), ...(s.minzoom != null ? { minzoom: s.minzoom } : {}) };
      if (!L(id + '-sh')) map.addLayer({ id: id + '-sh', type: 'fill', ...base, paint: { 'fill-color': `rgba(70,50,30,${a})`, 'fill-translate': [dx, dy], 'fill-translate-anchor': 'viewport', 'fill-antialias': true } }, id);
      const above = map.getStyle().layers[map.getStyle().layers.findIndex(l => l.id === id) + 1];
      if (!L(id + '-edge')) map.addLayer({ id: id + '-edge', type: 'line', ...base, paint: { 'line-color': 'rgba(255,252,240,.95)', 'line-width': 1.6 } }, above && above.id);
    };
    sheet('lc', 3, 4, .35); sheet('qfill', 4, 6, .4); sheet('depth', 3, 5, .3);
    // the land is a sheet over the sea: its coast casts a soft shadow seawards
    const sh = style('shore');
    if (sh && !L('coast-sh')) map.addLayer({ id: 'coast-sh', type: 'line', source: sh.source, 'source-layer': sh['source-layer'], ...(sh.filter ? { filter: sh.filter } : {}), paint: { 'line-color': 'rgba(30,40,50,.5)', 'line-width': 9, 'line-blur': 6, 'line-translate': [4, 7], 'line-translate-anchor': 'viewport' } }, 'shore');
  }

  // ---- card stock and kraft paper
  if (has('card')) {
    const tint = ['concat', 'card-', ['coalesce', ['get', 'qc'], ['get', 'c'], '#e9dcc3']];
    P('bld', 'fill-extrusion-pattern', tint); P('roof', 'fill-extrusion-pattern', tint);
    P('rd', 'line-pattern', 'kraft');
  }

  // ---- paper Mario: low flat cut-outs, white edges, chunky roads
  if (has('mario')) {
    for (const id of ['bld', 'roof']) {
      const h = map.getPaintProperty(id, 'fill-extrusion-height'), b = map.getPaintProperty(id, 'fill-extrusion-base');
      if (h != null) P(id, 'fill-extrusion-height', scale(h, .35)); if (b != null) P(id, 'fill-extrusion-base', scale(b, .35));
      P(id, 'fill-extrusion-vertical-gradient', false);
    }
    P('bld', 'fill-extrusion-color', ['coalesce', ['get', 'c'], ['get', 'qc'], '#f0c987']);
    const s = style('bld');
    if (s && !L('bld-edge')) map.addLayer({ id: 'bld-edge', type: 'line', source: s.source, 'source-layer': s['source-layer'], minzoom: 14, paint: { 'line-color': '#ffffff', 'line-width': ['interpolate', ['linear'], ['zoom'], 14, .8, 17, 2.5] } }, 'bld');
    P('rdcase', 'line-color', '#3a2c20'); P('rd', 'line-color', '#fffdf6');
    const w = map.getPaintProperty('rdcase', 'line-width'); if (w != null) P('rdcase', 'line-width', scale(w, 1.4));
    P('bld', 'fill-extrusion-opacity', 1);
  }

  // ---- folded map: creases and worn edges, in CSS over the map
  if (has('fold') && !document.getElementById('fold')) {
    const f = document.createElement('div'); f.id = 'fold';
    f.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:1;mix-blend-mode:multiply;' +
      'background:' +
      'linear-gradient(90deg,transparent 32.9%,rgba(80,60,40,.18) 33.2%,rgba(255,255,255,.0) 33.5%,transparent 34%),' +
      'linear-gradient(90deg,transparent 66%,rgba(255,255,255,0) 66.3%,rgba(80,60,40,.18) 66.6%,transparent 67.1%),' +
      'linear-gradient(0deg,transparent 49.6%,rgba(80,60,40,.18) 50%,transparent 50.6%),' +
      'radial-gradient(ellipse at center,transparent 55%,rgba(90,65,35,.22) 100%);' +
      'box-shadow:inset 0 0 0 3px rgba(120,95,60,.25),inset 0 0 28px rgba(110,80,40,.3)';
    document.body.appendChild(f);
    const hl = document.createElement('div'); hl.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:1;mix-blend-mode:screen;background:' +
      'linear-gradient(90deg,transparent 33.3%,rgba(255,255,255,.25) 33.6%,transparent 34.2%),linear-gradient(90deg,transparent 65.8%,rgba(255,255,255,.22) 66.2%,transparent 66.6%),linear-gradient(0deg,transparent 50.1%,rgba(255,255,255,.22) 50.4%,transparent 51%)';
    document.body.appendChild(hl);
  }

  // ---- pop-up paper model
  if (has('popup')) {
    // fibre fixed to the surface at two scales (a soft cloud and a fine tooth, a few strands); screen grain doesn't read as paper
    const fibre = (col, n, amt) => {
      const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'); g.fillStyle = col; g.fillRect(0, 0, n, n);
      let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 18; i++) { const x = r() * n, y = r() * n, rad = n * (.12 + r() * .2), gr = g.createRadialGradient(x, y, 0, x, y, rad), v = r() < .5 ? '255,250,240' : '120,90,50';
        gr.addColorStop(0, `rgba(${v},${.06 * amt})`); gr.addColorStop(1, `rgba(${v},0)`); g.fillStyle = gr; g.fillRect(0, 0, n, n) }
      for (let i = 0; i < n * n / 3; i++) { const v = r() < .5 ? '255,255,250' : '90,65,35'; g.fillStyle = `rgba(${v},${(.03 + r() * .05) * amt})`; g.fillRect(r() * n, r() * n, 1, 1) }
      for (let i = 0; i < n / 6; i++) { g.strokeStyle = `rgba(110,85,50,${.07 * amt})`; g.lineWidth = .5; g.beginPath(); const x = r() * n, y = r() * n, a = r() * 6.3, l = 2 + r() * 5; g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke() }
      return g.getImageData(0, 0, n, n);
    };
    map.on('styleimagemissing', e => { if (e.id.startsWith('pcard-') && !map.hasImage(e.id)) map.addImage(e.id, fibre(e.id.slice(6), 96, 1.3), { pixelRatio: 2 }) });
    const bg = map.getPaintProperty('bg', 'background-color');
    if (!map.hasImage('pground')) map.addImage('pground', fibre(typeof bg === 'string' ? bg : '#f1e7d4', 192, 1), { pixelRatio: 2 });
    P('bg', 'background-pattern', 'pground');
    // buildings: card in their quartier's colour, lit by a warm key from the left and a little in front
    const tint = ['concat', 'pcard-', ['coalesce', ['get', 'qc'], ['get', 'c'], '#e9dcc3']];
    P('bld', 'fill-extrusion-pattern', tint);
    if (map.setLight) map.setLight({ anchor: 'viewport', position: [1.5, 250, 42], color: '#ffdcb2', intensity: .5 });
    // warm cast shadow, sideways and behind; then the tight contact line at the foot of every piece
    const b = style('bld');
    if (b && !L('pshadow')) {
      const src = { source: b.source, 'source-layer': b['source-layer'] };
      map.addLayer({ id: 'pshadow', type: 'fill', ...src, minzoom: 14, paint: { 'fill-color': '#8a4a1c', 'fill-opacity': ['interpolate', ['linear'], ['zoom'], 14, 0, 15, .22], 'fill-translate': ['interpolate', ['linear'], ['zoom'], 14, ['literal', [1, -1]], 17, ['literal', [9, -6]]], 'fill-translate-anchor': 'viewport' } }, 'bld');
      map.addLayer({ id: 'pcontact', type: 'line', ...src, minzoom: 14.5, paint: { 'line-color': '#4a2a12', 'line-opacity': .55, 'line-width': ['interpolate', ['linear'], ['zoom'], 15, .6, 18, 1.6] } }, 'bld');
    }
    // the miniature: a tilt-shift blur at the top of the view, and a warm vignette (corners never dark)
    if (!document.getElementById('ptilt')) {
      const t = document.createElement('div'); t.id = 'ptilt';
      t.style.cssText = 'position:fixed;left:0;right:0;top:0;height:34%;pointer-events:none;z-index:1;-webkit-backdrop-filter:blur(3.5px);backdrop-filter:blur(3.5px);-webkit-mask-image:linear-gradient(#000 25%,transparent);mask-image:linear-gradient(#000 25%,transparent)';
      document.body.appendChild(t);
      const v = document.createElement('div'); v.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:1;background:radial-gradient(ellipse at 50% 40%,transparent 55%,rgba(110,70,30,.18) 100%)';
      document.body.appendChild(v);
    }
  }
};
