#!/usr/bin/env python3
"""data.json + figs/*.svg + KaTeX -> ../類題カード.html (1ファイル完結)"""
import base64, json, re
from pathlib import Path

B = Path(__file__).parent
K = B / 'node_modules/katex/dist'

css = (K / 'katex.min.css').read_text()
# フォントは woff2 のみ base64 で埋め込む
def font(m):
    name = m.group(1)
    data = base64.b64encode((K / 'fonts' / f'{name}.woff2').read_bytes()).decode()
    return f'src:url(data:font/woff2;base64,{data}) format("woff2")'
css = re.sub(r'src:url\(fonts/([\w-]+)\.woff2\) format\("woff2"\)(?:,url\([^)]*\) format\("[^"]*"\))*', font, css)
assert 'fonts/' not in css
js = (K / 'katex.min.js').read_text()

books = json.loads((B / 'data.json').read_text())
# 和文の行内改行(LaTeX では空白にならない)を除く
cjk = r'[　-ヿ一-鿿＀-￯]'
for b in books:
    for p in b['problems']:
        for k in ('q', 'a', 'title'):
            s = p[k]
            s = re.sub(rf'(?<={cjk})\n(?={cjk})', '', s)
            s = re.sub(r'^(\s|<br class="par">)+|(\s|<br class="par">|<br>)+$', '', s)
            # 行頭の \hspace* は、その行全体のぶら下げ字下げにする
            seg = r'(?:[^<]|<(?!/?div|br\b))*?'
            prev = None
            while prev != s:
                prev = s
                s = re.sub(r'(^|<br>|<br class="par">|<div[^>]*>|</div>)(\s*)<span class="hsi" style="width:([^"]+)"></span>(' + seg + r')(<br>|(?=<br class="par">)|(?=<div)|(?=</div>)|$)',
                           lambda m: f'{m.group(1)}{m.group(2)}<div class="ind" style="padding-left:{m.group(3)}">{m.group(4)}</div>', s)
            s = s.replace('<span class="hsi"', '<span class="hs"')
            # 解答の (1)(2) で始まる行は，番号の後ろに続きの行をそろえる
            if k == 'a':
                s = re.sub(r'(^|<br>|<br class="par">|</div>)(\s*)\((\d+)\) (' + seg + r')(<br>|(?=<br class="par">)|(?=<div)|(?=</div>)|$)',
                           lambda m: f'{m.group(1)}{m.group(2)}<div class="sub"><span class="sl">({m.group(3)})</span>{m.group(4)}</div>', s)
            # 確認・STEP のボタンを1行にまとめ，本文はその下から始める
            p[k] = s
        # 方針を解答から取り出して，別のボタンで見せる
        m = re.search(r'<div class="housin-src">(.*?)</div>\s*', p['a'], flags=re.S)
        p['h'] = m.group(1) if m else ''
        if m: p['a'] = p['a'][:m.start()] + p['a'][m.end():]
        # 残りの地の文の行も1行ずつ div にする（補足枠や行間の調整のため．方針を取り出した後，STEP 枠の外だけ）
        s = p['a']; keep = []
        s = re.sub(r'<div class="stepbox">.*?</div></div>', lambda m: keep.append(m.group(0)) or f'@@KEEP{len(keep)-1}@@', s, flags=re.S)
        s = re.sub(r'(^|<br>|<br class="par">|</div>)(\s*)(?!<div|<br|<img|\s|@@KEEP)((?:[^<\s]|<(?!/?div|br\b|img))' + seg + r')(<br>|(?=<br class="par">)|(?=<div)|(?=</div>)|(?=@@KEEP)|$)',
                   lambda m: f'{m.group(1)}{m.group(2)}<div class="ln">{m.group(3)}</div>', s)
        p['a'] = re.sub(r'@@KEEP(\d+)@@', lambda m: keep[int(m.group(1))], s)

figs = {}
for f in sorted((B / 'figs').glob('*.svg')):
    svg = f.read_text()
    svg = re.sub(r'(\d+\.\d\d)\d+', r'\1', svg)   # 座標の小数を2桁に丸めて軽くする
    w = float(re.search(r'width="([\d.]+)', svg).group(1))
    figs[f.stem] = {'w': w, 'src': 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()}

html = (B / 'app.html').read_text()
for key, val in [('/*KATEX_CSS*/', css), ('/*KATEX_JS*/', js),
                 ('/*DATA*/', json.dumps(books, ensure_ascii=False).replace('</', '<\\/')),
                 ('/*FIGS*/', json.dumps(figs))]:
    html = html.replace(key, val, 1)
out = B.parent / 'index.html'
out.write_text(html)
print(out, f'{len(html.encode())/1e6:.2f} MB')
