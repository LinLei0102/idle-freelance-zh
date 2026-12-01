# -*- coding: utf-8 -*-
import json, io, glob

ui = {}
for f in sorted(glob.glob('zh/ui*.json')):
    ui.update(json.load(open(f, encoding='utf-8')))
data = {}
try:
    data = json.load(open('build/zh_data.json', encoding='utf-8'))
except FileNotFoundError:
    pass
zones = {}
try:
    zones = json.load(open('zh/zones.json', encoding='utf-8'))
except FileNotFoundError:
    pass
hardcoded = {}
try:
    hardcoded = json.load(open('zh/hardcoded.json', encoding='utf-8'))
except FileNotFoundError:
    pass
datalabels = {}
try:
    datalabels = json.load(open('zh/datalabels.json', encoding='utf-8'))
except FileNotFoundError:
    pass

zh = {}
zh.update(ui)
zh.update(data)

head = '''/* 简体中文语言包 —— 通过 window.FreelanceStrings.zh 注入
   必须在 js/freelance.js 之前加载：FreelanceLang.offered() 在 bundle 加载时快照语言表。
   由 tools/gen_pack.py 生成：UI 键来自 zh/*.json，数据层键来自 build/zh_data.json，
   区域/分区名来自 zh/zones.json（ZONE_DEFS 不走 i18n，运行时原地改写） */
(function () {
  var W = window;
  var table = W.FreelanceStrings = W.FreelanceStrings || {};
  table.zh = '''

mid = ''';

  /* ---- 区域与分区：ZONE_DEFS 是数据对象，不查 i18n 表 ----
     bundle 里是 var 链赋值，用 setter 在赋值那一刻同步改写，
     这样首次渲染拿到的就是中文，不会闪一帧英文。 */
  var ZONE_ZH = '''

tail = ''';

  function applyZones(z) {
    if (!z || !z.length) return;
    for (var i = 0; i < z.length; i++) {
      var zone = z[i];
      if (!zone) continue;
      var zn = ZONE_ZH.zones && ZONE_ZH.zones[zone.id];
      if (zn) zone.name = zn;
      var areas = zone.areas || [];
      for (var j = 0; j < areas.length; j++) {
        var a = areas[j];
        if (!a) continue;
        var at = ZONE_ZH.areas && ZONE_ZH.areas[a.id];
        if (at) {
          if (at.name) a.name = at.name;
          if (at.desc && typeof a.description === "string") a.description = at.desc;
        }
      }
    }
  }

  try {
    Object.defineProperty(W, "ZONE_DEFS", {
      configurable: true,
      get: function () { return undefined; },
      set: function (v) {
        try { applyZones(v); } catch (e) {}
        Object.defineProperty(W, "ZONE_DEFS", { value: v, writable: true, configurable: true });
      }
    });
  } catch (e) {}

  /* 大区名：REGION_DEFS 同样是数据对象（荆棘之地 / 霜原），不在 i18n 表里 */
  function applyRegions(r) {
    try {
      var list = Array.isArray(r) ? r : [];
      for (var i = 0; i < list.length; i++) {
        var it = list[i];
        if (!it) continue;
        var rid = it.id !== undefined ? it.id : (Array.isArray(it) ? it[0] : null);
        var rn = ZONE_ZH.regions && ZONE_ZH.regions[rid];
        if (!rn) continue;
        if (Array.isArray(it)) { it[1] = rn; }
        else if (it.name !== undefined) { it.name = rn; }
      }
    } catch (e) {}
  }
  try {
    Object.defineProperty(W, "REGION_DEFS", {
      configurable: true,
      get: function () { return undefined; },
      set: function (v) {
        try { applyRegions(v); } catch (e) {}
        Object.defineProperty(W, "REGION_DEFS", { value: v, writable: true, configurable: true });
      }
    });
  } catch (e) {}

  /* 装备槽位名与商店货架一句话说明：同样是数据对象 */
  var DATA_LABELS = __DATA_LABELS__;

  function applySlotLabels(o) {
    try {
      if (!o || typeof o !== "object") return;
      var m = DATA_LABELS.slotLabels || {};
      for (var k in m) {
        if (Object.prototype.hasOwnProperty.call(m, k) && Object.prototype.hasOwnProperty.call(o, k)) o[k] = m[k];
      }
    } catch (e) {}
  }

  function applyShopLines(list) {
    try {
      if (!list || !list.length) return;
      var m = DATA_LABELS.shopLines || {};
      for (var i = 0; i < list.length; i++) {
        var e = list[i];
        if (!e || typeof e.line !== "string") continue;
        var t = m[e.line];
        if (t) e.line = t;
      }
    } catch (e) {}
  }

  function hookGlobal(name, apply) {
    try {
      Object.defineProperty(W, name, {
        configurable: true,
        get: function () { return undefined; },
        set: function (v) {
          try { apply(v); } catch (e) {}
          Object.defineProperty(W, name, { value: v, writable: true, configurable: true });
        }
      });
    } catch (e) {}
  }
  function applyNpcNames(o) {
    try {
      if (!o || typeof o !== "object") return;
      var names = DATA_LABELS.npcDisplayNames || {};
      var descs = DATA_LABELS.npcDesc || {};
      var says = DATA_LABELS.npcSays || {};
      for (var k in o) {
        var e = o[k];
        if (!e || typeof e !== "object") continue;
        if (names[k] && typeof e.name === "string") e.name = names[k];
        if (descs[k] && typeof e.desc === "string") e.desc = descs[k];
        if (says[k] && e.says && typeof e.says === "object") {
          for (var s in says[k]) {
            if (Object.prototype.hasOwnProperty.call(e.says, s) && typeof e.says[s] === "string") e.says[s] = says[k][s];
          }
        }
      }
    } catch (e) {}
  }

  function applyQuestCats(o) {
    try {
      if (!o || typeof o !== "object") return;
      var m = DATA_LABELS.questCategories || {};
      for (var k in o) {
        var q = o[k];
        if (q && typeof q.category === "string") {
          var t = m[q.category];
          if (t) q.category = t;
        }
      }
    } catch (e) {}
  }

  function applySkillNames(o) {
    try {
      if (!o || typeof o !== "object") return;
      var m = DATA_LABELS.skillNames || {};
      for (var k in m) {
        if (!Object.prototype.hasOwnProperty.call(m, k)) continue;
        if (o[k] && typeof o[k] === "object" && typeof o[k].name === "string") o[k].name = m[k];
      }
    } catch (e) {}
  }

  hookGlobal("SLOT_LABELS", applySlotLabels);
  hookGlobal("SKILL_DEFS", applySkillNames);
  hookGlobal("SHOP_ITEM_DEFS", applyShopLines);
  hookGlobal("TOWN_NPCS", applyNpcNames);
  function applyThemes(o) {
    try {
      if (!o || !o.themes) return;
      var m = DATA_LABELS.themeNames || {};
      for (var k in o.themes) {
        if (o.themes[k] && typeof o.themes[k].name === "string" && m[k]) o.themes[k].name = m[k];
      }
    } catch (e) {}
  }

  function applyByIdName(list, map) {
    try {
      if (!map || !list || !list.length) return;
      for (var i = 0; i < list.length; i++) {
        var e = list[i];
        if (!e || typeof e.name !== "string") continue;
        var t = map[e.id];
        if (t) e.name = t;
      }
    } catch (e) {}
  }

  /* 按"当前英文名"换成中文：适用于对象或数组里带 name 的表 */
  function applyByEnglishName(container, map) {
    try {
      if (!container || !map) return;
      var visit = function (e) {
        if (!e || typeof e !== "object" || typeof e.name !== "string") return;
        var t = map[e.name];
        if (t) e.name = t;
      };
      if (Array.isArray(container)) { for (var i = 0; i < container.length; i++) visit(container[i]); }
      else { for (var k in container) visit(container[k]); }
    } catch (e) {}
  }

  function applyGearTypes(list, map) {
    try {
      if (!list || !map) return;
      var visit = function (e) {
        if (!e || typeof e !== "object") return;
        if (typeof e.weaponType === "string" && map[e.weaponType]) e.weaponType = map[e.weaponType];
      };
      if (Array.isArray(list)) { for (var i = 0; i < list.length; i++) visit(list[i]); }
      else { for (var k in list) visit(list[k]); }
    } catch (e) {}
  }

  hookGlobal("GEAR_DEFS", function (v) { applyGearTypes(v, DATA_LABELS.gearWeaponTypes); });
  hookGlobal("FREELANCER_SHOP_DEFS", function (v) {
    applyByEnglishName(v, DATA_LABELS.freelancerShopNames);
    try {
      var m = DATA_LABELS.freelancerShopTexts || {};
      var visit = function (e) {
        if (e && typeof e.text === "string" && m[e.text]) e.text = m[e.text];
      };
      if (Array.isArray(v)) { for (var i = 0; i < v.length; i++) visit(v[i]); }
      else { for (var k in v) visit(v[k]); }
    } catch (e) {}
  });
  hookGlobal("FREELANCER_TIER_DEFS", function (v) { applyByEnglishName(v, DATA_LABELS.freelancerTiers); });
  hookGlobal("FREELANCER_SIZE_DEFS", function (v) { applyByEnglishName(v, DATA_LABELS.freelancerSizes); });
  hookGlobal("FREELANCER_CLIENT_DEFS", function (v) { applyByEnglishName(v, DATA_LABELS.freelancerClients); });
  hookGlobal("LODGING_LOOK_DEFS", function (v) {
    applyByEnglishName(v, DATA_LABELS.lodgingLookNames);
    applyFieldMap(v, { line: DATA_LABELS.lookLines });
  });
  hookGlobal("LODGING_ROOM_DEFS", function (v) { applyByEnglishName(v, DATA_LABELS.lodgingRoomNames); });
  hookGlobal("GLASSHOUSE_ROOM_DEFS", function (v) { applyByEnglishName(v, DATA_LABELS.lodgingRoomNames); });
  hookGlobal("DEVOTION_PRAYER_DEFS", function (v) { applyByEnglishName(v, DATA_LABELS.prayerNames); });
  hookGlobal("ENCHANT_DEFS", function (v) { applyByEnglishName(v, DATA_LABELS.enchantNames); });
  hookGlobal("MUSIC_TRACK_DEFS", function (v) { applyByEnglishName(v, DATA_LABELS.musicTrackNames); });

  function applyMonsterLore(container, map) {
    try {
      if (!container || !map) return;
      var visit = function (e) {
        if (!e || typeof e !== "object" || typeof e.lore !== "string") return;
        var t = map[e.lore];
        if (t) e.lore = t;
      };
      if (Array.isArray(container)) { for (var i = 0; i < container.length; i++) visit(container[i]); }
      else { for (var k in container) visit(container[k]); }
    } catch (e) {}
  }

  hookGlobal("MONSTER_DEFS", function (v) { applyMonsterLore(v, DATA_LABELS.monsterLore); });

  /* 家务：chore + blurb 成对，键是「chore|blurb」 */
  function applyLodgingMess(container) {
    try {
      var m = DATA_LABELS.lodgingMess || {};
      var visit = function (e) {
        if (!e || typeof e.chore !== "string" || typeof e.blurb !== "string") return;
        var t = m[e.chore + "|" + e.blurb];
        if (t) { e.chore = t[0]; e.blurb = t[1]; }
        var nm = (DATA_LABELS.lodgingMessNames || {})[e.name];
        if (nm) e.name = nm;
      };
      if (Array.isArray(container)) { for (var i = 0; i < container.length; i++) visit(container[i]); }
      else { for (var k in container) visit(container[k]); }
    } catch (e) {}
  }

  function applyPets(container) {
    try {
      applyByEnglishName(container, DATA_LABELS.petNames);
      var m = DATA_LABELS.petTexts || {};
      var visit = function (e) {
        if (!e || typeof e.hint !== "string" || typeof e.arrives !== "string") return;
        var t = m[e.hint + "|" + e.arrives];
        if (t) { e.hint = t[0]; e.arrives = t[1]; }
      };
      if (Array.isArray(container)) { for (var i = 0; i < container.length; i++) visit(container[i]); }
      else { for (var k in container) visit(container[k]); }
    } catch (e) {}
  }

  hookGlobal("LODGING_MESS_DEFS", applyLodgingMess);
  hookGlobal("PET_DEFS", applyPets);

  /* 通用：按英文原文替换任意文本字段（field 名 → 词表） */
  function applyFieldMap(container, fieldMaps) {
    try {
      var visit = function (e) {
        if (!e || typeof e !== "object") return;
        for (var f in fieldMaps) {
          var m = fieldMaps[f];
          var s = e[f];
          if (typeof s === "string" && m[s]) e[f] = m[s];
        }
      };
      if (Array.isArray(container)) { for (var i = 0; i < container.length; i++) visit(container[i]); }
      else { for (var k in container) visit(container[k]); }
    } catch (e) {}
  }

  function applyCaves(v) {
    applyByEnglishName(v, DATA_LABELS.caveNames);
    applyFieldMap(v, { text: DATA_LABELS.caveTexts });
  }

  function applyAttunement(v) {
    applyByEnglishName(v, DATA_LABELS.attunementNames);
    applyFieldMap(v, { description: DATA_LABELS.attunementDescs });
  }

  hookGlobal("DROP_CAVE_DEFS", applyCaves);
  hookGlobal("ATTUNEMENT_SOURCE_DEFS", applyAttunement);

  /* 物品：分类名（sortFamily）与信纸正文（note.body 是段落数组，含 {name} 占位符） */
  function applyItems(v) {
    try {
      applyFieldMap(v, { sortFamily: DATA_LABELS.sortFamilies });
      var nb = DATA_LABELS.noteBody || {};
      var names = DATA_LABELS.npcDisplayNames || {};
      var visit = function (e) {
        if (!e || typeof e !== "object" || !e.note || typeof e.note !== "object") return;
        var note = e.note;
        if (Array.isArray(note.body)) {
          for (var i = 0; i < note.body.length; i++) {
            var s = note.body[i];
            if (typeof s === "string" && nb[s]) note.body[i] = nb[s];
          }
        }
        if (typeof note.from === "string" && names[note.from.toLowerCase()]) note.from = names[note.from.toLowerCase()];
        if (typeof note.signature === "string") {
          var k = note.signature.toLowerCase();
          if (names[k]) note.signature = names[k];
        }
      };
      if (Array.isArray(v)) { for (var i = 0; i < v.length; i++) visit(v[i]); }
      else { for (var k in v) visit(v[k]); }
    } catch (e) {}
  }

  function applyGear(v) {
    /* weaponType 参与「单手/双手」判定，数据层不能改；显示改走文本覆盖 */
    applyFieldMap(v, { lockedReason: DATA_LABELS.gearLockedReasons });
    /* 「Locked until X is released.」按技能名动态拼，逐个技能加词表太脆，改成形状 + 词表 */
    try {
      var words = DATA_LABELS.skillWords || {};
      var fix = function (e) {
        if (!e || typeof e.lockedReason !== "string") return;
        var m = e.lockedReason.match(/^Locked until (.+) is released\.$/);
        if (!m) return;
        var skill = words[m[1]] || m[1];
        e.lockedReason = skill + "尚未开放，暂锁。";
      };
      if (Array.isArray(v)) { for (var i = 0; i < v.length; i++) fix(v[i]); }
      else { for (var k in v) fix(v[k]); }
    } catch (e) {}
  }

  function applyAmulets(v) {
    applyByEnglishName(v, DATA_LABELS.defNames);
    applyFieldMap(v, { descriptionLast: DATA_LABELS.amuletLastLines });
  }

  /* 深遍历：把对象里任意层级的字符串按词表替换（副本里有 routes→rooms→cache 多层） */
  function applyDeepText(container, map) {
    try {
      if (!map) return;
      var walk = function (o, depth) {
        if (!o || typeof o !== "object" || depth > 8) return;
        var keys; try { keys = Object.keys(o); } catch (e) { return; }
        for (var i = 0; i < keys.length; i++) {
          var k = keys[i], v;
          try { v = o[k]; } catch (e) { continue; }
          if (typeof v === "string") { if (map[v]) o[k] = map[v]; }
          else if (v && typeof v === "object") walk(v, depth + 1);
        }
      };
      walk(container, 0);
    } catch (e) {}
  }

  /* 「Locked until X is released.」按技能名动态拼 */
  function fixLockedReason(e, words) {
    if (!e || typeof e.lockedReason !== "string") return;
    var m = e.lockedReason.match(/^Locked until (.+) is released\.$/);
    if (!m) return;
    e.lockedReason = (words[m[1]] || m[1]) + "尚未开放，暂锁。";
  }
  function eachEntry(container, fn) {
    try {
      if (!container) return;
      if (Array.isArray(container)) { for (var i = 0; i < container.length; i++) fn(container[i]); }
      else { for (var k in container) fn(container[k]); }
    } catch (e) {}
  }

  function applyNewWeapons(v) {
    applyByEnglishName(v, DATA_LABELS.defNames);
    applyFieldMap(v, { weaponType: DATA_LABELS.gearWeaponTypes, description: DATA_LABELS.weaponDescs });
    var words = DATA_LABELS.skillWords || {};
    eachEntry(v, function (e) { fixLockedReason(e, words); });
  }

  function applyFurniture(v) {
    applyByEnglishName(v, DATA_LABELS.defNames);
    /* says 会被 /^(.*?)\.(\s|$)/ 解析取首句进货架说明，数据层不动，走文本覆盖 */
    applyFieldMap(v, { line: DATA_LABELS.furnitureLines });
  }

  function applyLodgingPieces(v) {
    applyByEnglishName(v, DATA_LABELS.defNames);
    applyFieldMap(v, { how: DATA_LABELS.lodgingHows, line: DATA_LABELS.furnitureLines });
  }

  /* 更新日志：CHANGELOG 是版本数组，每个版本的 sections.* 是条目数组 */
  var MONTHS_ZH = { january: 1, february: 2, march: 3, april: 4, may: 5, june: 6,
    july: 7, august: 8, september: 9, october: 10, november: 11, december: 12 };

  function applyChangelog(cfg) {
    try {
      if (!cfg) return;
      applyDeepText(cfg.CHANGELOG, DATA_LABELS.changelogTexts);
      applyDeepText(cfg.CHANGELOG_SECTIONS, DATA_LABELS.changelogLabels);
      /* 日期 "29 November 2026" → "2026 年 11 月 29 日" */
      var fixDate = function (e) {
        if (!e || typeof e.date !== "string") return;
        var m = e.date.match(/^(\d{1,2}) ([A-Za-z]+) (\d{4})$/);
        if (!m) return;
        var mon = MONTHS_ZH[m[2].toLowerCase()];
        if (!mon) return;
        e.date = m[3] + " 年 " + mon + " 月 " + Number(m[1]) + " 日";
      };
      eachEntry(cfg.CHANGELOG, fixDate);
    } catch (e) {}
  }

  hookGlobal("FreelanceConfig", applyChangelog);
  hookGlobal("NEW_WEAPON_DEFS", applyNewWeapons);
  hookGlobal("FURNITURE_DEFS", applyFurniture);
  hookGlobal("LODGING_PIECE_DEFS", applyLodgingPieces);
  hookGlobal("DUNGEON_DEFS", function (v) { applyDeepText(v, DATA_LABELS.dungeonTexts); });
  hookGlobal("DROP_DEPTH_DEFS", function (v) {
    applyByEnglishName(v, DATA_LABELS.depthNames);
    applyFieldMap(v, { text: DATA_LABELS.depthTexts });
  });
  hookGlobal("GAUNTLET_UPGRADES", function (v) { applyByEnglishName(v, DATA_LABELS.gauntletNames); });
  hookGlobal("LETTER_GIFTS", function (v) { applyByEnglishName(v, DATA_LABELS.mailGiftNames); });
  /* 其余零散表：按英文原文整串替换（名字、说明、提示都在内） */
  var MISC_TABLES = ['RARITY_DEFS','ATTUNEMENT_TIER_DEFS','CRAFTING_GROUP_DEFS','WOODCUTTING_TARGET_DEFS',
    'FISHING_SPOT_DEFS','MINING_ROCK_DEFS','FORAGE_PATCH_DEFS','TAVERN_MILESTONE_DEFS','TAVERN_TROPHY_DEFS',
    'FREELANCER_TITLE_DEFS','CRAFTED_RANGER_SET_DEFS','MASTERY_PROFILE_DEFS','FITTING_DEFS','COMBAT_STYLE_DEFS',
    'COMPLETION_OBJECTIVE_DEFS','DROP_KIND_DEFS','DROP_ROOM_DEFS','ACT_DEFS','PLANNED_SKILL_DEFS',
    'PLANNED_TOWN_SERVICE_DEFS','FEEDBACK_ROOM_ITEM_DEFS','HALLOWEEN_2026_ROOM_ITEM_DEFS'];
  MISC_TABLES.forEach(function (n) {
    hookGlobal(n, function (v) { applyDeepText(v, DATA_LABELS.miscTableNames); });
  });

  hookGlobal("BENCH_BANK_SERVICES", function (v) { applyDeepText(v, DATA_LABELS.benchBankTexts); });
  hookGlobal("BENCH_MASTERY", function (v) { applyDeepText(v, DATA_LABELS.defNames); });
  hookGlobal("COOKING_RECIPES", function (v) { applyByEnglishName(v, DATA_LABELS.cookingNames); });
  /* 这批表里有被代码解析的字段（正则从字符串里取等级/部位），
     数据层一律不动，只靠文本覆盖在渲染时替换，避免把解析打断。 */
  /* 这批表的字符串会被代码用正则解析（如 /^(.*?)\.(\s|$)/.exec(says)[1] 取首句作货架说明），
     数据层一律不改，全部走文本覆盖，避免解析落空。 */
  var SAFE_BATCH2 = [];
  /* 地图几何在装载后会参与计算，数据层不动，只靠文本覆盖 */
  ['CHARACTER_LOOKS', 'TRAVEL_ROUTE_TEXT', 'FARMING_PREVIEW_CROPS'].forEach(function (n) {
    hookGlobal(n, function (v) { applyDeepText(v, DATA_LABELS.lookAndTravelTexts); });
  });
  hookGlobal("HOME_STATION_FURNITURE", function (v) {
    applyDeepText(v, DATA_LABELS.lookAndTravelTexts);
    applyDeepText(v, DATA_LABELS.defNames);
    applyDeepText(v, DATA_LABELS.furnitureSays);
  });
  ['LODGING_FLOORS', 'LODGING_STAINS', 'LODGING_WALLS'].forEach(function (n) {
    hookGlobal(n, function (v) { applyDeepText(v, DATA_LABELS.lookListTexts); });
  });
  hookGlobal("GEAR_DEFS", applyGear);
  hookGlobal("TELEPORT_AMULET_DEFS", applyAmulets);
  hookGlobal("ITEM_DEFS", applyItems);
  ['CRAFTING_RECIPE_DEFS', 'SMITHING_RECIPE_DEFS', 'ALCHEMY_RECIPE_DEFS', 'FURNITURE_DEFS',
   'LODGING_PIECE_DEFS', 'NEW_WEAPON_DEFS', 'COOKING_STATION_DEFS'].forEach(function (n) {
    hookGlobal(n, function (v) { applyByEnglishName(v, DATA_LABELS.defNames); });
  });
  hookGlobal("QUEST_DEFS", applyQuestCats);
  hookGlobal("ACHIEVEMENT_CATEGORY_DEFS", function (v) { applyByIdName(v, DATA_LABELS.achCategories); });
  hookGlobal("ACHIEVEMENT_TIER_DEFS", function (v) { applyByIdName(v, DATA_LABELS.achTiers); });
  hookGlobal("FreelanceThemes", applyThemes);

  /* 兜底：setter 没接住（例如属性已存在）时，前几秒再补几遍；幂等，重复调用无副作用 */
  var zoneTries = 0;
  var zoneTimer = setInterval(function () {
    try { if (W.ZONE_DEFS && W.ZONE_DEFS.length) applyZones(W.ZONE_DEFS); } catch (e) {}
    try { if (W.REGION_DEFS && W.REGION_DEFS.length) applyRegions(W.REGION_DEFS); } catch (e) {}
    try { if (W.SHOP_ITEM_DEFS && W.SHOP_ITEM_DEFS.length) applyShopLines(W.SHOP_ITEM_DEFS); } catch (e) {}
    try { if (W.SLOT_LABELS) applySlotLabels(W.SLOT_LABELS); } catch (e) {}
    try { if (W.TOWN_NPCS) applyNpcNames(W.TOWN_NPCS); } catch (e) {}
    try { if (W.SKILL_DEFS) applySkillNames(W.SKILL_DEFS); } catch (e) {}
    try { if (W.QUEST_DEFS) applyQuestCats(W.QUEST_DEFS); } catch (e) {}
    try { if (W.FreelanceThemes) applyThemes(W.FreelanceThemes); } catch (e) {}
    try { if (W.ACHIEVEMENT_CATEGORY_DEFS) applyByIdName(W.ACHIEVEMENT_CATEGORY_DEFS, DATA_LABELS.achCategories); } catch (e) {}
    try { if (W.ACHIEVEMENT_TIER_DEFS) applyByIdName(W.ACHIEVEMENT_TIER_DEFS, DATA_LABELS.achTiers); } catch (e) {}
    try { if (W.GEAR_DEFS) applyGearTypes(W.GEAR_DEFS, DATA_LABELS.gearWeaponTypes); } catch (e) {}
    try { if (W.FREELANCER_SHOP_DEFS) { applyByEnglishName(W.FREELANCER_SHOP_DEFS, DATA_LABELS.freelancerShopNames); var _st = DATA_LABELS.freelancerShopTexts || {}; var _v = function (e) { if (e && typeof e.text === "string" && _st[e.text]) e.text = _st[e.text]; }; if (Array.isArray(W.FREELANCER_SHOP_DEFS)) { for (var _i = 0; _i < W.FREELANCER_SHOP_DEFS.length; _i++) _v(W.FREELANCER_SHOP_DEFS[_i]); } else { for (var _k in W.FREELANCER_SHOP_DEFS) _v(W.FREELANCER_SHOP_DEFS[_k]); } } } catch (e) {}
    try { if (W.FREELANCER_TIER_DEFS) applyByEnglishName(W.FREELANCER_TIER_DEFS, DATA_LABELS.freelancerTiers); } catch (e) {}
    try { if (W.FREELANCER_SIZE_DEFS) applyByEnglishName(W.FREELANCER_SIZE_DEFS, DATA_LABELS.freelancerSizes); } catch (e) {}
    try { if (W.FREELANCER_CLIENT_DEFS) applyByEnglishName(W.FREELANCER_CLIENT_DEFS, DATA_LABELS.freelancerClients); } catch (e) {}
    try { if (W.LODGING_LOOK_DEFS) { applyByEnglishName(W.LODGING_LOOK_DEFS, DATA_LABELS.lodgingLookNames); applyFieldMap(W.LODGING_LOOK_DEFS, { line: DATA_LABELS.lookLines }); } } catch (e) {}
    try { if (W.LODGING_ROOM_DEFS) applyByEnglishName(W.LODGING_ROOM_DEFS, DATA_LABELS.lodgingRoomNames); } catch (e) {}
    try { if (W.GLASSHOUSE_ROOM_DEFS) applyByEnglishName(W.GLASSHOUSE_ROOM_DEFS, DATA_LABELS.lodgingRoomNames); } catch (e) {}
    try { if (W.DEVOTION_PRAYER_DEFS) applyByEnglishName(W.DEVOTION_PRAYER_DEFS, DATA_LABELS.prayerNames); } catch (e) {}
    try { if (W.ENCHANT_DEFS) applyByEnglishName(W.ENCHANT_DEFS, DATA_LABELS.enchantNames); } catch (e) {}
    try { if (W.MUSIC_TRACK_DEFS) applyByEnglishName(W.MUSIC_TRACK_DEFS, DATA_LABELS.musicTrackNames); } catch (e) {}
    try { if (W.MONSTER_DEFS) applyMonsterLore(W.MONSTER_DEFS, DATA_LABELS.monsterLore); } catch (e) {}
    try { if (W.LODGING_MESS_DEFS) applyLodgingMess(W.LODGING_MESS_DEFS); } catch (e) {}
    try { if (W.PET_DEFS) applyPets(W.PET_DEFS); } catch (e) {}
    try { if (W.DROP_CAVE_DEFS) applyCaves(W.DROP_CAVE_DEFS); } catch (e) {}
    try { if (W.ATTUNEMENT_SOURCE_DEFS) applyAttunement(W.ATTUNEMENT_SOURCE_DEFS); } catch (e) {}
    try { if (W.ITEM_DEFS) applyItems(W.ITEM_DEFS); } catch (e) {}
    try { if (W.GEAR_DEFS) applyGear(W.GEAR_DEFS); } catch (e) {}
    try { if (W.BENCH_BANK_SERVICES) applyDeepText(W.BENCH_BANK_SERVICES, DATA_LABELS.benchBankTexts); } catch (e) {}
    try { if (W.BENCH_MASTERY) applyDeepText(W.BENCH_MASTERY, DATA_LABELS.defNames); } catch (e) {}
    try { if (W.COOKING_RECIPES) applyByEnglishName(W.COOKING_RECIPES, DATA_LABELS.cookingNames); } catch (e) {}
    try { ['CHARACTER_LOOKS','TRAVEL_ROUTE_TEXT','FARMING_PREVIEW_CROPS','HOME_STATION_FURNITURE'].forEach(function (n) { if (W[n]) { applyDeepText(W[n], DATA_LABELS.lookAndTravelTexts); applyDeepText(W[n], DATA_LABELS.defNames); applyDeepText(W[n], DATA_LABELS.furnitureSays); } }); } catch (e) {}


    try { ['LODGING_FLOORS','LODGING_STAINS','LODGING_WALLS'].forEach(function (n) { if (W[n]) applyDeepText(W[n], DATA_LABELS.lookListTexts); }); } catch (e) {}
    try { MISC_TABLES.forEach(function (n) { if (W[n]) applyDeepText(W[n], DATA_LABELS.miscTableNames); }); } catch (e) {}
    try { if (W.TELEPORT_AMULET_DEFS) applyAmulets(W.TELEPORT_AMULET_DEFS); } catch (e) {}
    try { if (W.DUNGEON_DEFS) applyDeepText(W.DUNGEON_DEFS, DATA_LABELS.dungeonTexts); } catch (e) {}
    try { if (W.DROP_DEPTH_DEFS) { applyByEnglishName(W.DROP_DEPTH_DEFS, DATA_LABELS.depthNames); applyFieldMap(W.DROP_DEPTH_DEFS, { text: DATA_LABELS.depthTexts }); } } catch (e) {}
    try { if (W.GAUNTLET_UPGRADES) applyByEnglishName(W.GAUNTLET_UPGRADES, DATA_LABELS.gauntletNames); } catch (e) {}
    try { if (W.LETTER_GIFTS) applyByEnglishName(W.LETTER_GIFTS, DATA_LABELS.mailGiftNames); } catch (e) {}
    try { if (W.NEW_WEAPON_DEFS) applyNewWeapons(W.NEW_WEAPON_DEFS); } catch (e) {}
    try { if (W.FreelanceConfig) applyChangelog(W.FreelanceConfig); } catch (e) {}
    try { if (W.FreelanceConfig && W.FreelanceConfig.CHANGELOG) { var _fd = function (e) { if (e && typeof e.date === "string") { var _m = e.date.match(/^(\d{1,2}) ([A-Za-z]+) (\d{4})$/); if (_m) { var _mo = {january:1,february:2,march:3,april:4,may:5,june:6,july:7,august:8,september:9,october:10,november:11,december:12}[_m[2].toLowerCase()]; if (_mo) e.date = _m[3] + " 年 " + _mo + " 月 " + Number(_m[1]) + " 日"; } } }; for (var _i2 = 0; _i2 < W.FreelanceConfig.CHANGELOG.length; _i2++) _fd(W.FreelanceConfig.CHANGELOG[_i2]); } } catch (e) {}
    try { if (W.FURNITURE_DEFS) applyFurniture(W.FURNITURE_DEFS); } catch (e) {}
    try { if (W.LODGING_PIECE_DEFS) applyLodgingPieces(W.LODGING_PIECE_DEFS); } catch (e) {}
    try {
      ['CRAFTING_RECIPE_DEFS', 'SMITHING_RECIPE_DEFS', 'ALCHEMY_RECIPE_DEFS', 'FURNITURE_DEFS',
       'LODGING_PIECE_DEFS', 'NEW_WEAPON_DEFS', 'COOKING_STATION_DEFS'].forEach(function (n) {
        if (W[n]) applyByEnglishName(W[n], DATA_LABELS.defNames);
      });
    } catch (e) {}
    if (++zoneTries > 400) clearInterval(zoneTimer);
  }, 150);

  /* 字体：--font-display/--font-body 只有 IBM Plex Mono（无汉字），
     不补 CJK 字体栈，中文会落到系统 serif（宋体），字重和对齐都不对。 */
  try {
    var css = document.createElement("style");
    css.id = "zh-fonts";
    css.textContent =
      'html:lang(zh) {' +
      '  --font-display: "IBM Plex Mono", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", "Hiragino Sans GB", "Source Han Sans SC", sans-serif;' +
      '  --font-body: var(--font-display);' +
      '  --font-mono: var(--font-display);' +
      '}' +
      'html:lang(zh) body, html:lang(zh) button, html:lang(zh) input { letter-spacing: 0; }';
    (document.head || document.documentElement).appendChild(css);
  } catch (e) {}

  /* ---- 硬编码标签层 ----
     bundle 里还有一批直接写在代码里的显示名（建筑、房间、地图地名、台词），
     既不查 i18n 也不在任何 *_DEFS 里，只能在渲染后按"整条文本精确匹配"替换。
     只替换整条节点文本完全相等的节点，所以不会误伤正常句子。 */
  var TEXT_ZH = __TEXT_ZH__;
  var TEXT_PATTERNS = [
    [/^Combat (\d+)$/, "战斗 $1"],
    [/^Level (\d+)$/, "$1 级"],
    [/^(\d+) XP$/, "$1 经验"],
    [/^(\d+) points$/, "$1 点"],
    [/^Bank Shelf (\d+) › (.+)$/, "银行格位 $1 › $2"],
    [/^Deeper Pockets (\d+) › (.+)$/, "更深的背包 $1 › $2"],
    [/^([\s\S]*[\u4e00-\u9fff])s(。?)$/, "$1$2"],
    [/^Auto-Healing (.+)$/, "自动治疗 $1"],
    [/^Careful Measures (.+)$/, "精细量取 $1"],
    [/^Kit Bag (.+)$/, "装备袋 $1"],
    [/^Standing Orders (.+)$/, "自动续约 $1"],

    [/^Bounty: (.+)$/, "悬赏：$1"],
    [/^Bounty: (.+)$/, "悬赏：$1"],
    [/^给(.+)的BOUNTY$/, "给$1的悬赏"],
    [/^给(.+)的Bounty$/, "给$1的悬赏"],
    [/^Bank Shelf (\d+)\s*›\s*([^\s]+)$/, "银行格位 $1 › $2"],
    [/^Deeper Pockets (\d+)\s*›\s*([^\s]+)$/, "更深的背包 $1 › $2"],
    [/^(\d+) \/ (\d+) slots$/, "$1 / $2 格"],
    [/^Press to open its (.+) entry\.$/, "点击打开它的$1条目。"],
    [/^Read to learn (.+), a Devotion prayer for level (\d+)\. Consumed when learned\.$/, "阅读以学会「$1」，一段供虔诚 $2 级使用的祈祷。学会即消耗。"]
  ];

  /* 拼接句里残留的小词：只替换这些固定形状，不做泛化 */
  var INLINE_RULES = [
    [/ Psalm/g, "圣咏"], [/Psalm/g, "圣咏"],
    [/(\d+)s › (\d+)s/g, "$1 秒 › $2 秒"],
    [/(\d+)s  ›  /g, "$1 秒 › "],
    [/Garrick/g, "加里克"], [/Pip/g, "皮普"], [/Orin/g, "奥林"], [/Nell/g, "内尔"],
    [/Edwin/g, "埃德温"], [/Mara/g, "玛拉"], [/Herbert/g, "赫伯特"], [/Tobias/g, "托拜厄斯"],
    [/Fennick/g, "芬尼克"], [/Ambrose/g, "安布罗斯"], [/Mogren Blacknail/g, "莫格伦·黑爪"],
    [/Stonehand’s Forge/g, "石手锻炉"], [/Stonehand's Forge/g, "石手锻炉"],
    [/^Hearth, /, "壁炉，"], [/^Workbench, /, "工作台，"], [/^Blacksmith, /, "铁匠台，"],
    [/^Apothecary, /, "药台，"], [/^Forge, /, "锻炉，"], [/^Pyre, /, "火葬台，"],
    [/^Altar, /, "祭坛，"], [/^Lapidary, /, "宝石台，"],
    [/^(Bring|Take|Deliver) (.+?) (\d+) (.+)$/, "\u7ed9$2\u5e26 $3 \u4efd$4"],
    [/(\d+)% faster travel/g, "\u65c5\u884c\u901f\u5ea6 +$1%"],
    [/\+(\d+)% chance of an effective strike/g, "+$1% \u6709\u6548\u4e00\u51fb\u7387"],
    [/(\d+):00\u5185/g, "$1 \u5206\u949f\u5185"],
    [/\u5feb (\d+)%\./g, "\u5feb $1%\u3002"],
    [/\+(\d+) \u7ea7\./g, "+$1 \u7ea7\u3002"],
    [/Travel is (\d+)% faster/g, "\u65c5\u884c\u901f\u5ea6\u5feb $1%"],
    [/Cooking is (\d+)% faster/g, "\u70f9\u996a\u5feb $1%"],
    [/ and (.+?) are (\d+)% faster/g, "\u3001$1 \u5feb $2%"],
    [/([A-Za-z\u4e00-\u9fff][^,;、]*?) is (\d+)% faster/g, "$1 \u5feb $2%"],
    [/([A-Za-z][A-Za-z ]*) \+(\d+) levels/g, "$1 +$2 \u7ea7"],
    [/Strength/g, "\u529b\u91cf"], [/Defence/g, "\u9632\u5fa1"], [/Ranged/g, "\u8fdc\u7a0b"],
    [/Attack/g, "\u653b\u51fb"], [/Travel/g, "\u65c5\u884c"],
    [/The (?=[\u4e00-\u9fff])/g, ""],
    [/the (?=[\u4e00-\u9fff])/g, ""],
    [/Bring ([^\s;()]+) (\d+) ([^\s;()]+)/g, "\u7ed9$1\u5e26 $2 \u4efd$3"],
    [/\u4ecd\u7136\u9700\u8981: /g, "\u4ecd\u7136\u9700\u8981\uff1a"],
    [/Oak Logs/g, "橡木原木"], [/Cooked River Fish/g, "熟河鱼"], [/Stolen Provisions/g, "偷来的口粮"],
    [/Slackwater Bend/g, "缓水湾"], [/Goblin Camp/g, "哥布林营地"],
    [/Gildroot/g, "镀根草"], [/Emberleaf/g, "灰烬叶"], [/Frostbell/g, "霜铃"],
    [/Mirewort/g, "沼草"], [/Thornmallow/g, "刺锦葵"], [/Sunwort/g, "日阳草"], [/Meadowcap/g, "草地菇"],
    [/Motes/g, "光尘"], [/Ghostly Essence/g, "幽魂精华"], [/Guilders/g, "委托金"], [/Chits/g, "票据"],
    [/制作a/g, "制作"],
    [/Smiting/g, "锻造"],
    [/Smithing/g, "锻造"],
    [/Crafting/g, "手工"],
    [/Farming/g, "农耕"],
    [/Fishing/g, "钓鱼"],
    [/Mining/g, "采矿"],
    [/Foraging/g, "采集"],
    [/Forestry/g, "林业"],
    [/Cooking/g, "烹饪"],
    [/Alchemy/g, "炼金"], [/Magic/g, "魔法"], [/Cooking/g, "烹饪"], [/Smithing/g, "锻造"], [/Crafting/g, "手工"],

    [/Rush(?=的)/g, "加急"], [/Warned(?=的)/g, "预警"],
    [/Plain Cut/g, "素切工"],
    [/Ember Cut/g, "余烬切工"],
    [/Edge Cut/g, "锋刃切工"],
    [/Heart Cut/g, "心形切工"],
    [/Frost Cut/g, "霜切工"],
    [/Flow Cut/g, "流切工"],
    [/Mind Cut/g, "心灵切工"],
    [/Fletcher Cut/g, "箭匠切工"],
    [/Hunter Cut/g, "猎手切工"],
    [/Wind Cut/g, "风切工"],
    [/Ward Cut/g, "守护切工"],
    [/Step Cut/g, "步伐切工"],
    [/Hearth Cut/g, "炉火切工"],
    [/Brilliant Cut/g, "明亮切工"],
    [/Rose Cut/g, "玫瑰切工"],
    [/Crown Cut/g, "皇冠切工"],
    [/Cook food or render materials here\./g, "在这里烹饪食物或熬制材料。"],
    [/Needs no logs\./g, "不需要柴火。"], [/Food burns (\d+)% more often\./g, "食物烧糊的概率高 $1%。"],
    [/Cooked Food/g, "熟食"], [/Melee/g, "近战"], [/Elite/g, "精英"],
    [/SUPPLY/g, "补给"], [/BOUNTY/g, "悬赏"], [/HUNT/g, "狩猎"], [/COMMISSION/g, "定制"],
    [/Maximum hitpoints raised by (\d+)%\./g, "最大生命 +$1%。"],
    [/Tatty/g, "破旧"], [/Shabby/g, "破旧"], [/Rickety/g, "摇摇欲坠"],
    [/Supply/g, "补给"], [/Bounty/g, "悬赏"], [/Hunt/g, "狩猎"], [/Commission/g, "定制"],
    [/Lure/g, "引诱"], [/Stockade/g, "清剿"],
    [/LURE/g, "引诱"], [/STOCKADE/g, "清剿"],
    [/Stolen Steel/g, "偷来的钢"], [/Dirty Cut/g, "肮脏的一刀"], [/Bestiary/g, "图鉴"], [/Brambleton/g, "布兰布尔顿"], [/Willow Crossing/g, "柳木渡口"], [/Willow Brook/g, "柳溪"],
    [/Hollow Thicket/g, "空心灌木丛"], [/Deadman's Drop/g, "亡者断崖"], [/Deadman’s Drop/g, "亡者断崖"],
    [/Harts Hold/g, "鹿堡"], [/Weeping Meadow/g, "哭泣草甸"], [/Sunken Marsh/g, "沉没沼泽"],
    [/Barrowmoor/g, "冢原"], [/Bramblelands/g, "荆棘之地"], [/Scarplands/g, "荒脊地"],
    [/Rimewold/g, "霜原野"], [/Starcatcher/g, "星捕手"], [/Master's Touch/g, "大师之手"], [/Master’s Touch/g, "大师之手"],
    [/Plunder/g, "掠夺"], [/Smith's Rhythm/g, "铁匠韵律"], [/Smith’s Rhythm/g, "铁匠韵律"],
    [/Feastfire/g, "宴火"], [/Lightning Strike/g, "闪电打击"], [/Starpath Teleport/g, "星径传送"],
    [/Bolt/g, "电箭"], [/LIGHTNING/g, "雷"], [/FROST/g, "霜"], [/EARTH/g, "土"],
    [/(\d+) s内/g, "$1 秒内"], [/(\d+) s/g, "$1 秒"],
    [/(\d+)% chance per hit to set the target alight for (\d+) damage/g, "$1% \u6982\u7387\u70b9\u71c3\u76ee\u6807\uff0c\u9020\u6210 $2 \u70b9\u4f24\u5bb3"],
    [/(\d+)% chance per hit to poison for (\d+) damage/g, "$1% \u6982\u7387\u4f7f\u76ee\u6807\u4e2d\u6bd2\uff0c\u9020\u6210 $2 \u70b9\u4f24\u5bb3"],
    [/(\d+)% chance per hit to bleed for (\d+) damage/g, "$1% \u6982\u7387\u4f7f\u76ee\u6807\u6d41\u8840\uff0c\u9020\u6210 $2 \u70b9\u4f24\u5bb3"],
    [/快 (\d+)%\./g, "快 $1%。"],
    [/(\d+) 级\./g, "$1 级。"],
    [/(\d+) 点伤害\./g, "$1 点伤害。"],
    [/内(\d)/g, "内 $1"]
  ];

  function applyInline(text) {
    var t = text;
    for (var i = 0; i < INLINE_RULES.length; i++) t = t.replace(INLINE_RULES[i][0], INLINE_RULES[i][1]);
    /* 中文名后面跟的英文复数 s：只在汉字 + s + 句号/空格 时去掉 */
    t = t.replace(/([\u4e00-\u9fff])s(?=[。\s.．])/g, "$1");
    for (var pk in PLACE_ZH) {
      if (t.indexOf(pk) >= 0) t = t.split(pk).join(PLACE_ZH[pk]);
    }
    return t;
  }

  function zhOn() {
    return String(document.documentElement.getAttribute("lang") || "").toLowerCase().indexOf("zh") === 0;
  }

  /* 只在理发/外观面板内生效的词：Short / Long / Full / Chin / Black / None 这类
     在别处也是正常英文，全局替换会误伤，所以限定容器。 */
  var LOOK_SEL = '[class*="look"],[class*="barber"],[class*="appearance"],[class*="face"],[class*="hair"],' +
    '[class*="picker"],[class*="creation"],[class*="portrait"],[class*="style"],[class*="option"],[class*="chip"],' +
    '[class*="tip"],[class*="hint"],[class*="tooltip"],[class*="look-editor"]';
  var LOOK_ZH = __LOOK_ZH__;

  /* 法术名同理：Fire / Earth / Wave 这类词在别处也是正常英文，
     只在法术/附魔面板容器内替换。 */
  var SPELL_SEL = '[class*="spell"],[class*="magic"],[class*="enchant"],[class*="rune"],[class*="element"],[class*="grimoire"]';
  var SPELL_ZH = __SPELL_ZH__;
  /* 术语表里的地名：无论出现在句子哪个位置都替换（长名优先） */
  var PLACE_ZH = __PLACE_ZH__;

  /* 关掉「跳回 itch.io」的入口：切语言时游戏会用 ITCH_PAGE_URL 导航，
     在本地上等于把玩家丢出游戏。置空后相关分支直接 return null。 */
  (function () {
    var W = window;
    function blank(cfg) {
      try {
        if (!cfg || typeof cfg !== "object") return cfg;
        if (cfg.ITCH_PAGE_URL) cfg.ITCH_PAGE_URL = "";
        if (cfg.itchPageUrl) cfg.itchPageUrl = "";
      } catch (e) {}
      return cfg;
    }
    if (W.FreelanceConfig) blank(W.FreelanceConfig);
    var desc = Object.getOwnPropertyDescriptor(W, "FreelanceConfig");
    if (!desc || desc.configurable) {
      var cur = W.FreelanceConfig;
      try {
        Object.defineProperty(W, "FreelanceConfig", {
          configurable: true,
          get: function () { return cur; },
          set: function (v) { cur = blank(v); }
        });
      } catch (e) {}
    }
    /* 兜底：点击 itch 整页链接时不要跳出 */
    document.addEventListener("click", function (ev) {
      var a = ev.target && ev.target.closest ? ev.target.closest("a[href]") : null;
      if (!a) return;
      var href = a.getAttribute("href") || "";
      if (href.replace(/\/$/, "") === "https://sezl.itch.io/idle-freelance") {
        ev.preventDefault();
        ev.stopPropagation();
      }
    }, true);
  })();

  function swapText(node) {
    var raw = node.nodeValue;
    if (!raw) return;
    var key = raw.trim();
    if (!key) return;

    if (LOOK_ZH[key] || SPELL_ZH[key]) {
      var host = node.parentElement;
      if (host && host.closest) {
        if (LOOK_ZH[key] && host.closest(LOOK_SEL)) {
          node.nodeValue = raw.replace(key, LOOK_ZH[key]);
          return;
        }
        if (SPELL_ZH[key] && host.closest(SPELL_SEL)) {
          node.nodeValue = raw.replace(key, SPELL_ZH[key]);
          return;
        }
      }
    }

    var hit = TEXT_ZH[key];
    if (hit && hit !== key) {
      node.nodeValue = raw.replace(key, hit);
      return;
    }
    /* 对白常带中文引号包裹，去掉引号再查一次，命中后把引号还原 */
    var lead = key.match(/^[\u201c\u201d\"']+/);
    var trail = key.match(/[\u201c\u201d\"']+$/);
    if (lead || trail) {
      var core = key.replace(/^[\u201c\u201d\"']+/, "").replace(/[\u201c\u201d\"']+$/, "");
      var hit2 = TEXT_ZH[core];
      if (hit2 && hit2 !== core) {
        node.nodeValue = raw.replace(key, (lead ? lead[0] : "") + hit2 + (trail ? trail[0] : ""));
        return;
      }
    }
    /* 少数动态标签（战斗等级、等级、经验）在 bundle 里是拼出来的，没有可查的键，
       只能按形状替换；只在整条文本完全匹配形状时生效。 */
    var inlined = applyInline(raw);
    if (inlined !== raw) { node.nodeValue = inlined; return; }

    for (var i = 0; i < TEXT_PATTERNS.length; i++) {
      var m = key.match(TEXT_PATTERNS[i][0]);
      if (m) {
        node.nodeValue = TEXT_PATTERNS[i][1].replace(/\$(\d)/g, function (_, d) {
          return m[Number(d)] === undefined ? "" : m[Number(d)];
        });
        return;
      }
    }
  }

  function swapAttrs(el) {
    var attrs = ["aria-label", "title", "placeholder", "alt", "data-tip"];
    for (var i = 0; i < attrs.length; i++) {
      var a = attrs[i];
      var v = el.getAttribute && el.getAttribute(a);
      if (!v) continue;
      var k = v.trim();
      var hit = TEXT_ZH[k];
      if (!hit) {
        var hostEl = el.parentElement || el;
        if (LOOK_ZH[k] && hostEl.closest && hostEl.closest(LOOK_SEL)) hit = LOOK_ZH[k];
        else if (SPELL_ZH[k] && hostEl.closest && hostEl.closest(SPELL_SEL)) hit = SPELL_ZH[k];
        else if (LOOK_ZH[k] && el.closest && el.closest(LOOK_SEL)) hit = LOOK_ZH[k];
        else if (SPELL_ZH[k] && el.closest && el.closest(SPELL_SEL)) hit = SPELL_ZH[k];
      }
      if (hit && hit !== k) el.setAttribute(a, v.replace(k, hit));
    }
  }

  function sweep(root) {
    if (!root) return;
    try {
      if (root.nodeType === 3) { swapText(root); return; }
      var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
      var n;
      while ((n = walker.nextNode())) {
        var p = n.parentNode;
        if (p && p.tagName && /^(SCRIPT|STYLE|TEXTAREA)$/.test(p.tagName)) continue;
        swapText(n);
      }
      if (root.querySelectorAll) {
        swapAttrs(root);
        var els = root.querySelectorAll("[aria-label],[title],[placeholder],[alt],[data-tip]");
        for (var j = 0; j < els.length; j++) swapAttrs(els[j]);
      }
    } catch (e) {}
  }

  function killItch() {
    try {
      var c = window.FreelanceConfig;
      if (c && typeof c === "object" && c.ITCH_PAGE_URL) c.ITCH_PAGE_URL = "";
    } catch (e) {}
  }
  killItch();
  var itchTimer = setInterval(killItch, 500);
  setTimeout(function () { clearInterval(itchTimer); }, 120000);

  function applyAllData() {
    try { if (W.ZONE_DEFS) applyZones(W.ZONE_DEFS); } catch (e) {}
    try { if (W.REGION_DEFS) applyRegions(W.REGION_DEFS); } catch (e) {}
    try { if (W.SHOP_ITEM_DEFS) applyShopLines(W.SHOP_ITEM_DEFS); } catch (e) {}
    try { if (W.SLOT_LABELS) applySlotLabels(W.SLOT_LABELS); } catch (e) {}
    try { if (W.TOWN_NPCS) applyNpcNames(W.TOWN_NPCS); } catch (e) {}
    try { if (W.SKILL_DEFS) applySkillNames(W.SKILL_DEFS); } catch (e) {}
    try { if (W.QUEST_DEFS) applyQuestCats(W.QUEST_DEFS); } catch (e) {}
    try { if (W.FreelanceThemes) applyThemes(W.FreelanceThemes); } catch (e) {}
    try { if (W.ACHIEVEMENT_CATEGORY_DEFS) applyByIdName(W.ACHIEVEMENT_CATEGORY_DEFS, DATA_LABELS.achCategories); } catch (e) {}
    try { if (W.ACHIEVEMENT_TIER_DEFS) applyByIdName(W.ACHIEVEMENT_TIER_DEFS, DATA_LABELS.achTiers); } catch (e) {}
    try { if (W.GEAR_DEFS) applyGearTypes(W.GEAR_DEFS, DATA_LABELS.gearWeaponTypes); } catch (e) {}
    try { if (W.FREELANCER_SHOP_DEFS) { applyByEnglishName(W.FREELANCER_SHOP_DEFS, DATA_LABELS.freelancerShopNames); var _st = DATA_LABELS.freelancerShopTexts || {}; var _v = function (e) { if (e && typeof e.text === "string" && _st[e.text]) e.text = _st[e.text]; }; if (Array.isArray(W.FREELANCER_SHOP_DEFS)) { for (var _i = 0; _i < W.FREELANCER_SHOP_DEFS.length; _i++) _v(W.FREELANCER_SHOP_DEFS[_i]); } else { for (var _k in W.FREELANCER_SHOP_DEFS) _v(W.FREELANCER_SHOP_DEFS[_k]); } } } catch (e) {}
    try { if (W.FREELANCER_TIER_DEFS) applyByEnglishName(W.FREELANCER_TIER_DEFS, DATA_LABELS.freelancerTiers); } catch (e) {}
    try { if (W.FREELANCER_SIZE_DEFS) applyByEnglishName(W.FREELANCER_SIZE_DEFS, DATA_LABELS.freelancerSizes); } catch (e) {}
    try { if (W.FREELANCER_CLIENT_DEFS) applyByEnglishName(W.FREELANCER_CLIENT_DEFS, DATA_LABELS.freelancerClients); } catch (e) {}
    try { if (W.LODGING_LOOK_DEFS) { applyByEnglishName(W.LODGING_LOOK_DEFS, DATA_LABELS.lodgingLookNames); applyFieldMap(W.LODGING_LOOK_DEFS, { line: DATA_LABELS.lookLines }); } } catch (e) {}
    try { if (W.LODGING_ROOM_DEFS) applyByEnglishName(W.LODGING_ROOM_DEFS, DATA_LABELS.lodgingRoomNames); } catch (e) {}
    try { if (W.GLASSHOUSE_ROOM_DEFS) applyByEnglishName(W.GLASSHOUSE_ROOM_DEFS, DATA_LABELS.lodgingRoomNames); } catch (e) {}
    try { if (W.DEVOTION_PRAYER_DEFS) applyByEnglishName(W.DEVOTION_PRAYER_DEFS, DATA_LABELS.prayerNames); } catch (e) {}
    try { if (W.ENCHANT_DEFS) applyByEnglishName(W.ENCHANT_DEFS, DATA_LABELS.enchantNames); } catch (e) {}
    try { if (W.MUSIC_TRACK_DEFS) applyByEnglishName(W.MUSIC_TRACK_DEFS, DATA_LABELS.musicTrackNames); } catch (e) {}
    try { if (W.MONSTER_DEFS) applyMonsterLore(W.MONSTER_DEFS, DATA_LABELS.monsterLore); } catch (e) {}
    try { if (W.LODGING_MESS_DEFS) applyLodgingMess(W.LODGING_MESS_DEFS); } catch (e) {}
    try { if (W.PET_DEFS) applyPets(W.PET_DEFS); } catch (e) {}
    try { if (W.DROP_CAVE_DEFS) applyCaves(W.DROP_CAVE_DEFS); } catch (e) {}
    try { if (W.ATTUNEMENT_SOURCE_DEFS) applyAttunement(W.ATTUNEMENT_SOURCE_DEFS); } catch (e) {}
    try { if (W.ITEM_DEFS) applyItems(W.ITEM_DEFS); } catch (e) {}
    try { if (W.GEAR_DEFS) applyGear(W.GEAR_DEFS); } catch (e) {}
    try { if (W.BENCH_BANK_SERVICES) applyDeepText(W.BENCH_BANK_SERVICES, DATA_LABELS.benchBankTexts); } catch (e) {}
    try { if (W.BENCH_MASTERY) applyDeepText(W.BENCH_MASTERY, DATA_LABELS.defNames); } catch (e) {}
    try { if (W.COOKING_RECIPES) applyByEnglishName(W.COOKING_RECIPES, DATA_LABELS.cookingNames); } catch (e) {}
    try { ['CHARACTER_LOOKS','TRAVEL_ROUTE_TEXT','FARMING_PREVIEW_CROPS','HOME_STATION_FURNITURE'].forEach(function (n) { if (W[n]) { applyDeepText(W[n], DATA_LABELS.lookAndTravelTexts); applyDeepText(W[n], DATA_LABELS.defNames); applyDeepText(W[n], DATA_LABELS.furnitureSays); } }); } catch (e) {}


    try { ['LODGING_FLOORS','LODGING_STAINS','LODGING_WALLS'].forEach(function (n) { if (W[n]) applyDeepText(W[n], DATA_LABELS.lookListTexts); }); } catch (e) {}
    try { MISC_TABLES.forEach(function (n) { if (W[n]) applyDeepText(W[n], DATA_LABELS.miscTableNames); }); } catch (e) {}
    try { if (W.TELEPORT_AMULET_DEFS) applyAmulets(W.TELEPORT_AMULET_DEFS); } catch (e) {}
    try { if (W.DUNGEON_DEFS) applyDeepText(W.DUNGEON_DEFS, DATA_LABELS.dungeonTexts); } catch (e) {}
    try { if (W.DROP_DEPTH_DEFS) { applyByEnglishName(W.DROP_DEPTH_DEFS, DATA_LABELS.depthNames); applyFieldMap(W.DROP_DEPTH_DEFS, { text: DATA_LABELS.depthTexts }); } } catch (e) {}
    try { if (W.GAUNTLET_UPGRADES) applyByEnglishName(W.GAUNTLET_UPGRADES, DATA_LABELS.gauntletNames); } catch (e) {}
    try { if (W.LETTER_GIFTS) applyByEnglishName(W.LETTER_GIFTS, DATA_LABELS.mailGiftNames); } catch (e) {}
    try { if (W.NEW_WEAPON_DEFS) applyNewWeapons(W.NEW_WEAPON_DEFS); } catch (e) {}
    try { if (W.FreelanceConfig) applyChangelog(W.FreelanceConfig); } catch (e) {}
    try { if (W.FreelanceConfig && W.FreelanceConfig.CHANGELOG) { var _fd = function (e) { if (e && typeof e.date === "string") { var _m = e.date.match(/^(\d{1,2}) ([A-Za-z]+) (\d{4})$/); if (_m) { var _mo = {january:1,february:2,march:3,april:4,may:5,june:6,july:7,august:8,september:9,october:10,november:11,december:12}[_m[2].toLowerCase()]; if (_mo) e.date = _m[3] + " 年 " + _mo + " 月 " + Number(_m[1]) + " 日"; } } }; for (var _i2 = 0; _i2 < W.FreelanceConfig.CHANGELOG.length; _i2++) _fd(W.FreelanceConfig.CHANGELOG[_i2]); } } catch (e) {}
    try { if (W.FURNITURE_DEFS) applyFurniture(W.FURNITURE_DEFS); } catch (e) {}
    try { if (W.LODGING_PIECE_DEFS) applyLodgingPieces(W.LODGING_PIECE_DEFS); } catch (e) {}
    try {
      ['CRAFTING_RECIPE_DEFS', 'SMITHING_RECIPE_DEFS', 'ALCHEMY_RECIPE_DEFS', 'FURNITURE_DEFS',
       'LODGING_PIECE_DEFS', 'NEW_WEAPON_DEFS', 'COOKING_STATION_DEFS'].forEach(function (n) {
        if (W[n]) applyByEnglishName(W[n], DATA_LABELS.defNames);
      });
    } catch (e) {}
  }

  var sweepQueued = false;
  function queueSweep() {
    if (sweepQueued) return;
    sweepQueued = true;
    Promise.resolve().then(function () {
      sweepQueued = false;
      if (!zhOn()) return;
      applyAllData();
      sweep(document.body);
    });
  }

  var observer = null;
  function startLabels() {
    if (observer || !document.body) return;
    sweep(document.body);
    observer = new MutationObserver(function (records) {
      if (!zhOn()) return;
      queueSweep();
    });
    observer.observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  var labelTries = 0;
  var labelTimer = setInterval(function () {
    if (zhOn()) {
      startLabels();
      if (observer) { queueSweep(); clearInterval(labelTimer); }
    }
    if (++labelTries > 60) clearInterval(labelTimer);
  }, 100);

  /* 切语言时 lang 会变，重新扫一遍（或停下） */
  try {
    new MutationObserver(function () {
      if (zhOn()) { startLabels(); queueSweep(); }
      else if (observer) { observer.disconnect(); observer = null; }
    }).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
  } catch (e) {}

  /* 国旗：bundle 里的 GameAssets 清单在赋值时才存在，用 setter 拦一次补上 flagZh */
  Object.defineProperty(W, "GameAssets", {
    configurable: true,
    set: function (v) {
      try {
        if (v && v.manifest && v.manifest.ui && !v.manifest.ui.flagZh)
          v.manifest.ui.flagZh = "assets/ui/flags/zh.svg";
      } catch (e) {}
      Object.defineProperty(W, "GameAssets", { value: v, writable: true, configurable: true });
    },
    get: function () { return undefined; }
  });
})();
'''

body = json.dumps(zh, ensure_ascii=False, indent=0).replace('\n', '')
zoneBody = json.dumps(zones, ensure_ascii=False, indent=0).replace('\n', '')
tail = tail.replace('__TEXT_ZH__', json.dumps(hardcoded, ensure_ascii=False))
looks = json.load(io.open('zh/looks.json', encoding='utf-8'))
tail = tail.replace('__LOOK_ZH__', json.dumps(looks, ensure_ascii=False))
_elen = {'Lightning': '闪电', 'Fire': '火焰', 'Frost': '霜', 'Earth': '大地',
         'Water': '水', 'Arcane': '奥术', 'Shadow': '暗影', 'Holy': '圣光'}
_form = {'Surge': '涌流', 'Wave': '之波', 'Strike': '打击', 'Bolt': '电箭', 'Blast': '爆裂'}
spells = {}
for e, ez in _elen.items():
    spells[e] = ez
    for f, fz in _form.items():
        spells[e + ' ' + f] = ez + fz
for f, fz in _form.items():
    spells[f] = fz
tail = tail.replace('__SPELL_ZH__', json.dumps(spells, ensure_ascii=False))
places = json.load(io.open('build/places.json', encoding='utf-8'))
tail = tail.replace('__PLACE_ZH__', json.dumps(places, ensure_ascii=False))
tail = tail.replace('__DATA_LABELS__', json.dumps(datalabels, ensure_ascii=False))
src = head + body + mid + zoneBody + tail
open('patch/i18n-zh.js', 'w', encoding='utf-8', newline='\n').write(src)
print('keys', len(zh), 'ui', len(ui), 'data', len(data),
      'zones', len(zones.get('zones', {})), 'areas', len(zones.get('areas', {})),
      'labels', len(hardcoded),
      'slots', len(datalabels.get('slotLabels', {})), 'shopLines', len(datalabels.get('shopLines', {})),
      'bytes', len(src))
