// Node logic test for 锁妖塔 music/story/guide (no real DOM/browser)
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const main = fs.readFileSync(path.join(__dirname, '_main.js'), 'utf8');

const store = {};
const elements = {};
function makeEl(id) {
  return {
    id, style: {}, textContent: '', title: '', innerHTML: '', offsetHeight: 0, offsetWidth: 0,
    width: 0, height: 0, children: [],
    addEventListener() {}, removeEventListener() {}, appendChild() {}, remove() {},
    querySelector() { return null; }, querySelectorAll() { return []; }, getBoundingClientRect() { return {left:0,top:0,width:960,height:640}; },
    getContext() { return ctxStub; },
    toDataURL() { return 'data:image/png;base64,'; },
    focus() {}, blur() {}, click() {}
  };
}
const ctxStub = new Proxy({}, {
  get(t, p) {
    if (p in t) return t[p];
    if (p === 'measureText') return (s) => ({ width: String(s).length * 8 });
    if (p === 'createLinearGradient' || p === 'createRadialGradient' || p === 'createConicGradient') return () => ({ addColorStop() {} });
    if (p === 'getImageData') return () => ({ data: new Uint8ClampedArray(4) });
    if (p === 'createPattern') return () => ({});
    return () => {};
  },
  set(t, p, v) { t[p] = v; return true; }
});
const documentStub = {
  hidden: false,
  getElementById(id) { if (!elements[id]) elements[id] = makeEl(id); return elements[id]; },
  createElement(tag) { return makeEl(tag); },
  createTextNode(t) { return { nodeValue: t }; },
  addEventListener() {}, removeEventListener() {},
  querySelector() { return null; }, querySelectorAll() { return []; },
  body: makeEl('body'), documentElement: makeEl('html')
};
const sandbox = {
  document: documentStub,
  window: null,
  console,
  performance: { now: () => 1 },
  requestAnimationFrame() { return 1; },
  cancelAnimationFrame() {},
  setTimeout(fn) { return 1; }, clearTimeout() {},
  localStorage: {
    getItem(k) { return Object.prototype.hasOwnProperty.call(store, k) ? store[k] : null; },
    setItem(k, v) { store[k] = String(v); },
    removeItem(k) { delete store[k]; }
  },
  Image: class { constructor() { this.onload = null; this.onerror = null; } set src(v) { this._src = v; } get src() { return this._src; } },
  navigator: { userAgent: 'node' },
  innerWidth: 1280, innerHeight: 720,
  addEventListener() {}, removeEventListener() {},
  atob: (b64) => Buffer.from(b64, 'base64').toString('binary'),
  btoa: (bin) => Buffer.from(bin, 'binary').toString('base64'),
  URL, Blob, ArrayBuffer, Uint8Array, DataView, TextDecoder, TextEncoder
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;

const tests = String.raw`
(function runTests(){
  let passed=0; const fails=[];
  function ok(cond,msg){ if(cond)passed++; else fails.push(msg); }
  function eq(a,b,msg){ ok(a===b, msg+' (got '+a+' expected '+b+')'); }
  // 0. defaults
  let m=defaultMeta();
  eq(m.bgm,true,'default bgm on');
  ok(m.story&&m.story.v===1&&typeof m.story.seen==='object','default story shape');
  ok(m.guide&&m.guide.v===1&&typeof m.guide.done==='object'&&m.guide.muted===false,'default guide shape');
  // legacy old save: sfx off and no bgm/story/guide
  meta=Object.assign(defaultMeta(),{sfx:false,jade:5}); delete meta.bgm; delete meta.story; delete meta.guide;
  ensureMetaExtras({jade:5,sfx:false});
  eq(meta.bgm,false,'legacy sfx off => bgm off');
  ok(meta.story.seen.prologue===true,'legacy save marks prologue seen');
  ok(meta.guide&&meta.guide.muted===false,'legacy guide default off-flag false');
  // legacy save with sfx absent/default => bgm on
  meta=Object.assign(defaultMeta(),{jade:7}); delete meta.bgm; delete meta.story; delete meta.guide;
  ensureMetaExtras({jade:7});
  eq(meta.bgm,true,'legacy normal => bgm on');
  // new save should not be marked seen
  meta=defaultMeta(); eq(storySeen('prologue'),false,'new save prologue unseen');
  // story DB completeness
  ['prologue','firstDeath','ascend','floor3Clear','floor4Enter','floor6Clear'].forEach(k=>ok(STORY_DB[k]&&STORY_DB[k].type==='full'&&STORY_DB[k].pages.length>=1,'story full '+k));
  for(let i=1;i<=7;i++) ok(STORY_DB['realm_'+i]&&STORY_DB['realm_'+i].type==='full','realm story '+i);
  ['jin','mu','shui','huo','tu','xie'].forEach(a=>ok(STORY_DB['attr_'+a]&&STORY_DB['attr_'+a].type==='full','attr story '+a));
  ['firstGongfa','firstMishu','firstPill','firstQingxin','firstLingdan','firstFulu'].forEach(k=>ok(STORY_DB[k]&&STORY_DB[k].type==='mono','mono story '+k));
  // story once + pages + close marks seen
  meta=defaultMeta(); storyOverlay=null; storyQueue=[]; monoQueue=[]; monoCur=null;
  triggerStory('firstDeath'); triggerStory('firstDeath');
  eq(storyQueue.length,1,'dedupe story queue');
  ok(openNextStory()===true,'openNextStory true');
  ok(storyOverlay&&storyOverlay.id==='firstDeath','overlay id');
  eq(storyOverlay.pages.length,2,'firstDeath 2 pages');
  advanceStory(); eq(storyOverlay.idx,1,'advance page'); 
  advanceStory(); eq(storyOverlay,null,'close after last page');
  eq(storySeen('firstDeath'),true,'seen persisted');
  triggerStory('firstDeath'); eq(storyQueue.length,0,'no retrigger after seen');
  // Esc skip marks seen
  triggerStory('ascend'); openNextStory(); closeStory(); eq(storySeen('ascend'),true,'skip marks seen');
  // mono
  meta=defaultMeta(); monoCur=null; monoQueue=[]; storyQueue=[]; storyOverlay=null;
  triggerStory('firstPill'); triggerStory('firstPill');
  eq(monoQueue.length,1,'mono dedupe');
  updateMono(0.1);
  ok(monoCur&&monoCur.id==='firstPill','mono current');
  eq(storySeen('firstPill'),true,'mono marks seen on show');
  updateMono(5.1); eq(monoCur,null,'mono expire 5s');
  triggerStory('firstPill'); eq(monoQueue.length,0,'mono no retrigger');
  // event freeze
  meta=defaultMeta(); storyOverlay=null; storyQueue=[]; scene='run'; game={intro:null,mbook:null,meditate:null,showHelp:false,bossIntro:null}; paused=true;
  update(0.2); // paused, updateRun skipped
  // guide starter chain
  meta=defaultMeta(); guideCur=null; guideQueue=[]; scene='run'; paused=false; storyOverlay=null;
  const g={player:{x:0,y:0},intro:null,mbook:null,meditate:null,showHelp:false,bossIntro:null};
  ensureStarterGuide(); eq(guideQueue.length,1,'starter queue one'); eq(guideQueue[0],'move','starter starts move');
  updateGuide(g,0.1); eq(guideCur,'move','guide current move');
  g.player.x=20; updateGuide(g,0.1); eq(guideCur,'move','20 moved still move');
  g.player.x=48; updateGuide(g,0.1); eq(guideDone('move'),true,'48 moved completes move');
  eq(guideCur,null,'move clears cur');
  ok(guideQueue.indexOf('aim')>=0,'aim queued after move');
  updateGuide(g,0.1); eq(guideCur,'aim','guide picks aim');
  completeGuide('aim'); eq(guideCur,null,'aim complete');
  ok(guideQueue.indexOf('dash')>=0,'dash queued');
  updateGuide(g,0.1); eq(guideCur,'dash','guide picks dash');
  completeGuide('dash');
  ok(guideQueue.indexOf('meditate')>=0,'meditate queued');
  updateGuide(g,0.1); eq(guideCur,'meditate','guide picks meditate');
  completeGuide('meditate'); eq(guideQueue.length,0,'starter chain ends');
  // side guides & reset
  resetGuide();
  eq(Object.keys(meta.guide.done).length,0,'reset clears done'); eq(meta.guide.muted,false,'reset unmutes');
  eq(guideQueue[0],'move','reset re-queues move');
  requestGuide('pill'); ok(guideQueue.indexOf('pill')>0,'pill queued after starter');
  requestGuide('pill'); eq(guideQueue.filter(x=>x==='pill').length,1,'pill dedupe');
  completeGuide('pill'); eq(guideDone('pill'),true,'pill done');
  meta.guide.muted=true; updateGuide(g,0.1); eq(guideCur,null,'muted clears current'); eq(guideQueue.length,0,'muted clears queue');
  // guide freeze while modal/story/paused
  meta=defaultMeta(); guideCur=null; guideQueue=[]; ensureStarterGuide(); updateGuide(g,0.1); eq(guideCur,'move','fresh guide');
  const before=g.player.x;
  console.log('DBG fresh guide', {scene,paused,guideCur,guideQueue,so:!!storyOverlay,muted:meta.guide.muted,done:meta.guide.done});
  storyOverlay={id:'x',pages:['a'],idx:0,t:0,def:{speaker:'旁白'}}; updateGuide(g,1); eq(guideCur,'move','guide frozen by story overlay');
  const soT=storyOverlay.t; update(1); ok(storyOverlay.t>soT,'updateStory advances in story overlay');
  eq(storyOverlay.id,'x','story remains'); storyOverlay=null;
  scene='menu'; update(0.1); eq(guideCur,'move','menu/not run does not advance guide');
  // integration: pickup first pill => mono + guide; use pill => guide done
  meta=defaultMeta(); monoCur=null; monoQueue=[]; guideCur=null; guideQueue=[]; storyOverlay=null; storyQueue=[];
  const gi={player:{x:10,y:10,items:Array(6).fill(null),selItem:0,hp:50,hpMax:100,mp:10,mpMax:60},fx:[],pickups:[],gongfaInv:[],mishuInv:[]};
  applyPickup(gi,{type:'pill',x:10,y:10});
  ok(monoQueue.indexOf('firstPill')>=0,'pickup pill queues mono');
  ok(guideQueue.indexOf('pill')>=0,'pickup pill queues guide');
  updateMono(0.1); ok(monoCur&&monoCur.id==='firstPill','mono displayed');
  useItem(gi); ok(guideDone('pill'),'using pill completes guide');
  ok(gi.player.items[0]===null||gi.player.items[0].count===0,'pill consumed');
  // integration: pickup each item type queues its mono/guide
  meta=defaultMeta(); monoCur=null; monoQueue=[]; guideCur=null; guideQueue=[]; storyOverlay=null;
  const gj={player:{x:10,y:10,items:Array(6).fill(null),selItem:0,hp:50,hpMax:100,mp:10,mpMax:60},fx:[],pickups:[],gongfaInv:[],mishuInv:[]};
  applyPickup(gj,{type:'gongfa',gfid:'0_jin',x:10,y:10});
  ok(monoQueue.indexOf('firstGongfa')>=0,'gongfa pickup queues mono');
  applyPickup(gj,{type:'mishu',mid:'hutilingguang',x:10,y:10});
  ok(monoQueue.indexOf('firstMishu')>=0,'mishu pickup queues mono');
  ok(guideQueue.indexOf('mishu_cast')>=0,'mishu pickup queues mishu_cast guide');
  applyPickup(gj,{type:'fulu',mid:'hutilingguang',r:0,count:3,x:10,y:10});
  ok(monoQueue.indexOf('firstFulu')>=0,'fulu pickup queues mono');
  ok(guideQueue.indexOf('fulu')>=0,'fulu pickup queues fulu guide');
  applyPickup(gj,{type:'qingxin',x:10,y:10});
  ok(monoQueue.indexOf('firstQingxin')>=0,'qingxin pickup queues mono');
  applyPickup(gj,{type:'lingdan',x:10,y:10});
  ok(monoQueue.indexOf('firstLingdan')>=0,'lingdan pickup queues mono');
  // integration: pickup does not retrigger once seen
  meta.story.seen.firstPill=true; monoQueue=[]; applyPickup(gj,{type:'pill',x:10,y:10});
  eq(monoQueue.indexOf('firstPill'),-1,'firstPill no retrigger');
  // (源字符串钩子另由静态脚本检查)
  // BGM fake engine
  let started=0,stopped=0;
  function makeGain(){ return {gain:{value:0}, connect(){}}; }
  audioCtx={ state:'running', destination:{}, resume(){}, createGain:makeGain,
    createBufferSource(){ return { buffer:null, loop:false, connect(){}, start(){started++}, stop(){stopped++} }; },
    decodeAudioData(){ return Promise.resolve({fake:1}); } };
  bgmBufs.main={}; bgmBufs.explore={}; bgmBufs.battle={}; bgmBufs.boss={};
  bgmMaster=makeGain(); bgmCur=null; bgmFading=[]; bgmWanted=''; bgmUnlocked=true; bgmHalted=false; for(const k in bgmFailed)delete bgmFailed[k]; for(const k in bgmLoading)delete bgmLoading[k];
  meta=defaultMeta(); scene='menu'; game=null; paused=false; document.hidden=false;
  bgmTick(0.1); ok(bgmCur&&bgmCur.name==='main','menu plays main');
  eq(bgmWanted,'main','want main');
  scene='hall'; bgmTick(0.1); ok(bgmCur&&bgmCur.name==='main','hall reuses main');
  // run explore
  scene='run'; game={intro:null,mbook:null,meditate:null,showHelp:false,bossIntro:null,curRoom:null,lockedRoom:null,enemies:[],player:{}};
  bgmTick(0.1); eq(bgmWanted,'explore','run explore track');
  ok(bgmCur&&bgmCur.name==='explore','explore starts');
  ok(bgmFading.length>=1,'crossfade old track');
  // battle
  game.enemies=[{dead:false,boss:false,room:null}]; game.curRoom={cleared:false}; game.lockedRoom={};
  bgmTick(0.1); eq(bgmWanted,'battle','battle on inBattle');
  // boss
  game.lockedRoom=null; game.curRoom={cleared:false,bossRoom:false}; game.bossIntro={t:1};
  bgmTick(0.1); eq(bgmWanted,'boss','boss on bossIntro');
  // pause ducking
  game.bossIntro=null; game.enemies=[]; game.lockedRoom=null; game.curRoom=null; scene='run'; paused=true;
  bgmMaster.gain.value=1; bgmTick(0.1); ok(bgmMaster.gain.value<1,'pause ducks volume');
  // toggling off fades and stops
  paused=false; meta.bgm=false; bgmCur={name:'explore',src:{start(){},stop(){stopped++}},gain:{gain:{value:1}}}; bgmMaster.gain.value=0.4; bgmWanted='explore';
  bgmTick(1); eq(bgmMaster.gain.value,0,'mute => master 0');
  ok(bgmCur===null,'mute stops current after fade');
  meta.bgm=true; scene='menu'; bgmTick(0.1);
  // decode fail doesn't throw
  delete bgmBufs.battle; for(const k in bgmFailed)delete bgmFailed[k]; for(const k in bgmLoading)delete bgmLoading[k]; audioCtx.decodeAudioData=function(){ throw new Error('bad'); };
  let threw=false; try{ bgmReq('battle'); }catch(e){ threw=true; }
  eq(threw,false,'decode failure swallowed'); eq(bgmFailed.battle,true,'decode failure marked failed');
  // storyDraw no throw with stub ctx
  meta=defaultMeta(); storyOverlay={id:'prologue',def:STORY_DB.prologue,pages:STORY_DB.prologue.pages,idx:0,t:0,replay:false};
  let drawThrew=false; try{ drawStory(); }catch(e){ drawThrew=true; console.log('drawStory err',e); }
  eq(drawThrew,false,'drawStory no throw');
  // sync dom no throw
  try{ scene='run'; game={intro:null,mbook:null,meditate:null,showHelp:false,bossIntro:null}; syncGuideDom(); }catch(e){ fails.push('syncGuideDom threw '+e.message); }
  // update with story overlay freezes updateRun
  storyOverlay={id:'x',def:{speaker:'旁白'},pages:['a'],idx:0,t:0,replay:false}; scene='run'; game=null;
  const t0=storyOverlay.t; update(0.1); ok(storyOverlay.t>t0,'update story advances');
  console.log('TESTS passed='+passed+' failed='+fails.length);
  fails.forEach(f=>console.log('FAIL: '+f));
  if(fails.length) throw new Error('test failures: '+fails.length);
})();
`;

try {
  vm.runInNewContext(main + '\n' + tests, sandbox, { filename: 'main-under-test.js' });
} catch (e) {
  console.error('TEST HARNESS ERROR:', e && e.stack || e);
  process.exit(1);
}
