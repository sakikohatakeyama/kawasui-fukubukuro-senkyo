# セクションを「枠・丸・帯はシェイプ」「写真は1枚ずつ」「文字はテキスト」のPSDに（幅1000px）
# usage: python3 tools/blk_psd.py <作業フォルダ> <url> <sectionId> <出力フォルダ> <PSD名>
# 商品ページ item.html のブロック（幅1000px）を編集できるPSDに
import os, sys, json, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP, url, SID, OUT, NAME = sys.argv[1:6]; os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
K = 1
jf = os.path.join(TMP, SID + '_blk.json'); bgp = os.path.join(TMP, SID + '_bgonly.png')
subprocess.run(['node', os.path.join(ROOT, 'tools', 'blk_layout.mjs'), url, SID, jf], check=True)
d = json.load(open(jf))

def rgba(s):
    v = [float(x) for x in re.findall(r'[\d.]+', s)]; return [int(v[0]), int(v[1]), int(v[2])], (v[3] if len(v) > 3 else 1)
def rad(r, w, h):
    if r.endswith('%'): return min(w, h) / 2 if float(r[:-1]) >= 50 else min(w, h) * float(r[:-1]) / 100
    return min(float(r[:-2] or 0), min(w, h) / 2)
NAMES = {'ao__sold': '帯（完売）', 'ao__card': 'カード（金）', 'ao__card::before': 'カードの内側の線', 'ao__off': '丸（最大62%OFF）', 'ao__new': '丸（2027新春企画）',
         'SPAN': 'ラベル', 'u': 'マーカー（白）', 'I': '「超」の四角', 'ao__sold::after': '帯の三角',
         'cp__pill': 'ラベル（テーマ）', 'cp__dots': '点々', 'cp__card': 'カード（白）', 'cp__ln': '見出しの下線', 'cp__tm': '時間の丸', 'cp__im': '写真の地', 'cp__row': '点線'}
items = []
if d['bgi'] != 'none':
    subprocess.run(['node', os.path.join(ROOT, 'tools', 'sec_shot.mjs'), url, SID, bgp, '1', '2'], check=True)
    items.append(dict(t='raster', f=bgp, x=0, y=0, w=d['w'] * K, h=d['h'] * K, nm='背景'))
else:
    c, a = rgba(d['bg']); items.append(dict(t='shape', x=0, y=0, w=d['w'] * K, h=d['h'] * K, r=0, ell=False, c=c, op=1, nm='背景'))
# ::before（カードの内側の線など）は本体の上に
deco = []
for x in d['deco']:
    deco.append(x)
for i in range(len(deco) - 1):
    if deco[i]['nm'].endswith('::before') and deco[i + 1]['nm'] == deco[i]['nm'][:-8]:
        deco[i], deco[i + 1] = deco[i + 1], deco[i]
for x in deco:
    X, Y, W, H = x['x'] * K, x['y'] * K, x['w'] * K, x['h'] * K; nm = NAMES.get(x['nm'], x['nm']); R = rad(x['rad'], W, H)
    ell = x['rad'].endswith('%') and abs(W - H) < 1
    bgi = x['bgi']
    if bgi.startswith('radial-gradient'):
        c, a = rgba(re.findall(r'rgba?\([^)]+\)', bgi)[0]); sw = float(re.findall(r'[\d.]+', x['bgs'])[0]) * K; rr = 2.5 * K
        n = int(round(W / sw))
        items.append(dict(t='dots', pts=[[X + sw * (k + .5), Y + H / 2] for k in range(n)], r=rr, c=c, nm=nm)); continue
    if bgi.startswith('linear-gradient'):
        cols = re.findall(r'(rgba?\([^)]+\))\s*([\d.]+%)?', bgi)
        if rgba(cols[0][0])[1] == 0:
            p = float(cols[0][1][:-1]) / 100; c, a = rgba(cols[1][0])
            items.append(dict(t='shape', x=X, y=Y + H * p, w=W, h=H * (1 - p), r=0, ell=False, c=c, op=a, nm=nm)); continue
        m = re.match(r'linear-gradient\((\d+)deg', bgi); angle = 90 - (int(m.group(1)) if m else 180)
        stops = []
        for k, (cc, pp) in enumerate(cols):
            c, a = rgba(cc); stops.append([c, float(pp[:-1]) / 100 if pp else k / (len(cols) - 1)])
        items.append(dict(t='grad', x=X, y=Y, w=W, h=H, r=R, ell=ell, stops=stops, ang=angle, nm=nm)); continue
    c, a = rgba(x['bg'])
    if a > 0 or x['allb']:
        it = dict(t='shape', x=X, y=Y, w=W, h=H, r=R, ell=ell, c=c, op=a if a > 0 else 1, fill0=a == 0, nm=nm, rot=x['rot'])
        if x['allb'] and x['bw']:
            sc, sa = rgba(x['bc']); it['stroke'] = dict(px=x['bw'] * K, c=sc, op=sa)
        items.append(it)
    if x['bw'] and not x['allb']:
        c, a = rgba(x['bc']); bw = x['bw'] * K
        items.append(dict(t='line', x=X, y=Y, w=W, h=bw, c=c, dot=x['bs'] == 'dotted', nm=nm))
from PIL import Image, ImageDraw
PUB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def local(src):
    i = src.find('/images/'); return os.path.join(PUB, src[i + 1:]) if i >= 0 else src
for n, im in enumerate(d['imgs']):
    f = local(im['src'])
    if im['nm'] == 'photo.jpg':   # FVの写真は上をなじませる（ページと同じ130pxのぼかし）
        a = Image.open(f).convert('RGBA'); m = Image.new('L', a.size, 255); dr = ImageDraw.Draw(m)
        for yy in range(130): dr.line([(0, yy), (a.width, yy)], fill=int(255 * yy / 130))
        a.putalpha(m); f = os.path.join(TMP, f'{SID}_photo.png'); a.save(f)
    elif im.get('rad', '0px').endswith('%'):   # 丸い顔写真は丸く切り抜く（object-fit:cover）
        a = Image.open(f).convert('RGBA'); s0 = min(a.size); a = a.crop(((a.width - s0) // 2, (a.height - s0) // 2, (a.width + s0) // 2, (a.height + s0) // 2))
        m = Image.new('L', a.size, 0); ImageDraw.Draw(m).ellipse([0, 0, s0 - 1, s0 - 1], fill=255); a.putalpha(m)
        f = os.path.join(TMP, f'{SID}_{n}_{im["nm"]}.png'); a.save(f)
    else:   # object-fit:cover の写真は枠の比率に合わせて中央で切り抜く
        a = Image.open(f); bw, bh = im['w'], im['h']
        if bw > 0 and bh > 0 and abs(a.width / a.height - bw / bh) > 0.02:
            if a.width / a.height > bw / bh: nw = int(a.height * bw / bh); a = a.crop(((a.width - nw) // 2, 0, (a.width + nw) // 2, a.height))
            else: nh = int(a.width * bh / bw); a = a.crop((0, (a.height - nh) // 2, a.width, (a.height + nh) // 2))
            f = os.path.join(TMP, f'{SID}_{n}_cover_{im["nm"]}'); a.save(f)
    items.append(dict(t='img', f=f, x=im['x'] * K, y=im['y'] * K, w=im['w'] * K, h=im['h'] * K, nm=im['nm']))
def font(ff, fw):
    f0 = ff.split(',')[0].strip('" ')
    if f0.startswith('Jost'): return 'Jost-SemiBold', False
    if 'Zen Maru' in f0: return 'ZenMaruGothic-Bold', False
    if 'Shippori' in f0: return 'HiraMinProN-W6', False
    return {500: 'NotoSansJP-Medium', 700: 'NotoSansJP-Bold', 800: 'NotoSansJP-ExtraBold', 900: 'NotoSansJP-Black'}.get(fw, 'NotoSansJP-Regular'), False
for t in d['texts']:
    c, a = rgba(t['c']); f, fb = font(t['ff'], t['fw']); L = t['lines'][0]
    base = L['y'] + (L['h'] * .76 if L['h'] > t['fs'] * 1.2 else t['fs'] * .88)
    cen = t['al'] == 'center'; x = (L['x'] + L['w'] / 2) if cen else min(l['x'] for l in t['lines'])
    s = '\r'.join(l['s'] for l in t['lines'])
    sh = None
    if t.get('sh') and t['sh'] != 'none':   # 文字の影（最初の1つ）→ ドロップシャドウ
        m = re.match(r'(rgba?\([^)]+\))\s+(-?[\d.]+)px\s+(-?[\d.]+)px\s*([\d.]+)?', t['sh'])
        if m:
            import math
            sc, sa = rgba(m.group(1)); dx, dy = float(m.group(2)), float(m.group(3))
            sh = dict(c=sc, op=sa, dist=math.hypot(dx, dy), ang=round(math.degrees(math.atan2(dy, -dx))), blur=float(m.group(4) or 0))
    items.append(dict(t='txt', sh=sh, s=s, x=x*K, y=base*K, size=t['fs']*K, lead=t['lh']*K, c=c, op=a, font=f, fb=fb, tr=round(t['ls'] / t['fs'] * 1000), cen=cen,
                      mix=bool(re.search(r'[0-9A-Za-z]', s)) and bool(re.search(r'[^\x00-\x7f]', s)), nm=s.replace('\r', '')[:14]))
for st in d.get('strikes', []):
    c, a = rgba(st['c']); items.append(dict(t='shape', x=st['x'], y=st['y'], w=st['w'], h=st['h'], r=0, ell=False, c=c, op=1, nm='取り消し線'))
W, H = 1000, round(d['h'] * K)
jsx = r'''#target photoshop
app.preferences.rulerUnits = Units.PIXELS; app.preferences.typeUnits = TypeUnits.PIXELS; app.displayDialogs = DialogModes.NO;
var IT = %s, OUTF = %s, W = %d, H = %d;
function cid(s){ return charIDToTypeID(s); } function sid(s){ return stringIDToTypeID(s); }
function rgbD(a){ var c = new ActionDescriptor(); c.putDouble(cid("Rd  "), a[0]); c.putDouble(cid("Grn "), a[1]); c.putDouble(cid("Bl  "), a[2]); return c; }
function col(a){ var c = new SolidColor(); c.rgb.red=a[0]; c.rgb.green=a[1]; c.rgb.blue=a[2]; return c; }
function shapeDesc(it){ var s = new ActionDescriptor(), P = cid("#Pxl"); s.putUnitDouble(cid("Top "),P,it.y); s.putUnitDouble(cid("Left"),P,it.x); s.putUnitDouble(cid("Btom"),P,it.y+it.h); s.putUnitDouble(cid("Rght"),P,it.x+it.w);
  if (!it.ell) s.putUnitDouble(cid("Rds "),P,it.r||0); return s; }
function mk(it, typeD, typeKey){ var d = new ActionDescriptor(), r = new ActionReference(); r.putClass(sid("contentLayer")); d.putReference(cid("null"), r);
  var d2 = new ActionDescriptor(); d2.putObject(cid("Type"), sid(typeKey), typeD);
  d2.putObject(cid("Shp "), it.ell ? cid("Elps") : cid("Rctn"), shapeDesc(it)); d.putObject(cid("Usng"), sid("contentLayer"), d2);
  executeAction(cid("Mk  "), d, DialogModes.NO); var l = app.activeDocument.activeLayer; l.name = it.nm; return l; }
function solid(it){ var t = new ActionDescriptor(); t.putObject(cid("Clr "), cid("RGBC"), rgbD(it.c)); var l = mk(it, t, "solidColorLayer"); l.opacity = (it.op||1)*100; return l; }
function grad(it){ var t = new ActionDescriptor(); t.putUnitDouble(cid("Angl"), cid("#Ang"), it.ang); t.putEnumerated(cid("Type"), cid("GrdT"), cid("Lnr "));
  var g = new ActionDescriptor(); g.putString(cid("Nm  "), "grad"); g.putEnumerated(cid("GrdF"), cid("GrdF"), cid("CstS")); g.putDouble(cid("Intr"), 4096);
  var cl = new ActionList(); for (var i = 0; i < it.stops.length; i++) { var s = new ActionDescriptor(); s.putObject(cid("Clr "), cid("RGBC"), rgbD(it.stops[i][0])); s.putEnumerated(cid("Type"), cid("Clry"), cid("UsrS")); s.putInteger(cid("Lctn"), Math.round(it.stops[i][1]*4096)); s.putInteger(cid("Mdpn"), 50); cl.putObject(cid("Clrt"), s); }
  g.putList(cid("Clrs"), cl); var tl = new ActionList(); for (var j = 0; j < 2; j++) { var s2 = new ActionDescriptor(); s2.putUnitDouble(cid("Opct"), cid("#Prc"), 100); s2.putInteger(cid("Lctn"), j*4096); s2.putInteger(cid("Mdpn"), 50); tl.putObject(cid("TrnS"), s2); }
  g.putList(cid("Trns"), tl); t.putObject(cid("Grad"), cid("Grdn"), g); return mk(it, t, "gradientLayer"); }
function stroke(st){ var d = new ActionDescriptor(), r = new ActionReference(); r.putProperty(cid("Prpr"), cid("Lefx")); r.putEnumerated(cid("Lyr "), cid("Ordn"), cid("Trgt")); d.putReference(cid("null"), r);
  var fx = new ActionDescriptor(); fx.putUnitDouble(cid("Scl "), cid("#Prc"), 100); var s = new ActionDescriptor(); s.putBoolean(cid("enab"), true);
  s.putEnumerated(cid("Styl"), cid("FStl"), cid("InsF")); s.putEnumerated(cid("PntT"), cid("FrFl"), cid("SClr")); s.putEnumerated(cid("Md  "), cid("BlnM"), cid("Nrml"));
  s.putUnitDouble(cid("Opct"), cid("#Prc"), st.op*100); s.putUnitDouble(cid("Sz  "), cid("#Pxl"), st.px); s.putObject(cid("Clr "), cid("RGBC"), rgbD(st.c));
  fx.putObject(cid("FrFX"), cid("FrFX"), s); d.putObject(cid("T   "), cid("Lefx"), fx); executeAction(cid("setd"), d, DialogModes.NO); }
function line(doc, it){ var l = doc.artLayers.add(); l.name = it.nm; var segs = [], st = it.dot ? it.h*2 : it.w;
  for (var x = it.x; x < it.x + it.w; x += st) segs.push([x, Math.min(x + (it.dot ? it.h : it.w), it.x + it.w)]);
  for (var i = 0; i < segs.length; i++) doc.selection.select([[segs[i][0],it.y],[segs[i][1],it.y],[segs[i][1],it.y+it.h],[segs[i][0],it.y+it.h]], i ? SelectionType.EXTEND : SelectionType.REPLACE);
  doc.selection.fill(col(it.c)); doc.selection.deselect(); }
function dots(doc, it){ var l = doc.artLayers.add(); l.name = it.nm;
  for (var i = 0; i < it.pts.length; i++) { var p = it.pts[i], r = it.r; doc.selection.select([[p[0]-r,p[1]-r],[p[0]+r,p[1]-r],[p[0]+r,p[1]+r],[p[0]-r,p[1]+r]], SelectionType.REPLACE);
    var d = new ActionDescriptor(), rf = new ActionReference(); rf.putProperty(cid("Chnl"), cid("fsel")); d.putReference(cid("null"), rf);
    var e = new ActionDescriptor(), P = cid("#Pxl"); e.putUnitDouble(cid("Top "),P,p[1]-r); e.putUnitDouble(cid("Left"),P,p[0]-r); e.putUnitDouble(cid("Btom"),P,p[1]+r); e.putUnitDouble(cid("Rght"),P,p[0]+r);
    d.putObject(cid("T   "), cid("Elps"), e); d.putBoolean(cid("AntA"), true); executeAction(cid("setd"), d, DialogModes.NO); doc.selection.fill(col(it.c)); }
  doc.selection.deselect(); }
function place(doc, it){ var d = new ActionDescriptor(); d.putPath(cid("null"), new File(it.f)); d.putEnumerated(cid("FTcs"), cid("QCSt"), cid("Qcsa")); executeAction(cid("Plc "), d, DialogModes.NO);
  var l = doc.activeLayer; l.name = it.nm; var b = l.bounds, w = b[2].as("px")-b[0].as("px"), h = b[3].as("px")-b[1].as("px");
  l.resize(it.w / w * 100, it.h / h * 100, AnchorPosition.TOPLEFT); b = l.bounds; l.translate(it.x - b[0].as("px"), it.y - b[1].as("px")); return l; }
function txt(doc, it){ var l = doc.artLayers.add(); l.kind = LayerKind.TEXT; l.name = it.nm; var t = l.textItem; var k = 72 / doc.resolution;
  t.contents = it.s; t.font = it.font; t.size = new UnitValue(it.size * k, "pt"); t.useAutoLeading = false; t.leading = new UnitValue(it.lead * k, "pt"); t.color = col(it.c); t.tracking = it.tr; if (it.fb) t.fauxBold = true;
  if (it.cen) t.justification = Justification.CENTER; t.position = [it.x, it.y]; l.opacity = it.op*100;
  if (it.sh) { var d0 = new ActionDescriptor(), r0 = new ActionReference(); r0.putProperty(cid("Prpr"), cid("Lefx")); r0.putEnumerated(cid("Lyr "), cid("Ordn"), cid("Trgt")); d0.putReference(cid("null"), r0);
    var fx0 = new ActionDescriptor(); fx0.putUnitDouble(cid("Scl "), cid("#Prc"), 100); var ds = new ActionDescriptor(); ds.putBoolean(cid("enab"), true);
    ds.putEnumerated(cid("Md  "), cid("BlnM"), cid("Nrml")); ds.putObject(cid("Clr "), cid("RGBC"), rgbD(it.sh.c)); ds.putUnitDouble(cid("Opct"), cid("#Prc"), it.sh.op*100);
    ds.putBoolean(cid("uglg"), false); ds.putUnitDouble(cid("lagl"), cid("#Ang"), it.sh.ang); ds.putUnitDouble(cid("Dstn"), cid("#Pxl"), it.sh.dist);
    ds.putUnitDouble(cid("Ckmt"), cid("#Pxl"), 0); ds.putUnitDouble(cid("blur"), cid("#Pxl"), it.sh.blur);
    fx0.putObject(cid("DrSh"), cid("DrSh"), ds); d0.putObject(cid("T   "), cid("Lefx"), fx0); executeAction(cid("setd"), d0, DialogModes.NO); }
  if (it.mix) try { var d=new ActionDescriptor(), r=new ActionReference(); r.putProperty(cid("Prpr"), sid("paragraphStyle")); r.putEnumerated(cid("TxLr"), cid("Ordn"), cid("Trgt"));
    d.putReference(cid("null"), r); var p=new ActionDescriptor(); p.putString(sid("mojiKumiName"), "Photoshop6MojiKumiNone"); d.putObject(cid("T   "), sid("paragraphStyle"), p);
    executeAction(cid("setd"), d, DialogModes.NO); } catch (e) {} }
var log = [];
var doc = app.documents.add(W, H, 72, "blk", NewDocumentMode.RGB, DocumentFill.WHITE);
for (var i = 0; i < IT.length; i++) { var it = IT[i];
  try {
  if (it.t == "raster") place(doc, it);
  else if (it.t == "shape") { var l = solid(it); if (it.fill0) l.fillOpacity = 0; if (it.stroke) stroke(it.stroke); if (it.rot) l.rotate(it.rot, AnchorPosition.MIDDLECENTER); }
  else if (it.t == "grad") grad(it);
  else if (it.t == "line") line(doc, it);
  else if (it.t == "dots") dots(doc, it);
  else if (it.t == "img") place(doc, it);
  else txt(doc, it);
  } catch (e) { log.push("ERR " + it.nm + " " + e.line + " " + e); } }
var bgl = doc.layers[doc.layers.length - 1]; if (bgl.isBackgroundLayer) bgl.remove();
doc.saveAs(new File(OUTF + ".psd"), new PhotoshopSaveOptions(), true);
doc.close(SaveOptions.DONOTSAVECHANGES);
log.push("ok " + IT.length); log.join("\n");
''' % (json.dumps(items, ensure_ascii=False), json.dumps(os.path.join(OUT, NAME), ensure_ascii=False), W, H)
jp = os.path.join(TMP, SID + '_blk.jsx'); open(jp, 'w', encoding='utf-8').write(jsx)
r = subprocess.run(['osascript', '-e', 'with timeout of 1500 seconds', '-e', f'tell application "Adobe Photoshop 2026" to do javascript (read POSIX file "{jp}" as «class utf8»)', '-e', 'end timeout'], capture_output=True, text=True)
print(r.stdout, r.stderr)
