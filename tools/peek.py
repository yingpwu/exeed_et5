# -*- coding: utf-8 -*-
import gzip, json

d = json.loads(gzip.decompress(open(r'D:\16_ai\ET5\tools\pdf_index.json.gz', 'rb').read()))
kw = ['激光雷达', '保险丝', '节温器', '前保险杠']
for doc in d['docs']:
    pages = doc['pages']
    print('==', doc['label'], 'pages', len(pages))
    for idx in (0, 1, 300, 1200):
        if idx < len(pages):
            print(f'  p{idx+1} ::', pages[idx][:140].replace('\n', '|'))
    for k in kw:
        hit = [i + 1 for i, t in enumerate(pages) if k in t]
        print(f'  「{k}」命中 {len(hit)} 页，前 5：', hit[:5])
