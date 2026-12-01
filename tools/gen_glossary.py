# -*- coding: utf-8 -*-
import json, io, os
d=json.load(io.open('zh/datalabels.json',encoding='utf-8'))
z=json.load(io.open('zh/zones.json',encoding='utf-8')) if os.path.exists('zh/zones.json') else {}
def tbl(title, m, note=''):
    if not m: return ''
    items=[(k,v) for k,v in m.items() if isinstance(v,str) and v.strip()]
    if not items: return ''
    o=['','## '+title,'']
    if note: o += [note,'']
    o += ['| 原文 | 中文 |','|---|---|']
    for k,v in sorted(items,key=lambda x:x[1]): o.append('| %s | %s |'%(k,v))
    o.append('')
    return '\n'.join(o)
P=[]
P.append('# 跨层术语表（Idle Freelance 汉化）')
P.append('')
P.append('本表是唯一权威：新译、改译、补译都先查这里；查不到的新词，译完立刻回填。')
P.append('')
P.append('由 tools/gen_glossary.py 从 zh/datalabels.json、zh/zones.json、zh/hardcoded.json 自动汇总 ——')
P.append('这几份也正是运行时 setter 使用的数据，所以表里写什么，游戏里就是什么。')
P.append('')
P.append('## 使用规则')
P.append('')
P.append('1. 先查表再动手，同一件东西只允许一个中文名。')
P.append('2. 以数据层为准：物品、怪物、技能、地点以玩家在背包与图鉴里看到的为准（镀根草，不是金根）。')
P.append('3. 专名风格：地名意译（柳木渡口）、NPC 音译（加里克）、技能按功能译（林业）。')
P.append('4. 不译：品牌（Freelance / Discord / iPhone / Android）、版本号、开发者入口、美术与动画 id。')
P.append('5. 冲突判定顺序：数据层玩家可见名 > 更新说明 > 内部注释。')
P.append(tbl('技能', d.get('skillWords') or d.get('skillNames',{}), 'SKILL_DEFS 的显示名，按英文对齐。'))
P.append(tbl('装备槽位', d.get('slotLabels',{})))
P.append(tbl('NPC', {v: d.get('npcDisplayNames',{}).get(k.lower(), v) for k,v in {'Mara':'Mara','Garrick':'Garrick','Herbert':'Herbert','Edwin':'Edwin','Pip':'Pip','Orin':'Orin','Nell':'Nell','Tobias':'Tobias','Fennick':'Fennick','Ambrose':'Ambrose'}.items()}))
places={}
for k,v in (z.get('zones') or {}).items(): places[k]=v
for k,v in (z.get('areas') or {}).items():
    if isinstance(v,dict) and v.get('name'): places[k]=v['name']
for k,v in (z.get('regions') or {}).items(): places[k]=v
P.append(tbl('区域与地点', places))
P.append(tbl('房间与建筑', d.get('lodgingRoomNames',{})))
P.append(tbl('家具类别', d.get('furnitureLines',{})))
P.append(tbl('墙纸与地板', d.get('lodgingLookNames',{})))
P.append(tbl('宠物', d.get('petNames',{})))
P.append(tbl('成就分类与难度', {**d.get('achCategories',{}), **d.get('achTiers',{})}))
P.append(tbl('武器类型', d.get('gearWeaponTypes',{})))
P.append(tbl('委托客户与档位', {**d.get('freelancerClients',{}), **d.get('freelancerTiers',{}), **d.get('freelancerSizes',{})}))
P.append(tbl('主题', d.get('themeNames',{})))
P.append(tbl('附魔', d.get('enchantNames',{})))
misc=d.get('miscTableNames',{})
combat={k:v for k,v in misc.items() if k in ('Accurate','Aggressive','Defensive','Rapid','Longrange','Common','Uncommon','Rare','Epic','Legendary','Faint','Vibrant','Radiant','Brilliant','Blinding','Stellar','Celestial','Primordial','Boss','Cave','Standard')}
P.append(tbl('战斗姿态、稀有度与共鸣档位', combat))
dns=d.get('defNames',{})
P.append('')
P.append('## 物品与配方名（%d 条）'%len(dns))
P.append('')
P.append('完整清单见 zh/datalabels.json 的 defNames。材质遵循同一译法：')
P.append('')
P.append('- 金属：青铜 / 铁 / 黑钢 / 霜铁；锭、钉子、铆钉、箭头')
P.append('- 皮革：柳皮 / 霜皮 / 雪毛 / 海豹皮 / 蝙蝠皮 / 洞螈皮 / 鸦羽 / 毛皮')
P.append('- 织物：微光丝 / 丝织 / 帆布')
P.append('')
P.append('## 维护')
P.append('')
P.append('- 改 zh/datalabels.json 或 zh/hardcoded.json 后，跑 python tools/gen_pack.py 与 python tools/gen_glossary.py 重新生成。')
io.open('docs/glossary.md','w',encoding='utf-8').write('\n'.join(P))
print('ok', len('\n'.join(P).splitlines()))