// Used by preview.py: opens each written chapter in headless Chrome, reports overflow, photographs figures and pages.
import {spawn} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const [, , base, out, list] = process.argv, nap = ms => new Promise(r => setTimeout(r, ms));
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'book-preview-'));
const chrome = spawn(process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--no-first-run', 'about:blank'], {stdio: 'ignore'});
let port, ws, id = 0; const wait = new Map();
for (let k = 0; k < 80 && !ws; k++) try {
  port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0];
  const tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  ws = new WebSocket(tabs.find(t => t.type == 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
} catch { ws = null; await nap(250); }
ws.onmessage = m => { const d = JSON.parse(m.data); wait.get(d.id)?.(d.result ?? d.error); };
const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); ws.send(JSON.stringify({id, method, params})); });
const run = async x => (await cmd('Runtime.evaluate', {expression: x, returnByValue: true, awaitPromise: true})).result?.value;
const shot = async (file, x, y, width, height, scale = 1) => fs.writeFileSync(file, Buffer.from((await cmd('Page.captureScreenshot', {format: 'png', captureBeyondViewport: true, clip: {x, y, width, height, scale}})).data, 'base64'));
await cmd('Page.enable');
for (const n of list.split(',')) for (const w of [1366, 390]) {
  await cmd('Emulation.setDeviceMetricsOverride', {width: w, height: 900, deviceScaleFactor: 1, mobile: w < 500});
  await cmd('Page.navigate', {url: `${base}/preview/${n}`});
  for (let k = 0; k < 40 && !(await run(`location.pathname=='/preview/${n}'&&document.readyState=='complete'`)); k++) await nap(100);
  const o = JSON.parse(await run(`document.fonts.ready.then(()=>JSON.stringify({over:document.documentElement.scrollWidth-document.documentElement.clientWidth,
    wide:[...document.querySelectorAll('.text .wide,.formula,.text pre')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>(e.tagName=='PRE'?'code':e.className)+' +'+(e.scrollWidth-e.clientWidth)+'px: '+e.textContent.slice(0,40)),
    cut:[...document.querySelectorAll('figure svg')].filter(s=>s.getClientRects().length).flatMap(s=>{const b=s.getBoundingClientRect();return [...s.querySelectorAll('text')].filter(t=>!t.closest('.hit')).filter(t=>{const r=t.getBoundingClientRect();return r.left<b.left-1||r.right>b.right+1||r.top<b.top-1||r.bottom>b.bottom+1}).map(t=>t.textContent)}),
    bars:[...document.querySelectorAll('.bars b')].filter(b=>b.getBoundingClientRect().right>b.closest('figure').getBoundingClientRect().right+1).map(b=>b.textContent),
    box:(r=>[r.x,r.y+scrollY,r.width,r.height])(document.querySelector('.text').getBoundingClientRect()),
    figs:[...document.querySelectorAll('.text figure')].map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y+scrollY,r.width,r.height]})}))`));
  const notes = [o.over > 0 && `PAGE OVERFLOWS by ${o.over}px`, o.cut.length && 'CLIPPED LABELS: ' + o.cut.join(' | '), o.bars.length && 'BAR VALUES OUTSIDE (raise "max"): ' + o.bars.join(' | '), ...(w > 500 ? o.wide : o.wide.filter(x => !x.startsWith('code')))].filter(Boolean);
  console.log(`chapter ${n} at ${w}px:`, notes.length ? '\n  - ' + notes.join('\n  - ') : 'fits');
  let k = 0; const p = String(n).padStart(2, '0');
  for (const f of o.figs) await shot(path.join(out, 'parts', `${w}-${p}-f${k++}.png`), f[0] - 6, f[1] - 6, f[2] + 12, f[3] + 12);
  if (w > 500) await shot(path.join(out, `page-${p}.png`), o.box[0] - 10, o.box[1], o.box[2] + 20, o.box[3], Math.min(1, 7000 / o.box[3]));
}
await cmd('Browser.close'); chrome.on('exit', () => {}); await nap(500);
try { fs.rmSync(prof, {recursive: true, force: true}); } catch {}
process.exit(0);
