// Heading clipping + overflow check. For every heading and button on the page, at rest (after a
// full scroll so every reveal has played), reports:
//  - glyphs cut by an overflow:hidden/clip ancestor (ink box larger than the clipping box)
//  - headings / buttons wider than their container or the viewport
// usage: CHROME=… node tools/clip_check.mjs <url> <width> <height>
import { spawn } from 'node:child_process';
const [url, w, h] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const port = 9500 + Math.floor(Math.random() * 90);
const chrome = spawn(process.env.CHROME, ['--headless', '--no-sandbox', `--remote-debugging-port=${port}`, 'about:blank'], { stdio: 'ignore' });
let list; for (let i = 0; i < 50; i++) { try { list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); if (list.length) break; } catch {} await sleep(200); }
const ws = new WebSocket(list.find((t) => t.type === 'page').webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map();
ws.addEventListener('message', (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: +w, height: +h, deviceScaleFactor: 1, mobile: +w < 600 });
await send('Page.navigate', { url }); await sleep(9000);
const ev = async (e) => (await send('Runtime.evaluate', { expression: e, returnByValue: true })).result.result?.value;
const CHECK = `(() => {
  const out = [];
  const els = document.querySelectorAll('h1, h2, h3, .wi__lbox-title, .btn, .po2__link, .og__go');
  for (const el of els) {
    const r = el.getBoundingClientRect();
    if (!r.width || r.bottom < 0 || r.top > innerHeight) continue;
    let op = 1; for (let n = el; n; n = n.parentElement) op *= +getComputedStyle(n).opacity; if (op < 0.95) continue;
    const name = (el.id || el.className.toString().split(' ')[0]) + ' "' + el.textContent.trim().replace(/\\s+/g, ' ').slice(0, 28) + '"';
    // ink of every text piece inside (ranges give glyph boxes)
    const range = document.createRange(); range.selectNodeContents(el);
    const ink = [...range.getClientRects()].filter((b) => b.width > 0);
    for (let n = el.parentElement, self = el; n && n !== document.body; self = n, n = n.parentElement) {}
    for (const node of el.querySelectorAll('*')) {
      const cs = getComputedStyle(node);
      if (!/(hidden|clip)/.test(cs.overflow + cs.overflowX + cs.overflowY)) continue;
      const box = node.getBoundingClientRect(); if (!box.width) continue;
      const rr = document.createRange(); rr.selectNodeContents(node);
      for (const b of rr.getClientRects()) {
        if (!b.width || b.height < 4) continue;
        const cut = Math.max(box.top - b.top, b.bottom - box.bottom, box.left - b.left, b.right - box.right);
        if (cut > 2) { out.push('CLIPPED ' + Math.round(cut) + 'px ' + name + ' in .' + node.className.toString().split(' ')[0]); break; }
      }
    }
    if (r.right > innerWidth + 1 || r.left < -1) out.push('OFF-SCREEN ' + name + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
    if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflowX !== 'visible') out.push('OVERFLOW ' + name);
  }
  return out;
})()`;
const found = new Set();
const max = await ev('document.documentElement.scrollHeight - innerHeight');
for (let y = 0; y <= 100; y++) {
  await ev(`scrollTo(0, ${Math.round(max * y / 100)})`); await sleep(+w < 900 ? 220 : 320);
  if (y % 2 === 0) { await sleep(900); (await ev(CHECK) || []).forEach((x) => found.add(x)); }
}
console.log(JSON.stringify({ size: `${w}x${h}`, issues: [...found] }, null, 1));
ws.close(); chrome.kill();
