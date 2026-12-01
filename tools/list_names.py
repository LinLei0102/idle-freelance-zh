import json
rows=dict(json.load(open('build/en_all.json',encoding='utf-8'))['rows'])
def dump(prefix, suffix='.name'):
    out=[]
    for k,v in rows.items():
        if k.startswith(prefix) and k.endswith(suffix):
            ident=k[len(prefix):-len(suffix)].strip('.')
            if '.' in ident: continue
            out.append((ident,v))
    out.sort()
    return out
items=dump('data.ITEM_DEFS.','.name')
mons=dump('data.MONSTER_DEFS.','.name')
print('ITEMS',len(items))
print('; '.join(f'{i}={n}' for i,n in items))
print()
print('MONSTERS',len(mons))
print('; '.join(f'{i}={n}' for i,n in mons))
