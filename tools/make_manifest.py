import json, csv, os
en = json.load(open('build/i18n/en.json', encoding='utf-8'))
de = json.load(open('build/i18n/de.json', encoding='utf-8'))
data_keys = [k for k in de if k.startswith('data.')]
rows = []
for k, v in en.items():
    assert isinstance(v, str) or isinstance(v, dict)
    src = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    rows.append([k, src, '', 'ui', 'one|other' if isinstance(v, dict) else ''])
for k in data_keys:
    rows.append([k, '', '', 'data', ''])
os.makedirs('build', exist_ok=True)
with open('build/manifest.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['key', 'english', 'zh', 'layer', 'plural'])
    w.writerows(rows)
print('manifest rows', len(rows), 'ui', len(en), 'data', len(data_keys))
