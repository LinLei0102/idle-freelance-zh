import json
rows=json.load(open('build/en_snapshots.json',encoding='utf-8'))['rows']
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
keys=[k for k in de if k.startswith('data.')]
print('rows',len(rows),'keys',len(keys))
# apply() 迭代顺序 == de 表插入顺序 == de.json 顺序
bad=[i for i,(r,k) in enumerate(zip(rows,keys)) if r[0].split('.')[-1]!=k.rsplit('.',1)[1]]
print('field mismatch at', len(bad), bad[:5])
# 值校验：当前值应等于 de[key]
mism=[i for i,(r,k) in enumerate(zip(rows,keys)) if r[2]!=de[k]]
print('value mismatch at', len(mism), mism[:5])
out={k:r[1] for r,k in zip(rows,keys) if isinstance(r[1],str)}
json.dump(out,open('build/i18n/data_en.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('written',len(out))
for k in ['data.ITEM_DEFS.gold.name','data.MONSTER_DEFS.rat.name','data.GEAR_DEFS.weapon_root_ripper.name']:
    print(k,'->',out.get(k))
