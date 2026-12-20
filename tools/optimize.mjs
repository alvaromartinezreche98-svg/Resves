// v283 build-time speed pass on the staged site (run by stage.py after the pages are written):
//  1. CSS: drop every selector that names a class or id that appears nowhere in the site's HTML or JS (it can never
//     match). (The stage already compacts the CSS.) Selectors inside :not()/:is()/:where()/:has() are never used to drop.
//  2. JS: minify assets/*.js and design-system/components.js with esbuild (same file names).
// Source files are untouched; only the deploy copy changes.
import fs from 'node:fs'; import path from 'node:path';
import postcss from 'postcss'; import sp from 'postcss-selector-parser';
import * as esbuild from 'esbuild';
import { slim } from './slim_css.mjs';
const out = process.argv[2];
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? (e.name === 'node_modules' ? [] : walk(path.join(d, e.name))) : [path.join(d, e.name)]);
const files = walk(out);
const text = files.filter((f) => /\.(html|js|mjs)$/.test(f)).map((f) => fs.readFileSync(f, 'utf8')).join('\n');
const tokens = new Set(text.match(/[A-Za-z_][\w-]*/g));
const cssFile = files.find((f) => /assets\/app\.\d+\.css$/.test(f));
let css = fs.readFileSync(cssFile, 'utf8'); const before = css.length;
let dropped = 0;
const dead = (sel) => {
  let isDead = false;
  sp((root) => root.walk((n) => {
    if (n.type !== 'class' && n.type !== 'id') return;
    for (let p = n.parent; p; p = p.parent) if (p.type === 'pseudo') return;   // inside :not()/:is()/… → never decides
    if (!tokens.has(n.value)) isDead = true;
  })).processSync(sel);
  return isDead;
};
const root = postcss.parse(css);
root.walkRules((r) => {
  if (r.parent && r.parent.type === 'atrule' && /keyframes$/i.test(r.parent.name)) return;
  let sels; try { sels = r.selectors; } catch { return; }
  const keep = sels.filter((s) => { try { return !dead(s); } catch { return true; } });
  if (keep.length === sels.length) return;
  dropped += sels.length - keep.length;
  if (!keep.length) r.remove(); else r.selectors = keep;
});
root.walkAtRules((a) => { if (/^(media|supports|container|layer)$/.test(a.name) && a.nodes && !a.nodes.length) a.remove(); });
css = root.toString();
/* 2026-12-18: shorter specificity chains, same cascade (tools/slim_css.mjs) */
{ const r = slim(css); css = r.css; console.log(r.note); }
/* no second minifier: lightningcss reordered / merged rules here and moved the features' icon circles on phones;
   the stage's own minify_css already compacts the file */
const min = { code: Buffer.from(css) };
fs.writeFileSync(cssFile, min.code);
console.log(`optimize: css ${Math.round(before / 1024)}KB → ${Math.round(min.code.length / 1024)}KB (${dropped} dead selectors)`);
// v283 the CSS-variable router's table (landing.js), computed here so the browser doesn't walk the stylesheet:
// for every variable the scripts write, the relaxed selectors of the rules that read it (same relax() as the page).
const landing = files.find((f) => /assets\/landing\.js$/.test(f));
let vrTable = '';
if (landing) {
  const src = fs.readFileSync(landing, 'utf8');
  const pick = (re) => (src.match(re) || [''])[0];
  const fnSrc = [pick(/const splitTop = [\s\S]*?return out; \};/), pick(/const PSEUDO = .*;/), pick(/const relax = \(sel\) => \{[\s\S]*?\n  \};/)].join('\n');
  const relax = new Function(fnSrc + '\nreturn relax;')();
  const written = new Set([...text.matchAll(/setProperty\(\s*'(--[\w-]+)'/g)].map((m) => m[1]));
  /* names built at run time (`--s${i}`): add every variable the CSS reads with that stem */
  for (const m of text.matchAll(/setProperty\(\s*`(--[\w-]*)\$\{/g)) for (const n of fs.readFileSync(cssFile, 'utf8').matchAll(/var\((--[\w-]+)/g)) if (n[1].startsWith(m[1]) && /^\d+$/.test(n[1].slice(m[1].length))) written.add(n[1]);
  const map = {};
  postcss.parse(fs.readFileSync(cssFile, 'utf8')).walkRules((r) => {
    if (r.parent && r.parent.type === 'atrule' && /keyframes$/i.test(r.parent.name)) return;
    const names = new Set(); r.walkDecls((d) => d.value.replace(/var\(\s*(--[\w-]+)/g, (m, n) => names.add(n)));
    const hit = [...names].filter((n) => written.has(n)); if (!hit.length) return;
    let sels; try { sels = r.selectors; } catch { return; }
    for (const s of sels) { const rx = relax(s); for (const n of hit) (map[n] || (map[n] = [])).push(rx); }
  });
  for (const k in map) map[k] = [...new Set(map[k])];
  vrTable = `window.RESVES_VR=${JSON.stringify(map)};\n`;
  console.log(`optimize: variable router table for ${Object.keys(map).length} variables`);
}
for (const f of files.filter((f) => /(assets\/[^/]+\.js|design-system\/components\.js)$/.test(f) && !f.includes('vendor'))) {
  let src = fs.readFileSync(f, 'utf8');
  if (f === landing) src = vrTable + src;
  const r = await esbuild.transform(src, { minify: true, target: 'es2020', legalComments: 'none' });
  fs.writeFileSync(f, r.code);
  console.log(`optimize: ${path.relative(out, f)} ${Math.round(src.length / 1024)}KB → ${Math.round(r.code.length / 1024)}KB`);
}
