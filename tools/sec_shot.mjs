// セクションを指定倍率でPNGに（hide=1 で文字だけ消した背景用）
// usage: node sec_shot.mjs <url> <sectionId> <out.png> <scale> [hide]  hide=1 文字だけ消す / hide=2 背景だけ
import { spawn } from 'node:child_process';
import fs from 'node:fs';
const [url, sid, out, scale, hide] = process.argv.slice(2);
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
await send('Emulation.setDeviceMetricsOverride', { width: 1000, height: 1500, deviceScaleFactor: Number(scale), mobile: false });
await send('Page.navigate', { url }); await sleep(3500);
if (hide === '1') await send('Runtime.evaluate', { expression: `document.head.insertAdjacentHTML('beforeend','<style>#${sid} *, #${sid} *::before, #${sid} *::after{color:transparent!important;text-shadow:none!important}</style>')` });
if (hide === '2') await send('Runtime.evaluate', { expression: `document.head.insertAdjacentHTML('beforeend','<style>#${sid} > *{visibility:hidden!important}</style>')` });
await sleep(300);
const r = (await send('Runtime.evaluate', { expression: `JSON.stringify(document.getElementById('${sid}').getBoundingClientRect())`, returnByValue: true })).result.result.value;
const b = JSON.parse(r);
await send('Emulation.setDeviceMetricsOverride', { width: 1000, height: Math.ceil(b.bottom) + 10, deviceScaleFactor: Number(scale), mobile: false });
await sleep(500);
const s = await send('Page.captureScreenshot', { format: 'png', clip: { x: b.left, y: b.top, width: b.width, height: b.height, scale: 1 }, captureBeyondViewport: true });
fs.writeFileSync(out, Buffer.from(s.result.data, 'base64')); chrome.kill(); process.exit(0);
