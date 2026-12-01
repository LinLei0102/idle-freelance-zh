import json
snap=json.load(open('build/en_snapshots.json',encoding='utf-8'))['rows']
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
keys=[k for k in de if k.startswith('data.')]

by_val={}
for k in keys:
    v=de.get(k)
    if isinstance(v,str):
        by_val.setdefault((k.rsplit('.',1)[1], v), []).append(k)

def walk(root, path):
    g=root
    for s in path.split('.'):
        if g is None: return None
        if isinstance(g,list):
            if s.startswith('@'):
                g=next((x for x in g if isinstance(x,dict) and str(x.get('id'))==s[1:]), None)
            elif s.isdigit():
                g=g[int(s)] if int(s)<len(g) else None
            else: return None
        elif isinstance(g,dict):
            g=g.get(s)
        else: return None
    return g

out={}; amb=[]; miss=[]
for row in snap:
    path, en, defid = row[0], row[1], row[2] if len(row)>2 else ''
    # snapshots 行结构是 [path, english, defId]? 实际是 [p, v, id]
    cur=None
    try: cur=walk(None, path)
    except Exception: cur=None
    field=path.split('.')[-1]
    # 当前值由 apply 后快照保存，englishText 里存的是英文；当前值需从 def 读，这里由调用方补
    out.setdefault(path, []).append(en)
print('rows', len(snap))
print('sample rows', snap[:3])
