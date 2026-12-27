import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9334;
const profile = path.join(os.tmpdir(), 'syta-stage-' + Date.now());
fs.mkdirSync(profile, { recursive: true });
const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const htmlUrl = 'file:///D:/DIY_game/' + encodeURIComponent('锁妖塔.html');
const args = [
  '--headless=new', '--no-sandbox', '--disable-gpu', '--disable-crash-reporter', '--disable-breakpad',
  '--no-first-run', '--no-default-browser-check',
  '--remote-debugging-port=' + PORT, '--remote-allow-origins=*',
  '--user-data-dir=' + profile,
  '--window-size=1440,940', '--hide-scrollbars', htmlUrl
];
const child = spawn(chrome, args, { stdio: 'ignore' });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let ws, seq = 0, pending = new Map();
const errors = [], logs = [];
async function getList() {
  for (let i = 0; i < 60; i++) {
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
    if (r.exceptionDetails) throw new Error('eval exception: ' + JSON.stringify(r.exceptionDetails).slice(0, 800));
    return r.result && r.result.value;
  });
}
async function waitFor(expr, timeout = 8000, step = 150) {
  const t0 = Date.now();
  let last;
  while (Date.now() - t0 < timeout) {
    try { last = await evalExpr(expr); if (last) return last; } catch (e) { last = 'ERR ' + e.message; }
    await sleep(step);
  }
  throw new Error('waitFor timeout: ' + expr + ' last=' + JSON.stringify(last));
}
async function shotClip(name, clip) {
  const r = await send('Page.captureScreenshot', { format: 'png', clip: { ...clip, scale: 1 } });
  fs.writeFileSync(path.join(OUT, name), Buffer.from(r.data, 'base64'));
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
      errors.push(JSON.stringify(m.params.exceptionDetails).slice(0, 1500));
    } else if (m.method === 'Runtime.consoleAPICalled') {
      const t = m.params.type;
      const txt = m.params.args.map(a => a.value !== undefined ? a.value : a.description).join(' ');
      if (t === 'error' || t === 'warning') logs.push(t + ': ' + txt);
    }
  };
  await send('Runtime.enable'); await send('Page.enable');
  await sleep(1000);
  await evalExpr(`localStorage.clear(); 'cleared'`);
  await send('Page.reload', { ignoreCache: true });
  await sleep(1600);
  await waitFor(`document.readyState==='complete' && typeof genFloor==='function' && typeof floorStage==='function'`, 8000);
  const clip = await evalExpr(`(()=>{const r=canvas.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
  console.log('clip ' + JSON.stringify(clip));

  await evalExpr(`(() => {
    meta = defaultMeta();
    meta.story.seen = {prologue:true, firstDeath:true, firstPill:true};
    meta.guide.done = {move:1, aim:1, dash:1, fulu:1, lingdan:1, qingxin:1};
    meta.guide.muted = true;
    saveMeta();
    updateRun = function(){}; // freeze gameplay updates; render loop keeps drawing the staged state
    scene = 'run';
  })()`);

  for (const [fl, name, label] of [[1, 'stage_A_floor1.png', 'A'], [4, 'stage_B_floor4.png', 'B'], [7, 'stage_C_floor7.png', 'C']]) {
    const info = await evalExpr(`(() => {
      game = newRun();
      game.floor = ${fl};
      genFloor(game);
      const rooms = game.rooms.slice().sort((a,b) => {
        const na = (a.obstacles||[]).reduce((s,o)=>s+(o.broken?0:1),0) + (game.enemies||[]).filter(e=>!e.dead&&e.room===a).length*2;
        const nb = (b.obstacles||[]).reduce((s,o)=>s+(o.broken?0:1),0) + (game.enemies||[]).filter(e=>!e.dead&&e.room===b).length*2;
        return nb-na;
      });
      const r = rooms[0] || game.rooms[0];
      game.curRoom = r;
      game.player.x = r.x + r.w/2;
      game.player.y = r.y + r.h*0.58;
      snapCam(game);
      game.lockedRoom = null;
      game.bossIntro = null;
      storyOverlay = null; storyQueue = []; guideCur = null; guideQueue = []; monoCur = null; monoQueue = [];
      guideDone = guideDone; // keep function
      return {floor: game.floor, stage: floorStage(game.floor), room: {x:r.x,y:r.y,w:r.w,h:r.h,theme:r.theme}, obstacles:(r.obstacles||[]).length, enemies:(game.enemies||[]).length, pal: themePal(r.theme), vig: !!stageVignette(game.floor), guideDisp: document.getElementById('guideBar').style.display};
    })()`);
    await sleep(350);
    await evalExpr(`document.getElementById('guideBar').style.display='none'; document.getElementById('guideMono').style.display='none'; 'hide dom'`);
    await sleep(120);
    await shotClip(name, clip);
    console.log(label + ' ' + JSON.stringify(info));
  }
  console.log('ERRORS=' + errors.length + ' LOGS=' + logs.length);
  if (errors.length) console.log(errors.join('\n---\n'));
  if (logs.length) console.log(logs.join('\n'));
  if (errors.length) process.exitCode = 2;
} catch (e) {
  console.error('STAGE TEST ERROR:', e.stack || e);
  console.log('ERRORS so far:', errors);
  console.log('LOGS so far:', logs);
  process.exitCode = 1;
} finally {
  try { ws && ws.close(); } catch (e) {}
  try { child.kill(); } catch (e) {}
}
