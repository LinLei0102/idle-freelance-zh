import json, re
s = open('orig/js/freelance.js', encoding='utf-8', errors='replace').read()
start = s.find('(function(L){"use strict";var p=L.FreelanceStrings=L.FreelanceStrings||{}')
print("def start", start)

def scan_balanced(s, i):
    # i points at the opening delimiter
    depth = 0
    n = len(s)
    stack = []
    while i < n:
        ch = s[i]
        if ch in '"\'':
            q = ch
            i += 1
            while i < n:
                if s[i] == '\\':
                    i += 2
                    continue
                if s[i] == q:
                    break
                i += 1
            i += 1
            continue
        if ch == '`':
            i += 1
            while i < n:
                if s[i] == '\\':
                    i += 2
                    continue
                if s[i] == '`':
                    break
                if s[i] == '$' and i+1 < n and s[i+1] == '{':
                    i = scan_balanced(s, i+1)
                    continue
                i += 1
            i += 1
            continue
        if ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth -= 1
            if depth == 0:
                return i+1
        i += 1
    raise RuntimeError('unbalanced')

# find last add call and the end of the whole chain
lastadd = s.rfind('window.FreelanceStrings.add(')
print("last add", lastadd)
end = scan_balanced(s, lastadd + len('window.FreelanceStrings') - 1) if False else None
# the call opens at the '(' after 'add'
p = lastadd + len('window.FreelanceStrings.add')
print("char at p", repr(s[p]))
end = scan_balanced(s, p)
print("end", end, "tail:", repr(s[end:end+60]))
code = s[start:end]
# drop trailing comma if any
code = code.rstrip().rstrip(',')
open('build/i18n_region.js','w',encoding='utf-8').write(code)
print("region chars", len(code))
