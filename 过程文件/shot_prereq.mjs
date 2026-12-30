// 截图：G 修炼台（底部修为条）+ T 参悟面板（只剩参悟）
import {spawn} from 'node:child_process';
import fs from 'node:fs';
const CHROME='C:/Program Files/Google/Chrome/Application/chrome.exe',PORT=9392;
const ch=spawn(CHROME,['--headless=new','--disable-gpu','--no-sandbox','--remote-debugging-port='+PORT,'--window-size=900,560','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const get=p=>new Promise((res,rej)=>fetch('http://127.0.0.1:'+PORT+p).then(r=>r.json()).then(res,rej));
async function main(){
  let ws;for(let i=0;i<40;i++){try{const l=await get('/json/list');ws=l.find(t=>t.type==='page');if(ws)break}catch{}await sleep(250)}
  const sock=new WebSocket(ws.webSocketDebuggerUrl);await new Promise(r=>sock.onopen=r);
  let id=0;const pending=new Map();sock.onmessage=m=>{const j=JSON.parse(m.data);if(j.id&&pending.has(j.id)){pending.get(j.id)(j);pending.delete(j.id)}};
  const send=(method,params={})=>new Promise(r=>{const i=++id;pending.set(i,r);sock.send(JSON.stringify({id:i,method,params}))});
  const ev=async expr=>{const r=await send('Runtime.evaluate',{expression:expr,returnByValue:true,awaitPromise:true});if(r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,300));return r.result.result.value};
  await send('Page.enable');await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:900,height:560,deviceScaleFactor:3,mobile:false});
  await send('Page.navigate',{url:'file:///D:/DIY_game/'+encodeURIComponent('锁妖塔.html')});
  for(let i=0;i<80;i++){if(await ev("typeof blankProfile==='function'&&typeof gfDrawBreakBar==='function'").catch(()=>false))break;await sleep(250)}
  fs.mkdirSync('过程文件/_shot_prereq',{recursive:true});
  const clip={x:150,y:60,width:600,height:330,scale:1};
  // G 修炼台：有功法资格、修为 0/30、灵石 1000
  await ev(`blankProfile();startRun();game.gongfaLearnedRun['0_jin']=1;game.lingshi=1000;openGfTree(game);'ok'`);
  await sleep(700);
  let shot=await send('Page.captureScreenshot',{format:'png',clip});
  fs.writeFileSync('过程文件/_shot_prereq/gtree.png',Buffer.from(shot.result.data,'base64'));
  // G 修炼台：修为注满，条变金色可突破
  await ev(`game.lingshi=1000;fillBar(game);'ok'`);
  await sleep(300);
  shot=await send('Page.captureScreenshot',{format:'png',clip});
  fs.writeFileSync('过程文件/_shot_prereq/gtree_full.png',Buffer.from(shot.result.data,'base64'));
  // T 参悟面板：三种状态
  await ev(`game.gfTree=null;game.gongfaInv=['1_jin','0_huo','3_shui'];meta.gongfaProgress['0_huo']=JINGJIE[0].full;meta.gongfaProgress['0_shui']=JINGJIE[0].full;meta.gongfaProgress['1_shui']=JINGJIE[1].full;meta.gongfaProgress['2_shui']=JINGJIE[2].full;startMeditate(game);game.meditate.sel=0;drawMeditate(game);'ok'`);
  await sleep(300);
  shot=await send('Page.captureScreenshot',{format:'png',clip});
  fs.writeFileSync('过程文件/_shot_prereq/meditate.png',Buffer.from(shot.result.data,'base64'));
  console.log('saved');sock.close();ch.kill();process.exit(0);
}
main().catch(e=>{console.log('脚本异常',String(e).slice(0,300));ch.kill();process.exit(2)});
