import json, sys
rows=dict(json.load(open('build/en_all.json',encoding='utf-8'))['rows'])
zh=json.load(open('build/zh_data.json',encoding='utf-8'))
table=sys.argv[1]; field=sys.argv[2]; off=int(sys.argv[3]); lim=int(sys.argv[4])
items=sorted((k.split('.')[2],k) for k in rows if k.startswith('data.%s.'%table) and k.endswith('.'+field) and k.count('.')==3)
todo=[(i,k) for i,k in items if k not in zh]
print('remaining', len(todo), 'batch', off, '-', off+lim)
for i,k in todo[off:off+lim]:
    print(i+'|'+rows[k].replace(chr(10),' / '))
