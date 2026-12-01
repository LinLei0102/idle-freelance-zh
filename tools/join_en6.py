import json
rows=json.load(open('build/en_snapshots.json',encoding='utf-8'))['rows']
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
keys=set(k for k in de if k.startswith('data.'))
out={}; extra=[]; miss=set(keys)
for table,ident,path,en in rows:
    k=f'data.{table}.{ident}.{path}'
    if k in keys:
        out[k]=en
        miss.discard(k)
    else:
        extra.append(k)
print('matched',len(out),'of',len(keys),'unmatched keys',len(miss),'extra',len(extra))
print('miss sample',list(miss)[:5])
print('extra sample',extra[:5])
json.dump(out,open('build/i18n/data_en.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for k in ['data.ITEM_DEFS.gold.name','data.MONSTER_DEFS.rat.name','data.GEAR_DEFS.weapon_root_ripper.name','data.QUEST_DEFS.fennick-quarry.title']:
    print(k,'->',out.get(k))
