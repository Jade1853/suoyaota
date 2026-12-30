// 境界突破改版验收（无头 Chrome CDP）：修为条、B 突破、结算卡片、渡劫失败/成功
import { spawn } from 'node:child_process';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const ROOT='D:/DIY_game'; const OUT=path.join(ROOT,'过程文件','_shot_break2'); fs.mkdirSync(OUT,{recursive:true});
const PORT=9393; const profile=path.join(os.tmpdir(),'syta-brk-'+Date.now()); fs.mkdirSync(profile,{recursive:true});
const child=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--no-sandbox','--disable-gpu','--disable-crash-reporter','--no-first-run','--remote-debugging-port='+PORT,'--remote-allow-origins=*','--user-data-dir='+profile,'--autoplay-policy=no-user-gesture-required','--window-size=1366,768','--hide-scrollbars','file:///D:/DIY_game/'+encodeURIComponent('锁妖塔.html')],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let ws,seq=0;const pend=new Map();let pass=0;const fails=[];
async function getList(){for(let i=0;i<80;i++){try{const r=await fetch(`http://127.0.0.1:${PORT}/json/list`);const a=await r.json();const p=a.find(x=>x.type==='page'&&x.url.startsWith('file:'));if(p)return p}catch{}await sleep(200)}throw new Error('no page')}
function send(method,params={}){return new Promise((res,rej)=>{const id=++seq;pend.set(id,{res,rej});ws.send(JSON.stringify({id,method,params}))})}
function ev(x){return send('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true}).then(r=>{if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails.exception&&r.exceptionDetails.exception.description||r.exceptionDetails.text));return r.result.value})}
async function waitFor(expr,timeout=15000,step=100){const t0=Date.now();while(Date.now()-t0<timeout){try{const v=await ev(expr);if(v)return v}catch{}await sleep(step)}return null}
function ok(name,cond,detail){if(cond){pass++;console.log('[PASS] '+name+(detail!==undefined?' '+JSON.stringify(detail):''))}else{fails.push(name);console.log('[FAIL] '+name+(detail!==undefined?' '+JSON.stringify(detail):''))}}
async function shot(name){const r=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(OUT,name+'.png'),Buffer.from(r.data,'base64'))}
try{
  const target=await getList(); ws=new WebSocket(target.webSocketDebuggerUrl); await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
  ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&pend.has(m.id)){const p=pend.get(m.id);pend.delete(m.id);m.error?p.rej(new Error(m.error.message)):p.res(m.result)}};
  await waitFor("typeof startJie==='function'&&typeof drawBreakCard==='function'&&typeof blankProfile==='function'");
  const r1=await ev(`(function(){localStorage.clear();profiles=[blankProfile('测')];curSlot=0;meta=profiles[0].meta;normMeta();startRun();storyQueue.length=0;storyOverlay=null;paused=false;
    const g=game;g.lingshi=0;g.gongfaLearnedRun={'0_jin':1};g.enemies.forEach(e=>e.dead=true);g.curRoom.cleared=true;
    openGfTree(g);return {cost:barCost(g),exp:barExp(g),qual:hasBreakQual(g)}})()`);
  ok('开局：炼气前期修为条 0/30，有功法资格',r1.cost===30&&r1.exp===0&&r1.qual===true,r1);
  await sleep(150);
  await ev(`keys['b']=true`); await sleep(120);
  const r2b=await ev(`(function(){keys['b']=false;const g=game;return {phase:g.phase,exp:barExp(g),msg:g.fx.filter(f=>f.type==='text'&&/没有灵石/.test(f.text)).length}})()`);
  ok('没灵石时按 B：不突破，提示「没有灵石」',r2b.phase===0&&r2b.exp===0&&r2b.msg>=1,r2b);
  await sleep(100);
  await ev(`(function(){game.lingshi=1000;game.fx=[]})()`);
  await ev(`keys['b']=true`); await sleep(120); await ev(`keys['b']=false`);
  const r3=await ev(`(function(){const g=game;return {exp:barExp(g),ls:g.lingshi,full:barFull(g),phase:g.phase}})()`);
  ok('按 B：一次注入 30 灵石把修为填满，灵石 1000→970，还不突破',r3.exp===30&&r3.ls===970&&r3.full===true&&r3.phase===0,r3);
  await sleep(100);
  await shot('bar_full');
  await ev(`keys['b']=true`); await sleep(150); await ev(`keys['b']=false`);
  const r4=await ev(`(function(){const g=game;return {phase:g.phase,realm:g.realm,exp:barExp(g),card:g.breakCard?{big:g.breakCard.big,before:g.breakCard.before,after:g.breakCard.after,label:g.breakCard.label}:null,ls:g.lingshi}})()`);
  ok('按 B：前期→中期，修为条清零，突破不再扣灵石',r4.phase===1&&r4.realm===0&&r4.exp===0&&r4.ls===970,r4);
  ok('弹出结算卡片：标注修为精进·炼气中期，属性前后都有',!!(r4.card&&!r4.card.big&&r4.card.label==='炼气中期'&&r4.card.after.atk>r4.card.before.atk&&r4.card.after.hp>r4.card.before.hp),r4.card);
  await sleep(400); await shot('card');
  await sleep(300);
  const r5=await ev(`(function(){keys['x']=true;return game.breakCard?1:0})()`); await sleep(120); await ev(`keys['x']=false`);
  const r5b=await ev(`game.breakCard?1:0`);
  ok('结算卡片：按任意键关闭',r5===1&&r5b===0,{beforeClose:r5,afterClose:r5b});
  // 三期连破到炼气大圆满，再进阶筑基（这一步不渡劫）
  const r6=await ev(`(async function(){const g=game;const out=[];
    const until=async(f)=>{for(let i=0;i<40&&!f();i++)await new Promise(r=>setTimeout(r,50))};
    for(let i=0;i<3;i++){keys['x']=true;await new Promise(r=>setTimeout(r,120));keys['x']=false;await new Promise(r=>setTimeout(r,60));if(!g.gfTree)openGfTree(g);
      const p0=g.phase;keys['b']=true;await until(()=>barFull(g));keys['b']=false;await new Promise(r=>setTimeout(r,100));out.push(barExp(g)+'/'+barCost(g));
      keys['b']=true;await until(()=>g.phase!==p0||!!g.breakCard);keys['b']=false;await new Promise(r=>setTimeout(r,100));out.push(g.phase+(g.breakCard?'C':''));}
    return {out,phase:g.phase,realm:g.realm,qual:hasBreakQual(g)}})()`);
  ok('中→后→大圆满：每期都要先填满再按 B',r6.out[0]==='50/50'&&r6.out[1]==='2C'&&r6.out[2]==='70/70'&&r6.out[3]==='3C'&&r6.out[4]==='120/120'&&r6.out[5]==='3',r6);
  const r7=await ev(`(function(){const g=game;g.breakCard=null;g.gongfaLearnedRun['1_jin']=1;g.fx=[];keys['b']=true;return {qual:hasBreakQual(g),jie:isJieBreak(g)}})()`); await sleep(150); await ev(`keys['b']=false`);
  const r7b=await ev(`(function(){const g=game;return {realm:g.realm,phase:g.phase,exp:barExp(g),card:g.breakCard&&g.breakCard.big}})()`);
  ok('炼气大圆满→筑基前期：不渡劫，直接进阶，卡片标注破境',r7.qual===true&&r7.jie===false&&r7b.realm===1&&r7b.phase===0&&r7b.exp===0&&r7b.card===true,{r7,r7b});
  // 渡劫失败：站着不动被劈 4 次
  const r8=await ev(`(function(){const g=game;g.breakCard=null;g.realm=4;g.phase=3;g.gongfaLearnedRun['5_jin']=1;g.lingshi=3000;g.phaseExp=barCost(g);g.player.hp=g.player.hpMax;g.gfTree=null;storyQueue.length=0;storyOverlay=null;paused=false;
    openGfTree(g);return {cost:barCost(g),jie:isJieBreak(g),qual:hasBreakQual(g),failCost:jieFailCost(g),hp0:g.player.hp}})()`);
  await sleep(120); await ev(`keys['b']=true`); await sleep(150); await ev(`keys['b']=false`);
  const r8b=await ev(`(function(){const g=game;return {jie:!!g.jie,tree:!!g.gfTree}})()`);
  ok('化神大圆满按 B：进入渡劫，修炼台关闭',r8b.jie===true&&r8b.tree===false,{r8,r8b});
  await sleep(2600); await shot('jie_warn');
  const r9=await waitFor(`(function(){const g=game;return !g.jie?{realm:g.realm,phase:g.phase,hp:g.player.hp,hp0:${r8.hp0},ls:g.lingshi,card:!!g.breakCard}:null})()`,40000);
  ok('站着不动被劈 4 次：渡劫失败，境界不变、血回到渡劫前一半、赔 1/3 修为的灵石',!!(r9&&r9.realm===4&&r9.phase===3&&r9.hp===Math.max(1,Math.round(r8.hp0*0.5))&&r9.ls===3000-r8.failCost&&r9.card===false),{r8,r9});
  // 渡劫成功：每轮把人挪到离所有红圈都远的格子
  await ev(`(function(){const g=game;g.lingshi=3000;g.phaseExp=barCost(g);g.player.hp=g.player.hpMax;g.fx=[];storyQueue.length=0;storyOverlay=null;paused=false;openGfTree(g);keys['b']=false;g._gtB=false})()`); await sleep(250);
  console.log('before B:',JSON.stringify(await ev(`(function(){const g=game;return {tree:!!g.gfTree,jie:!!g.jie,bHeld:g._gtB,b:keys['b'],sel:g.gfTree&&g.gfTree.sel}})()`)));
  await ev(`keys['b']=true`); await sleep(120);
  console.log('during B:',JSON.stringify(await ev(`(function(){const g=game;return {tree:!!g.gfTree,jie:!!g.jie,bHeld:g._gtB,b:keys['b'],fx:g.fx.filter(f=>f.type==='text').map(f=>f.text)}})()`)));
  await sleep(100); await ev(`keys['b']=false`);
  console.log('after B (success setup):',JSON.stringify(await ev(`(function(){const g=game;return {tree:!!g.gfTree,jie:!!g.jie,bHeld:g._gtB,paused:!!paused,story:!!storyOverlay,card:!!g.breakCard,mbook:!!g.mbook,phase:g.phase,fx:g.fx.filter(f=>f.type==='text').map(f=>f.text),learned:Object.keys(g.gongfaLearnedRun),jieBreak:isJieBreak(g),pe:g.phaseExp}})()`)));
  const t0=Date.now();let lastState='',iters=0;
  while(Date.now()-t0<22000){
    const done=await ev(`(function(){const g=game;if(!g.jie)return 'done';const p=g.player,j=g.jie;if(j.state==='warn'){const r=g.curRoom;let best=null,bd=-1;
      for(let gx=0;gx<8;gx++)for(let gy=0;gy<6;gy++){const x=r.x+WALL+40+gx*(r.w-2*WALL-80)/7,y=r.y+WALL+40+gy*(r.h-2*WALL-80)/5;let d=1e9;for(const z of j.zaps)d=Math.min(d,Math.hypot(z.x-x,z.y-y));if(d>bd){bd=d;best=[x,y]}}
      if(best){p.x=best[0];p.y=best[1]}}
      return j.state+'#'+j.round+'#'+j.hits})()`);
    lastState=String(done);iters++;
    if(done==='done')break;
    await sleep(120);
  }
  console.log('dodge loop: iters',iters,'elapsed',Date.now()-t0,'last',lastState);
  const r10=await ev(`(function(){const g=game;return {jie:!!g.jie,realm:g.realm,phase:g.phase,exp:barExp(g),card:g.breakCard&&g.breakCard.big,label:g.breakCard&&g.breakCard.label,hp:g.player.hp,hpMax:g.player.hpMax,qual:hasBreakQual(g),full:barFull(g),cost:barCost(g),fx:g.fx.filter(f=>f.type==='text').map(f=>f.text)}})()`);
  ok('躲开 5 轮天雷：渡劫成功，化神→合体前期，修为条清零，弹破境卡片',r10.jie===false&&r10.realm===5&&r10.phase===0&&r10.exp===0&&r10.card===true&&r10.label==='合体前期',r10);
  await shot('jie_done');
  const r11=await ev(`(function(){const g=game;g.breakCard=null;g.phaseExp=40;const d=serializeRun(g);const g2=deserializeRun(d);return {exp:g2.phaseExp,phase:g2.phase,realm:g2.realm}})()`);
  ok('存档往返：修为条进度保存并读回',r11.exp===40&&r11.realm===5,r11);
}catch(e){fails.push('脚本异常');console.log('脚本异常',e.message)}
ws&&ws.close();child.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true})}catch{}
console.log(`结果：PASS ${pass} / FAIL ${fails.length}`+(fails.length?'  ← '+fails.join('；'):''));
process.exit(0);
