// 修炼树 Phase 3（圆球版）实机验收：无头 Chrome 加载 锁妖塔.html，开一局（跳过试炼），检查六球转盘、长树动画、悬停预看、状态与事件接线
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9352;
const profile = path.join(os.tmpdir(), 'syta-chrome-gf3-' + Date.now());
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
  await waitFor(`document.readyState==='complete' && typeof loadMeta==='function' && typeof gfTreeBuild==='function'`, 8000);

  // 开一局：走存档槽入口，再把试炼关掉，设成金丹期、灵石充足
  await evalExpr(`localStorage.clear(); meta=defaultMeta(); saveMeta(); scene='menu'; paused=false; storyOverlay=null; storyQueue=[]; openSlots('start'); slotSel=0; slotPrimary(); 'slot'`);
  await waitFor(`!!game && scene==='run'`, 4000);
  await evalExpr(`game.tutorial=false; game._tut=null; storyOverlay=null; storyQueue=[]; game.realm=3; game.lingshi=9999; paused=false; 'run'`);
  await sleep(300);


  // ---- 1. 六球与每棵树的内容 ----
  const geo = await evalExpr(`(()=>{const out={},T=GF_TREE;out.fit=gfTreeFitZoom();
    const inter=(a,b)=>a.x<b.x+b.w-0.01&&b.x<a.x+a.w-0.01&&a.y<b.y+b.h-0.01&&b.y<a.y+a.h-0.01;
    out.trees=GF_TREE_ATTR.map(a=>{const L=gfTreeBuild(a);let ov=0;for(let i=0;i<L.nodes.length;i++)for(let j=i+1;j<L.nodes.length;j++)if(inter(L.nodes[i],L.nodes[j]))ov++;
      return{a,gf:L.nodes.filter(n=>n.kind==='gf').length,gen:L.nodes.filter(n=>n.kind==='ms'&&!(n.m.at&&n.m.at!=='general')).length,attrMs:L.nodes.filter(n=>n.kind==='ms'&&n.m.at===a).length,attrAll:MISHU.filter(m=>m.at===a).length,trunk:L.edges.filter(e=>e.type==='trunk').length,overlap:ov}});
    const L=gfTreeBuild('jin'),xs=L.nodes.map(n=>n.x),xe=L.nodes.map(n=>n.x+n.w),ys=L.nodes.map(n=>n.y),ye=L.nodes.map(n=>n.y+n.h);
    out.bbox=[Math.min(...xs),Math.max(...xe),Math.min(...ys),Math.max(...ye)];out.HALF=T.HALF;out.HEIGHT=T.HEIGHT;out.mishuTotal=MISHU.length;out.ballCount=GF_TREE_ATTR.length;return out})()`);
  console.log('[geo] ' + JSON.stringify(geo));
  ok('六个属性球', geo.ballCount === 6, geo.ballCount);
  ok('每棵树主干 = 8 个境界节点、7 条主干连线', geo.trees.every(t => t.gf === 8 && t.trunk === 7), geo.trees.map(t => [t.gf, t.trunk]));
  ok('每棵树都带全部通用秘术', geo.trees.every(t => t.gen === geo.trees[0].gen && t.gen > 0), geo.trees.map(t => t.gen));
  ok('每棵树包含本系全部秘术', geo.trees.every(t => t.attrMs === t.attrAll), geo.trees.map(t => [t.attrMs, t.attrAll]));
  ok('六棵树合起来覆盖全部秘术', geo.trees.reduce((s, t) => s + t.attrMs, 0) + geo.trees[0].gen === geo.mishuTotal, [geo.trees.reduce((s, t) => s + t.attrMs, 0) + geo.trees[0].gen, geo.mishuTotal]);
  ok('树内节点无重叠', geo.trees.every(t => t.overlap === 0), geo.trees.map(t => t.overlap));
  ok('树在声明范围内（主干±HALF，侧枝可再外伸 40）', geo.bbox[0] >= -geo.HALF-40 && geo.bbox[1] <= geo.HALF+40 && geo.bbox[2] >= -geo.HEIGHT && geo.bbox[3] <= 14, [geo.bbox, geo.HALF, geo.HEIGHT]);
  ok('整树适配缩放在 0.5–1 之间', geo.fit > 0.5 && geo.fit < 1, geo.fit);

  // ---- 2. 打开：本局球在顶上、长树动画 ----
  const open = await evalExpr(`(()=>{meta.gongfaProgress={};meta.mishuProgress={};meta.mishuLearned={};meta.gongfaLearned={};game.gongfaLearnedRun={};game.realm=3;game.lingshi=9999;openGfTree(game);const t=game.gfTree;return{attr:t.attr,rot:t.rot,sel:t.sel,zoom:t.zoom,growT:t.growT,ci:GF_TREE_ATTR.indexOf(t.attr)}})()`);
  console.log('[open] ' + JSON.stringify(open));
  ok('打开时本局（金）球在顶上，默认选中当前境界金系功法', open.attr === 'jin' && open.rot === 0 && open.sel === '3_jin', open);
  ok('打开时视图为整树适配', Math.abs(open.zoom - geo.fit) < 1e-9, [open.zoom, geo.fit]);
  await sleep(120);
  await shot('shot_gf3_growing.png');
  const mid = await evalExpr(`(()=>{const t=game.gfTree,L=gfTreeBuild(t.attr);return{g:t.growT,p0:gfAppear(t,L.byId['0_jin']),p7:gfAppear(t,L.byId['7_jin'])}})()`);
  ok('长树动画：下层先出现、上层后出现', mid.p0 > mid.p7, mid);
  await sleep(1700);
  const grown = await evalExpr(`(()=>{const t=game.gfTree,L=gfTreeBuild(t.attr);return{p:Math.min(...L.nodes.map(n=>gfAppear(t,n))),errors:0}})()`);
  ok('动画结束后所有节点完全出现', grown.p === 1, grown);
  await shot('shot_gf3_grown.png');

  // ---- 3. 点球换系：转到顶上 + 长出新树 ----
  const clickBall = async i => { const c = await evalExpr(`(()=>{const t=game.gfTree,p=gfBallPos(t,${i}),r=canvas.getBoundingClientRect();return{clientX:r.left+p.x/VW*r.width,clientY:r.top+p.y/VH*r.height,x:p.x,y:p.y}})()`); await evalExpr(`canvas.dispatchEvent(new MouseEvent('mousedown',{clientX:${c.clientX},clientY:${c.clientY},bubbles:true}));'ok'`); return c; };
  const tap = async (k, code) => { await key('keydown', k, code); await sleep(90); await key('keyup', k, code); await sleep(50); };
  await clickBall(3);
  await sleep(60);
  const c1 = await evalExpr(`({attr:game.gfTree.attr,sel:game.gfTree.sel,growT:game.gfTree.growT,down:mouse.down,preview:game.gfTree.preview})`);
  ok('点火球 → 切到火系树、选中当前境界火系功法、开始重新长树', c1.attr === 'huo' && c1.sel === '3_huo' && c1.growT < 0.2 && c1.down === false && c1.preview === -1, c1);
  await sleep(800);
  const c2 = await evalExpr(`game.gfTree.rot`);
  const c2m = ((c2 - 3) % 6 + 6) % 6;
  ok('转盘转到火球在顶上（rot≈3）', c2m < 0.08 || c2m > 5.92, c2);
  await sleep(1200);
  await shot('shot_gf3_huo.png');
  await tap('2', 'Digit2');
  const k2 = await evalExpr(`({attr:game.gfTree.attr,sel:game.gfTree.sel})`);
  ok('数字键 2 → 切到木系树', k2.attr === 'mu' && k2.sel === '3_mu', k2);
  await sleep(1200);

  // ---- 4. 悬停预看 ----
  const hoverBall = async (i, ms) => { await evalExpr(`(()=>{const t=game.gfTree,p=gfBallPos(t,${i});mouse.x=p.x;mouse.y=p.y;return 1})()`); await sleep(ms); };
  await hoverBall(5, 400);
  const h1 = await evalExpr(`({attr:game.gfTree.attr,preview:game.gfTree.preview,growT:game.gfTree.growT})`);
  ok('悬停在邪球上 0.4s → 进入预看（本局仍是木）', h1.attr === 'mu' && h1.preview === 5, h1);
  await sleep(900);
  await shot('shot_gf3_preview.png');
  await evalExpr(`mouse.x=60;mouse.y=120;'m'`);
  await sleep(120);
  const h2 = await evalExpr(`({attr:game.gfTree.attr,preview:game.gfTree.preview,growT:game.gfTree.growT})`);
  ok('移开鼠标 → 退出预看，回到本局树并快速重长', h2.attr === 'mu' && h2.preview === -1 && h2.growT < 0.5, h2);
  await sleep(900);
  await hoverBall(1, 400);
  ok('悬停在本局球上不预看', await evalExpr(`game.gfTree.preview`) === -1);
  await evalExpr(`mouse.x=60;mouse.y=120;'m'`);
  // 预看中点那颗球 = 选定
  await hoverBall(4, 400);
  const pv = await evalExpr(`game.gfTree.preview`);
  await clickBall(4);
  await sleep(60);
  const c4 = await evalExpr(`({attr:game.gfTree.attr,preview:game.gfTree.preview,sel:game.gfTree.sel})`);
  ok('预看中点那颗球 → 直接选定（土）', pv === 4 && c4.attr === 'tu' && c4.preview === -1 && c4.sel === '3_tu', [pv, c4]);
  await tap('2', 'Digit2');
  await sleep(1000);

  // ---- 5. 节点交互：点选 / 双击修炼 / E / 拖动 / 滚轮 / G / ESC ----
  await evalExpr(`meta.gongfaProgress={};meta.gongfaProgress['3_mu']=JINGJIE[3].full;game.gfTree.sel=null;'v'`);
  const nodeCenter = id => `(()=>{const t=game.gfTree,n=gfTreeBuild(t.attr).byId[${JSON.stringify(id)}],p=gfW2S(t,n.cx,n.cy),r=canvas.getBoundingClientRect();return{clientX:r.left+p.x/VW*r.width,clientY:r.top+p.y/VH*r.height,x:p.x,y:p.y}})()`;
  const clickNode = async id => { const c = await evalExpr(nodeCenter(id)); await evalExpr(`canvas.dispatchEvent(new MouseEvent('mousedown',{clientX:${c.clientX},clientY:${c.clientY},bubbles:true}));'ok'`); return c; };
  const hit1 = await clickNode('3_mu'); await sleep(60);
  const s1 = await evalExpr(`({sel:game.gfTree.sel,down:mouse.down})`);
  ok('点节点 → 选中且不进入拖动', s1.sel === '3_mu' && s1.down === false, [s1, hit1]);
  await clickNode('3_mu'); await sleep(150);
  const tr = await evalExpr(`({tree:!!game.gfTree,learned:!!(game.gongfaLearnedRun&&game.gongfaLearnedRun['3_mu']),ls:game.lingshi,intro:game.intro?game.intro.kind:null})`);
  ok('双击可修炼节点 → 修成并关闭修炼树、弹介绍卡', tr.tree === false && tr.learned === true && tr.ls < 9999 && !!tr.intro, tr);
  await evalExpr(`game.intro=null;storyOverlay=null;storyQueue=[];openGfTree(game);'v'`);
  await sleep(300);
  ok('修成木系后，本局金环跟到木球（runGongfaAttr）', await evalExpr(`runGongfaAttr(game)`) === 'mu' && await evalExpr(`game.gfTree.attr`) === 'mu');
  // E：已修节点 → 不扣灵石、给原因
  const e0 = await evalExpr(`game.lingshi`);
  await evalExpr(`game.gfTree.sel='3_mu';'v'`);
  await tap('e', 'KeyE');
  const e1 = await evalExpr(`({tree:!!game.gfTree,ls:game.lingshi,msg:game.gfTree&&game.gfTree.msg})`);
  ok('对已修节点按 E → 不扣灵石、树不关、给出原因', e1.tree === true && e1.ls === e0 && !!e1.msg, e1);
  // 异系：本局已定木，金系节点标异系
  await evalExpr(`meta.gongfaProgress['3_jin']=JINGJIE[3].full;'v'`);
  const yi = await evalExpr(`gfNodeStatus(game,'3_jin').s`);
  ok('本局已定木后金系节点标「异系」', yi === '异系', yi);
  // 方向键：从 3_mu 向上应到 4_mu
  await tap('ArrowUp', 'ArrowUp');
  ok('↑ 从当前境界功法跳到上一层', await evalExpr(`game.gfTree.sel`) === '4_mu', await evalExpr(`game.gfTree.sel`));
  // 拖动平移：视口左侧空白处按下，鼠标右移 40px → panx +40
  const pan0 = await evalExpr(`game.gfTree.panx`);
  await evalExpr(`(()=>{const r=canvas.getBoundingClientRect();mouse.x=60;mouse.y=120;canvas.dispatchEvent(new MouseEvent('mousedown',{clientX:r.left+60/VW*r.width,clientY:r.top+120/VH*r.height,bubbles:true}));return 1})()`);
  await evalExpr(`mouse.x+=40;'m'`);
  await sleep(80);
  const dr = await evalExpr(`({panx:game.gfTree.panx,drag:!!game.gfTree.drag,down:mouse.down})`);
  await evalExpr(`window.dispatchEvent(new MouseEvent('mouseup',{bubbles:true}));'u'`);
  await sleep(60);
  const dr2 = await evalExpr(`({drag:!!game.gfTree.drag,down:mouse.down})`);
  ok('空白处按下并右移 → 视图平移 40px', Math.abs(dr.panx - pan0 - 40) < 0.5 && dr.down === true, [dr, pan0]);
  ok('mouseup 后结束拖动', dr2.drag === false && dr2.down === false, dr2);
  // 滚轮缩放：放大后节点仍可命中；修炼树打开时滚轮不切道具栏
  const itemSel = await evalExpr(`game.player.selItem`);
  const z0 = await evalExpr(`game.gfTree.zoom`);
  await evalExpr(`mouse.x=284;mouse.y=120;window.dispatchEvent(new WheelEvent('wheel',{deltaY:-120,bubbles:true,cancelable:true}));'w'`);
  await sleep(60);
  const z1 = await evalExpr(`game.gfTree.zoom`);
  await evalExpr(`window.dispatchEvent(new WheelEvent('wheel',{deltaY:120,bubbles:true,cancelable:true}));window.dispatchEvent(new WheelEvent('wheel',{deltaY:120,bubbles:true,cancelable:true}));'w'`);
  await sleep(60);
  const z2 = await evalExpr(`game.gfTree.zoom`);
  ok('滚轮上=放大、下=缩小（不小于整树适配）', z1 > z0 && z2 < z1 && z2 >= geo.fit - 1e-9, [z0, z1, z2]);
  ok('修炼树打开时滚轮不切道具栏', await evalExpr(`game.player.selItem`) === itemSel, itemSel);
  await evalExpr(`game.gfTree.sel='4_mu';'v'`);
  await tap('f', 'KeyF');
  const f1 = await evalExpr(`({sel:game.gfTree.sel,zoom:game.gfTree.zoom,panx:game.gfTree.panx})`);
  ok('F → 回当前境界并复位视图', f1.sel === '3_mu' && Math.abs(f1.zoom - geo.fit) < 1e-9 && f1.panx === 0, f1);
  // G 关闭；ESC 关闭但不暂停
  await tap('g', 'KeyG');
  ok('G 关闭修炼树', await evalExpr(`game.gfTree`) === null);
  await evalExpr(`openGfTree(game);'v'`);
  await tap('Escape', 'Escape');
  const esc = await evalExpr(`({tree:!!game.gfTree,paused})`);
  ok('ESC 关闭修炼树且不触发暂停', esc.tree === false && esc.paused === false, esc);
  ok('全程无未捕获异常', errors.length === 0, errors.slice(0, 2));
  console.log('[console-warn] ' + JSON.stringify(logs.slice(0, 5)));
  console.log(`SUMMARY pass=${pass} fail=${fails.length} ${fails.join(' | ')}`);
  process.exitCode = fails.length ? 1 : 0;
} catch (e) {
  console.log('[ERROR] ' + (e && e.stack || e));
  console.log(`SUMMARY pass=${pass} fail=${fails.length + 1} exception`);
  process.exitCode = 1;
} finally {
  try { ws && ws.close(); } catch (e) {}
  try { child.kill(); } catch (e) {}
  await sleep(300);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
}
