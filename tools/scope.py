import json
from collections import Counter, defaultdict
rows=json.load(open('build/en_all.json',encoding='utf-8'))['rows']
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
data_keys=[k for k in de if k.startswith('data.')]
by=defaultdict(list)
for k,v in rows: 
    parts=k.split('.')
    by[parts[1]].append((k,v))
print('tables',len(by))
for t in ['ITEM_DEFS','MONSTER_DEFS','GEAR_DEFS','ABILITY_DEFS','ACHIEVEMENT_DEFS','ZONE_DEFS','QUEST_DEFS']:
    f=Counter(k.split('.')[-1] for k,v in by.get(t,[]))
    print(t, 'strings',len(by.get(t,[])), dict(f.most_common(6)))
# 名字类
names={k:v for k,v in rows if k.endswith('.name') or k.endswith('.title')}
print('name/title strings', len(names))
print('ITEM names', sum(1 for k in names if k.startswith('data.ITEM_DEFS')))
print('ITEM desc', sum(1 for k,v in rows if k.startswith('data.ITEM_DEFS') and k.endswith('.description')))
print('MON names', sum(1 for k in names if k.startswith('data.MONSTER_DEFS')))
print('GEAR names', sum(1 for k in names if k.startswith('data.GEAR_DEFS')))
