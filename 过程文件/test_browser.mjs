import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9333;
const profile = path.join(os.tmpdir(), 'syta-chrome-' + Date.now());
fs.mkdirSync(profile, { recursive: true });
const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const htmlUrl = 'file:///D:/DIY_game/' + encodeURIComponent('锁妖塔.html');
const args = [
  '--headless=new', '--no-sandbox', '--disable-gpu', '--disable-crash-reporter', '--disable-breakpad',
  '--no-first-run', '--no-default-browser-check',
  '--remote-debugging-port=' + PORT, '--remote-allow-origins=*',
  '--user-data-dir=' + profile, '--autoplay-policy=no-user-gesture-required',
  '--window-size=1440,940', '--hide-scrollbars', htmlUrl
];
const child = spawn(chrome, args, { stdio: 'ignore' });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let ws, seq = 0, pending = new Map();
const errors = [];
const logs = [];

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
    if (r.exceptionDetails) throw new Error('eval exception: ' + JSON.stringify(r.exceptionDetails).slice(0, 500));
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
async function shot(name) {
  const r = await send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(path.join(OUT, name), Buffer.from(r.data, 'base64'));
}
async function clickAt(x, y) {
  await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
}
function result(name, obj) { console.log('[' + name + '] ' + JSON.stringify(obj)); }
function assert(cond, msg) { if (!cond) throw new Error('ASSERT FAIL: ' + msg); }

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
  await sleep(1200);
  // fresh storage then reload
  await evalExpr(`localStorage.clear(); 'cleared'`);
  await send('Page.reload', { ignoreCache: true });
  await sleep(1600);
  await waitFor(`document.readyState==='complete' && typeof loadMeta==='function'`, 8000);
  result('init', await evalExpr(`({ready:document.readyState, scene:scene, bgmKeys:Object.keys(window.BGM_RAW||{}), guideBar:!!document.getElementById('guideBar'), canvasW:canvas.style.width, canvasH:canvas.style.height})`));
  await shot('shot_menu.png');

  // 1) default/legacy meta
  result('meta', await evalExpr(`(()=>{ meta=Object.assign(defaultMeta(),{sfx:false}); delete meta.bgm; delete meta.story; delete meta.guide; ensureMetaExtras({sfx:false}); return {bgm:meta.bgm, prologue:meta.story.seen.prologue, muted:meta.guide.muted}; })()`));

  // 2) BGM decode + unlock
  await evalExpr(`meta=defaultMeta(); meta.bgm=true; scene='menu'; for(const k in bgmFailed)delete bgmFailed[k]; for(const k in bgmLoading)delete bgmLoading[k]; for(const k in bgmBufs)delete bgmBufs[k]; audioCtx=null; bgmMaster=null; bgmCur=null; bgmFading=[]; bgmWanted=''; bgmUnlocked=false; bgmHalted=false; bgmUnlock(); 'unlocked'`);
  await waitFor(`(bgmCur&&bgmCur.name==='main') || Object.keys(bgmFailed).length>0`, 9000, 200).catch(e => result('bgm-wait-warn', { msg: e.message, state: 'poll failed' }));
  await sleep(400);
  result('bgm-menu', await evalExpr(`({ctxState:audioCtx&&audioCtx.state, cur:bgmCur&&bgmCur.name, want:bgmWanted, bufs:Object.keys(bgmBufs), failed:Object.keys(bgmFailed), master:bgmMaster&&bgmMaster.gain.value})`));
  await evalExpr(`bgmReq('explore'); bgmReq('battle'); bgmReq('boss'); 'decode all'`);
  await waitFor(`Object.keys(bgmBufs).length===4 || Object.keys(bgmFailed).length>0`, 9000, 200).catch(e => result('bgm-all-warn', { msg: e.message }));
  result('bgm-all-buffers', await evalExpr(`({bufs:Object.keys(bgmBufs), failed:Object.keys(bgmFailed), loading:Object.keys(bgmLoading)})`));

  // 3) new run -> prologue
  await evalExpr(`meta=defaultMeta(); saveMeta(); scene='menu'; storyOverlay=null; storyQueue=[]; monoCur=null; monoQueue=[]; guideCur=null; guideQueue=[]; btnMain=null; startRun(); 'started'`);
  await waitFor(`!!storyOverlay`, 4000);
  await sleep(250);
  result('prologue', await evalExpr(`({scene:scene, story:storyOverlay&&{id:storyOverlay.id,idx:storyOverlay.idx,pages:storyOverlay.pages.length}, guideQueue:guideQueue.slice(), guideCur:guideCur, bgmWant:bgmWanted, bgmCur:bgmCur&&bgmCur.name, player:{x:game.player.x,y:game.player.y}, fl:game.floor, enemies:game.enemies.length})`));
  await shot('shot_prologue.png');
  // advance 3 pages + close 4th via real canvas clicks
  const rect = await evalExpr(`(()=>{const r=canvas.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2,w:r.width,h:r.height};})()`);
  for (let i = 0; i < 4; i++) { await clickAt(rect.x, rect.y); await sleep(220); }
  await sleep(300);
  result('after-prologue', await evalExpr(`({overlay:!!storyOverlay, seen:meta.story.seen.prologue, guideCur:guideCur, guideQueue:guideQueue.slice(), barDisp:document.getElementById('guideBar').style.display, key:document.getElementById('guideKey').textContent, text:document.getElementById('guideText').textContent, guideH:document.getElementById('guideBar').offsetHeight, canvasRect:(()=>{const r=canvas.getBoundingClientRect();return {top:r.top,bottom:r.bottom,h:r.height};})(), barRect:(()=>{const r=document.getElementById('guideBar').getBoundingClientRect();return {top:r.top,bottom:r.bottom,h:r.height};})(), innerH:window.innerHeight})`));
  await shot('shot_guide_start.png');

  // 4) move guide: hold d
  await evalExpr(`keys['d']=true; 'd down'`);
  await sleep(1000);
  await evalExpr(`keys['d']=false; 'd up'`);
  await sleep(200);
  result('after-move', await evalExpr(`({done:{...meta.guide.done}, cur:guideCur, queue:guideQueue.slice(), key:document.getElementById('guideKey').textContent, player:{x:game.player.x,y:game.player.y}, _moved:game._guideMoved})`));
  await shot('shot_guide_aim.png');

  // 5) aim via actual fireSword then check guide done
  await evalExpr(`fireSword(game); 'fired'`);
  await sleep(200);
  result('after-aim', await evalExpr(`({aimDone:guideDone('aim'), cur:guideCur, queue:guideQueue.slice()})`));

  // 6) help panel render + buttons
  await evalExpr(`game.showHelp=true; game._pauseHold=false; paused=true; 'help'`);
  await sleep(300);
  result('help', await evalExpr(`({show:game.showHelp, replay:helpReplayBtn, reset:helpGuideResetBtn, key:'help'})`));
  await shot('shot_help.png');
  await evalExpr(`game.showHelp=false; paused=false; 'help closed'`);

  // 7) mono pickup row
  await evalExpr(`triggerStory('firstPill'); 'pill'`);
  await sleep(350);
  result('mono', await evalExpr(`({mono:monoCur&&{id:monoCur.id,t:monoCur.t}, monoDisp:document.getElementById('guideMono').style.display, who:document.getElementById('guideWho').textContent, mtext:document.getElementById('guideMonoText').textContent, barDisp:document.getElementById('guideBar').style.display})`));
  await shot('shot_mono.png');

  // 8) BGM scene switch in run (explore -> battle via fake enemy)
  await sleep(300);
  result('bgm-run', await evalExpr(`({want:bgmWanted, cur:bgmCur&&bgmCur.name, hall:false, master:bgmMaster&&bgmMaster.gain.value, target:bgmVolFor(bgmWanted)})`));
  await evalExpr(`paused=true; game.lockedRoom={}; game.curRoom={cleared:false}; game.enemies=[{dead:false,room:null}]; 'battle set'`);
  await sleep(500);
  result('bgm-battle', await evalExpr(`({want:bgmWanted, cur:bgmCur&&bgmCur.name, faded:bgmFading.length, master:bgmMaster&&bgmMaster.gain.value})`));
  await evalExpr(`game.bossIntro={t:1}; 'boss set'`);
  await sleep(450);
  result('bgm-boss', await evalExpr(`({want:bgmWanted, cur:bgmCur&&bgmCur.name, faded:bgmFading.length, master:bgmMaster&&bgmMaster.gain.value})`));
  await evalExpr(`paused=false; game.bossIntro=null; game.lockedRoom=null; game.curRoom=null; game.enemies=[]; 'cleared battle'`);

  // 9) toggle N / V keys through direct functions + keydown event
  const beforeBgm = await evalExpr(`meta.bgm`);
  await evalExpr(`window.dispatchEvent(new KeyboardEvent('keydown',{key:'n',bubbles:true})); 'n'`);
  await sleep(300);
  result('toggle-n', await evalExpr(`({before:${JSON.stringify(beforeBgm)}, bgm:meta.bgm, saved:JSON.parse(localStorage.getItem('suoyata_save_v1')).bgm})`));
  await evalExpr(`window.dispatchEvent(new KeyboardEvent('keydown',{key:'n',bubbles:true})); 'n2'`);
  await sleep(200);

  // 10) reset guide logic
  await evalExpr(`resetGuide(); 'reset'`);
  await sleep(200);
  result('reset-guide', await evalExpr(`({done:{...meta.guide.done}, muted:meta.guide.muted, cur:guideCur, queue:guideQueue.slice(), moved:game._guideMoved, curId:game._guideCurId})`));

  // 11) story skip / firstDeath from hall flow
  await evalExpr(`scene='hall'; storyOverlay=null; storyQueue=[]; triggerStory('firstDeath'); 'q'`);
  await waitFor(`!!storyOverlay && storyOverlay.id==='firstDeath'`, 3000);
  await sleep(150);
  result('hall-story', await evalExpr(`({id:storyOverlay.id, idx:storyOverlay.idx, t:storyOverlay.t, guideDisp:document.getElementById('guideBar').style.display})`));
  await evalExpr(`window.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true})); 'esc'`);
  await sleep(250);
  result('after-skip', await evalExpr(`({overlay:!!storyOverlay, seen:meta.story.seen.firstDeath, scene:scene})`));

  console.log('ERRORS=' + errors.length + ' LOGS=' + logs.length);
  if (errors.length) { console.log(errors.join('\n---\n')); }
  if (logs.length) { console.log(logs.join('\n')); }
  if (errors.length) process.exitCode = 2;
} catch (e) {
  console.error('BROWSER TEST ERROR:', e.stack || e);
  console.log('ERRORS so far:', errors);
  console.log('LOGS so far:', logs);
  process.exitCode = 1;
} finally {
  try { ws && ws.close(); } catch (e) {}
  try { child.kill(); } catch (e) {}
}
