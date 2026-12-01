# -*- coding: utf-8 -*-
import json
p = 'zh/hardcoded.json'
h = json.load(open(p, encoding='utf-8'))
add = {
 'Enclosed': '箱内',
 'Take All': '全部取出',
 'Enclosed in the letter': '信里附带的',
 'Rewards': '奖励',
 'Click a piece to take it, or drag it to your bag.': '点击一件取走，或拖进背包。',
 'Tap a piece to take it into your bag.': '点一下即可收进背包。',
 'You have taken everything that was in it.': '里面已经空了。',
 ', taken out of the letter': '，已从信中取出',
}
n = 0
for k, v in add.items():
    if k not in h: h[k] = v; n += 1
json.dump(h, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added', n, 'total', len(h))
