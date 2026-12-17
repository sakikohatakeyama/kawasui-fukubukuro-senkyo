# 商品ページ item.html を作る（幅1000px・高さ1500px以内のブロックを縦に並べる。ブロック画像として書き出す前提）
# 福袋の中身・価格・ひとことは index.html から読む
# 使い方: python3 tools/build_item.py   （kawasui-fukubukuro-senkyo フォルダで実行）
import re, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(R, 'index.html'), encoding='utf-8').read()

def bag(k):
    a = src.index(f'<section class="bag" id="bag-{k}">')
    t = src[a:src.index('</section>', a)]
    g = lambda p: re.search(p, t, re.S).group(1).strip()
    return dict(
        k=k.upper(),
        ttl=g(r'<h2 class="bag__ttl">(.*?)</h2>'),
        catch=re.sub(r'<span class="uline">(.*?)</span>', r'<em>\1</em>', g(r'<p class="bag__catch">(.*?)</p>')),
        items=g(r'<p class="inbox__l">福袋の中身</p>\s*<ul>(.*?)</ul>'),
        extra=g(r'<p class="inbox__l">福袋の中身</p>\s*<ul>.*?</ul>\s*</div>(.*?)<div class="price">'),
        was=g(r'<p class="price__was">約<b>(.*?)</b>'),
        now=g(r'<p class="price__now">.*?<b>(.*?)</b>'),
        note=re.search(r'<p class="price__tax">(.*?)</p>', t, re.S).group(1).strip(),
        by=g(r'<p class="voice__by">(.*?)</p>'),
        q=g(r'<q>(.*?)</q>'),
        voice=g(r'</q>(.*?)</div>'),
    )

bags = [bag(k) for k in 'abcde']
role = {'A': '楽天市場店長 雑賀', 'B': '営業担当 山本', 'C': '受注担当 江川', 'D': '出荷担当 小林', 'E': '社長'}
flat = lambda s: re.sub(r'<[^>]+>', '', s)
count = lambda items: len(re.findall(r'<li', items))
note_small = lambda s: re.sub(r'(※[^<]*)', r'<span class="nt">\1</span>', s)

blocks = []
def blk(cls, body, head='', card='card'):
    inner = f'<div class="{card}">\n{body}\n</div>' if card else body
    blocks.append(f'<section class="blk {cls}" id="b{len(blocks)+1:02d}">\n{head}{inner}\n</section>')

# 1 FV（ユーザー作 総選挙福袋.psd の素材を 1000×1500 に組み直し）
blk('fv2', '''<img class="fv2__photo" src="images/fv2027/photo.jpg" alt="" width="1086" height="1184">
<img class="fv2__logo" src="images/fv2027/logo.png" alt="うなぎ屋かわすい" width="178" height="195">
<h1 class="fv2__ttl">新春福袋</h1>
<p class="fv2__sub"><span>5種！</span><span>総選挙！</span></p>
<p class="fv2__lead">かわすいスタッフ<b>5</b>名が本気で選んだ</p>
<img class="fv2__don fv2__don--r" src="images/fv2027/don2.png" alt="" width="481" height="371">
<img class="fv2__don fv2__don--l" src="images/fv2027/don1.png" alt="うな丼" width="490" height="364">
<div class="fv2__kuji"><img src="images/fv2027/kuji.png" alt="かわすい福鰻くじ" width="303" height="214"><p>くじ付き</p></div>
<p class="fv2__term"><span>販売期間</span>2026.12.24（木）0:00 〜 2027.1.18（月）13:59</p>''', card='')

# 2 開運くじ
blk('kuji', '''<p class="kuji__t"><em>さらに！</em>どの福袋を選んでも<br><em>開運「福鰻くじ」</em>が<br>付いてきます！</p>
<img class="kuji__band" src="images/fv-kuji-band.png" alt="福袋購入のお客様先着2027名様に　かわすい福鰻くじ付　一等5000円OFFクーポン当たるチャンス！" width="1467" height="376">
<img class="kuji__img" src="images/unakuji-2027.jpg" alt="かわすい福鰻くじ" width="1280" height="720">
<p class="kuji__n">※くじは先着2027名様、無くなり次第終了となります。</p>''')

# 3 5種類から選ぶ
pick = '\n'.join(f'''<li><span class="pk__l">{b["k"]}</span><img src="images/staff/{b["k"].lower()}-face.jpg" alt="" width="400" height="400"><div class="pk__t"><small>{role[b["k"]]}</small><b>{flat(b["ttl"])}</b><p class="pk__p"><s>約{b["was"]}円相当が</s><b>{b["now"]}<i>円</i></b></p></div></li>''' for b in bags)
blk('pick', f'''<ul class="pk">
{pick}
</ul>''', head='<h2 class="h2"><small>5 FUKUBUKURO</small>5種類からお選びください</h2>\n', card='')

# 4 総選挙
blk('senkyo', '''<p class="senkyo__lb">ただいま開催中</p>
<p class="senkyo__ttl">幸せ福袋 総選挙</p>
<p class="senkyo__t">いちばん選ばれた福袋がNo.1に！<br>No.1福袋の購入者から<br><b>抽選5名様</b>に</p>
<p class="senkyo__off"><b>5,000</b><span><i>円</i><i>OFF</i></span></p>
<p class="senkyo__cp">クーポンプレゼント</p>''', card='card card--dark')

SQ = os.environ.get('SQ') == '1'   # 写真なし・正方形
COMPACT = os.environ.get('COMPACT', '1') == '1'   # 12/17〜 1枚版が本番
def pcnote(n):
    t = re.sub(r'^\s*税込\s*(<br>)?\s*', '', n).strip()
    return f'<p class="pc__note">{t}</p>' if t else ''
SPLIT = set(os.environ.get('SPLIT', '').upper())   # コンパクト版でひとことを別ブロックにする福袋
if not COMPACT:
    # 各福袋（1：見出し＋写真　2：セット内容＋価格　3：食べ方（あれば）＋ひとこと）
    for b in bags:
        k = b['k']; lk = k.lower()
        blk(f'bag1 bag-{lk}', head=f'''<div class="bag__hd"><span class="bag__l">{k}</span><div><p class="bag__by">{role[k]}が選んだ</p><h2 class="bag__ttl">{b["ttl"]}</h2></div></div>\n''', body=f'''<p class="bag__catch">{b["catch"]}</p>
    <div class="bag__img"><img src="images/staff/{lk}-box-1216.jpg" alt="{flat(b["ttl"])}の中身" width="1000" height="1000"><img class="kb" src="images/kaiun-kuji.png" alt="開運くじ付" width="372" height="310"></div>''')
        blk(f'bag2 bag-{lk}', head=f'<p class="bag__mini"><span>{k}</span>{flat(b["ttl"])}</p>\n', body=f'''<div class="inbox">
    <p class="inbox__l">セット内容<span>{count(b["items"])}品</span></p>
    <ul>{b["items"]}</ul>
    </div>
    <div class="price">
    <p class="price__was">約<b>{b["was"]}</b>円相当が</p>
    <p class="price__now"><i>特別<br>価格</i><b>{b["now"]}</b><small>円</small></p>
    <p class="price__tax">{b["note"]}</p>
    </div>''')
        if b['extra']:
            blk(f'bag3 bag-{lk} is-extra', head=f'<p class="bag__mini"><span>{k}</span>{flat(b["ttl"])}</p>\n', body=note_small(b['extra']))
        blk(f'bag3 bag-{lk}', head=f'<p class="bag__mini"><span>{k}</span>{flat(b["ttl"])}</p>\n', body=f'''<div class="voice">
    <img src="images/staff/{lk}-face.jpg" alt="" width="400" height="400">
    <p class="voice__by">{b["by"]}</p>
    </div>
    <p class="voice__q">{b["q"]}</p>
    <p class="voice__t">{b["voice"]}</p>
    <p class="bag__sel">ご注文の際は選択肢で<br><b>「{k}：{flat(b["ttl"])}」</b><br>をお選びください</p>''')


else:
  # コンパクト版（1：見出し＋写真＋価格　2：セット内容＋食べ方＋ひとこと）
  for b in bags:
    k = b['k']; lk = k.lower(); mini = f'<p class="bag__mini"><span>{k}</span>{flat(b["ttl"])}</p>\n'
    if os.environ.get('ONE', '1') != '1': blk(f'bagc1 bag-{lk}', head=f'''<div class="bag__hd"><span class="bag__l">{k}</span><div><p class="bag__by">{role[k]}が選んだ</p><h2 class="bag__ttl">{b["ttl"]}</h2></div></div>\n''', body=f'''<p class="bag__catch">{b["catch"]}</p>
<div class="bag__img"><img src="images/staff/{lk}-box-1216.jpg" alt="{flat(b["ttl"])}の中身" width="1000" height="1000"><img class="kb" src="images/kaiun-kuji.png" alt="開運くじ付" width="372" height="310"></div>
<div class="pc"><p class="pc__was">約<b>{b["was"]}</b>円相当が</p><p class="pc__now"><i>特別価格</i><b>{b["now"]}</b><small>円<span>{b["note"]}</span></small></p></div>''')
    voice = f'''<div class="vc"><img src="images/staff/{lk}-face.jpg" alt="" width="400" height="400"><p class="voice__by">{b["by"]}</p></div>
<p class="voice__q">{b["q"]}</p>
<p class="voice__t">{b["voice"]}</p>
<p class="bag__sel">ご注文の際は選択肢で<b>「{k}：{flat(b["ttl"])}」</b>をお選びください</p>'''
    lst = f'''<div class="inbox"><p class="inbox__l">セット内容<span>{count(b["items"])}品</span></p><ul>{b["items"]}</ul></div>'''
    ex = note_small(b['extra']) if b['extra'] else ''
    if os.environ.get('REF', '1') == '1':   # 12/17 ユーザー見本の並び：見出し→写真→中身＋価格→ひとこと
        blk(f'bagr bag-{lk}' + (' has-ex' if b['extra'] else ''), card='', body=f'''<div class="br__hd"><div class="br__no"><p>＼ エントリーNo.{k} ／</p><span><i></i>{k}</span></div>
<div class="br__t"><h2>{flat(b["ttl"]) if len(flat(b["ttl"])) <= 9 else b["ttl"]}</h2><p>{b["catch"]}</p></div></div>
<div class="br__ph"><img src="images/staff/{lk}-box-1216.jpg" alt="{flat(b["ttl"])}の中身" width="1000" height="1000"><img class="kb" src="images/kaiun-kuji.png" alt="開運くじ付" width="372" height="310"></div>
<div class="br__mid"><div class="br__in"><p class="br__lb">福袋の中身</p><ul>{b["items"]}</ul></div>
<div class="br__pr"><p class="br__was">約{b["was"]}円相当が</p><p class="br__now"><i>特別<br>価格</i><b>{b["now"]}</b><small>円</small></p><p class="br__tax">{b["note"]}</p></div></div>
{('<div class="br__ex">' + ex + '</div>') if ex else ''}
<div class="br__v"><div class="br__face"><img src="images/staff/{lk}-face.jpg" alt="" width="400" height="400"><p>{b["by"]}</p></div>
<div class="br__msg"><p class="br__q">{b["q"]}</p><p class="br__txt">{b["voice"]}</p></div></div>''')
    elif os.environ.get('ONE', '1') == '1':   # 1ブロック版：白いカード1枚に全部
        photo = '' if SQ else f'<div class="bag__img"><img src="images/staff/{lk}-box-1216.jpg" alt="{flat(b["ttl"])}の中身" width="1000" height="1000"><img class="kb" src="images/kaiun-kuji.png" alt="開運くじ付" width="372" height="310"></div>'
        blk(f'bagx bag-{lk}' + (' sq' if SQ else ''), body=f'''<div class="bx__hd"><span class="bag__l">{k}</span><div><p class="bag__by">{role[k]}が選んだ</p><h2 class="bag__ttl">{flat(b["ttl"])}</h2></div></div>
<p class="bag__catch">{b["catch"]}</p>
<div class="bx__row">{photo}
<div class="inbox"><p class="inbox__l">セット内容<span>{count(b["items"])}品</span></p><ul>{b["items"]}</ul></div></div>
<div class="pc"><p class="pc__was">約<b>{b["was"]}</b>円相当が</p><p class="pc__now"><i>特別価格</i><b>{b["now"]}</b><small>円<span>税込</span></small></p>{pcnote(b["note"])}</div>
{ex}
<div class="bx__v"><div class="vc"><img src="images/staff/{lk}-face.jpg" alt="" width="400" height="400"><div><p class="voice__by">{b["by"]}</p><p class="voice__q">{b["q"]}</p></div></div>
<p class="voice__t">{b["voice"]}</p></div>
<p class="bag__sel">ご注文の際は選択肢で<b>「{k}：{flat(b["ttl"])}」</b>をお選びください</p>''')
    elif k in SPLIT:
        blk(f'bagc2 bag-{lk}', head=mini, body=lst + ex)
        blk(f'bagc2 bag-{lk}', head=mini, body=voice)
    else:
        blk(f'bagc2 bag-{lk}', head=mini, body=lst + ex + '<hr class="sep">' + voice)

# 商品情報
blk('info', head='<h2 class="h2"><small>INFORMATION</small>商品情報</h2>\n', body='''<table>
<tr><th>商品名</th><td>うなぎ屋かわすい<br>幸せ福袋2027<br>（A〜Eの5種類から選択）</td></tr>
<tr><th>内容</th><td>各福袋のセット内容をご覧ください</td></tr>
<tr><th>産地</th><td class="todo">要確認</td></tr>
<tr><th>保存方法</th><td class="todo">要確認</td></tr>
<tr><th>賞味期限</th><td class="todo">要確認</td></tr>
<tr><th>配送</th><td class="todo">要確認</td></tr>
<tr><th>発送時期</th><td class="todo">要確認</td></tr>
<tr><th>販売期間</th><td>2026.12.24（木）0:00〜<br>2027.1.18（月）13:59</td></tr>
</table>''')

# ご注意
blk('caution', '''<h2 class="caution__ttl">ご注意</h2>
<ul>
<li><i class="kome">※</i>福袋のため、お客様都合による返品・交換はお受けできません。</li>
<li><i class="kome">※</i>開運「福鰻くじ」は先着2027名様の特典です。無くなり次第終了となります。</li>
<li><i class="kome">※</i>総選挙の5,000円OFFクーポンは、No.1になった福袋をご購入いただいた方の中から抽選でお送りします。</li>
<li><i class="kome">※</i>写真はイメージです。盛り付けの食器・薬味などは含まれません。</li>
</ul>''')

html = '''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1000">
<meta name="robots" content="noindex,nofollow">
<title>【商品ページ】うなぎ屋かわすい 幸せ福袋2027（5種から選べる）</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&family=Zen+Maru+Gothic:wght@700;900&family=Shippori+Mincho+B1:wght@700&family=Jost:wght@500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="item.css?v=1216shippo">
</head>
<body>
<main class="wrap">
''' + '\n\n'.join(blocks) + '''
</main>
</body>
</html>
'''
OUTN = os.environ.get('OUT', 'item.html')
if COMPACT: html = html.replace('</head>', '<link rel="stylesheet" href="item-compact.css?v=3">\n<link rel="stylesheet" href="item-ref.css?v=5">\n</head>')
open(os.path.join(R, OUTN), 'w', encoding='utf-8').write(html)
print('ok', OUTN, len(blocks), 'blocks')
