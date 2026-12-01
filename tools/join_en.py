import json, re
snap=json.load(open('build/en_snapshots.json',encoding='utf-8'))['rows']
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
keys=[k for k in de if k.startswith('data.')]
suffix_index={}
for k in keys:
    rest=k[len('data.'):]
    table,_,path=rest.partition('.')
    suffix_index.setdefault(path, []).append(k)
out={}; amb=[]; miss=[]
for path,en,defid in snap:
    path=path.lstrip('@')
    if path in suffix_index:
        ks=suffix_index[path]
        if len(ks)==1: out[ks[0]]=en
        else: amb.append((path,ks))
    else:
        # try prefix wildcard: maybe path contains @ for arrays
        cand=[k for p,kl in suffix_index.items() if p.replace('@','')==path.replace('@','') for k in kl]
        if len(cand)==1: out[cand[0]]=en
        else: miss.append((path,en[:40]))
print('joined',len(out),'of',len(keys),'ambiguous',len(amb),'miss',len(miss))
print('amb sample',amb[:3])
print('miss sample',miss[:5])
json.dump(out,open('build/i18n/data_en.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
