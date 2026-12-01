# -*- coding: utf-8 -*-
import json
p = 'zh/hardcoded.json'
h = json.load(open(p, encoding='utf-8'))
add = {
 'Well Rested': '休息充分',
 'Maximum hitpoints raised by 10%.': '最大生命 +10%。',
}
n = 0
for k, v in add.items():
    if k not in h: h[k] = v; n += 1
json.dump(h, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added', n, 'total', len(h))
