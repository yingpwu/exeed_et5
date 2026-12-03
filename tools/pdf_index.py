# -*- coding: utf-8 -*-
"""把 PDF/ 下的原厂手册逐页抽文本 -> 压缩索引 -> 前端检索用的 assets/pdfindex.js

用法：python tools/pdf_index.py
产物：
  tools/pdf_index.json.gz     便于离线复查
  assets/pdfindex.js          window.__PDF_B64="<gzip+base64>"

两种抽取器：
  pypdf       —— 维修手册（正文中文正常，速度快）
  pdfplumber  —— 电路图手册（pypdf 无法还原其子集字体，pdfminer 可正确解码）
"""
import base64, gzip, json, os, re, time
from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF_DIR = os.path.join(ROOT, 'PDF')

# (文件名, key, 标签, 日期, 抽取器)
FILES = [
    ('星途ET5电路图手册-V02-20251231.pdf', 'wiring', '电路图手册 V02', '2025/12/31', 'pdfplumber'),
    ('星途ET5维修手册-V01-20260212.pdf', 'repair', '维修手册 V01', '2026/02/12', 'pypdf'),
]


def dedouble_line(line):
    """维修手册的粗体标题被抽成双重字符（目目录录 / DDTTCC代代码码）。
    按行统计“相邻同字符”比例，比例异常的行整行折叠。"""
    letters = [c for c in line if c.isalpha()]
    if len(letters) < 4:
        return line
    dup = sum(1 for i in range(1, len(letters)) if letters[i] == letters[i - 1])
    if dup / len(letters) < 0.35:
        return line
    out, i = [], 0
    while i < len(line):
        if i + 1 < len(line) and line[i] == line[i + 1] and line[i].isalpha():
            out.append(line[i])
            i += 2
        else:
            out.append(line[i])
            i += 1
    return ''.join(out)


def clean(t):
    t = t.replace('\u3000', ' ').replace('\xa0', ' ')
    t = re.sub(r'[ \t]{2,}', ' ', t)
    lines = [dedouble_line(ln.strip()) for ln in t.split('\n')]
    out, blank = [], 0
    for ln in lines:
        if not ln:
            blank += 1
            if blank > 1:
                continue
        else:
            blank = 0
        out.append(ln)
    return '\n'.join(out).strip()


def extract(path, engine):
    if engine == 'pdfplumber':
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            return [(p.extract_text() or '') for p in pdf.pages]
    reader = PdfReader(path)
    pages = []
    for p in reader.pages:
        try:
            pages.append(p.extract_text() or '')
        except Exception:
            pages.append('')
    return pages


def main():
    docs = []
    for fn, key, label, date, engine in FILES:
        t0 = time.time()
        raw = extract(os.path.join(PDF_DIR, fn), engine)
        pages = [clean(t) for t in raw]
        docs.append({'key': key, 'label': label, 'file': fn, 'date': date, 'pages': pages})
        print(f'{fn} [{engine}]: {len(pages)} 页，用时 {time.time()-t0:.0f}s', flush=True)

    payload = json.dumps({'docs': docs}, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    gz = gzip.compress(payload, 9)
    b64 = base64.b64encode(gz).decode()

    with open(os.path.join(ROOT, 'tools', 'pdf_index.json.gz'), 'wb') as f:
        f.write(gz)
    with open(os.path.join(ROOT, 'assets', 'pdfindex.js'), 'w', encoding='ascii') as f:
        f.write('window.__PDF_B64="%s";\n' % b64)
    print(f'原始 {len(payload)/1048576:.2f} MB -> gzip {len(gz)/1048576:.2f} MB -> base64 {len(b64)/1048576:.2f} MB')


if __name__ == '__main__':
    main()
