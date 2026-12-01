import json
from collections import Counter
de=json.load(open('build/i18n/de.json',encoding='utf-8'))
done=json.load(open('build/i18n/data_en.json',encoding='utf-8'))
todo=json.load(open('build/i18n/data_unresolved.json',encoding='utf-8'))
allk=[k for k in de if k.startswith('data.')]
tot=Counter(k.split('.')[1] for k in allk)
ok=Counter(k.split('.')[1] for k in done)
bad=Counter(k.split('.')[1] for k in todo)
for t,c in tot.most_common():
    print(f"{t:32s} total={c:4d} ok={ok.get(t,0):4d} bad={bad.get(t,0):4d}")
print()
print('sample unresolved:', todo[:8])
