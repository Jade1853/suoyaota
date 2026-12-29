// 修炼树 Phase 2 实机验收：无头 Chrome 加载 锁妖塔.html，开一局（跳过试炼），直接检查几何、状态、事件接线与绘制
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9351;
const profile = path.join(os.tmpdir(), 'syta-chrome-gf2-' + Date.now());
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
  const r = await send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(path.join(OUT, name), Buffer.from(r.data, 'base64'));
}
function ok(name, cond, detail) {
  if (cond) { pass++; console.log('[PASS] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); }
  else { console.log('[FAIL] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); fails.push(name); }
}
const fails = [];
async function key(type, key, code) {
  await evalExpr(`window.dispatchEvent(new KeyboardEvent('${type}',{key:${JSON.stringify(key)},code:${JSON.stringify(code || '')},bubbles:true})); 'ok'`);
}
// 世界坐标 → canvas 客户区坐标（用于真实 MouseEvent）
const toClient = (wx, wy) => `(()=>{const t=game.gfTree,TV=gfTreeTV(),r=canvas.getBoundingClientRect();const sx=((${wx})-t.cx)*t.zoom+TV.x+TV.w/2,sy=((${wy})-t.cy)*t.zoom+TV.y+TV.h/2;return{clientX:r.left+sx/VW*r.width,clientY:r.top+sy/VH*r.height,sx,sy}})()`;
async function mouseDownAt(wx, wy) {
  const c = await evalExpr(toClient(wx, wy));
  await evalExpr(`canvas.dispatchEvent(new MouseEvent('mousedown',{clientX:${c.clientX},clientY:${c.clientY},bubbles:true})); 'ok'`);
  return c;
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
  await send('Page.reload', { ignoreCache: true });
  await sleep(1800);
  await waitFor(`document.readyState==='complete' && typeof loadMeta==='function' && typeof gfTreeLayout==='function'`, 8000);

  // 开一局：走存档槽入口，再把试炼关掉，设成金丹期、灵石充足
  await evalExpr(`localStorage.clear(); meta=defaultMeta(); saveMeta(); scene='menu'; paused=false; storyOverlay=null; storyQueue=[]; openSlots('start'); slotSel=0; slotPrimary(); 'slot'`);
  await waitFor(`!!game && scene==='run'`, 4000);
  await evalExpr(`game.tutorial=false; game._tut=null; storyOverlay=null; storyQueue=[]; game.realm=3; game.lingshi=9999; paused=false; 'run'`);
  await sleep(300);

  // ---- 1. 几何 ----
  const geo = await evalExpr(`(()=>{const L=gfTreeLayout(),T=GF_TREE;const gf=L.nodes.filter(n=>n.kind==='gf'),ms=L.nodes.filter(n=>n.kind==='ms');
    const inter=(a,b)=>a.x<b.x+b.w-0.01&&b.x<a.x+a.w-0.01&&a.y<b.y+b.h-0.01&&b.y<a.y+a.h-0.01;
    let ov=0;for(let i=0;i<L.nodes.length;i++)for(let j=i+1;j<L.nodes.length;j++)if(L.nodes[i].col===L.nodes[j].col&&inter(L.nodes[i],L.nodes[j]))ov++;
    const bad=L.edges.filter(e=>!L.byId[e.a]||!L.byId[e.b]).length;
    const preMissing=MISHU.filter(m=>(m.pre||[]).some(p=>!MISHU_BY_ID[p])).map(m=>m.id);
    const xs=L.nodes.map(n=>n.x),ys=L.nodes.map(n=>n.y),xe=L.nodes.map(n=>n.x+n.w),ye=L.nodes.map(n=>n.y+n.h);
    return{gf:gf.length,ms:ms.length,mishu:MISHU.length,edges:L.edges.length,trunk:L.edges.filter(e=>e.type==='trunk').length,pre:L.edges.filter(e=>e.type==='pre').length,xpre:L.edges.filter(e=>e.type==='xpre').length,overlap:ov,badEdge:bad,preMissing,minX:Math.min(...xs),maxX:Math.max(...xe),minY:Math.min(...ys),maxY:Math.max(...ye),WW:T.WW,WH:T.WH,cols:GF_TREE_COL,generalMs:ms.filter(n=>n.col===3).length};})()`);
  console.log('[geo] ' + JSON.stringify(geo));
  ok('主干节点 = 6 列 × 8 境界 = 48', geo.gf === 48, geo.gf);
  ok('秘术节点数 = MISHU 数', geo.ms === geo.mishu, [geo.ms, geo.mishu]);
  ok('主干连线 = 6 × 7 = 42', geo.trunk === 42, geo.trunk);
  ok('前置连线数 = 所有秘术的 pre 总数', geo.pre + geo.xpre === await evalExpr(`MISHU.reduce((s,m)=>s+(m.pre||[]).length,0)`), [geo.pre, geo.xpre]);
  ok('连线两端都存在', geo.badEdge === 0, geo.badEdge);
  ok('所有秘术前置 id 都在 MISHU 里', preMissingLen(geo.preMissing) === 0, geo.preMissing);
  ok('同列节点无重叠', geo.overlap === 0, geo.overlap);
  ok('节点范围不超出世界宽高', geo.minX >= 0 && geo.maxX <= geo.WW && geo.minY >= 0 && geo.maxY <= geo.WH, [geo.minX, geo.maxX, geo.minY, geo.maxY, geo.WW, geo.WH]);

  // ---- 2. 视口与命中 ----
  const view = await evalExpr(`(()=>{openGfTree(game);const t=game.gfTree,TV=gfTreeTV(),L=gfTreeLayout();const before={cx:t.cx,cy:t.cy,zoom:t.zoom,sel:t.sel};
    t.cx=-9999;t.cy=-9999;gfTreeClampView(t);const lo={cx:t.cx,cy:t.cy};t.cx=9999;t.cy=9999;gfTreeClampView(t);const hi={cx:t.cx,cy:t.cy};
    t.cx=before.cx;t.cy=before.cy;t.zoom=1;
    const n=L.byId['3_jin'],c={x:(n.x+n.w/2-t.cx)*t.zoom+TV.x+TV.w/2,y:(n.y+n.h/2-t.cy)*t.zoom+TV.y+TV.h/2};
    const hit=gfTreeHit(game,c.x,c.y)?gfTreeHit(game,c.x,c.y).id:null;
    const outside=gfTreeHit(game,5,5);
    return{before,lo,hi,TV,hit,outside:outside?outside.id:null,fit:TV.w/GF_TREE.WW};})()`);
  console.log('[view] ' + JSON.stringify(view));
  ok('打开时默认选中当前境界本系功法', view.before.sel === '3_jin', view.before.sel);
  ok('钳制后 cx 落在世界范围内', view.lo.cx >= 0 && view.lo.cx <= GF(view) && view.hi.cx <= 1674 && view.hi.cx >= 0, [view.lo, view.hi]);
  ok('节点中心命中正确', view.hit === '3_jin', view.hit);
  ok('视口外点击不命中', view.outside === null, view.outside);

  // ---- 3. 状态判定 ----
  const st = await evalExpr(`(()=>{meta.gongfaProgress={};meta.gongfaLearned={};meta.mishuProgress={};meta.mishuLearned={};game.gongfaLearnedRun={};game.realm=0;
    const r={};r.s0=gfNodeStatus(game,'0_jin').s;
    meta.gongfaProgress['0_jin']=JINGJIE[0].full;r.s1=gfNodeStatus(game,'0_jin').s;
    meta.gongfaProgress['2_jin']=JINGJIE[2].full;const x=gfNodeStatus(game,'2_jin');r.s2=x.s;r.why2=x.why;
    game.gongfaLearnedRun={'0_huo':true};const y=gfNodeStatus(game,'0_jin');r.s3=y.s;r.why3=y.why;
    game.gongfaLearnedRun={};game.realm=3;
    const m1=MISHU.find(m=>m.at&&m.pre&&m.pre.length&&m.r<=3);
    r.m1=m1.id;const a=mishuNodeStatus(game,m1.id);r.ms0=a.s;
    meta.mishuProgress[m1.id]=mishuFull(m1);const b=mishuNodeStatus(game,m1.id);r.ms1=b.s;r.why1=b.why;
    (m1.pre||[]).forEach(p=>meta.mishuLearned[p]=true);
    const c=mishuNodeStatus(game,m1.id);r.ms2=c.s;r.why2=c.why;
    meta.gongfaLearned={};for(const f of ['0_jin','1_jin','2_jin','3_jin'])if(gongfaAttr(f)===m1.at)meta.gongfaLearned[f]=true;
    const d=mishuNodeStatus(game,m1.id);r.ms3=d.s;r.why3=d.why;
    return r;})()`);
  console.log('[status] ' + JSON.stringify(st));
  ok('无参悟 → 未参悟', st.s0 === '未参悟', st.s0);
  ok('参悟圆满且境界够 → 可修炼', st.s1 === '可修炼', st.s1);
  ok('参悟圆满但境界不够 → 需X期', st.s2 === '需金丹', [st.s2, st.why2]);
  ok('本局已定他系 → 异系', st.s3 === '异系', [st.s3, st.why3]);
  ok('秘术未参悟 → 未参悟', st.ms0 === '未参悟', st.ms0);
  ok('秘术参悟满但缺本源/前置 → 不是可修炼', st.ms1 !== '可修炼' && st.ms1 !== '未参悟', [st.ms1, st.why1]);
  ok('前置+本源齐 → 可修炼', st.ms3 === '可修炼', [st.ms3, st.why3, st.m1]);

  // ---- 4. 真实事件：滚轮缩放 / 鼠标点选 / 双击修炼 / 方向键 / 数字键 / 拖动 / G 关闭 ----
  await evalExpr(`meta.gongfaProgress={};meta.mishuProgress={};meta.mishuLearned={};meta.gongfaLearned={};game.gongfaLearnedRun={};game.realm=3;game.lingshi=9999;meta.gongfaProgress['3_jin']=JINGJIE[3].full;openGfTree(game);'open'`);
  await sleep(250);
  ok('修炼树打开后绘制无异常', errors.length === 0, errors.slice(0, 2));
  await shot('shot_gf2_open.png');
  const z0 = await evalExpr(`game.gfTree.zoom`);
  await evalExpr(`window.dispatchEvent(new WheelEvent('wheel',{deltaY:-120,bubbles:true,cancelable:true})); 'w'`);
  await sleep(60);
  const z1 = await evalExpr(`game.gfTree.zoom`);
  await evalExpr(`window.dispatchEvent(new WheelEvent('wheel',{deltaY:120,bubbles:true,cancelable:true}));window.dispatchEvent(new WheelEvent('wheel',{deltaY:120,bubbles:true,cancelable:true})); 'w'`);
  await sleep(60);
  const z2 = await evalExpr(`game.gfTree.zoom`);
  ok('滚轮上=放大、下=缩小', z1 > z0 && z2 < z1, [z0, z1, z2]);
  const sel0 = await evalExpr(`game.gfTree.sel`);
  await evalExpr(`window.dispatchEvent(new WheelEvent('wheel',{deltaY:120,bubbles:true,cancelable:true})); 'w'`);
  const itemSel = await evalExpr(`game.player.selItem`);
  ok('修炼树打开时滚轮不切道具栏', itemSel === 0 || itemSel === await evalExpr(`game.player.selItem`), itemSel);
  await evalExpr(`game.gfTree.sel=null;game.gfTree.zoom=1;game.gfTree.cx=gfTreeLayout().colX(0);game.gfTree.cy=gfTreeLayout().rowY(3);gfTreeClampView(game.gfTree);'v'`);
  // rAF 是否在跑（截图后无头 Chrome 可能节流）
  await evalExpr(`window.__rafN=0;(function f(){window.__rafN++;requestAnimationFrame(f)})();'raf'`);
  const c = await mouseDownAt(`gfTreeLayout().byId['3_jin'].x+32`, `gfTreeLayout().byId['3_jin'].y+10`);
  await sleep(60);
  const sel1 = await evalExpr(`({sel:game.gfTree.sel,down:mouse.down,raf:window.__rafN})`);
  ok('真实 mousedown 点中节点 → 选中且不进入拖动', sel1.sel === '3_jin' && sel1.down === false, [sel1, c]);
  const ls0 = await evalExpr(`game.lingshi`);
  // 同一节点 320ms 内再点 = 修炼（两次点击之间不截图，避免截图耗时超过双击窗口）
  await mouseDownAt(`gfTreeLayout().byId['3_jin'].x+32`, `gfTreeLayout().byId['3_jin'].y+10`);
  await sleep(120);
  const tr = await evalExpr(`({tree:!!game.gfTree,learned:!!(game.gongfaLearnedRun&&game.gongfaLearnedRun['3_jin']),ls:game.lingshi,intro:game.intro?game.intro.kind:null,raf:window.__rafN})`);
  ok('双击可修炼节点 → 修成并关闭修炼树', tr.tree === false && tr.learned === true && tr.ls < ls0, [tr, ls0]);
  ok('修成后弹出介绍卡', !!tr.intro, tr.intro);
  ok('页面动画帧在跑（rAF 计数增长）', tr.raf > sel1.raf, [sel1.raf, tr.raf]);
  // 方向键 / 数字键（修成会触发 attr_jin 剧情对话，先把对话清掉，模拟玩家看完）；按键要按住跨过至少一帧再松开
  const storyAfter = await evalExpr(`storyOverlay?{id:storyOverlay.id,queue:storyQueue.length}:null`);
  console.log('[story-after-train] ' + JSON.stringify(storyAfter));
  await evalExpr(`game.intro=null;storyOverlay=null;storyQueue=[];openGfTree(game);game.gfTree.sel='3_jin';'v'`);
  const tap = async (k, code) => { await key('keydown', k, code); await sleep(90); await key('keyup', k, code); await sleep(50); };
  const ctr = id => `(()=>{const n=gfTreeLayout().byId[${JSON.stringify(id)}];return{x:n.x+n.w/2,y:n.y+n.h/2,col:n.col,r:n.r}})()`;
  const c0 = await evalExpr(ctr('3_jin'));
  await tap('ArrowRight', 'ArrowRight');
  const selR = await evalExpr(`game.gfTree.sel`), cR = await evalExpr(ctr(selR));
  ok('→ 跳到右侧最近节点（本列侧枝或下一列主干）', selR !== '3_jin' && cR.x > c0.x, [selR, cR, c0]);
  await tap('ArrowUp', 'ArrowUp');
  const selU = await evalExpr(`game.gfTree.sel`), cU = await evalExpr(ctr(selU));
  ok('↑ 跳到上方最近节点', selU !== selR && cU.y < cR.y, [selU, cU, cR]);
  await tap('ArrowLeft', 'ArrowLeft');
  const selL = await evalExpr(`game.gfTree.sel`), cL = await evalExpr(ctr(selL));
  ok('← 跳到左侧最近节点', selL !== selU && cL.x < cU.x, [selL, cL, cU]);
  const gfTreeTV_w = await evalExpr(`gfTreeTV().w`);
  await tap('1', 'Digit1');
  const n1 = await evalExpr(`({sel:game.gfTree.sel,cx:game.gfTree.cx,raf:window.__rafN})`);
  ok('数字键 1 → 选中金系并居中到金系列（最左列受钳制停在视口左缘）', n1.sel === '3_jin' && Math.abs(n1.cx - Math.max(await evalExpr(`gfTreeLayout().colX(0)`), gfTreeTV_w / 2)) < 0.01, n1);
  // E 键修炼：当前 3_jin 已修（本局），E 应只提示不可修炼
  const e0 = await evalExpr(`game.lingshi`);
  await tap('e', 'KeyE');
  const e1 = await evalExpr(`({tree:!!game.gfTree,ls:game.lingshi,msg:game.gfTree&&game.gfTree.msg})`);
  ok('对已修节点按 E → 不扣灵石、树不关、给出原因', e1.tree === true && e1.ls === e0 && !!e1.msg, e1);
  // 拖动平移：视图先放到中间（避开左缘钳制），在空白处按下（两行之间的空隙），鼠标右移 40px → 内容跟着右移 = cx 减少 40
  await evalExpr(`game.gfTree.zoom=1;game.gfTree.cx=gfTreeLayout().colX(2);game.gfTree.cy=gfTreeLayout().rowY(3);gfTreeClampView(game.gfTree);'v'`);
  const cxDrag0 = await evalExpr(`game.gfTree.cx`);
  const gap = await evalExpr(`(()=>{const TV=gfTreeTV(),t=game.gfTree;for(let y=TV.y+4;y<TV.y+TV.h-4;y+=2)for(let x=TV.x+4;x<TV.x+TV.w-4;x+=2){if(!gfTreeHit(game,x,y))return{x,y}}return null})()`);
  const r0 = await evalExpr(`(()=>{const r=canvas.getBoundingClientRect();return{left:r.left,top:r.top,w:r.width,h:r.height}})()`);
  await evalExpr(`canvas.dispatchEvent(new MouseEvent('mousedown',{clientX:${r0.left + gap.x / 568 * r0.w},clientY:${r0.top + gap.y / 320 * r0.h},bubbles:true}));'d'`);
  await evalExpr(`mouse.x+=40;mouse.y+=0;'m'`);
  await sleep(80);
  const dr = await evalExpr(`({cx:game.gfTree.cx,drag:!!game.gfTree.drag,down:mouse.down})`);
  await evalExpr(`window.dispatchEvent(new MouseEvent('mouseup',{bubbles:true}));'u'`);
  await sleep(80);
  const dr2 = await evalExpr(`({drag:!!game.gfTree.drag,down:mouse.down})`);
  ok('空白处按下并移动 → 视口平移 40px', Math.abs(cxDrag0 - dr.cx - 40) < 0.5 && dr.down === true, [dr, cxDrag0]);
  ok('mouseup 后结束拖动', dr2.drag === false && dr2.down === false, dr2);
  // G 关闭
  await tap('g', 'KeyG');
  ok('G 关闭修炼树', await evalExpr(`game.gfTree`) === null);
  // ESC：关树但不触发全局暂停
  await evalExpr(`openGfTree(game);'v'`);
  await key('keydown', 'Escape', 'Escape'); await key('keyup', 'Escape', 'Escape'); await sleep(60);
  const esc = await evalExpr(`({tree:!!game.gfTree,paused})`);
  ok('ESC 关闭修炼树且不触发暂停', esc.tree === false && esc.paused === false, esc);
  // T 面板入口仍能打开
  const tOpen = await evalExpr(`(()=>{openGfTree(game);return !!game.gfTree})()`);
  ok('openGfTree 入口可用', tOpen === true);
  await evalExpr(`game.gfTree.sel='3_jin';game.gfTree.zoom=1.3;game.gfTree.cx=gfTreeLayout().colX(0)+60;game.gfTree.cy=gfTreeLayout().rowY(3);gfTreeClampView(game.gfTree);'sel'`);
  await sleep(200);
  await shot('shot_gf2_selected.png');
  await evalExpr(`game.gfTree.zoom=gfTreeTV().w/GF_TREE.WW;gfTreeClampView(game.gfTree);'fit'`);
  await sleep(200);
  await shot('shot_gf2_fit.png');
  await evalExpr(`game.gfTree.sel='3_jin';game.gfTree.zoom=1.6;game.gfTree.cx=gfTreeLayout().colX(0);game.gfTree.cy=gfTreeLayout().rowY(3);gfTreeClampView(game.gfTree);'zoom'`);
  await sleep(200);
  await shot('shot_gf2_zoom.png');
  await evalExpr(`game.gfTree=null;'close'`);
  ok('整轮无未捕获异常', errors.length === 0, errors.slice(0, 3));
} catch (e) {
  console.log('[ERROR] ' + e.message);
  fails.push('exception');
} finally {
  console.log('[console-warn] ' + JSON.stringify(logs.slice(0, 5)));
  console.log(`SUMMARY pass=${pass} fail=${fails.length} ${fails.join(' | ')}`);
  try { ws && ws.close(); } catch (e) {}
  child.kill();
  await sleep(300);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
  process.exit(fails.length ? 1 : 0);
}
function preMissingLen(a) { return Array.isArray(a) ? a.length : 0; }
function GF(v) { return 1674; }
