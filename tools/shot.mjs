// node tools/shot.mjs spec.json  -> renders spec.out ; spec.items[].url relative to project root
import { chromium } from 'playwright-core'; import esbuild from 'esbuild'; import http from 'http'; import fs from 'fs';
const js = (await esbuild.build({ entryPoints: ['src/shot.ts'], bundle: true, write: false, format: 'iife' })).outputFiles[0].text;
const srv = http.createServer((q, s) => { if (q.url === '/') { s.setHeader('content-type', 'text/html'); return s.end('<!doctype html><body></body><script src=/x.js></script>'); } if (q.url === '/x.js') return s.end(js); try { s.end(fs.readFileSync('.' + q.url.split('?')[0])); } catch { s.statusCode = 404; s.end(); } }).listen(0);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.on('console', m => { if (m.type() !== 'log' && !/GPU stall/.test(m.text())) console.log(m.text().slice(0, 1500)); }); p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(`http://localhost:${srv.address().port}/`); await p.waitForFunction('window.ready');
for (const f of process.argv.slice(2)) { const specs = JSON.parse(fs.readFileSync(f)); for (const s of [specs].flat()) { const n = await p.evaluate(s => window.shot(s), s); const d = await p.evaluate(() => document.querySelector('canvas').toDataURL('image/png')); fs.writeFileSync(s.out, Buffer.from(d.split(',')[1], 'base64')); console.log(s.out, n); } }
await b.close(); srv.close();
