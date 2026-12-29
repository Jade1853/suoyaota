// 面板 × 切屏暂停 实机验收：无头 Chrome 开一局，分别打开修炼树 / 图鉴 / 法诀盘 / 参悟面板，模拟窗口失焦（blur），检查暂停层与 ESC 的先后顺序
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9374;
const profile = path.join(os.tmpdir(), 'syta-chrome-pp-' + Date.now());
fs.mkdirSync(profile, { recursive: true });
const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const htmlUrl = 'file:///D:/DIY_game/' + encodeURIComponent('锁妖塔.html');
const args = [
  '--headless=new', '--no-sandbox', '--disable-gpu', '--disable-crash-reporter', '--disable-breakpad',
  '--no-first-run', '--no-default-browser-check',
  '--remote-debugging-port=' + PORT, '--remote-allow-origins=*',
  '--user-data-dir=' + profile, '--autoplay-policy=no-user-gesture-required',
  '--window-size=1366,768', '--hide-scrollbars', htmlUrl
];
const child = spawn(chrome, args, { stdio: 'ignore' });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let ws, seq = 0;
const pending = new Map();
const errors = [];
let pass = 0;
const fails = [];

async function getList() {
  for (let i = 0; i < 80; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const a = await r.json();
      const p = a.find(x => x.type === 'page' && x.url.includes('DIY_game'));
      if (p) return p;
    } catch (e) {}
    await sleep(250);
  }
  throw new Error('chrome target not found');
}
function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const id = ++seq;
    pending.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });
}
function evalExpr(expr) {
  return send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }).then(r => {
    if (r.exceptionDetails) throw new Error('eval exception: ' + JSON.stringify(r.exceptionDetails).slice(0, 1000));
    return r.result && r.result.value;
  });
}
async function waitFor(expr, timeout = 8000, step = 100) {
  const t0 = Date.now(); let last;
  while (Date.now() - t0 < timeout) {
    try { last = await evalExpr(expr); if (last) return last; } catch (e) { last = 'ERR ' + e.message; }
    await sleep(step);
  }
  throw new Error('waitFor timeout: ' + expr + ' last=' + JSON.stringify(last));
}
async function key(type, key, code) {
  await evalExpr(`window.dispatchEvent(new KeyboardEvent('${type}',{key:${JSON.stringify(key)},code:${JSON.stringify(code)},bubbles:true})); 'ok'`);
}
async function tap(k, code) { await key('keydown', k, code); await sleep(220); await key('keyup', k, code); await sleep(80); }
const esc = () => tap('Escape', 'Escape');
const blur = () => evalExpr(`window.dispatchEvent(new Event('blur')); 'blur'`);
const state = () => evalExpr(`({paused, gf:!!game.gfTree, mb:!!game.mbook, fj:!!game.fajue, md:!!game.meditate, run:scene==='run'})`);
function ok(name, cond, detail) {
  if (cond) { pass++; console.log('[PASS] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); }
  else { console.log('[FAIL] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); fails.push(name); }
}

try {
  const target = await getList();
  ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) {
      const p = pending.get(m.id); pending.delete(m.id);
      if (m.error) p.reject(new Error(m.error.message)); else p.resolve(m.result);
    } else if (m.method === 'Runtime.exceptionThrown') {
      errors.push(JSON.stringify(m.params.exceptionDetails).slice(0, 1200));
    }
  };
  await send('Runtime.enable'); await send('Page.enable');
  await sleep(1400);
  await send('Page.reload', { ignoreCache: true });
  await sleep(1800);
  await waitFor(`document.readyState==='complete' && typeof loadMeta==='function' && typeof openSlots==='function'`, 8000);
  await evalExpr(`localStorage.clear(); meta=defaultMeta(); saveMeta(); scene='menu'; paused=false; storyOverlay=null; storyQueue=[]; openSlots('start'); slotSel=0; slotPrimary(); 'slot'`);
  await waitFor(`!!game && scene==='run'`, 4000);
  await evalExpr(`game.tutorial=false; game._tut=null; storyOverlay=null; storyQueue=[]; game.realm=3; game.lingshi=9999; paused=false; 'run'`);
  await sleep(300);

  // ---- 0. 基线：没有面板时切屏仍然自动暂停，ESC 恢复（原有行为不变） ----
  await blur(); let s = await state();
  ok('无面板：切屏 → 自动暂停', s.paused === true && s.run, s);
  await esc(); s = await state();
  ok('无面板：ESC 一次恢复游戏', s.paused === false, s);

  // ---- 1. 修炼树：切屏回来不再叠暂停层，ESC 一次直接回游戏 ----
  await tap('g', 'KeyG');
  await waitFor(`!!game.gfTree`, 3000);
  await blur(); s = await state();
  ok('修炼树：切屏 → 不暂停、面板还在', s.paused === false && s.gf === true, s);
  await esc(); s = await state();
  ok('修炼树：ESC 一次关面板且回到游戏（未暂停）', s.gf === false && s.paused === false, s);

  // ---- 2. 图鉴：同上 ----
  await tap('m', 'KeyM');
  await waitFor(`!!game.mbook`, 3000);
  await blur(); s = await state();
  ok('图鉴：切屏 → 不暂停、面板还在', s.paused === false && s.mb === true, s);
  await esc(); s = await state();
  ok('图鉴：ESC 一次关面板且回到游戏', s.mb === false && s.paused === false, s);

  // ---- 3. 法诀盘：不冻结战斗 → 切屏仍暂停；但 ESC 一次就掀掉暂停并收起法诀盘，直接回游戏 ----
  await evalExpr(`game.fajue={sel:0,page:0}; 'fajue'`);
  await blur(); s = await state();
  ok('法诀盘：切屏 → 仍然自动暂停（战斗没冻结）', s.paused === true && s.fj === true, s);
  await esc(); s = await state();
  ok('法诀盘：ESC 一次收起法诀盘并回到游戏（未暂停）', s.paused === false && s.fj === false, s);

  // ---- 4. 参悟面板：同法诀盘（面板结构未知，只在同一个同步调用里验证 ESC，不让主循环碰到假面板） ----
  const r = await evalExpr(`(()=>{paused=true;game.meditate={};window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',code:'Escape',bubbles:true}));const r={paused,md:!!game.meditate};game.meditate=null;return r})()`);
  ok('参悟面板：暂停层在下时 ESC 先掀掉暂停层、面板留着', r.paused === false && r.md === true, r);
  await evalExpr(`paused=false; 'reset'`);

  // ---- 5. 收尾：游戏循环还在跑、没有脚本报错 ----
  const t0 = await evalExpr(`game.time`);
  await sleep(600);
  const t1 = await evalExpr(`game.time`);
  ok('游戏循环仍在推进', t1 > t0, { t0, t1 });
  ok('没有未捕获的脚本报错', errors.length === 0, errors);
} catch (e) {
  console.log('[ERROR]', e.message);
  fails.push('EXCEPTION');
} finally {
  try { ws && ws.close(); } catch (e) {}
  child.kill();
  await sleep(300);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
}
console.log(`\n结果：${pass} 通过 / ${fails.length} 失败`);
if (fails.length) { console.log('失败项：' + fails.join('、')); process.exit(1); }
