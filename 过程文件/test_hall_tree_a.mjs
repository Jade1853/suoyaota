// 轮回殿淬体树 Phase A 实机验收：迁移、殿内选节点/淬炼/前置/上限/鼠标、叶子效果（开局属性、开局灵石、瞬身冷却、减伤、妖王伤害、箱子灵石、掉落倍率、上楼回血）
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const ROOT = 'D:/DIY_game';
const OUT = path.join(ROOT, '过程文件');
const PORT = 9376;
const profile = path.join(os.tmpdir(), 'syta-chrome-hall-' + Date.now());
fs.mkdirSync(profile, { recursive: true });
const chrome = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const htmlUrl = 'file:///D:/DIY_game/' + encodeURIComponent('锁妖塔.html');
const args = ['--headless=new', '--no-sandbox', '--disable-gpu', '--disable-crash-reporter', '--disable-breakpad',
  '--no-first-run', '--no-default-browser-check', '--remote-debugging-port=' + PORT, '--remote-allow-origins=*',
  '--user-data-dir=' + profile, '--autoplay-policy=no-user-gesture-required', '--window-size=1366,768', '--hide-scrollbars', htmlUrl];
const child = spawn(chrome, args, { stdio: 'ignore' });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
let ws, seq = 0; const pending = new Map(); const errors = []; let pass = 0; const fails = [];
async function getList() { for (let i = 0; i < 80; i++) { try { const r = await fetch(`http://127.0.0.1:${PORT}/json/list`); const a = await r.json(); const p = a.find(x => x.type === 'page' && x.url.includes('DIY_game')); if (p) return p; } catch (e) {} await sleep(250); } throw new Error('chrome target not found'); }
function send(method, params = {}) { return new Promise((resolve, reject) => { const id = ++seq; pending.set(id, { resolve, reject }); ws.send(JSON.stringify({ id, method, params })); }); }
function evalExpr(expr) { return send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }).then(r => { if (r.exceptionDetails) throw new Error('eval exception: ' + JSON.stringify(r.exceptionDetails).slice(0, 800)); return r.result && r.result.value; }); }
async function waitFor(expr, timeout = 8000, step = 100) { const t0 = Date.now(); let last; while (Date.now() - t0 < timeout) { try { last = await evalExpr(expr); if (last) return last; } catch (e) { last = 'ERR ' + e.message; } await sleep(step); } throw new Error('waitFor timeout: ' + expr + ' last=' + JSON.stringify(last)); }
async function key(type, key, code) { await evalExpr(`window.dispatchEvent(new KeyboardEvent('${type}',{key:${JSON.stringify(key)},code:${JSON.stringify(code)},bubbles:true})); 'ok'`); }
async function tap(k, code) { await key('keydown', k, code); await sleep(120); await key('keyup', k, code); await sleep(80); }
function ok(name, cond, detail) { if (cond) { pass++; console.log('[PASS] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); } else { console.log('[FAIL] ' + name + (detail !== undefined ? ' ' + JSON.stringify(detail) : '')); fails.push(name); } }
// 进殿：直接摆好档案与场景
const toHall = (nodes) => evalExpr(`(function(){ localStorage.clear(); profiles=[blankProfile('测')]; curSlot=0; meta=profiles[0].meta; meta.jade=100000; meta.hall.nodes=Object.assign({hp:0,atk:0,spd:0,rate:0},${JSON.stringify(nodes || {})}); scene='hall'; paused=false; storyOverlay=null; hallSel='hp'; hallMsgT=0; return 'hall'; })()`);
const shot = async (name) => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(OUT, name), Buffer.from(r.data, 'base64')); };

try {
  const target = await getList();
  ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.reject(new Error(JSON.stringify(m.error))) : p.resolve(m.result); } else if (m.method === 'Runtime.exceptionThrown') { errors.push(JSON.stringify(m.params.exceptionDetails).slice(0, 400)); } };
  await send('Runtime.enable'); await send('Page.enable');
  await waitFor(`typeof normMeta==='function' && typeof hallBuy==='function'`);

  // ---- 1. 迁移 ----
  const mig = await evalExpr(`(function(){ const a=normMeta({perm:{hp:4,atk:2,spd:1,rate:3},jade:10}); const b=normMeta({hall:{nodes:{hp:7,atk_boss:2},imprint:{}},perm:{hp:1}}); const c=normMeta({hall:{nodes:{hp:99,atk_boss:'x'}}}); return {a:{nodes:a.hall.nodes,perm:a.perm,jade:a.jade},b:b.hall.nodes,c:c.hall.nodes,imprint:a.hall.imprint}; })()`);
  ok('老档 perm 四项迁进 hall.nodes', mig.a.nodes.hp === 4 && mig.a.nodes.atk === 2 && mig.a.nodes.spd === 1 && mig.a.nodes.rate === 3 && mig.a.nodes.hp_armor === 0, mig.a);
  ok('迁移后 perm 删除、其他字段保留', mig.a.perm === undefined && mig.a.jade === 10, mig.a);
  ok('新档已有 hall 时以 hall 为准（perm 不再覆盖）', mig.b.hp === 7 && mig.b.atk_boss === 2 && mig.b.atk === 0, mig.b);
  ok('越界/非法等级被夹回', mig.c.hp === 10 && mig.c.atk_boss === 0, mig.c);
  ok('imprint 默认是空对象', JSON.stringify(mig.imprint) === '{}', mig.imprint);

  // ---- 2. 殿内：方向键选节点、E 淬炼、前置、上限、鼠标 ----
  await toHall({});
  await waitFor(`hallBtns && hallBtns.length===12`);
  const r1 = await evalExpr(`(function(){ const out={start:hallSel}; return out; })()`);
  ok('进殿默认选中炼体（主干 0）', r1.start === 'hp', r1);
  await tap('ArrowRight', 'ArrowRight'); await tap('ArrowUp', 'ArrowUp');
  ok('→ 再 ↑：选中 破势', (await evalExpr('hallSel')) === 'atk_boss');
  const jade0 = await evalExpr('meta.jade');
  await tap('e', 'KeyE'); await sleep(100);
  ok('前置未满足时拒绝淬炼（破势要炼气 3 级）', (await evalExpr(`hallLv('atk_boss')===0 && meta.jade===${jade0}`)) === true, await evalExpr('hallMsg'));
  await tap('ArrowDown', 'ArrowDown'); await tap('ArrowDown', 'ArrowDown');
  ok('↓↓ 回到炼气', (await evalExpr('hallSel')) === 'atk');
  for (let i = 0; i < 3; i++) { await tap('e', 'KeyE'); await sleep(60); }
  const atk = await evalExpr(`({lv:hallLv('atk'),jade:meta.jade,msg:hallMsg})`);
  ok('炼气淬到 3 级，花掉 40+54+73=167 玉', atk.lv === 3 && atk.jade === jade0 - 167, atk);
  await tap('ArrowUp', 'ArrowUp'); await tap('e', 'KeyE'); await sleep(60);
  ok('炼气 3 级后破势可淬', (await evalExpr(`hallLv('atk_boss')`)) === 1);
  await tap('ArrowUp', 'ArrowUp'); await tap('e', 'KeyE'); await sleep(60);
  ok('上叶（蓄灵）还要下叶 1 级，此时可淬', (await evalExpr(`hallLv('atk_lingshi')`)) === 1, await evalExpr('hallMsg'));
  // 上限：把炼气买到满
  await evalExpr(`hallSel='atk'`); for (let i = 0; i < 9; i++) { await tap('e', 'KeyE'); await sleep(40); }
  const mx = await evalExpr(`({lv:hallLv('atk'),msg:hallMsg})`);
  ok('炼气 10 级封顶，再买被拒', mx.lv === 10 && /圆满/.test(mx.msg), mx);
  // 鼠标：点一下选中，再点一下淬炼
  const clicked = await evalExpr(`(function(){ const b=hallBtns.find(b=>b.id==='spd'); const r=canvas.getBoundingClientRect(); const cx=r.left+(b.x+b.w/2)*r.width/VW, cy=r.top+(b.y+b.h/2)*r.height/VH; canvas.dispatchEvent(new MouseEvent('mousedown',{clientX:cx,clientY:cy,bubbles:true})); return {sel:hallSel,lv:hallLv('spd')}; })()`);
  ok('鼠标点一下：选中身法', clicked.sel === 'spd' && clicked.lv === 0, clicked);
  await evalExpr(`canvas.dispatchEvent(new MouseEvent('mouseup',{bubbles:true})); 'ok'`);
  await sleep(50);
  const clicked2 = await evalExpr(`(function(){ const b=hallBtns.find(b=>b.id==='spd'); const r=canvas.getBoundingClientRect(); const cx=r.left+(b.x+b.w/2)*r.width/VW, cy=r.top+(b.y+b.h/2)*r.height/VH; canvas.dispatchEvent(new MouseEvent('mousedown',{clientX:cx,clientY:cy,bubbles:true})); return {sel:hallSel,lv:hallLv('spd')}; })()`);
  ok('再点一下：淬炼身法', clicked2.lv === 1, clicked2);
  await evalExpr(`canvas.dispatchEvent(new MouseEvent('mouseup',{bubbles:true})); 'ok'`);
  const card = await evalExpr(`(function(){ return document.title && typeof renderHall==='function'; })()`);
  await shot('shot_hall_a_1.png');
  ok('截图 shot_hall_a_1.png 已出', fs.existsSync(path.join(OUT, 'shot_hall_a_1.png')) && card);

  // ---- 3. 叶子效果：开局属性、开局灵石 ----
  await toHall({ hp: 5, atk: 10, spd: 4, rate: 2, hp_armor: 5, atk_boss: 5, atk_lingshi: 3, spd_dash: 4, spd_chest: 5, rate_wd: 5, rate_jade: 5, hp_regen: 2 });
  const run = await evalExpr(`(function(){ meta.runs=0; startRun(); game.slotIdx=curSlot; const p=game.player; return {scene, hpMax:p.hpMax, atk:Math.round(p.atk*1000)/1000, spd:Math.round(p.spd*100)/100, rate:Math.round(p.rate*1000)/1000, lingshi:game.lingshi, runs:meta.runs, dashMax:p.dashCdMax}; })()`);
  ok('开局进入战斗场景', run.scene === 'run', run);
  ok('气血 = (100+5×6)=130', run.hpMax === 130, run.hpMax);
  ok('攻击 = 12×(1+10×3%)=15.6', Math.abs(run.atk - 15.6) < 0.01, run.atk);
  ok('移速 = 130+4×2.5=140', Math.abs(run.spd - 140) < 0.01, run.spd);
  ok('射速 = 2×(1+2×2.5%)=2.1', Math.abs(run.rate - 2.1) < 0.001, run.rate);
  ok('开局灵石 = 蓄灵 3×30=90', run.lingshi === 90, run.lingshi);
  ok('轮回次数 +1（周目不动）', run.runs === 1 && (await evalExpr('meta.week')) === 1, run.runs);
  // 瞬身冷却：轻身 4 级 → 2.2-0.6=1.6
  await evalExpr(`game.player.dashCd=0; game.player.dashT=0; keys['d']=true; tryDash(game,0); keys['d']=false; 'ok'`);
  const dash = await evalExpr(`({cd:Math.round(game.player.dashCd*100)/100, max:game.player.dashCdMax})`);
  ok('瞬身冷却 = max(0.6, 瞬身上限-4×0.15)=1.6', Math.abs(dash.cd - Math.max(0.6, dash.max - 0.6)) < 0.01, dash);
  // 减伤：厚甲 5 级 → -10%
  const red = await evalExpr(`(function(){ const p=game.player; p.inv=0; p.dashT=0; p.hp=p.hpMax; const h0=p.hp; damagePlayer(game,100,null); return {loss:Math.round((h0-p.hp)*100)/100, inv:p.inv}; })()`);
  ok('受伤 100 → 实扣 90（厚甲 5 级）', Math.abs(red.loss - 90) < 0.6, red);
  // 妖王伤害：破势 5 级 → +20%
  const boss = await evalExpr(`(function(){ const e={x:0,y:0,r:10,hp:1000,maxHp:1000,boss:true,type:'boss',st:{},dead:false}; damageEnemy(game,e,100); return Math.round((1000-e.hp)*10)/10; })()`);
  ok('对妖王 100 伤害 → 120（破势 5 级）', Math.abs(boss - 120) < 0.6, boss);
  const mob = await evalExpr(`(function(){ const e={x:0,y:0,r:10,hp:1000,maxHp:1000,boss:false,type:'mob',st:{},dead:false}; damageEnemy(game,e,100); return Math.round((1000-e.hp)*10)/10; })()`);
  ok('对小怪 100 伤害 → 100（破势只对妖王）', Math.abs(mob - 100) < 0.6, mob);
  // 箱子灵石：寻宝 5 级 → ×2
  const chest = await evalExpr(`(function(){ game.pickups=[]; for(let i=0;i<30;i++)chestLoot(game,0,0); const a=game.pickups.filter(p=>p.type==='lingshi').map(p=>p.amount); return {min:Math.min.apply(null,a), n:a.length}; })()`);
  ok('箱子灵石最小 6×2=12（寻宝 5 级）', chest.min >= 12, chest);
  // 掉落倍率：聚魂 5 级 → 魂玉均值 ×1.25
  const kills = await evalExpr(`(function(){ game.enemies.length=0; meta.hall.nodes.rate_jade=0; const j0=meta.jade; for(let i=0;i<400;i++){ const e={x:0,y:0,r:6,hp:1,maxHp:1,boss:false,type:'mob',st:{},dead:false,room:{}}; game.enemies.push(e); try{damageEnemy(game,e,10)}catch(x){} } const a=meta.jade-j0; meta.hall.nodes.rate_jade=5; const j1=meta.jade; for(let i=0;i<400;i++){ const e={x:0,y:0,r:6,hp:1,maxHp:1,boss:false,type:'mob',st:{},dead:false,room:{}}; game.enemies.push(e); try{damageEnemy(game,e,10)}catch(x){} } return {a,b:meta.jade-j1}; })()`);
  // 小数值（1–3）先乘 1.25 再四舍五入会系统性偏高（1→1、2→3、3→4，均值 ×1.33），所以上限放到 1.45
  ok('聚魂 5 级：400 次击杀魂玉均值明显高于基准（×1.25 含取整偏高）', kills.b > kills.a * 1.15 && kills.b < kills.a * 1.45, kills);
  // 上楼回血：归元 2 级 → 每层回 20
  const regen = await evalExpr(`(function(){ paused=false; game.intro=null; storyOverlay=null; game.bossIntro=null; const p=game.player; p.hp=50; game.stairs={x:p.x,y:p.y,t:1}; game._eHeld=false; keys['e']=true; return {before:p.hp, floor:game.floor, time:game.time}; })()`);
  await sleep(250);
  const regen2 = await evalExpr(`(function(){ keys['e']=false; const p=game.player; return {hp:p.hp, floor:game.floor, hpMax:p.hpMax, time:game.time}; })()`);
  ok('上一层楼回血 20（归元 2 级）', regen2.floor === regen.floor + 1 && regen2.hp === 70, { regen, regen2 });
  ok('（验收用）主循环在跑：game.time 前进', regen2.time > regen.time, { regen, regen2 });
  // 殿里四张卡显示轮回次数
  await evalExpr(`scene='hall'; 'ok'`); await sleep(100);
  ok('回到殿里不报错', errors.length === 0, errors.slice(0, 3));
} catch (e) {
  console.log('[ERROR] ' + e.message); fails.push('exception');
} finally {
  try { ws && ws.close(); } catch (e) {}
  child.kill();
  await sleep(300);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
  console.log(`\n结果：${pass} 通过 / ${fails.length} 失败` + (fails.length ? ' → ' + fails.join('、') : ''));
  if (errors.length) console.log('页面异常：' + errors.slice(0, 5).join('\n'));
  process.exit(fails.length ? 1 : 0);
}
