# -*- coding: utf-8 -*-
import json
p = 'zh/hardcoded.json'
h = json.load(open(p, encoding='utf-8'))
add = {
 'Click to take it, or drag it to your bag.': '点击取走，或拖进背包。',
 'Tap to take it into your bag.': '点一下收进背包。',
 'Tatty': '破旧', 'Worn': '磨损', 'Plain': '朴素', 'Fine': '精致',
 'Fancy': '华丽', 'Grand': '华贵', 'Drab': '寒酸', 'Cosy': '舒适',
}
n = 0
for k, v in add.items():
    if k not in h: h[k] = v; n += 1
json.dump(h, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added', n, 'total', len(h))
