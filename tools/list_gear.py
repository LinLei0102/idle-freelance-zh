import json
rows=dict(json.load(open('build/en_all.json',encoding='utf-8'))['rows'])
g=sorted((k.split('.')[2],v) for k,v in rows.items() if k.startswith('data.GEAR_DEFS.') and k.endswith('.name') and k.count('.')==3)
a=sorted((k.split('.')[2],v) for k,v in rows.items() if k.startswith('data.ABILITY_DEFS.') and k.endswith('.name') and k.count('.')==3)
print('GEAR',len(g))
print('; '.join(f'{i}={n}' for i,n in g))
print()
print('ABIL',len(a))
print('; '.join(f'{i}={n}' for i,n in a))
