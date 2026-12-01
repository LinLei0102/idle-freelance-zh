// 用 with(Proxy) 兜住 bundle 里引用的外部常量，把字面量求值出来
const fs = require('fs');
const src = fs.readFileSync('orig/js/freelance.js', 'utf8');

function sliceLiteral(s, i) {
  let depth = 0, n = s.length; const start = i;
  while (i < n) {
    const ch = s[i];
    if (ch === '"' || ch === "'") { const q = ch; i++; while (i < n) { if (s[i] === '\\') { i += 2; continue; } if (s[i] === q) break; i++; } i++; continue; }
    if (ch === '`') { i++; while (i < n) { if (s[i] === '\\') { i += 2; continue; } if (s[i] === '`') break; i++; } i++; continue; }
    if (ch === '(' || ch === '[' || ch === '{') depth++;
    else if (ch === ')' || ch === ']' || ch === '}') { depth--; if (depth === 0) return s.slice(start, i + 1); }
    else if ((ch === ';' || ch === '\n') && depth === 0) return s.slice(start, i);
    i++;
  }
  return s.slice(start, i);
}

const REAL = new Set(['Object','Array','String','Number','Boolean','Math','JSON','Date','undefined','NaN','Infinity','isNaN','parseInt','parseFloat']);
function makeStub() {
  const f = function () { return stub; };
  const stub = new Proxy(f, {
    get(t, k) { if (k === Symbol.toPrimitive) return () => 0; if (k === 'then') return undefined; return stub; },
    apply() { return stub; }, construct() { return stub; }
  });
  return stub;
}
const stub = makeStub();
const scope = new Proxy({}, {
  has(t, k) { return typeof k === 'string' && k !== '__OUT__' && !REAL.has(k); },
  get(t, k) { if (k === Symbol.unscopables) return undefined; return stub; }
});

function evalLiteral(lit) {
  const body = 'with (__SCOPE__) { __OUT__ = (' + lit + '); }';
  const fn = new Function('__SCOPE__', '__OUT__', 'return (function(){ var __OUT__; ' + body + ' return __OUT__; })()');
  return fn(scope);
}
module.exports = { sliceLiteral, evalLiteral, src };

if (require.main === module) {
  for (const t of ['GEAR_DEFS','MONSTER_DEFS','ACHIEVEMENT_DEFS','ABILITY_DEFS','ITEM_DEFS','QUEST_DEFS','TOWN_NPCS']) {
    const re = new RegExp('\\b' + t + '\\s*=', 'g');
    let m; const hits = [];
    while ((m = re.exec(src))) hits.push(m.index + m[0].length);
    let best = null;
    for (const h of hits) {
      const lit = sliceLiteral(src, h);
      if (!/^\s*[[{]/.test(lit)) continue;
      try { const v = evalLiteral(lit); if (!best || JSON.stringify(v).length > JSON.stringify(best).length) best = v; } catch (e) { }
    }
    const n = best ? (Array.isArray(best) ? best.length : Object.keys(best).length) : 0;
    console.log(t, 'entries=' + n, best ? JSON.stringify(Array.isArray(best) ? best[0] : Object.values(best)[0]).slice(0, 90) : 'FAIL');
  }
}
