// 轮回殿烙印页 Phase B 实机验收：Tab 开页、节点状态、烙印三道关、扣魂玉、开局/突破自动修成、鼠标与滚轮路由、局内树不受影响
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9377;
const profile = path.join(os.tmpdir(), 'syta-chrome-hallb-' + Date.now());
fs.mkdirSync(profile, { recursive: true });
const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const htmlUrl = 'file:///D:/DIY_game/' + encodeURIComponent('锁妖塔.html');
const args = ['--headless=new', '--no-sandbox', '--disable-gpu', '--disable-crash-reporter', '--disable-breakpad',
  '--no-first-run', '--no-default-browser-check', '--remote-debugging-port=' + PORT, '--remote-allow-origins=*',
  '--user-data-dir=' + profile, '--autoplay-policy=no-user-gesture-required', '--window-size=1366,768', '--hide-scrollbars', htmlUrl];
const child = spawn(chrome, args, { stdio: 'ignore' });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let ws, seq = 0; const pending = new Map(); let pass = 0; const fails = [];
async function getList() { for (let i = 0; i < 80; i++) { try { const r = await fetch(`http://127.0.0.1:${PORT}/json/list`); const a = await r.json(); const p = a.find(x => x.type === 'page'); if (p) return p; } catch (e) {} await sleep(150); } throw new Error('chrome 没起来'); }
function send(method, params = {}) { return new Promise((resolve, reject) => { const id = ++seq; pending.set(id, { resolve, reject }); ws.send(JSON.stringify({ id, method, params })); }); }
function evalExpr(expr) { return send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }).then(r => { if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 400)); return r.result.value; }); }
async function waitFor(expr, timeout = 8000, step = 100) { const t0 = Date.now(); let last; while (Date.now() - t0 < timeout) { try { last = await evalExpr(expr); if (last) return last; } catch (e) {} await sleep(step); } throw new Error('等待超时：' + expr + ' 最后值 ' + JSON.stringify(last)); }
async function key(type, key, code) { await evalExpr(`window.dispatchEvent(new KeyboardEvent('${type}',{key:${JSON.stringify(key)},code:${JSON.stringify(code)},bubbles:true,cancelable:true}))`); }
async function tap(k, code) { await key('keydown', k, code); await sleep(120); await key('keyup', k, code); await sleep(80); }
function ok(name, cond, detail) { if (cond) { pass++; console.log('[PASS] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); } else { fails.push(name); console.log('[FAIL] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); } }
const toHall = (jade) => evalExpr(`(function(){ localStorage.clear(); profiles=[blankProfile('测')]; curSlot=0; meta=profiles[0].meta; meta.jade=${jade}; meta.gongfaProgress={}; meta.hall.imprint={}; hallG=null; hallBtns=null; hallSel='hp'; scene='hall'; saveMeta(); return hallLv('hp'); })()`);
const clickAt = (x, y) => evalExpr(`(function(){ const r=canvas.getBoundingClientRect(); canvas.dispatchEvent(new MouseEvent('mousedown',{bubbles:true,clientX:r.left+(${x})*r.width/VW,clientY:r.top+(${y})*r.height/VH})); return true; })()`);
const mouseup = () => evalExpr(`window.dispatchEvent(new MouseEvent('mouseup',{bubbles:true}))`);
const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(OUT, name), Buffer.from(r.data, 'base64')); };

try {
  const target = await getList();
  ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.reject(new Error(JSON.stringify(m.error))) : p.resolve(m.result); } };
  await send('Runtime.enable'); await send('Page.enable');
  await waitFor(`typeof normMeta==='function' && typeof hallTreeOpen==='function' && typeof applyImprints==='function'`);

  // ---- 1. 节点状态（殿里） ----
  const st = await evalExpr(`(function(){ hallG={hallMode:true,gfTree:null,fx:[],realm:JINGJIE.length-1,lingshi:0,gongfaLearnedRun:{},gongfaInv:[],mishuInv:[],mishuCd:{}}; meta.hall.imprint={};
    const out={};
    out.a=gfNodeStatus(hallG,'0_jin').s;
    meta.gongfaProgress['0_jin']=2; out.b=gfNodeStatus(hallG,'0_jin').s;
    meta.gongfaProgress['0_jin']=JINGJIE[0].full; out.c=gfNodeStatus(hallG,'0_jin'); out.c={s:out.c.s,train:out.c.train};
    meta.hall.imprint['0_jin']=true; out.d=gfNodeStatus(hallG,'0_jin').s;
    out.cost=hallImprintCost('0_jin'); out.cost3=hallImprintCost('3_huo');
    return out; })()`);
  ok('未参悟', st.a === '未参悟', st);
  ok('参悟中', st.b === '参悟中');
  ok('圆满 → 可烙印（train:true）', st.c.s === '可烙印' && st.c.train === true, st.c);
  ok('已烙印', st.d === '已烙印');
  ok('烙印价 = 40×(境界+1)', st.cost === 40 && st.cost3 === 160, [st.cost, st.cost3]);

  // ---- 2. 开页：Tab 键、标签按钮、绘制不报错 ----
  await toHall(1000);
  await waitFor(`hallBtns && hallBtns.length===12`);
  await tap('Tab', 'Tab'); await sleep(150);
  ok('Tab 打开烙印页', await evalExpr(`!!(hallG&&hallG.gfTree)`));
  ok('伪局：hallMode 标记、境界拉满只为显示', await evalExpr(`hallG.hallMode===true && hallG.realm===JINGJIE.length-1`));
  await sleep(200); await shot('shot_hall_b_1.png');
  const t2 = await evalExpr(`(function(){ const t=hallG.gfTree; return {attr:t.attr,sel:t.sel,nodes:gfTreeBuild(t.attr).nodes.length}; })()`);
  ok('没有进度时默认金系、选中炼气金', t2.attr === 'jin' && t2.sel === '0_jin' && t2.nodes > 30, t2);
  const best = await evalExpr(`(function(){ meta.gongfaProgress={'0_huo':JINGJIE[0].full,'1_huo':JINGJIE[1].full,'0_jin':JINGJIE[0].full}; const a=hallBestAttr(); meta.gongfaProgress={'0_mu':2,'1_mu':3}; meta.hall.imprint['1_mu']=true; const b=hallBestAttr(); meta.gongfaProgress={}; meta.hall.imprint={}; return [a,b]; })()`);
  ok('烙印页默认打开圆满/烙印最多的那一系', best[0] === 'huo' && best[1] === 'mu', best);
  await tap('2', 'Digit2'); await sleep(100);
  ok('1–6 换系在殿里照常可用', await evalExpr(`hallG.gfTree.attr`) === 'mu');
  // Tab 键在殿里必须 preventDefault（否则焦点会跑）
  const pd = await evalExpr(`(function(){ const ev=new KeyboardEvent('keydown',{key:'Tab',code:'Tab',bubbles:true,cancelable:true}); window.dispatchEvent(ev); keys['tab']=false; return ev.defaultPrevented; })()`);
  ok('Tab 在殿里被拦下（不切浏览器焦点）', pd === true, pd);
  await tap('Escape', 'Escape'); await sleep(120);
  ok('ESC 关闭烙印页回淬体页', await evalExpr(`!hallG.gfTree && scene==='hall'`));
  // 标签按钮：点「烙印」
  await clickAt('btnHallTabI.x+10', 'btnHallTabI.y+10'); await sleep(80); await mouseup(); await sleep(120);
  ok('右上「烙印」标签打开烙印页', await evalExpr(`!!hallG.gfTree`));
  await sleep(200); await shot('shot_hall_b_2.png');

  // ---- 3. 烙印三道关 + 成功扣魂玉 ----
  const r3 = await evalExpr(`(function(){ const out={}; const t=hallG.gfTree;
    hallG.gfTree.attr='jin'; hallG.gfTree.sel='0_jin';
    meta.gongfaProgress={}; meta.hall.imprint={}; meta.jade=1000;
    let n=gfTreeBuild('jin').nodes.find(x=>x.kind==='gf'&&x.id==='0_jin');
    gfTreeTrain(hallG,n); out.msg1=t.msg; out.jade1=meta.jade; out.imp1=!!meta.hall.imprint['0_jin'];
    meta.gongfaProgress['0_jin']=JINGJIE[0].full; meta.jade=10;
    gfTreeTrain(hallG,n); out.msg2=t.msg; out.jade2=meta.jade; out.imp2=!!meta.hall.imprint['0_jin'];
    meta.jade=1000; hallG.gfTree={msg:'',msgT:0};
    gfTreeTrain(hallG,n); out.jade3=meta.jade; out.imp3=!!meta.hall.imprint['0_jin']; out.msg3=hallG.gfTree.msg; out.saved=(profiles[0].meta.hall.imprint['0_jin']===true);
    const ms=gfTreeBuild('jin').nodes.find(x=>x.kind==='ms'); meta.gongfaProgress[ms.id]=999; meta.hall.imprint={};
    hallG.gfTree={msg:'',msgT:0}; gfTreeTrain(hallG,ms); out.msgMs=hallG.gfTree.msg; out.msImp=!!meta.hall.imprint[ms.id];
    return out; })()`);
  ok('未圆满：拒绝并给提示、不扣魂玉', !r3.imp1 && r3.jade1 === 1000 && /答满/.test(r3.msg1), r3.msg1);
  ok('魂玉不足：拒绝并给提示', !r3.imp2 && r3.jade2 === 10 && /魂玉不足/.test(r3.msg2), r3.msg2);
  ok('圆满+魂玉够：扣 40 魂玉并烙印', r3.imp3 && r3.jade3 === 960, [r3.jade3]);
  ok('秘术：殿里不可烙印', !r3.msImp && /塔内/.test(r3.msgMs), r3.msgMs);
  ok('烙印已写入存档（saveMeta 立刻落盘）', r3.saved === true);

  // ---- 4. 自动修成：开局、突破 ----
  const r4 = await evalExpr(`(function(){ const out={};
    meta.hall.imprint={}; meta.gongfaLearned={};
    meta.hall.imprint['0_jin']=true; meta.hall.imprint['2_jin']=true; meta.hall.imprint['1_mu']=true;
    game=newRun(); paused=false; game.intro=null; storyOverlay=null;
    out.l0=!!game.gongfaLearnedRun['0_jin']; out.l2=!!game.gongfaLearnedRun['2_jin']; out.ls=game.lingshi; out.attr=runGongfaAttr(game);
    out.learned0=!!meta.gongfaLearned['0_jin'];
    game.realm=1; game.phase=2; game.gongfaLearnedRun['1_jin']=true; applyGongfaEffect(game,'1_jin'); // 站在筑基后期、已修筑基金系，满足突破资格
    out.brk=breakRealm(game);
    out.realm=game.realm; out.l2b=!!game.gongfaLearnedRun['2_jin']; out.l1=!!game.gongfaLearnedRun['1_mu'];
    return out; })()`);
  ok('开局：炼气烙印自动修成，不花灵石', r4.l0 === true && r4.l2 === false && r4.ls === 0, r4);
  ok('开局自动修成会写入永久已学', r4.learned0 === true);
  ok('突破到金丹后金系烙印自动修成；木系烙印被本局一系挡住', r4.brk === true && r4.realm === 2 && r4.l2b === true && r4.l1 === false, r4);
  const r4b = await evalExpr(`(function(){ meta.hall.imprint={}; meta.gongfaLearned={}; meta.hall.imprint['1_mu']=true;
    game=newRun(); paused=false; game.intro=null; storyOverlay=null; const out={};
    game.gongfaLearnedRun['0_jin']=true; applyGongfaEffect(game,'0_jin'); breakRealm(game);
    out.l1=!!game.gongfaLearnedRun['1_mu']; return out; })()`);
  ok('本局已定金系：木系烙印不生效', r4b.l1 === false, r4b);

  // ---- 5. 局内修炼树不受影响 ----
  const r5 = await evalExpr(`(function(){ game=newRun(); paused=false; game.intro=null; storyOverlay=null; game.lingshi=500; openGfTree(game); const out={};
    out.title=typeof game.gfTree==='object'; out.realm=game.realm; out.st=gfNodeStatus(game,'0_jin').s;
    const n=gfTreeBuild('jin').nodes.find(x=>x.kind==='gf'&&x.id==='0_jin'); meta.gongfaProgress['0_jin']=JINGJIE[0].full;
    game.gongfaLearnedRun['0_jin']=false; meta.gongfaLearned['0_jin']=false;
    out.st2=gfNodeStatus(game,'0_jin'); out.st2=out.st2.s+'/'+out.st2.train; out.cost=trainCost('0_jin');
    game.gfTree=null; return out; })()`);
  ok('局内树照常打开、状态仍是「可修炼」而非「可烙印」', r5.title === true && r5.st2 === '可修炼/true', r5);

  // ---- 6. 鼠标与滚轮路由：树开着时点底部按钮不触发「进入锁妖塔」 ----
  await toHall(500);
  await waitFor(`hallBtns && hallBtns.length===12`);
  await tap('Tab', 'Tab'); await sleep(150);
  const r6 = await evalExpr(`(function(){ const out={}; const z0=hallG.gfTree.cam.zoom;
    window.dispatchEvent(new WheelEvent('wheel',{deltaY:-100,bubbles:true,cancelable:true})); out.zoomed=hallG.gfTree.cam.zoom!==z0;
    return out; })()`);
  await clickAt('btnMain.x+20', 'btnMain.y+10'); await sleep(80);
  const sc1 = await evalExpr('scene'); await mouseup(); await sleep(120); const sc2 = await evalExpr('scene');
  ok('滚轮缩放走到殿里的树', r6.zoomed === true, r6);
  ok('点底部按钮位置不会误触「进入锁妖塔」', sc1 === 'hall' && sc2 === 'hall', [sc1, sc2]);
} catch (e) { fails.push('异常 ' + e.message); console.log('[FAIL] 异常 ' + e.message); }
finally { try { child.kill(); } catch (e) {} }
console.log(`\n结果：PASS ${pass} / FAIL ${fails.length}`);
if (fails.length) { console.log('失败项：' + fails.join(' | ')); process.exit(1); }
