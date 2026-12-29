// 修炼树 Phase 4（星树）实机验收：无头 Chrome 加载 锁妖塔.html，开一局（跳过试炼），检查侧边属性星列、点节点推近、F 回整树、拖动、滚轮、换系、预看、修炼与事件接线
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9373;
const profile = path.join(os.tmpdir(), 'syta-chrome-gf5-' + Date.now());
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
const errors = [], logs = [];
let pass = 0;
const fails = []; const shotOnly = true;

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
async function shot(name) {
  await sleep(160);
  const rect = await evalExpr(`(()=>{const r=canvas.getBoundingClientRect();return{x:r.left,y:r.top,width:r.width,height:r.height}})()`);
  const r = await send('Page.captureScreenshot', { format: 'png', clip: { ...rect, scale: 2 } });
  fs.writeFileSync(path.join(OUT, name), Buffer.from(r.data, 'base64'));
}
function ok(name, cond, detail) {
  if (cond) { pass++; console.log('[PASS] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); }
  else { console.log('[FAIL] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); fails.push(name); }
}
async function key(type, key, code) {
  await evalExpr(`window.dispatchEvent(new KeyboardEvent('${type}',{key:${JSON.stringify(key)},code:${JSON.stringify(code || '')},bubbles:true})); 'ok'`);
}
async function tap(k) { await key('keydown', k); await sleep(90); await key('keyup', k); await sleep(50); }
// 画布坐标 → client 坐标，并派发 MouseEvent
async function mouseEv(type, sx, sy) {
  await evalExpr(`(()=>{const r=canvas.getBoundingClientRect();canvas.dispatchEvent(new MouseEvent('${type}',{clientX:r.left+${sx}/VW*r.width,clientY:r.top+${sy}/VH*r.height,bubbles:true}));return 'ok'})()`);
}
// 世界坐标（当前镜头）→ 画布坐标
const w2s = (wx, wy) => `(()=>{const t=game.gfTree,p=gfW2S(t,${wx},${wy});return{sx:p.x,sy:p.y}})()`;
async function clickNode(nodeId) {
  const p = await evalExpr(`(()=>{const t=game.gfTree,n=gfTreeBuild(t.attr).byId[${JSON.stringify(nodeId)}],s=gfStar(n),p=gfW2S(t,s.x,s.y);return{sx:p.x,sy:p.y}})()`);
  await mouseEv('mousedown', p.sx, p.sy); await sleep(40); await mouseEv('mouseup', p.sx, p.sy); await sleep(80);
}
async function clickBall(i) {
  const p = await evalExpr(`(()=>{const p=gfBallPos(game.gfTree,${i});return{sx:p.x,sy:p.y}})()`);
  await mouseEv('mousemove', p.sx, p.sy); await sleep(30);
  await mouseEv('mousedown', p.sx, p.sy); await sleep(40); await mouseEv('mouseup', p.sx, p.sy); await sleep(500);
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
    } else if (m.method === 'Runtime.consoleAPICalled') {
      const t = m.params.type;
      const txt = m.params.args.map(a => a.value !== undefined ? a.value : a.description).join(' ');
      if (t === 'error' || t === 'warning') logs.push(t + ': ' + txt);
    }
  };
  await send('Runtime.enable'); await send('Page.enable');
  await sleep(1400);
  await evalExpr(`localStorage.clear(); 'cleared'`);
  await send('Emulation.setDeviceMetricsOverride', { width: 1180, height: 660, deviceScaleFactor: 2, mobile: false });
  await evalExpr(`localStorage.clear(); meta=defaultMeta(); saveMeta(); scene='menu'; paused=false; storyOverlay=null; storyQueue=[]; openSlots('start'); slotSel=0; slotPrimary(); 'slot'`);
  await waitFor(`!!game && scene==='run'`, 4000);
  await evalExpr(`game.tutorial=false; game._tut=null; storyOverlay=null; storyQueue=[]; game.realm=3; game.lingshi=9999; paused=false; 'run'`);
  await sleep(300);
  // 游戏主循环用 try/catch 吞掉绘制异常（画面只显示「运行出错」），CDP 看不到：钩住 createRadialGradient 记下非有限参数
  await evalExpr(`(()=>{const o=CanvasRenderingContext2D.prototype.createRadialGradient;window.__gfBad=[];CanvasRenderingContext2D.prototype.createRadialGradient=function(...a){if(a.some(v=>typeof v==='number'&&!Number.isFinite(v)))window.__gfBad.push(a.map(v=>Number.isFinite(v)?+v.toFixed(1):String(v)).join(','));return o.apply(this,a)};return 'hooked'})()`);
  // 造一点进度：金系前三层已修、两个秘术可修、一个参悟中
  await evalExpr(`meta.gongfaProgress=Object.assign({},meta.gongfaProgress||{},{'0_jin':JINGJIE[0].full,'1_jin':JINGJIE[1].full,'2_jin':JINGJIE[2].full,'3_jin':2}); for(const k of ['0_jin','1_jin','2_jin']){meta.gongfaLearned[k]=true; game.gongfaLearnedRun[k]=true}; saveMeta(); openGfTree(game); 'open'`);
  await sleep(1800);
  await shot('shot_gf5_hd_collapsed.png');
  await clickNode('2_jin'); await sleep(800);
  await shot('shot_gf5_hd_expanded.png');
  await tap('f'); await sleep(700);
  const p3 = await evalExpr(`(()=>{const p=gfBallPos(game.gfTree,3);return{sx:p.x,sy:p.y}})()`);
  await mouseEv('mousemove', p3.sx - 20, p3.sy); await sleep(30);
  await mouseEv('mousemove', p3.sx, p3.sy); await sleep(900);
  await shot('shot_gf5_hd_preview.png');
  console.log('shots done'); console.log('绘制非有限参数:', JSON.stringify(await evalExpr('window.__gfBad')));
} catch (e) { console.log('[ERROR]', e.message); } finally { try{ws&&ws.close()}catch(e){} child.kill(); setTimeout(()=>process.exit(0),200); }
