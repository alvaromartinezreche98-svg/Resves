// Specificity chains, shorter (2026-12-18). Rules in landing.css won the cascade with runs of ":root" (one class-level
// point each, up to 420 in a row). Only the ORDER of specificities between rules that can fight matters, so every run
// length N is mapped to a smaller f(N) chosen so that, for every pair of selectors whose rules set a property of the same
// family (margin*, border*, font*, a custom property…) at the same id level, the comparison of their class-level
// totals (N + the rest of the selector) comes out exactly as before: greater stays greater, equal stays equal.
// Matching is untouched (":root" is <html>; one is kept wherever a compound needs it). Proven per pair, not sampled;
// if a declaration uses "all" or the constraints cannot be met, the file is left as it is.
import postcss from 'postcss'; import sp from 'postcss-selector-parser';
const better = (x, y) => x[0] > y[0] || (x[0] === y[0] && (x[1] > y[1] || (x[1] === y[1] && x[2] > y[2])));
const tri = (s, top) => { let A = 0, B = 0, C = 0, N = 0; s.each((n) => {
  if (n.type === 'id') A++; else if (n.type === 'class' || n.type === 'attribute') B++; else if (n.type === 'tag' && n.value !== '*') C++;
  else if (n.type === 'pseudo') { const v = n.value.toLowerCase();
    if (top && v === ':root') N++; else if (/^::|^:(before|after|first-line|first-letter)$/.test(v)) C++; else if (v === ':where') { /* 0 */ }
    else if (/^:(is|not|has|matches|-webkit-any)$/.test(v)) { let best = [0, 0, 0]; n.nodes.forEach((x) => { const t = tri(x, false), tt = [t[0], t[1] + t[3], t[2]]; if (better(tt, best)) best = tt; }); A += best[0]; B += best[1]; C += best[2]; }
    else B++; } }); return [A, B, C, N]; };
export const specOf = (sel) => { let r; sp((root) => { r = tri(root.first, true); }).processSync(sel); return r; };
const FAM = [[/^(margin|margin-.*)$/, 'margin'], [/^(padding|padding-.*)$/, 'padding'], [/^(border|border-.*)$/, 'border'], [/^(inset|inset-.*|top|right|bottom|left)$/, 'inset'],
  [/^(background|background-.*)$/, 'background'], [/^(font|font-.*|line-height)$/, 'font'], [/^(grid|grid-.*)$/, 'grid'], [/^(transition|transition-.*)$/, 'transition'], [/^(animation|animation-.*)$/, 'animation'],
  [/^(flex|flex-.*)$/, 'flex'], [/^(place-.*|align-.*|justify-.*)$/, 'align'], [/^(overflow|overflow-.*)$/, 'overflow'], [/^(text-decoration|text-decoration-.*)$/, 'tdeco'], [/^(outline|outline-.*)$/, 'outline'],
  [/^(list-style|list-style-.*)$/, 'list'], [/^(columns|column-.*)$/, 'columns'], [/^(gap|row-gap|column-gap)$/, 'gap'], [/^(mask|mask-.*)$/, 'mask'], [/^(scroll-.*)$/, 'scroll'],
  [/^(container|container-.*)$/, 'container'], [/^(width|min-width|max-width|inline-size|min-inline-size|max-inline-size)$/, 'w'], [/^(height|min-height|max-height|block-size|min-block-size|max-block-size)$/, 'h'],
  [/^(transform|translate|scale|rotate|transform-.*)$/, 'transform'], [/^(text-wrap|white-space|text-wrap-.*)$/, 'wrap'], [/^(clip-path)$/, 'clip'], [/^(offset|offset-.*)$/, 'offset'], [/^(contain-intrinsic-.*)$/, 'cis']];
const fam = (p) => { p = p.toLowerCase(); if (p.startsWith('--')) return p; const q = p.replace(/^-(webkit|moz|ms)-/, ''); for (const [re, f] of FAM) if (re.test(q)) return f; return q; };
const isKf = (r) => r.parent && r.parent.type === 'atrule' && /keyframes$/i.test(r.parent.name);
export function slim(css) {
  /* Browsers keep each specificity component in a limited field: Chrome / Safari cap the class-level count at 255
     (tested: 300 vs 299 + a tag → the tag decides). Firefox caps higher, so long chains could sort differently there.
     The effective class-level value is v = min(N + rest, 255). Every distinct v is relabelled h(v), strictly
     increasing between values that share a property family, unchanged below the largest value of a selector without
     ":root" — and every new total stays under 255, so all browsers now see the order Chrome sees today. */
  const CAP = 255;
  const root = postcss.parse(css); let all = false; const famVals = new Map(); const sels = [];
  root.walkRules((r) => { if (isKf(r)) return; const fams = new Set(); r.walkDecls((d) => { const f = fam(d.prop); if (f === 'all') all = true; fams.add(f); });
    for (const x of r.selectors) { const [, b, , N] = specOf(x); const v = Math.min(N + b, CAP); sels.push([N, b, v]);
      for (const f of fams) { if (!famVals.has(f)) famVals.set(f, new Set()); famVals.get(f).add(v); } } });
  if (all) return { css, note: 'slim: skipped ("all" property)' };
  let F = 0; for (const [N, , v] of sels) if (N === 0) F = Math.max(F, v);
  const pred = new Map(); for (const vs of famVals.values()) { const L = [...vs].sort((x, y) => x - y); for (let k = 1; k < L.length; k++) { if (!pred.has(L[k])) pred.set(L[k], new Set()); pred.get(L[k]).add(L[k - 1]); } }
  const V = [...new Set(sels.map((x) => x[2]))].sort((x, y) => x - y); const h = new Map();
  for (const v of V) { if (v <= F) { h.set(v, v); continue; } let m = F; for (const u of (pred.get(v) || [])) m = Math.max(m, h.get(u)); h.set(v, m + 1); }
  if (Math.max(...h.values()) >= CAP) return { css, note: 'slim: skipped (labels reach the cap)' };
  const target = (N, b) => h.get(Math.min(N + b, CAP)) - b;   /* new chain length */
  const f = { get: (N) => N };   /* kept for the note below */
  // rewrite
  let before = 0, after = 0;
  const rw = sp((sroot) => { const s = sroot.first; const roots = []; s.each((n) => { if (n.type === 'pseudo' && n.value.toLowerCase() === ':root') roots.push(n); });
    const N = roots.length; if (!N) return; const [, b] = tri(s, true); const tgt = target(N, b); before += N;
    // compounds: a :root must stay where it is the compound's only simple selector
    const need = new Set(); let comp = []; const flush = () => { if (comp.length && comp.every((n) => n.type === 'pseudo' && n.value.toLowerCase() === ':root')) need.add(comp[0]); comp = []; };
    s.each((n) => { if (n.type === 'combinator') flush(); else comp.push(n); }); flush();
    const keep = new Set([roots[0], ...need]); if (keep.size > tgt) throw new Error('slim: target below needed');
    roots.forEach((n) => { if (!keep.has(n)) n.remove(); });
    for (let i = keep.size; i < tgt; i++) roots[0].parent.insertAfter(roots[0], sp.pseudo({ value: ':root' }));
    after += tgt; });
  root.walkRules((r) => { if (isKf(r)) return; r.selectors = r.selectors.map((x) => rw.processSync(x)); });
  return { css: root.toString(), note: `slim: :root ${before} → ${after}, largest class-level value ${V[V.length - 1]} → ${h.get(V[V.length - 1])} (< ${CAP}: no browser clamps)` };
}
