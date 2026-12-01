import json
from collections import defaultdict
rows=json.load(open('build/en_snapshots.json',encoding='utf-8'))['rows']
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
keys=[k for k in de if k.startswith('data.')]

# 按 (table,id) 分组：field -> 德语
groups=defaultdict(dict)
keymeta={}
for k in keys:
    parts=k[len('data.'):].split('.')
    table,ident=parts[0],parts[1]
    field=parts[-1]
    groups[(table,ident)][field]=de[k]
    keymeta[k]=(table,ident,field)

# 按 def 归集快照
defs=defaultdict(list)
for path,en,cur,defid in rows:
    idx=id(path)  # 不能跨行聚合，用 defid/序列合并；改用逐行 + 组内匹配
for _ in [0]: pass

# 逐行：field+cur 命中的候选组，再要求 id==defid（若有）
by_field_val=defaultdict(list)
for (table,ident),fields in groups.items():
    for field,v in fields.items():
        by_field_val[(field,v)].append((table,ident))

result={}; unresolved=[]
de_vals=de
for path,en,cur,defid in rows:
    field=path.split('.')[-1]
    cands=by_field_val.get((field,cur),[])
    if defid:
        cands=[c for c in cands if c[1]==defid]
    if len(cands)==1:
        table,ident=cands[0]
        result[f'data.{table}.{ident}.{field}']=en
    else:
        unresolved.append((path,cur[:40],defid,len(cands)))
print('resolved',len(result),'unresolved',len(unresolved))
from collections import Counter
print(Counter(u[3] for u in unresolved))
print(unresolved[:6])
json.dump(result,open('build/i18n/data_en.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
