# -*- coding: utf-8 -*-
import json, re, sys
en=dict(json.load(open('build/en_all.json',encoding='utf-8'))['rows'])
en.update(json.load(open('build/i18n/en.json',encoding='utf-8')))
zh=json.load(open('build/zh_data.json',encoding='utf-8'))
import glob
for f in sorted(glob.glob('zh/ui*.json')):
    zh.update(json.load(open(f,encoding='utf-8')))
PH=re.compile(r'\{([A-Za-z_][A-Za-z0-9_]*)\}')
bad_ph=[]; bad_nl=[]; unknown=[]
import sys
sys.path.insert(0,'tools')
from en_lookup import get as lookup
for k,v in zh.items():
    if not isinstance(v,str): continue
    e=en.get(k)
    if e is None: e=lookup(k) or None
    if e is None:
        unknown.append(k); continue
    if isinstance(e,dict): e=e.get('other','')
    a=sorted(PH.findall(e)); b=sorted(PH.findall(v))
    if a!=b: bad_ph.append((k,a,b))
    if e.count(chr(10))!=v.count(chr(10)): bad_nl.append((k,e.count(chr(10)),v.count(chr(10))))
print('checked',len(zh),'unknown(in en_all)',len(unknown),'placeholder mismatch',len(bad_ph),'newline mismatch',len(bad_nl))
for x in bad_ph[:5]: print(' PH',x)
for x in bad_nl[:5]: print(' NL',x)
