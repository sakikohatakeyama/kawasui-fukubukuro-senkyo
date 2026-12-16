# 商品ページ item.html を作る（福袋の中身・価格・ひとことは index.html から読む）
# 使い方: python3 tools/build_item.py   （kawasui-fukubukuro-senkyo フォルダで実行）
import re, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(R, 'index.html'), encoding='utf-8').read()

def bag(k):
    a = src.index(f'<section class="bag" id="bag-{k}">')
    b = src.index('</section>', a)
    t = src[a:b]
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

def count(items):
    return len(re.findall(r'<li', items))

pick = '\n'.join(f'''      <li><span class="pk__l">{b["k"]}</span><img src="images/staff/{b["k"].lower()}-face.jpg" alt="" width="400" height="400"><div class="pk__t"><small>{role[b["k"]]}<span>{count(b["items"])}品</span></small><b>{flat(b["ttl"])}</b><p class="pk__p"><s>約{b["was"]}円相当が</s><b>{b["now"]}<i>円</i></b></p></div></li>''' for b in bags)

thumbs = '\n'.join(f'''      <li><img src="images/staff/{b["k"].lower()}-list-1216.jpg" alt="" width="600" height="600"><span class="th__l">{b["k"]}</span><span class="th__p">{b["now"]}<i>円</i></span></li>''' for b in bags)

secs = '\n'.join(f'''
  <!-- ===== 福袋{b["k"]} ===== -->
  <section class="bag" id="bag-{b["k"].lower()}">
    <div class="bag__hd"><span class="bag__l">{b["k"]}</span><div><p class="bag__by">{role[b["k"]]}が選んだ</p><h2 class="bag__ttl">{b["ttl"]}</h2></div></div>
    <p class="bag__catch">{b["catch"]}</p>
    <div class="bag__img"><img src="images/staff/{b["k"].lower()}-box-1216.jpg" alt="{flat(b["ttl"])}の中身" width="1000" height="1000"><img class="kb" src="images/kaiun-kuji.png" alt="開運くじ付" width="372" height="310"></div>
    <div class="inbox">
      <p class="inbox__l">セット内容<span>{count(b["items"])}品</span></p>
      <ul>{b["items"]}</ul>
    </div>
    {b["extra"]}
    <div class="price">
      <p class="price__was">約<b>{b["was"]}</b>円相当が</p>
      <p class="price__now"><i>特別<br>価格</i><b>{b["now"]}</b><small>円</small></p>
      <p class="price__tax">{b["note"]}</p>
    </div>
    <div class="voice">
      <img src="images/staff/{b["k"].lower()}-face.jpg" alt="" width="400" height="400">
      <div><p class="voice__by">{b["by"]}</p><p class="voice__q">{b["q"]}</p><p class="voice__t">{b["voice"]}</p></div>
    </div>
    <p class="bag__sel">ご注文の際は、選択肢で<b>「{b["k"]}：{flat(b["ttl"])}」</b>をお選びください</p>
  </section>''' for b in bags)

html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>【商品ページ】うなぎ屋かわすい 幸せ福袋2027（5種から選べる）</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;700;900&family=Shippori+Mincho+B1:wght@700&family=Jost:wght@500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="item.css">
</head>
<body>
<main class="wrap">

  <!-- ===== FV ===== -->
  <section class="fv">
    <p class="fv__logo"><img src="images/logo-kawasui.png" alt="うなぎ屋かわすい" width="960" height="160"></p>
    <p class="fv__lb">かわすい<b>5</b>名が本気で選んだ</p>
    <h1 class="fv__ttl"><span>幸せ福袋</span><span class="fv__yr">2027</span></h1>
    <p class="fv__sub">選べる<b>5</b>種類</p>
    <ul class="th">
{thumbs}
    </ul>
    <p class="fv__term"><span>販売期間</span><br><b class="nw">2026.12.24（木）0:00</b> 〜 <b class="nw">2027.1.18（月）13:59</b></p>
  </section>

  <!-- ===== 開運くじ ===== -->
  <section class="kuji">
    <img class="kuji__band" src="images/fv-kuji-band.png" alt="福袋購入のお客様先着2027名様に　かわすい福鰻くじ付　一等5000円OFFクーポン当たるチャンス！" width="1467" height="376">
    <p class="kuji__t"><span class="nw"><em>さらに！</em>どの福袋を選んでも</span><br><span class="nw"><em>開運「福鰻くじ」</em>が付いてきます！</span></p>
    <img class="kuji__img" src="images/unakuji-2027.jpg" alt="かわすい福鰻くじ" width="1280" height="720">
    <p class="kuji__n">※くじは先着2027名様、無くなり次第終了となります。</p>
  </section>

  <!-- ===== 5種類から選ぶ ===== -->
  <section class="pick">
    <h2 class="h2"><small>5 FUKUBUKURO</small>5種類からお選びください</h2>
    <p class="pick__lead">スタッフ5名が「お客様に一番喜んでもらえる福袋」を考えて、それぞれ中身を選びました。</p>
    <ul class="pk">
{pick}
    </ul>
    <p class="pick__note">ご注文の際は、ページ上部の選択肢で<br>ご希望の福袋（A〜E）をお選びください。</p>
  </section>

  <!-- ===== 総選挙 ===== -->
  <section class="senkyo">
    <p class="senkyo__lb">ただいま開催中</p>
    <p class="senkyo__ttl">幸せ福袋 総選挙</p>
    <p class="senkyo__t">いちばん選ばれた福袋がNo.1に！<br>No.1福袋の購入者から<b>抽選5名様</b>に</p>
    <p class="senkyo__off"><b>5,000</b><span><i>円</i><i>OFF</i></span></p>
    <p class="senkyo__cp">クーポンプレゼント</p>
  </section>
{secs}

  <!-- ===== 商品情報 ===== -->
  <section class="info">
    <h2 class="h2"><small>INFORMATION</small>商品情報</h2>
    <table>
      <tr><th>商品名</th><td>うなぎ屋かわすい 幸せ福袋2027（A〜Eの5種類から選択）</td></tr>
      <tr><th>内容</th><td>各福袋のセット内容をご覧ください</td></tr>
      <tr><th>産地</th><td class="todo">要確認</td></tr>
      <tr><th>保存方法</th><td class="todo">要確認（例：冷凍 −18℃以下）</td></tr>
      <tr><th>賞味期限</th><td class="todo">要確認</td></tr>
      <tr><th>配送</th><td class="todo">要確認（例：ヤマト運輸 クール便・冷凍）</td></tr>
      <tr><th>発送時期</th><td class="todo">要確認</td></tr>
      <tr><th>販売期間</th><td>2026.12.24（木）0:00 〜 2027.1.18（月）13:59</td></tr>
    </table>
  </section>

  <!-- ===== ご注意 ===== -->
  <section class="caution">
    <h2 class="caution__ttl">ご注意</h2>
    <ul>
      <li>福袋のため、お客様都合による返品・交換はお受けできません。</li>
      <li>開運「福鰻くじ」は先着2027名様の特典です。無くなり次第終了となります。</li>
      <li>総選挙の5,000円OFFクーポンは、No.1になった福袋をご購入いただいた方の中から抽選でお送りします。</li>
      <li>写真はイメージです。盛り付けの食器・薬味などは含まれません。</li>
    </ul>
  </section>

</main>
</body>
</html>
'''
open(os.path.join(R, 'item.html'), 'w', encoding='utf-8').write(html)
print('ok item.html')
