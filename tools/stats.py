import json
from collections import Counter
en=json.load(open('build/i18n/en.json',encoding='utf-8'))
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
data_keys=[k for k in de if k.startswith('data.')]
print('data.* keys in de:',len(data_keys))
tabs=Counter(k.split('.')[1] for k in data_keys)
print('tables:',tabs.most_common(12))
print('sample:',data_keys[:5])
print('en data keys:',len([k for k in en if k.startswith('data.')]))
# placeholder inventory
import re
ph=Counter()
for v in en.values():
    if isinstance(v,str):
        for m in re.findall(r'\{([A-Za-z_][A-Za-z0-9_]*)\}',v): ph[m]+=1
print('top placeholders:',ph.most_common(15))
# key prefixes count
pref=Counter(k.split('.')[0] for k in en)
print('prefix count:',len(pref))
# plurals
print('plural objs en:',sum(1 for v in en.values() if isinstance(v,dict)))
print('avg chars en:', sum(len(v) for v in en.values() if isinstance(v,str))//max(1,len(en)))
