import json
from collections import Counter
rows=dict(json.load(open('build/en_all.json',encoding='utf-8'))['rows'])
types=Counter()
for k,v in rows.items():
    if k.startswith('data.ITEM_DEFS.') and k.endswith('.type') and k.count('.')==3:
        types[v]+=1
print(len(types))
for t,c in types.most_common(): print(c,repr(t))
