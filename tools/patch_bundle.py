# -*- coding: utf-8 -*-
"""把 bundle 里的 ITCH_PAGE_URL 置空，避免切换语言时跳出到 itch.io。
幂等：已置空则跳过。"""
import io, sys
P = 'game/js/freelance.js'
OLD = 'ITCH_PAGE_URL:"https://sezl.itch.io/idle-freelance"'
NEW = 'ITCH_PAGE_URL:""'
s = io.open(P, encoding='utf-8', errors='surrogateescape').read()
if OLD in s:
    s = s.replace(OLD, NEW)
    io.open(P, 'w', encoding='utf-8', errors='surrogateescape').write(s)
    print('patched bundle: ITCH_PAGE_URL -> ""')
elif NEW in s:
    print('already patched')
else:
    print('pattern not found (bundle changed?)')
    sys.exit(1)
