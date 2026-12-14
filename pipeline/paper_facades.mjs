// Bakes the paper catalog's façades into the map's tile atlases (app/paper/facades.png, facades_n.png, facades.json),
// by opening app/mock/facade-bake.html in headless Chromium. Needs a server on app/ (tests/run.sh's http-server, port 8765)
// and Playwright. Run: node pipeline/paper_facades.mjs
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');   // global install: NODE_PATH=$(npm root -g)
import fs from 'node:fs';
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.setDefaultTimeout(900000);
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type() === 'error' && console.log('CE', m.text().slice(0, 300)));
await p.goto('http://localhost:8765/mock/facade-bake.html?pop=soft&face=v2&lite', { waitUntil: 'load' });
await p.waitForFunction(() => window.__ready, null, { timeout: 900000 });
const r = await p.evaluate(() => window.__bake);
fs.mkdirSync('app/paper', { recursive: true });
const save = (f, d) => fs.writeFileSync('app/paper/' + f, Buffer.from(d.split(',')[1], 'base64'));
save('facades.png', r.colour); save('facades_n.png', r.relief);
fs.writeFileSync('app/paper/facades.json', JSON.stringify({ cell: r.cell, alt: r.alt, rows: r.rows, vars: r.meta }));
console.log('variants', r.meta.length, 'cell', r.cell);
await b.close();
