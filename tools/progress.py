import json
from collections import Counter
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
data_keys=[k for k in de if k.startswith('data.')]
zh=json.load(open('build/zh_data.json',encoding='utf-8'))
ui=json.load(open('zh/ui.json',encoding='utf-8'))
covered=set(zh)
rem=[k for k in data_keys if k not in covered]
print('de data keys', len(data_keys))
print('covered', len([k for k in data_keys if k in covered]))
print('remaining data', len(rem))
c=Counter(k.split('.')[1] for k in rem)
print(c.most_common(12))
f=Counter(k.rsplit('.',1)[1] for k in rem)
print('by field', f.most_common(8))
print('ui keys', len(ui), 'of', len([k for k in de if not k.startswith('data.')]))
