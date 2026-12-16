// セクションの「枠・丸・帯（装飾）」「画像」「文字」をすべて読み取ってJSONに（編集できるPSD用）
// usage: node blk_layout.mjs <url> <sectionId> <out.json>
import { spawn } from 'node:child_process';
import fs from 'node:fs';
const [url, sid, out] = process.argv.slice(2);
const port = 9333 + Math.floor(Math.random() * 300);
const prof = fs.mkdtempSync('/private/tmp/claude-501/s/356678617729/scratchpad/chrome-');
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws;
for (let i = 0; i < 50; i++) { try { const j = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); const p = j.find(t => t.type === 'page'); if (p) { ws = new WebSocket(p.webSocketDebuggerUrl); break; } } catch {} await sleep(200); }
await new Promise(r => ws.onopen = r);
let id = 0; const pend = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
await send('Emulation.setDeviceMetricsOverride', { width: 1000, height: 1500, deviceScaleFactor: 1, mobile: false });
await send('Page.navigate', { url }); await sleep(3500);
const expr = `(() => {
 const sec = document.getElementById(${JSON.stringify(sid)}); const R0 = sec.getBoundingClientRect();
 const cs0 = getComputedStyle(sec);
 const res = { w: R0.width, h: R0.height, bg: cs0.backgroundColor, bgi: cs0.backgroundImage, deco: [], imgs: [], texts: [], strikes: [] };
 const ang = t => { if (!t || t === 'none') return 0; const m = t.match(/matrix\\(([^)]+)\\)/); if (!m) return 0; const v = m[1].split(',').map(Number); return Math.round(Math.atan2(v[1], v[0]) * 180 / Math.PI); };
 const deco = (cs, x, y, w, h, nm) => {
  const bw = parseFloat(cs.borderTopWidth) || 0, bbw = parseFloat(cs.borderBottomWidth) || 0;
  const d = { nm, x: x - R0.left, y: y - R0.top, w, h, bg: cs.backgroundColor, bgi: cs.backgroundImage, bgs: cs.backgroundSize,
   rad: cs.borderTopLeftRadius, bw: cs.borderTopStyle !== 'none' ? bw : 0, bc: cs.borderTopColor, bs: cs.borderTopStyle,
   bbw: cs.borderBottomStyle !== 'none' ? bbw : 0, bbc: cs.borderBottomColor, bbs: cs.borderBottomStyle,
   allb: cs.borderTopStyle !== 'none' && cs.borderLeftStyle !== 'none' && bw > 0 && parseFloat(cs.borderLeftWidth) > 0, rot: ang(cs.transform), op: parseFloat(cs.opacity) };
  if (d.bg !== 'rgba(0, 0, 0, 0)' || d.bgi !== 'none' || d.bw || d.bbw) res.deco.push(d); };
 const all = [...sec.querySelectorAll('*')];
 for (const el of all) {
  const cs = getComputedStyle(el), r = el.getBoundingClientRect(); const nm = (el.className || el.tagName).toString().split(' ')[0];
  for (const ps of ['::before']) { const p = getComputedStyle(el, ps); if (p.content === 'none' || p.content === 'normal') continue;
    const x = r.left + (parseFloat(p.left) || 0) + (parseFloat(p.marginLeft) || 0), y = r.top + (parseFloat(p.top) || 0) + (parseFloat(p.marginTop) || 0);
    const w = p.width === 'auto' ? r.width - (parseFloat(p.left) || 0) - (parseFloat(p.right) || 0) : parseFloat(p.width);
    const h = p.height === 'auto' ? r.height - (parseFloat(p.top) || 0) - (parseFloat(p.bottom) || 0) : parseFloat(p.height);
    deco(p, x, y, w, h, nm + ps); }
  deco(cs, r.left, r.top, r.width, r.height, nm);
  { const p = getComputedStyle(el, '::after'); if (p.content !== 'none' && p.content !== 'normal' && p.position === 'absolute') {
    const x = r.left + parseFloat(p.left) + (parseFloat(p.marginLeft) || 0), y = r.top + parseFloat(p.top) + (parseFloat(p.marginTop) || 0);
    deco(p, x, y, parseFloat(p.width), parseFloat(p.height), nm + '::after'); } }
  if (el.tagName === 'IMG') { const bw = parseFloat(cs.borderTopWidth) || 0; res.imgs.push({ src: decodeURIComponent(new URL(el.src).pathname), x: r.left - R0.left + bw, y: r.top - R0.top + bw, w: r.width - 2*bw, h: r.height - 2*bw, rad: cs.borderTopLeftRadius, nm: el.getAttribute('src').split('/').pop().split('?')[0] }); }
  if ((cs.textDecorationLine || '').includes('line-through')) { const th = parseFloat(cs.textDecorationThickness) || 2; res.strikes.push({ x: r.left - R0.left, y: r.top - R0.top + r.height * 0.52 - th / 2, w: r.width, h: th, c: cs.textDecorationColor }); }
  { const mixed = [...el.childNodes].some(c => c.nodeType === 1 && c.tagName !== 'BR');
   const groups = mixed ? [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).map(n => [n]) : [[...el.childNodes]];
   for (const g of groups) { const lines = []; let cur = null; const rg = document.createRange();
   for (const n of g) { if (n.nodeType !== 3 || !n.textContent.trim()) continue;
    for (let i = 0; i < n.length; i++) { rg.setStart(n, i); rg.setEnd(n, i + 1); const rr = rg.getClientRects()[0]; const ch = n.textContent[i];
     if (!rr) continue; if (!cur || rr.top > cur.top + 4) { cur = { top: rr.top, s: '', l: rr.left, r: rr.right, h: rr.height }; lines.push(cur); }
     cur.s += ch; cur.r = Math.max(cur.r, rr.right); cur.l = Math.min(cur.l, rr.left); } }
   const ls = lines.map(l => ({ s: l.s.replace(/\\s+$/,'').replace(/^\\s+/,''), x: l.l - R0.left, y: l.top - R0.top, w: l.r - l.l, h: l.h })).filter(l => l.s);
   const base = { fs: parseFloat(cs.fontSize), lh: parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.5, c: cs.color, op: parseFloat(cs.opacity),
     fw: parseInt(cs.fontWeight), ff: cs.fontFamily, ls: parseFloat(cs.letterSpacing) || 0, sh: cs.textShadow, nm };
   if (mixed || cs.display === 'inline') for (const l of ls) res.texts.push({ ...base, lines: [l], al: cs.textAlign === 'center' ? 'center' : 'left' });
   else if (ls.length) res.texts.push({ ...base, lines: ls, al: cs.textAlign }); } } }
 return res; })()`;
const v = (await send('Runtime.evaluate', { expression: expr, returnByValue: true })).result.result.value;
fs.writeFileSync(out, JSON.stringify(v, null, 1)); chrome.kill(); process.exit(0);
