import json
rows=json.load(open('build/en_snapshots.json',encoding='utf-8'))['rows']
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
keys=[k for k in de if k.startswith('data.')]
by=( {})
for k in keys:
    v=de.get(k)
    if isinstance(v,str):
        by.setdefault((k.rsplit('.',1)[1], v), []).append(k)
out={}; amb=0; miss=0; missex=[]
for path,en,cur,defid in rows:
    field=path.split('.')[-1]
    cands=by.get((field,cur), [])
    if len(cands)==1:
        out[cands[0]]=en
    elif len(cands)==0:
        miss+=1
        if len(missex)<5: missex.append((path,cur[:50],en[:50]))
    else:
        amb+=1
print('matched',len(out),'amb',amb,'miss',miss)
print('miss sample',missex)
json.dump(out,open('build/i18n/data_en.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('sample',list(out.items())[:2])
