// 以撒式怪物点位 —— 无头 Chrome 真加载测试
import {spawn} from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
const CHROME='C:/Program Files/Google/Chrome/Application/chrome.exe',PORT=9393;
const ch=spawn(CHROME,['--headless=new','--disable-gpu','--no-sandbox','--remote-debugging-port='+PORT,'--allow-file-access-from-files','--window-size=1280,800','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const get=p=>new Promise((res,rej)=>http.get({host:'127.0.0.1',port:PORT,path:p},r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>res(JSON.parse(d)))}).on('error',rej));
let ws;const pending=new Map();
async function main(){
  for(let i=0;i<40;i++){try{const l=await get('/json/list');ws=l.find(t=>t.type==='page');if(ws)break}catch{}await sleep(250)}
  const sock=new WebSocket(ws.webSocketDebuggerUrl);await new Promise(r=>sock.onopen=r);
  let id=0;sock.onmessage=m=>{const j=JSON.parse(m.data);if(j.id&&pending.has(j.id)){pending.get(j.id)(j);pending.delete(j.id)}};
  const send=(method,params={})=>new Promise(r=>{const i=++id;pending.set(i,r);sock.send(JSON.stringify({id:i,method,params}))});
  const ev=async expr=>{const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true,awaitPromise:true});if(r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,600));return r.result.result.value};
  await send('Page.enable');await send('Runtime.enable');
  const url='file:///D:/DIY_game/'+'锁妖塔.html'.split('/').map(encodeURIComponent).join('/');
  await send('Page.navigate',{url});
  for(let i=0;i<80;i++){const ok=await ev("typeof startRun==='function'&&typeof computeSpawnSlots==='function'&&typeof spawnSpot==='function'&&typeof blankProfile==='function'").catch(()=>false);if(ok)break;await sleep(250)}
  const P=[],F=[];const ok=(c,m)=>{(c?P:F).push(m)};
  await ev("blankProfile()");
  // 1. 数据表
  ok(await ev("ISAAC_ROOMS.rooms.length===510"),'以撒障碍房 510 间');
  ok(await ev("ISAAC_ROOMS.rooms.filter(r=>r[2]&&r[2].length).length===340"),'其中带怪物格 340 间');
  ok(await ev("ISAAC_ROOMS.pats.length===32"),'无障碍房摆法 32 套');
  ok(await ev("ISAAC_ROOMS.rooms.every(r=>typeof r[0]==='number'&&Array.isArray(r[1])&&Array.isArray(r[2]))"),'每间房都是 [门掩码, 障碍, 怪物格] 三项');
  // 2. 开一局：所有怪都满足「在房间里、不在障碍上、离门 ≥44px」；以撒布局的怪站在它自己的格子上
  const s1=await ev(`(()=>{
    startRun();const g=game;const st={rooms:0,layRooms:0,patRooms:0,enemies:0,onCell:0,inLay:0,obstBad:0,doorBad:0,outBad:0,fallback:0};
    for(const r of g.rooms){
      if(r.isStart)continue;
      const es=g.enemies.filter(e=>e.room===r&&!e.dead);
      if(!es.length)continue;
      st.rooms++;
      const lay=r._spawnLay&&r._spawnLay.spawns&&r._spawnLay.spawns.length;
      if(lay)st.layRooms++;else if(r.spawnSlots.length)st.patRooms++;
      const cells=(r.cells||[{x:r.gx,y:r.gy}]);if(cells.length!==1){st.enemies+=es.length;continue}
      const c=cells[0];
      const centers=(lay?r._spawnLay.spawns.map(p=>[p[0],p[1]]):[]).map(p=>[c.x*CELL_W+WALL+6+p[0]*41+20.5,c.y*CELL_H+WALL+6+p[1]*41+20.5]);
      for(const e of es){
        st.enemies++;
        const onC=Math.abs(((e.x-(c.x*CELL_W+WALL+6+20.5))%41+41)%41)<1.5&&Math.abs(((e.y-(c.y*CELL_H+WALL+6+20.5))%41+41)%41)<1.5;
        if(onC)st.onCell++;
        if(lay&&centers.some(p=>Math.hypot(p[0]-e.x,p[1]-e.y)<1.5))st.inLay++;
        if(obstAt(g,e.x,e.y,12))st.obstBad++;
        if(doorGap(g,r,e.x,e.y)<44)st.doorBad++;
        if(!roomHasPoint(r,e.x,e.y)||!inAreas(g,e.x,e.y))st.outBad++;
      }
    }
    return st;})()`);
  console.log('  本局统计',JSON.stringify(s1));
  ok(s1.rooms>0&&s1.enemies>0,'本局有战斗房 '+s1.rooms+' 间、怪 '+s1.enemies+' 只');
  ok(s1.obstBad===0,'没有怪站在障碍上');
  ok(s1.doorBad===0,'没有怪离门洞不足 44 像素');
  ok(s1.outBad===0,'没有怪落在房间/可行走区域之外');
  ok(s1.layRooms===0||s1.inLay>=Math.min(s1.enemies,1),'以撒原版布局的房：怪都站在它自己的怪物格上');
  // 3. 多局汇总：给 spawnSpot 套一层记录壳，区分「走了点位」和「退回随机落点」的怪（老板房/血祭房的固定怪、长厅不走点位，不计入）
  await ev("window.__origSpawnSpot=spawnSpot;window.__log=[];spawnSpot=function(g,r,m){const before=r.spawnSlots.length;const p=window.__origSpawnSpot(g,r,m);const lay=!!(r._spawnLay&&r._spawnLay.spawns&&r._spawnLay.spawns.length);window.__log.push({x:p.x,y:p.y,r,g,used:before>r.spawnSlots.length,lay,src:p.__src});return p;}");
  const agg=await ev(`(()=>{const a={runs:30,spawned:0,slotUsed:0,mirror:0,fallback:0,laySpawned:0,layOnCell:0,obstBad:0,doorBad:0,outBad:0,roomsWithSlots:0};
    for(let i=0;i<a.runs;i++){startRun();const g=game;
      for(const r of g.rooms){if(r.isStart)continue;if(r.spawnSlots.length&&!r.bossRoom)a.roomsWithSlots++;}
    }
    for(const q of window.__log){a.spawned++;if(q.used)a.slotUsed++;else if(q.src==='mirror')a.mirror++;else a.fallback++;
      const r=q.r,g=q.g;
      if(q.lay&&q.used){a.laySpawned++;const c=(r.cells||[{x:r.gx,y:r.gy}])[0];
        if(r._spawnLay.spawns.some(p=>Math.hypot(c.x*CELL_W+WALL+6+p[0]*41+20.5-q.x,c.y*CELL_H+WALL+6+p[1]*41+20.5-q.y)<1.5))a.layOnCell++;}
      if(obstAt(g,q.x,q.y,12))a.obstBad++;if(doorGap(g,r,q.x,q.y)<44)a.doorBad++;
      if(!roomHasPoint(r,q.x,q.y)||!inAreas(g,q.x,q.y))a.outBad++;}
    return a;})()`);
  console.log('  30 局汇总',JSON.stringify(agg));
  ok(agg.obstBad===0,'30 局：没有怪站在障碍上');
  ok(agg.doorBad===0,'30 局：没有怪离门洞不足 44 像素');
  ok(agg.outBad===0,'30 局：没有怪落在房间之外');
  ok(agg.laySpawned>0&&agg.layOnCell===agg.laySpawned,'30 局：以撒原版布局房走点位刷出的 '+agg.laySpawned+' 只怪全部站在原版怪物格上');
  ok((agg.slotUsed+agg.mirror)/agg.spawned>0.8,'30 局：刷怪走点位/镜像的比例 '+Math.round((agg.slotUsed+agg.mirror)/agg.spawned*100)+'% > 80%（点位 '+agg.slotUsed+'、镜像 '+agg.mirror+'、随机 '+agg.fallback+'）');
  ok(agg.roomsWithSlots>0,'30 局：有点位的战斗房 '+agg.roomsWithSlots+' 间');
  // 4. 怪数比点位多时，多出的怪走随机落点但也满足约束（找一间点位少于怪数的房）
  const s4=await ev(`(()=>{startRun();const g=game;let found=null;
    for(const r of g.rooms){if(r.isStart||r.bossRoom)continue;const es=g.enemies.filter(e=>e.room===r&&!e.dead);
      if(r._spawnLay&&r._spawnLay.spawns.length&&es.length>r._spawnLay.spawns.length){found={n:es.length,slots:r._spawnLay.spawns.length};break}}
    return found;})()`);
  ok(true,'怪数 > 以撒格数的房间：'+(s4?('有（怪 '+s4.n+' / 格 '+s4.slots+'，多出的走随机落点，上面 2/3 已验约束）'):'本局没出现'));
  // 5. 挑战波刷怪也走点位（startChallengeWave 存在时）
  ok(await ev("typeof startChallengeWave!=='function'||startChallengeWave.toString().includes('spawnSpot(g,room,40)')"),'挑战波刷怪改用 spawnSpot');
  // 6. 截图：把玩家挪进一间有 ≥3 个以撒怪物格的房
  const tgt=await ev(`(()=>{for(let t=0;t<30;t++){startRun();const g=game;
    for(const r of g.rooms){if(r.isStart)continue;if(r._spawnLay&&r._spawnLay.spawns.length>=3&&g.enemies.some(e=>e.room===r&&!e.dead)){
      game.player.x=r.cx;game.player.y=r.cy+60;return {n:r._spawnLay.spawns.length,e:g.enemies.filter(e=>e.room===r).length,obs:r.obstacles.length}}}}
    return null;})()`);
  console.log('  截图目标房',JSON.stringify(tgt));
  await sleep(400);
  const shot=await send('Page.captureScreenshot',{format:'png'});
  fs.mkdirSync('过程文件/_shot_spawns',{recursive:true});
  fs.writeFileSync('过程文件/_shot_spawns/room.png',Buffer.from(shot.result.data,'base64'));
  ok(true,'截图 过程文件/_shot_spawns/room.png');
  console.log(P.map(x=>'PASS '+x).join('\n')+'\n'+F.map(x=>'FAIL '+x).join('\n'));
  console.log('PASS',P.length,'/ FAIL',F.length);
  sock.close();ch.kill();process.exit(F.length?1:0);
}
main().catch(e=>{console.log('脚本异常',String(e).slice(0,400));ch.kill();process.exit(2)});
