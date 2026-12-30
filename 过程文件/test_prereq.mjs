// 功法参悟前置链 + 已参悟圆满卷轴拾取消散 —— 无头 Chrome 真加载测试
import {spawn} from 'node:child_process';
import http from 'node:http';
import fs from 'node:fs';
const CHROME='C:/Program Files/Google/Chrome/Application/chrome.exe',PORT=9391;
const html=fs.readFileSync('锁妖塔.html','utf8');
const ch=spawn(CHROME,['--headless=new','--disable-gpu','--no-sandbox','--remote-debugging-port='+PORT,'--allow-file-access-from-files','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const get=p=>new Promise((res,rej)=>http.get({host:'127.0.0.1',port:PORT,path:p},r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>res(JSON.parse(d)))}).on('error',rej));
let ws;const pending=new Map();
async function main(){
  for(let i=0;i<40;i++){try{const l=await get('/json/list');ws=l.find(t=>t.type==='page');if(ws)break}catch{}await sleep(250)}
  const sock=new WebSocket(ws.webSocketDebuggerUrl);await new Promise(r=>sock.onopen=r);
  let id=0;sock.onmessage=m=>{const j=JSON.parse(m.data);if(j.id&&pending.has(j.id)){pending.get(j.id)(j);pending.delete(j.id)}};
  const send=(method,params={})=>new Promise(r=>{const i=++id;pending.set(i,r);sock.send(JSON.stringify({id:i,method,params}))});
  const ev=async expr=>{const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true,awaitPromise:true});if(r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,400));return r.result.result.value};
  await send('Page.enable');await send('Runtime.enable');
  const url='file:///D:/DIY_game/'+'锁妖塔.html'.split('/').map(encodeURIComponent).join('/');
  await send('Page.navigate',{url});
  for(let i=0;i<80;i++){const ok=await ev("typeof startRun==='function'&&typeof applyPickup==='function'&&typeof updateMeditate==='function'&&typeof gfPrevMissing==='function'").catch(()=>false);if(ok)break;await sleep(250)}
  const P=[],F=[];const ok=(c,m)=>{(c?P:F).push(m)};
  // 基础：把 meta 换成空白档
  await ev("blankProfile()");
  ok(await ev("gfPrevMissing('0_jin')===''"),'炼气期功法没有上一部，不受限');
  ok(await ev("gfPrevMissing('1_jin')==='0_jin'"),"筑基·金缺上一部时返回 '0_jin'");
  ok(await ev("gfPrevMissing('3_huo')==='2_huo'"),"金丹·火缺上一部时返回 '2_huo'");
  await ev("meta.gongfaProgress['0_jin']=JINGJIE[0].full");
  ok(await ev("gfPrevMissing('1_jin')===''"),'炼气·金参悟圆满后，筑基·金不再缺上一部');
  ok(await ev("gfPrevMissing('2_jin')==='1_jin'"),'金丹·金仍缺筑基·金');
  // 参悟面板：缺上一部按 E 不扣悟道、不进答题
  await ev("meta.gongfaProgress={};inStoneRoom=()=>true;startRun();game.gongfaInv=['1_jin'];meta.wudao=999;startMeditate(game);keys['e']=true;updateMeditate(game,0.016)");
  ok(await ev("game.meditate.stage==='select'"),'缺上一部：仍停在选卷轴页');
  ok((await ev("game.meditate.hint||''")).includes('上一部《炼气·金剑诀》'),'提示文案：需先参悟上一部《炼气·金剑诀》');
  ok(await ev("meta.wudao===999"),'缺上一部：不扣悟道值');
  // 上一部圆满后可参悟
  await ev("meta.gongfaProgress['1_jin']=0;meta.gongfaProgress['0_jin']=JINGJIE[0].full;meta.wudao=999;keys['e']=true;updateMeditate(game,0.016)");
  ok(await ev("game.meditate.stage==='quiz'"),'上一部圆满后按 E 进入答题');
  ok(await ev("meta.wudao===999-JINGJIE[1].cost"),'按筑基价扣悟道值（扣 '+await ev('JINGJIE[1].cost')+'）');
  // 拾取：已参悟圆满的卷轴就地消散
  await ev("startRun()");
  const r1=await ev("meta.gongfaProgress['0_jin']=JINGJIE[0].full;applyPickup(game,{type:'gongfa',gfid:'0_jin',x:game.player.x,y:game.player.y})");
  ok(r1===true,'已圆满卷轴：applyPickup 返回 true（地上移除）');
  ok(await ev("game.gongfaInv.length===0"),'已圆满卷轴：不进识海');
  ok((await ev("game.fx.some(f=>f.type==='text'&&f.text.includes('已参悟，卷轴消散'))")),'飘字：《炼气·金剑诀》已参悟，卷轴消散');
  // 拾取：未圆满的卷轴照常进识海
  await ev("meta.gongfaProgress['0_jin']=0;applyPickup(game,{type:'gongfa',gfid:'0_jin',x:game.player.x,y:game.player.y})");
  ok(await ev("game.gongfaInv.includes('0_jin')"),'未圆满卷轴：照常进识海');
  // 参悟面板列表：缺上一部的卷轴标红（走一遍 drawMeditate 不报错）
  await ev("game.gongfaInv=['1_jin','0_jin'];startMeditate(game);game.meditate.sel=0;drawMeditate(game)");
  ok(true,'drawMeditate 列表渲染无异常');
  console.log(P.map(x=>'PASS '+x).join('\n')+'\n'+F.map(x=>'FAIL '+x).join('\n'));
  console.log('PASS',P.length,'/ FAIL',F.length);
  sock.close();ch.kill();process.exit(F.length?1:0);
}
main().catch(e=>{console.log('脚本异常',String(e).slice(0,300));ch.kill();process.exit(2)});
