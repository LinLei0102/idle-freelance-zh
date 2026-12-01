# -*- coding: utf-8 -*-
import json, importlib.util, glob, re

def loadmod(path):
    spec=importlib.util.spec_from_file_location('m',path)
    m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

ITEMS={}
for f in ['zh/items_a.py','zh/items_b.py','zh/items_c.py']:
    ITEMS.update(loadmod(f).ITEMS)
ITEMS['stockadeScroll']='寨门传送卷轴'
MONS=loadmod('zh/monsters.py').MONSTERS
GEAR={}
for f in ['zh/gear_a.py','zh/gear_b.py']:
    GEAR.update(loadmod(f).GEAR)
ABIL=loadmod('zh/abilities.py').ABIL
QUEST={}
for f in sorted(glob.glob('zh/quest_*.py')):
    QUEST.update(loadmod(f).Q)

MISC={}
for f in sorted(glob.glob('zh/misc_*.py')):
    MISC.update(loadmod(f).M)

ACH={}
for f in sorted(glob.glob('zh/ach_*.py')):
    ACH.update(loadmod(f).ACH)

DESC={}
for f in sorted(glob.glob('zh/*desc*.py')):
    DESC.update(loadmod(f).DESC)

TYPES={'Stew':'炖菜','Furniture':'家具','Materials':'材料','Fish':'鱼类','Meat':'肉类','Potion':'药水','Consumable':'消耗品','Psalm':'圣咏','Reagent':'试剂','Ammunition':'弹药','Pattern':'图纸','Container':'容器','Gem':'宝石','Smithing Products':'锻造品','Tool':'工具','Relic':'遗物','Mote':'光尘','Ore':'矿石','Fletching Products':'制箭材料','Quest Item':'任务物品','Trophy':'战利品','Bars':'金属锭','Test Loot':'测试掉落','Seed':'种子','Jewellery':'首饰','Keepsake':'纪念品','Writ':'文书','Scroll':'卷轴','Currency':'货币','Treat':'零食','Herb':'草药','Mushroom':'蘑菇','Bait':'鱼饵','Letter':'信件'}

FISH={'RiverFish':'河鱼','PitTench':'坑塘丁鲷','Reekjaw':'臭颚鱼','Squid':'鱿鱼','ThornbackRay':'刺背鳐','MarshEel':'沼泽鳗'}
ING={'Meadowcap':'草地菇','Redberries':'红莓','Stonemoss':'石苔','Sunwort':'日阳草'}
ING['Redberry']='红莓'
ADJ={'rich, oily':'油润丰腴的炖菜','dark, earthy':'深色带土味的炖菜','clear, mineral':'清亮带矿味的炖菜','thin, honest':'清淡实在的炖菜','sweet, milky':'清甜乳白的炖菜','inky, briny':'墨黑带咸的炖菜'}

STEW={}
for fid,fish in FISH.items():
    STEW['stew'+fid]=fish+'炖菜'
    for i1 in ING:
        for i2 in ING:
            base=fish+'炖菜'
            tail=('配双份'+ING[i1]) if i1==i2 else ('配'+ING[i1]+'与'+ING[i2])
            STEW['stew'+fid+i1+i2]=base+tail
            STEW['stew'+fid+i1+i2+'Rich']='浓香'+base+tail
for n in range(1,6):
    STEW['quartzWayfarerAmulet%d'%n]='石英旅者护符（%d）'%n
STEW['quartzWayfarerAmulet']='石英旅者护符'

def stew_desc(en):
    """从英文句式生成炖菜描述，避免手写 198 条"""
    m=re.match(r'^(?:A|An) (.+?) stew', en)
    if not m: return None
    adj=ADJ.get(m.group(1))
    if not adj: return None
    if 'Just fish and water' in en: return adj+'。只有鱼和水。'
    heavy=re.search(r'Heavy on the (\w+)', en)
    if heavy:
        ing=ING.get(heavy.group(1))
        return adj+'。多加'+ing+'。' if ing else None
    if 'flecked with herbs' in en: return adj+'，撒着香草。'
    if 'strong with herbs' in en: return adj+'，香草味浓。'
    return None

ALL={}; ALL.update(STEW); ALL.update(ITEMS); ALL.update(GEAR)
rows=dict(json.load(open('build/en_all.json',encoding='utf-8'))['rows'])

out={}; missing=[]; gen=0
for k,v in rows.items():
    if k in MISC:
        out[k]=MISC[k]
        continue
    if k.startswith('data.QUEST_DEFS.'):
        qs=k[len('data.QUEST_DEFS.'):]
        if qs in QUEST: out[k]=QUEST[qs]
        continue
    p=k.split('.')
    if len(p)!=4: continue
    table,ident,field=p[1],p[2],p[3]
    if table=='ACHIEVEMENT_DEFS' and ident in ACH:
        nm,de_=ACH[ident]
        if field=='name': out[k]=nm
        elif field=='description': out[k]=de_
        continue
    if field=='name':
        m={'ITEM_DEFS':ALL,'GEAR_DEFS':GEAR,'MONSTER_DEFS':MONS,'ABILITY_DEFS':ABIL}.get(table)
        if m is None: continue
        zh=m.get(ident)
        if zh: out[k]=zh
        else: missing.append(k)
    elif field=='description':
        zh=DESC.get(ident)
        if zh: out[k]=zh
        elif table=='ITEM_DEFS':
            g=stew_desc(v)
            if g: out[k]=g; gen+=1
    elif table=='QUEST_DEFS' and k[len('data.QUEST_DEFS.'):] in QUEST:
        out[k]=QUEST[k[len('data.QUEST_DEFS.'):]]
    elif table=='ITEM_DEFS' and field=='type':
        zh=TYPES.get(v)
        if zh: out[k]=zh
# 任务键里有 @ 路径，不在 en_all 里：直接按 de 的键集合补齐
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
for k in de:
    if k.startswith('data.QUEST_DEFS.') and k not in out:
        qs=k[len('data.QUEST_DEFS.'):]
        if qs in QUEST: out[k]=QUEST[qs]
print('entries',len(out),'rule-generated stew desc',gen,'missing names',len(missing))
json.dump(out,open('build/zh_data.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
