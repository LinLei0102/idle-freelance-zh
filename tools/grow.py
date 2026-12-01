import re
s=open('orig/js/freelance.js',encoding='utf-8',errors='replace').read()
for t in ['ITEM_DEFS','QUEST_DEFS','GEAR_DEFS','MONSTER_DEFS']:
    print('=====',t)
    for pat in [r'Object\.assign\(\s*'+t, t+r'\s*\[', t+r'\.push', t+r'\s*=']:
        print('  ',pat, len(re.findall(pat,s)))
    for m in list(re.finditer(r'Object\.assign\(\s*'+t+r'|'+t+r'\s*\[[^\]]{0,20}\]\s*=', s))[:4]:
        a=m.start(); print('   ctx:', s[max(0,a-80):a+120].replace(chr(10),' '))
