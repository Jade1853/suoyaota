// 修炼树 Phase 5（侧枝按需展开）实机验收 = Phase 4 全部用例 + 展开/收起用例：无头 Chrome 加载 锁妖塔.html，开一局（跳过试炼），检查侧边属性星列、点节点推近、F 回整树、拖动、滚轮、换系、预看、修炼与事件接线
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9372;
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
async function shot(name) {
  await sleep(160);
  const r = await send('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync(path.join(OUT, name), Buffer.from(r.data, 'base64'));
}
function ok(name, cond, detail) {
  if (cond) { pass++; console.log('[PASS] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); }
  else { console.log('[FAIL] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); fails.push(name); }
}
async function key(type, key, code) {
  await evalExpr(`window.dispatchEvent(new KeyboardEvent('${type}',{key:${JSON.stringify(key)},code:${JSON.stringify(code || '')},bubbles:true})); 'ok'`);
}
// 无头 Chrome 帧率不稳：按键多按一会儿，保证至少被一帧看到
async function tap(k) { await key('keydown', k); await sleep(220); await key('keyup', k); await sleep(60); }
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
  await send('Page.reload', { ignoreCache: true });
  await sleep(1800);
  await waitFor(`document.readyState==='complete' && typeof loadMeta==='function' && typeof gfTreeBuild==='function' && typeof gfW2S==='function'`, 8000);

  // 开一局：走存档槽入口，再把试炼关掉，设成金丹期、灵石充足
  await evalExpr(`localStorage.clear(); meta=defaultMeta(); saveMeta(); scene='menu'; paused=false; storyOverlay=null; storyQueue=[]; openSlots('start'); slotSel=0; slotPrimary(); 'slot'`);
  await waitFor(`!!game && scene==='run'`, 4000);
  await evalExpr(`game.tutorial=false; game._tut=null; storyOverlay=null; storyQueue=[]; game.realm=3; game.lingshi=9999; paused=false; 'run'`);
  await sleep(300);
  // 游戏主循环用 try/catch 吞掉绘制异常（画面只显示「运行出错」），CDP 看不到：钩住 createRadialGradient 记下非有限参数
  await evalExpr(`(()=>{const o=CanvasRenderingContext2D.prototype.createRadialGradient;window.__gfBad=[];CanvasRenderingContext2D.prototype.createRadialGradient=function(...a){if(a.some(v=>typeof v==='number'&&!Number.isFinite(v)))window.__gfBad.push(a.map(v=>Number.isFinite(v)?+v.toFixed(1):String(v)).join(','));return o.apply(this,a)};return 'hooked'})()`);

  // ---- 1. 几何：侧边一列六星、整树放进视口、同层秘术不重叠 ----
  const geo = await evalExpr(`(()=>{const out={},T=GF_TREE;
    out.fit=+gfTreeFitZoom().toFixed(3);
    out.ballCol=[...Array(6)].every((_,i)=>Math.abs(gfBallPos({time:0},i).x-T.BX.x)<0.01);
    out.ballTop=gfBallPos({time:0},0).y-T.BX.R;out.ballBottom=gfBallPos({time:0},5).y+T.BX.R;out.ballRight=T.BX.x+T.BX.R+3;
    out.tree={};
    for(const a of GF_TREE_ATTR){const L=gfTreeBuild(a);const t={cam:{cx:T.WC.x,cy:T.WC.y,zoom:out.fit}};
      const pts=L.nodes.map(n=>gfStar(n)).map(s=>gfW2S(t,s.x,s.y));
      const xs=pts.map(p=>p.x),ys=pts.map(p=>p.y);
      const labels=L.nodes.filter(n=>n.kind==='ms').map(n=>{const s=gfStar(n),p=gfW2S(t,s.x,s.y);return{n,side:n.side,x:p.x,r:(s.r+5)*out.fit}});
      let overlap=0;for(let i=0;i<labels.length;i++)for(let j=i+1;j<labels.length;j++){const A=labels[i],B=labels[j];if(A.n.r!==B.n.r||A.side!==B.side)continue;
        // 同层同侧：星点间距要够放两个标签（标签在最外侧星点之外）
        if(Math.abs(A.x-B.x)<20)overlap++;}
      out.tree[a]={trunk:L.nodes.filter(n=>n.kind==='gf').length,ms:L.nodes.filter(n=>n.kind==='ms').length,trunkEdges:L.edges.filter(e=>e.type==='trunk').length,
        minx:+Math.min(...xs).toFixed(1),maxx:+Math.max(...xs).toFixed(1),miny:+Math.min(...ys).toFixed(1),maxy:+Math.max(...ys).toFixed(1),overlap};
    }
    return out})()`);
  ok('六颗属性星在同一竖列', geo.ballCol, geo);
  ok('属性星列在视口左侧不与视口重叠', geo.ballRight <= 70, { top: geo.ballTop, bottom: geo.ballBottom, right: geo.ballRight });
  for (const a of ['jin', 'mu', 'shui', 'huo', 'tu', 'xie']) {
    const t = geo.tree[a];
    ok(`树 ${a}: 8 主干 + 7 主干边`, t.trunk === 8 && t.trunkEdges === 7, t);
    ok(`树 ${a}: 整树在视口内`, t.minx >= 70 && t.maxx <= 376 && t.miny >= 40 && t.maxy <= 298, t);
    ok(`树 ${a}: 同层秘术不重叠`, t.overlap === 0, t);
  }
  ok('滚轮缩放下限 = 整树适配', geo.fit > 0.9 && geo.fit <= 1, geo.fit);

  // ---- 2. 打开：长树动画、镜头在整树 ----
  await evalExpr(`openGfTree(game); 'open'`);
  await sleep(120);
  const opened = await evalExpr(`(()=>{const t=game.gfTree;return{zoom:+t.cam.zoom.toFixed(3),growT:+t.growT.toFixed(2),cx:t.cam.cx,cy:+t.cam.cy.toFixed(1),fit:+gfTreeFitZoom().toFixed(3),paused,sel:t.sel}})()`);
  ok('打开时镜头 = 整树适配', Math.abs(opened.zoom - opened.fit) < 1e-6 && opened.cx === 0, opened);
  ok('打开时树正在长（growT 从 -0.3 起递增）', opened.growT > -0.3 && opened.growT < 0.3, opened.growT);
  ok('打开树不暂停游戏', opened.paused === false, opened.paused);
  ok('默认选中本局境界的主干', opened.sel === '3_' + opened.sel.split('_')[1], opened.sel);
  await shot('shot_gf4_growing.png');
  await sleep(1400);
  const grown = await evalExpr(`(()=>{const t=game.gfTree;return{appear:gfTreeBuild(t.attr).nodes.map(n=>gfAppear(t,n)).filter(v=>v<1).length,sel:t.sel}})()`);
  ok('1.4s 后全部节点出现', grown.appear === 0, grown);
  await shot('shot_gf4_grown.png');

  // ---- 3. 点侧边第 3 颗星（水）：换系 + 镜头回整树 ----
  await clickBall(2);
  const c1 = await evalExpr(`(()=>{const t=game.gfTree;return{attr:t.attr,zoom:+t.cam.zoom.toFixed(3),fit:+gfTreeFitZoom().toFixed(3),growT:+t.growT.toFixed(2),fast:t.growFast,sel:t.sel}})()`);
  ok('点水星 → 切到水道', c1.attr === 'shui', c1);
  ok('换系后镜头回整树', Math.abs(c1.zoom - c1.fit) < 1e-6, c1);
  ok('换到别的系 → 完整长树动画', c1.fast === false && c1.growT < 1, c1);
  ok('换系后选中本局境界的水主干', c1.sel === '3_shui', c1.sel);
  await sleep(600);

  // ---- 4. 数字键换系 ----
  await tap('4');
  const c2 = await evalExpr(`game.gfTree.attr`);
  ok('按 4 → 切到火道（金木水火土邪顺序）', c2 === 'huo', c2);

  // ---- 5. 悬停预看：停在本局之外的星上 → 预看那棵树；移开 → 回来 ----
  await evalExpr(`game.gongfaLearnedRun={'0_jin':true}; game.gfTree.attr='jin'; game.gfTree.sel='3_jin'; gfTreeFit(game.gfTree); 'jin'`);
  await sleep(100);
  const p3 = await evalExpr(`(()=>{const p=gfBallPos(game.gfTree,4);return{sx:p.x,sy:p.y}})()`);
  await mouseEv('mousemove', p3.sx - 20, p3.sy); await sleep(30);
  await mouseEv('mousemove', p3.sx, p3.sy);
  await sleep(260);
  const pv = await evalExpr(`({preview:game.gfTree.preview,attr:game.gfTree.attr,ci:GF_TREE_ATTR.indexOf(runGongfaAttr(game)||game.gfTree.attr)})`);
  ok('悬停土星 0.25s → 预看土道（本局仍是金）', pv.preview === 4 && pv.attr === 'jin' && pv.ci === 0, pv);
  await shot('shot_gf4_preview.png');
  await mouseEv('mousemove', 300, 20); await sleep(120);
  const pv2 = await evalExpr(`game.gfTree.preview`);
  ok('移开 → 退出预看', pv2 === -1, pv2);
  // 本局那颗星不预看
  await mouseEv('mousemove', 200, 20); await sleep(30);
  const p0 = await evalExpr(`(()=>{const p=gfBallPos(game.gfTree,0);return{sx:p.x,sy:p.y}})()`);
  await mouseEv('mousemove', p0.sx - 20, p0.sy); await sleep(30);
  await mouseEv('mousemove', p0.sx, p0.sy); await sleep(300);
  const pv3 = await evalExpr(`game.gfTree.preview`);
  ok('悬停本局金星不预看', pv3 === -1, pv3);
  await mouseEv('mousemove', 200, 20); await sleep(80);

  // ---- 6. 点节点 → 镜头推近到该节点 ----
  await clickNode('5_jin');
  const f1 = await evalExpr(`(()=>{const t=game.gfTree,n=gfTreeBuild(t.attr).byId['5_jin'],s=gfStar(n);return{sel:t.sel,tw:!!t.tw,zoom:+t.cam.zoom.toFixed(3)}})()`);
  ok('点 5_jin → 选中', f1.sel === '5_jin', f1);
  ok('点节点 → 镜头开始移动', f1.tw === true, f1);
  await sleep(700);
  const f2 = await evalExpr(`(()=>{const t=game.gfTree,n=gfTreeBuild(t.attr).byId['5_jin'],s=gfStar(n);return{zoom:+t.cam.zoom.toFixed(3),tw:!!t.tw,dx:+(t.cam.cx-s.x).toFixed(2),dy:+(t.cam.cy-s.y).toFixed(2),ZFOCUS:GF_TREE.ZFOCUS,TV:GF_TREE.TV}})()`);
  ok('0.7s 后镜头停在节点上（主干推近，最多 1.4 倍）', f2.tw === false && Math.abs(f2.zoom - (await evalExpr('gfBranchZoom(game.gfTree,5)'))) < 1e-3, f2);
  ok('镜头中心 = 该节点（允许边界夹紧）', Math.abs(f2.dx) <= 1 && Math.abs(f2.dy) <= 60, { dx: f2.dx, dy: f2.dy });
  ok('点主干同时展开了这一层的侧枝', (await evalExpr('game.gfTree.open')) === 5, null); await shot('shot_gf5_focus.png');

  // ---- 7. 拖动平移：在放大的视图里按下-移动-松开 ----
  const d0 = await evalExpr(`({cx:game.gfTree.cam.cx,cy:game.gfTree.cam.cy})`);
  const c = await evalExpr(`(()=>{const r=canvas.getBoundingClientRect();return{l:r.left,t:r.top,w:r.width,h:r.height}})()`);
  await mouseEv('mousedown', 220, 150); await sleep(20);
  await mouseEv('mousemove', 250, 150); await sleep(20);
  await mouseEv('mousemove', 262, 150); await sleep(40);
  await mouseEv('mouseup', 262, 150); await sleep(80);
  const d1 = await evalExpr(`({cx:game.gfTree.cam.cx,cy:game.gfTree.cam.cy,press:!!game.gfTree.press,sel:game.gfTree.sel})`);
  ok('拖动后镜头中心左移（内容右移）', d1.cx < d0.cx - 10, { before: d0, after: d1 });
  ok('拖动后松开不残留 press', d1.press === false, d1.press);
  ok('拖动不改变选中', d1.sel === '5_jin', d1.sel);

  // ---- 8. 滚轮缩放：不切道具栏 ----
  const ai0 = await evalExpr(`game.activeItem`);
  const z0 = await evalExpr(`game.gfTree.cam.zoom`);
  await evalExpr(`window.dispatchEvent(new WheelEvent('wheel',{deltaY:-120,clientX:220,clientY:150,bubbles:true})); 'w'`);
  await sleep(60);
  const z1 = await evalExpr(`game.gfTree.cam.zoom`);
  await evalExpr(`window.dispatchEvent(new WheelEvent('wheel',{deltaY:120,clientX:220,clientY:150,bubbles:true})); window.dispatchEvent(new WheelEvent('wheel',{deltaY:120,clientX:220,clientY:150,bubbles:true})); 'w'`);
  await sleep(60);
  const z2 = await evalExpr(`game.gfTree.cam.zoom`);
  const ai1 = await evalExpr(`game.activeItem`);
  ok('滚轮上 → 放大', z1 > z0, { z0, z1 });
  ok('滚轮下 ×2 → 缩小但不少于整树适配', z2 < z1 && z2 >= geo.fit - 1e-6, { z1, z2, fit: geo.fit });
  ok('滚轮不切道具栏', ai0 === ai1, { ai0, ai1 });

  // ---- 9. F 回整树 ----
  await tap('f');
  await sleep(700);
  const f3 = await evalExpr(`({zoom:game.gfTree.cam.zoom,fit:gfTreeFitZoom(),tw:!!game.gfTree.tw})`);
  ok('按 F → 镜头回整树且侧枝收起', f3.tw === false && Math.abs(f3.zoom - f3.fit) < 1e-6 && (await evalExpr('game.gfTree.open')) === -1, f3);

  // ---- 10. 方向键移动选中 ----
  await evalExpr(`game.gfTree.sel='3_jin'; 'sel'`);
  await tap('ArrowUp');
  const u = await evalExpr(`game.gfTree.sel`);
  ok('↑ → 选到上一层主干', u === '4_jin', u);
  await tap('ArrowDown');
  const dn = await evalExpr(`game.gfTree.sel`);
  ok('↓ → 回到下一层', dn === '3_jin', dn);

  // ---- 11. E：不能修的节点给原因、不扣灵石 ----
  await evalExpr(`game.gfTree.sel='6_jin'; 'sel'`);
  const ls0 = await evalExpr(`game.lingshi`);
  await tap('e');
  const e1 = await evalExpr(`({msg:game.gfTree.msg,msgT:+game.gfTree.msgT.toFixed(1),ls:game.lingshi,open:!!game.gfTree})`);
  ok('E 不可修节点 → 不扣灵石、树仍开着、有原因', e1.ls === ls0 && e1.open && e1.msg.length > 0, e1);

  // ---- 12. 双击可修炼节点 → 修炼成功 → 闪光后关树 ----
  await evalExpr(`meta.gongfaProgress=Object.assign({},meta.gongfaProgress||{},{['0_jin']:JINGJIE[0].full}); saveMeta(); game.gongfaLearnedRun={}; game.lingshi=9999; openGfTree(game); 'prep'`);
  await sleep(900);
  const cost = await evalExpr(`trainCost('0_jin')`);
  const before = await evalExpr(`({ls:game.lingshi,learned:!!(game.gongfaLearnedRun||{})['0_jin']})`);
  await clickNode('0_jin'); await sleep(120); await clickNode('0_jin');
  const tr = await evalExpr(`({learned:!!(game.gongfaLearnedRun||{})['0_jin'],ls:game.lingshi,flashT:+((game.gfTree&&game.gfTree.flashT)||0).toFixed(2),open:!!game.gfTree})`);
  ok('双击可修炼节点 → 修成', tr.learned === true, { before, tr });
  ok('修炼扣了灵石', tr.ls === before.ls - cost, { cost });
  const tr2 = await evalExpr(`({open:!!game.gfTree,paused,intro:!!game.intro,introKind:game.intro&&game.intro.kind,introId:game.intro&&game.intro.id})`);
  ok('修成后立即关树、介绍卡弹出、游戏不暂停', tr2.open === false && tr2.paused === false && tr2.intro === true, tr2);

  // ---- 13. G / ESC 关闭不暂停（先把修成后弹出的介绍卡与剧情独白关掉——剧情会接管按键，这是设计行为）----
  await evalExpr(`game.intro=null; storyOverlay=null; storyQueue=[]; openGfTree(game); 'open'`); await sleep(200);
  await tap('g'); await sleep(80);
  const g1 = await evalExpr(`({open:!!game.gfTree,paused})`);
  ok('G 关树不暂停', g1.open === false && g1.paused === false, g1);
  await evalExpr(`game.intro=null; storyOverlay=null; storyQueue=[]; openGfTree(game); 'open'`); await sleep(200);
  await tap('Escape'); await sleep(80);
  const g2 = await evalExpr(`({open:!!game.gfTree,paused})`);
  ok('ESC 关树不暂停', g2.open === false && g2.paused === false, g2);

  // ---- 15. 侧枝按需展开：整树只亮主干 + 已修/可修/参悟中的秘术；点主干展开并推近 1.4 倍；F 收起 ----
  await evalExpr(`game.intro=null; storyOverlay=null; storyQueue=[]; game.realm=7;
    const jin=MISHU.filter(m=>(m.at||'general')==='jin'&&!m.pre).sort((a,b)=>a.r-b.r);
    meta.mishuLearned=Object.assign({},meta.mishuLearned||{},{[jin[0].id]:true});
    meta.mishuProgress=Object.assign({},meta.mishuProgress||{},{[jin[1].id]:mishuFull(jin[1]),[jin[2].id]:1});
    meta.gongfaProgress=Object.assign({},meta.gongfaProgress||{},{'0_jin':JINGJIE[0].full,'1_jin':JINGJIE[1].full,'2_jin':JINGJIE[2].full});
    for(const k of ['0_jin','1_jin','2_jin']){meta.gongfaLearned[k]=true;game.gongfaLearnedRun[k]=true}
    saveMeta(); openGfTree(game); 'open'`);
  await sleep(1200);
  const b0 = await evalExpr(`(()=>{const g=game,t=g.gfTree,L=gfTreeBuild(t.attr);const ms=L.nodes.filter(n=>n.kind==='ms');return{open:t.open,oa:Math.max(...t.oa),all:ms.length,shown:ms.filter(n=>gfMishuShown(g,n)).length,vis:ms.filter(n=>gfNodeVisible(g,t,n)).length,fit:+gfTreeFitZoom().toFixed(3),zoom:+t.cam.zoom.toFixed(3)}})()`);
  ok('打开时侧枝全部收起', b0.open === -1 && b0.oa === 0 && b0.vis === b0.shown, b0);
  ok('整树只亮着已修/可修/参悟中的秘术（其余藏起）', b0.shown >= 3 && b0.shown < b0.all, b0);
  await shot('shot_gf5_collapsed.png');
  const hid = await evalExpr(`(()=>{const t=game.gfTree,L=gfTreeBuild(t.attr),n=L.nodes.find(n=>n.kind==='ms'&&!gfMishuShown(game,n))||L.nodes.find(n=>n.kind==='ms');const s=gfStar(n),p=gfW2S(t,s.x,s.y);return{id:n.id,r:n.r,sx:p.x,sy:p.y,hit:(gfTreeHit(game,p.x,p.y)||{}).id||null}})()`);
  ok('收起时藏着的秘术点不到', hid.hit === null, hid);
  await clickNode(hid.r + '_jin'); await sleep(900);
  const b1 = await evalExpr(`(()=>{const t=game.gfTree,L=gfTreeBuild(t.attr),n=L.byId[${JSON.stringify(hid.id)}],s=gfNodePos(n,t.oa[n.r],gfMishuShown(game,n)),p=gfW2S(t,s.x,s.y);return{open:t.open,oa:+t.oa[${hid.r}].toFixed(2),zoom:+t.cam.zoom.toFixed(3),bz:+gfBranchZoom(t,n.r).toFixed(3),fit:+gfTreeFitZoom().toFixed(3),tw:!!t.tw,hit:(gfTreeHit(game,p.x,p.y)||{}).id||null,sel:t.sel}})()`);
  ok('点主干 → 这一层展开（展开度到 1）', b1.open === hid.r && b1.oa >= 0.9, b1);
  ok('点主干 → 镜头推近（最多 1.4 倍，这一层秘术更宽时自动少推）并停稳', b1.tw === false && Math.abs(b1.zoom - b1.bz) < 1e-3 && b1.zoom > b1.fit, b1);
  ok('展开后秘术点得到', b1.hit === hid.id, b1);
  await shot('shot_gf5_expanded.png');
  await evalExpr(`game.gfTree.sel=${JSON.stringify(hid.id)}; 'sel'`);
  await tap('f'); await sleep(800);
  const b2 = await evalExpr(`(()=>{const t=game.gfTree;return{open:t.open,sel:t.sel,zoom:+t.cam.zoom.toFixed(3),fit:+gfTreeFitZoom().toFixed(3),oa:Math.max(...t.oa)}})()`);
  ok('F → 收起侧枝、选中落回那层主干、镜头回整树', b2.open === -1 && b2.sel === hid.r + '_jin' && Math.abs(b2.zoom - b2.fit) < 1e-6 && b2.oa === 0, b2);
  await clickNode('4_jin'); await sleep(900);
  const b3 = await evalExpr(`({open:game.gfTree.open,oa:+game.gfTree.oa[4].toFixed(2)})`);
  ok('再点一下主干 → 展开', b3.open === 4 && b3.oa >= 0.9, b3);
  await clickNode('4_jin'); await sleep(900);
  const b4 = await evalExpr(`({open:game.gfTree.open,oa:+game.gfTree.oa[4].toFixed(2)})`);
  ok('再点一下已展开的主干 → 收起', b4.open === -1 && b4.oa === 0, b4);
  await tap('f'); await sleep(300);
  const lr = await evalExpr(`gfTreeBuild('jin').nodes.find(n=>n.kind==='ms'&&n.side==='L'&&!gfMishuShown(game,n)).r`);
  await evalExpr(`game.gfTree.sel='${lr}_jin'; 'sel'`);
  await tap('ArrowLeft'); await sleep(1000);
  const b5 = await evalExpr(`(()=>{const t=game.gfTree,n=t.sel&&gfTreeBuild(t.attr).byId[t.sel];return{open:t.open,sel:t.sel,kind:n&&n.kind,side:n&&n.side,r:n&&n.r,oa:+t.oa[${lr}].toFixed(2)}})()`);
  ok('收着的主干上按 ← → 展开并选到左侧第一门秘术', b5.open === lr && b5.kind === 'ms' && b5.side === 'L' && b5.r === lr && b5.oa > 0.9, b5);
  await tap('2'); await sleep(400);
  const b6 = await evalExpr(`({attr:game.gfTree.attr,open:game.gfTree.open,oa:Math.max(...game.gfTree.oa)})`);
  ok('换系 → 侧枝收起', b6.attr === 'mu' && b6.open === -1 && b6.oa === 0, b6);

  // ---- 14. 没有异常 ----
  ok('绘制参数全是有限数（游戏循环吞掉的「运行出错」也算失败）', (await evalExpr('window.__gfBad.length')) === 0, await evalExpr('window.__gfBad.slice(0,3)'));
  ok('游戏循环仍在跑', (await evalExpr('game.gfTree.time')) > 5, null);
  ok('无未捕获异常', errors.length === 0, errors.slice(0, 3));
  ok('无 console error/warning', logs.length === 0, logs.slice(0, 3));
} catch (e) {
  console.log('[ERROR]', e.message); fails.push('exception');
} finally {
  console.log(`\n结果: ${pass} 通过 / ${fails.length} 失败`);
  if (fails.length) console.log('失败项:', fails.join(' | '));
  try { ws && ws.close(); } catch (e) {}
  child.kill();
  setTimeout(() => process.exit(fails.length ? 1 : 0), 300);
}
