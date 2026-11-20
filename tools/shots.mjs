// Section screenshots for before/after comparisons (Chromium via CDP, no dependencies).
// usage: CHROME=<chrome-headless-shell> node tools/shots.mjs <base-url> <out-dir> <tag>
// Shoots EN + PT at 375, 768, 1440 and 1680 wide, one image per section (pinned scenes by scroll share).
import { spawn } from 'node:child_process'; import fs from 'node:fs';
const [base, outDir, tag] = process.argv.slice(2);
const SIZES = [[375, 812], [768, 1024], [1440, 900], [1680, 1000]];
const PAGES = { en: '/private-offices/', pt: '/pt/escritorios-privados/' };
const DESK = { hero: '0', intro: 'document.querySelector(".sf-hero").offsetHeight - H', included: 'W', 'included-box': 'W + R * 0.17',
  offices: 'W + R * 0.69', location: 'W + R * 0.97', community: 'q("#community")', faq: 'q("#faq")', quote: 'q("#quote")', footer: 'document.documentElement.scrollHeight' };
const FLOW = { hero: '0', intro: 'q(".un")', included: 'q("#included")', offices: 'q(".po2")', location: 'q(".og")', community: 'q("#community")',
  faq: 'q("#faq")', quote: 'q("#quote")', footer: 'document.documentElement.scrollHeight' };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
fs.mkdirSync(outDir, { recursive: true });
const port = 9400 + Math.floor(Math.random() * 90);
const chrome = spawn(process.env.CHROME, ['--headless', '--no-sandbox', '--hide-scrollbars', `--remote-debugging-port=${port}`, 'about:blank'], { stdio: 'ignore' });
let list; for (let i = 0; i < 50; i++) { try { list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); if (list.length) break; } catch {} await sleep(200); }
const ws = new WebSocket(list.find((t) => t.type === 'page').webSocketDebuggerUrl); await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const pend = new Map(); const errs = [];
ws.addEventListener('message', (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); }
  if (d.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(d.params.exceptionDetails).slice(0, 200)); });
const send = (method, params = {}) => new Promise((r) => { const i = ++id; pend.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
await send('Runtime.enable'); await send('Page.enable');
const ev = async (e) => (await send('Runtime.evaluate', { expression: e, returnByValue: true })).result.result?.value;
for (const [lang, path] of Object.entries(PAGES)) for (const [w, h] of SIZES) {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: w < 600 });
  await send('Page.navigate', { url: base + path + '?motion=1' }); await sleep(9000);
  const pinned = await ev('!!document.querySelector(".wi.is-pinned")');
  for (const [name, expr] of Object.entries(pinned ? DESK : FLOW)) {
    // walk there in steps so scroll-driven scenes and reveals settle as a visitor would see them
    const target = await ev(`(() => { const q = (s) => document.querySelector(s).getBoundingClientRect().top + scrollY; const wi = document.querySelector('[data-wi]');
      const W = wi.offsetTop, H = innerHeight, R = wi.offsetHeight - H; return Math.round(${expr}); })()`);
    const from = await ev('scrollY');
    for (let k = 1; k <= 6; k++) { await ev(`scrollTo(0, ${from + (target - from) * k / 6})`); await sleep(160); }
    await sleep(2200);
    const s = await send('Page.captureScreenshot', { format: 'jpeg', quality: 70 });
    fs.writeFileSync(`${outDir}/${lang}-${w}-${name}-${tag}.jpg`, Buffer.from(s.result.data, 'base64'));
  }
}
console.log(JSON.stringify({ errs }));
ws.close(); chrome.kill();
