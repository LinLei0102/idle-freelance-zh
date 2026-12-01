// 从 bundle 切出数据表字面量，按源码顺序求值，再用 FreelanceDataText 同样的路径规则取英文
const fs = require('fs');
const src = fs.readFileSync('orig/js/freelance.js', 'utf8');
const de = JSON.parse(fs.readFileSync('build/i18n/de.json', 'utf8'));
const dataKeys = Object.keys(de).filter(k => k.indexOf('data.') === 0);
const tables = [...new Set(dataKeys.map(k => k.split('.')[1]))];
console.log('tables needed:', tables.length);

const names = ['ITEM_DEFS','GEAR_DEFS','MONSTER_DEFS','ACHIEVEMENT_DEFS','ABILITY_DEFS','ZONE_DEFS','QUEST_DEFS','DUNGEON_DEFS','TOWN_NPCS','SHOP_ITEM_DEFS','DEVOTION_PRAYER_DEFS','PET_DEFS','CRAFTING_RECIPE_DEFS','COOKING_STATION_DEFS','BENCH_BANK_SERVICES','TOOL_ACTIONS','PLANNED_TOWN_SERVICE_DEFS','TELEPORT_AMULET_DEFS','ATTUNEMENT_SOURCE_DEFS','COMBAT_STYLE_DEFS','FARMING_PREVIEW_CROPS','STEW_FISH','FREELANCER_CONTRACT_POOL','LODGING_MESS_DEFS','LODGING_ROOM_DEFS','GLASSHOUSE_ROOM_DEFS','LODGING_PIECE_DEFS','LODGING_PATTERNS','LODGING_DYES','LODGING_FLOORS','LODGING_STAINS','LODGING_LOOK_DEFS','FREELANCER_SHOP_DEFS'];

function sliceLiteral(s, i) {
  // i points at first char of RHS
  let depth = 0, n = s.length;
  const start = i;
  while (i < n) {
    const ch = s[i];
    if (ch === '"' || ch === "'") { const q = ch; i++; while (i < n) { if (s[i] === '\\') { i += 2; continue; } if (s[i] === q) break; i++; } i++; continue; }
    if (ch === '`') { i++; while (i < n) { if (s[i] === '\\') { i += 2; continue; } if (s[i] === '`') break; if (s[i] === '$' && s[i+1] === '{') { i = sliceLiteral(s, i + 2) - 1; continue; } i++; } i++; continue; }
    if (ch === '(' || ch === '[' || ch === '{') depth++;
    else if (ch === ')' || ch === ']' || ch === '}') { depth--; if (depth === 0) return s.slice(start, i + 1); }
    else if (ch === ';' || ch === '\n') { if (depth === 0) return s.slice(start, i); }
    i++;
  }
  return s.slice(start, i);
}

const ctx = {};
for (const t of names) {
  const re = new RegExp('\\b' + t + '\\s*=', 'g');
  let m, parts = [];
  // 只取形如  NAME=[ 或 NAME={ 的整字面量定义，按出现顺序
  while ((m = re.exec(src))) {
    let j = m.index + m[0].length;
    const lit = sliceLiteral(src, j);
    if (!/^\s*[[{]/.test(lit)) continue;
    parts.push(lit);
  }
  if (!parts.length) { console.log('MISS', t); continue; }
  let ok = 0;
  for (const lit of parts) {
    try { ctx[t] = (0, eval)('(' + lit + ')'); ok++; } catch (e) { /* 依赖运行时的定义跳过 */ }
  }
  console.log(t, 'defs=' + parts.length, 'evaluated=' + ok);
}

function getByPath(root, segs) {
  let g = root;
  for (let i = 0; i < segs.length - 1; i++) {
    const s = segs[i];
    if (g && typeof g === 'object') {
      if (Array.isArray(g) && s[0] === '@') {
        let found; for (const it of g) if (it && it.id === s.slice(1)) { if (found) return null; found = it; }
        g = found;
      } else if (Array.isArray(g) && /^\d+$/.test(s)) g = g[Number(s)];
      else g = g[s];
    } else return null;
    if (!g || typeof g !== 'object') return null;
  }
  const last = segs[segs.length - 1];
  return g && typeof g === 'object' && Object.prototype.hasOwnProperty.call(g, last) ? g[last] : null;
}

const out = {}; const unresolved = [];
for (const k of dataKeys) {
  const segs = k.split('.');
  const table = segs[1], id = segs[2];
  const t = ctx[table];
  if (!t) { unresolved.push(k); continue; }
  let root;
  if (Array.isArray(t)) {
    root = t.find(x => x && String(x.id) === id) || null;
    if (!root && t && typeof t === 'object') root = t[id];
  } else {
    root = t[id];
  }
  const v = root ? getByPath(root, segs.slice(3)) : null;
  if (typeof v === 'string') out[k] = v; else unresolved.push(k);
}
console.log('resolved', Object.keys(out).length, 'unresolved', unresolved.length);
fs.writeFileSync('build/i18n/data_en.json', JSON.stringify(out, null, 1));
fs.writeFileSync('build/i18n/data_unresolved.json', JSON.stringify(unresolved, null, 1));
console.log('sample', Object.entries(out).slice(0,3));
