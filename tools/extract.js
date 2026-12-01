const fs = require('fs');
const code = fs.readFileSync('build/i18n_region.js', 'utf8');
global.window = {};
(0, eval)(code);
const T = global.window.FreelanceStrings;
const langs = Object.keys(T);
const out = {};
for (const l of langs) out[l] = T[l];
fs.mkdirSync('build/i18n', { recursive: true });
for (const l of langs) fs.writeFileSync('build/i18n/' + l + '.json', JSON.stringify(out[l], null, 1));
const en = Object.keys(out.en);
for (const l of langs) {
  const ks = new Set(Object.keys(out[l]));
  const missing = en.filter(k => !ks.has(k));
  const extra = Object.keys(out[l]).filter(k => !(k in out.en));
  const objs = Object.values(out[l]).filter(v => v && typeof v === 'object').length;
  console.log(l.padEnd(7), 'keys=' + ks.size, 'pluralObjs=' + objs, 'missingVsEn=' + missing.length, 'extra=' + extra.length);
}
// prefix stats for en
const pref = {};
for (const k of en) { const p = k.split('.')[0]; pref[p] = (pref[p] || 0) + 1; }
console.log('prefixes:', JSON.stringify(Object.entries(pref).sort((a,b)=>b[1]-a[1])));
// plural forms used
const forms = {};
for (const [k,v] of Object.entries(out.en)) { if (v && typeof v === 'object') { const f = Object.keys(v).sort().join('+'); forms[f] = (forms[f]||0)+1; } }
console.log('plural shapes en:', JSON.stringify(forms));
const formsDe = {};
for (const [k,v] of Object.entries(out.fr)) { if (v && typeof v === 'object') { const f = Object.keys(v).sort().join('+'); formsDe[f] = (formsDe[f]||0)+1; } }
console.log('plural shapes fr:', JSON.stringify(formsDe));
const formsPl = {};
for (const [k,v] of Object.entries(out['pt-BR'])) { if (v && typeof v === 'object') { const f = Object.keys(v).sort().join('+'); formsPl[f] = (formsPl[f]||0)+1; } }
console.log('plural shapes pt-BR:', JSON.stringify(formsPl));
