# -*- coding: utf-8 -*-
import json
rows=dict(json.load(open('build/en_all.json',encoding='utf-8'))['rows'])
norm={}
for k,v in rows.items():
    norm[k.replace('@','')]=v
def get(k):
    return rows.get(k) or norm.get(k.replace('@','')) or ''
