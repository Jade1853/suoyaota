# -*- coding: utf-8 -*-
"""Patch D:/DIY_game/锁妖塔.html: embedded BGM + story + novice guide (single-file)."""
import base64, json, sys
from pathlib import Path

ROOT = Path(r'D:\DIY_game')
HTML = ROOT / '锁妖塔.html'
raw = HTML.read_bytes()
s = raw.decode('utf-8')
assert '\r\n' not in s, 'expected LF line endings'

def rep(name, old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('ANCHOR FAIL [%s]: found %d, expected %d; head=%r' % (name, c, n, old[:120]))
    s = s.replace(old, new, n)

# ---------------- 1. CSS ----------------
css_add = '''
#guideBar{display:none;flex:none;width:960px;box-sizing:border-box;background:linear-gradient(180deg,#15121f 0%,#0d0b14 100%);border:2px solid #6f5f42;border-top:none;padding:4px 10px;font-family:"Microsoft YaHei","PingFang SC",sans-serif;color:#d8d2c4;user-select:none;flex-direction:column;gap:2px}
#guideMono{display:none;align-items:center;height:20px;font-size:12px;color:#e8dcc0}
#guideMono .who{color:#ffd76a;font-weight:700;margin-right:4px;flex:none}
#guideMonoText{flex:1;min-width:0;overflow:hidden;white-space:nowrap;text-overflow:ellipsis}
.guideX{flex:none;background:none;border:none;color:#8a8496;font:13px "Microsoft YaHei",sans-serif;cursor:pointer;padding:0 4px}
.guideX:hover{color:#ffe9a8}
#guideHintRow{display:flex;align-items:center;height:22px;font-size:12px;color:#cfc6b4;white-space:nowrap}
#guideKey{flex:none;display:inline-block;min-width:20px;padding:1px 6px;margin-right:6px;box-sizing:border-box;text-align:center;background:#2a2436;border:1px solid #9a8a60;border-radius:4px;font:bold 11px "Microsoft YaHei",sans-serif;color:#ffe9a8}
#guideText{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
#guideClose{flex:none;margin-left:8px;background:none;border:1px solid #5a5040;border-radius:4px;color:#9a92a6;font:11px "Microsoft YaHei",sans-serif;cursor:pointer;padding:1px 5px}
#guideClose:hover{color:#e8dcc0;border-color:#9a8a60}
'''
rep('css', '</style>\n</head>', css_add + '</style>\n</head>')

guide_html = '<div id="guideBar"><div id="guideMono"><span class="who" id="guideWho">你</span><span id="guideMonoText"></span><button class="guideX" id="guideMonoClose" title="收起">×</button></div><div id="guideHintRow"><span id="guideKey">？</span><span id="guideText"></span><button id="guideClose" title="可在「？关于」中重开">关闭引导</button></div></div>\n'
rep('html-guide', '<div id="itemBar"></div>\n</div>', '<div id="itemBar"></div>\n' + guide_html + '</div>')

# ---------------- 2. BGM data script ----------------
bgm_raw = {}
for name in ('menu', 'hall', 'battle', 'boss'):
    fp = ROOT / '素材' / '音乐' / '内嵌版' / (name + '.mp3')
    b = fp.read_bytes()
    assert b[:3] != b'ID3' or True
    bgm_raw[name] = base64.b64encode(b).decode('ascii')
bgm_json = json.dumps(bgm_raw, separators=(',', ':'), ensure_ascii=True)
rep('bgm-data', '</div>\n</div>\n<script>\nconst VW=568,VH=320;',
    '</div>\n</div>\n<script>window.BGM_RAW=' + bgm_json + ';</script>\n<script>\nconst VW=568,VH=320;')

# ---------------- 3. fitCanvas incl guideBar ----------------
rep('fitCanvas-head',
    "  const hud=document.getElementById('hudTop'),bar=document.getElementById('itemBar');\n  let extra=0;\n  if(hud)extra+=hud.offsetHeight;\n  if(bar)extra+=bar.offsetHeight;",
    "  const hud=document.getElementById('hudTop'),bar=document.getElementById('itemBar'),gbar=document.getElementById('guideBar');\n  let extra=0;\n  if(hud)extra+=hud.offsetHeight;\n  if(bar)extra+=bar.offsetHeight;\n  if(gbar&&gbar.style.display!=='none')extra+=gbar.offsetHeight;")
rep('fitCanvas-width',
    "  if(hud)hud.style.width=w+'px';\n  if(bar)bar.style.width=w+'px';",
    "  if(hud)hud.style.width=w+'px';\n  if(bar)bar.style.width=w+'px';\n  if(gbar)gbar.style.width=w+'px';")

# ---------------- 4. meta defaults / legacy migration ----------------
rep('defaultMeta',
    "function defaultMeta(){return{jade:0,wudao:0,shenhun:0,week:1,perm:{hp:0,atk:0,spd:0,rate:0},runs:0,realm:0,phase:0,gongfaProgress:{},gongfaLearned:{},mishuProgress:{},mishuLearned:{}}}",
    "function defaultMeta(){return{jade:0,wudao:0,shenhun:0,week:1,perm:{hp:0,atk:0,spd:0,rate:0},runs:0,realm:0,phase:0,gongfaProgress:{},gongfaLearned:{},mishuProgress:{},mishuLearned:{},bgm:true,story:{v:1,seen:{}},guide:{v:1,done:{},muted:false}}}\n"
    "// 老存档补齐新字段：没有 story 的老档不突然弹序章；没存过 bgm 的，之前关了音效就默认静音\n"
    "function ensureMetaExtras(raw){\n"
    "  const rawStory=(raw&&raw.story&&raw.story.seen&&typeof raw.story.seen==='object')?raw.story.seen:null;\n"
    "  if(!meta.story||typeof meta.story!=='object')meta.story={v:1,seen:{}};\n"
    "  if(!meta.story.seen||typeof meta.story.seen!=='object')meta.story.seen={};\n"
    "  if(!rawStory&&raw)meta.story.seen.prologue=true;\n"
    "  meta.story.v=1;\n"
    "  if(!meta.guide||typeof meta.guide!=='object')meta.guide={v:1,done:{},muted:false};\n"
    "  if(!meta.guide.done||typeof meta.guide.done!=='object')meta.guide.done={};\n"
    "  if(typeof meta.guide.muted!=='boolean')meta.guide.muted=false;\n"
    "  meta.guide.v=1;\n"
    "  if(typeof meta.bgm!=='boolean')meta.bgm=(raw&&raw.sfx===false)?false:true;\n"
    "}")
rep('loadMeta',
    "    const d=defaultMeta();\n    meta=s?Object.assign(d,JSON.parse(s)):d;\n    meta.perm=Object.assign(defaultMeta().perm,meta.perm||{});",
    "    const d=defaultMeta();\n    let rawObj=null;\n    if(s){rawObj=JSON.parse(s);meta=Object.assign(d,rawObj);}else{meta=d;}\n    meta.perm=Object.assign(defaultMeta().perm,meta.perm||{});")
rep('loadMeta-extras',
    "    meta.week=Math.max(1,Math.floor(meta.week));\n  }catch(e){meta=defaultMeta()}",
    "    meta.week=Math.max(1,Math.floor(meta.week));\n    if(rawObj)ensureMetaExtras(rawObj);\n  }catch(e){meta=defaultMeta()}")
rep('readSlot-meta',
    "    // 恢复该存档自己的永久数据（魂玉/悟道/神魂/周目/境界/轮回殿强化/参悟进度）\n    meta=Object.assign(defaultMeta(),s.metaSnapshot||{});\n    meta.perm=Object.assign(defaultMeta().perm,meta.perm||{});\n    meta.gongfaProgress=meta.gongfaProgress||{};\n    meta.gongfaLearned=meta.gongfaLearned||{};\n    meta.mishuProgress=meta.mishuProgress||{};\n    meta.mishuLearned=meta.mishuLearned||{};",
    "    // 恢复该存档自己的永久数据（魂玉/悟道/神魂/周目/境界/轮回殿强化/参悟进度）\n    const rawSnap=s.metaSnapshot||{};\n    meta=Object.assign(defaultMeta(),rawSnap);\n    meta.perm=Object.assign(defaultMeta().perm,meta.perm||{});\n    meta.gongfaProgress=meta.gongfaProgress||{};\n    meta.gongfaLearned=meta.gongfaLearned||{};\n    meta.mishuProgress=meta.mishuProgress||{};\n    meta.mishuLearned=meta.mishuLearned||{};\n    ensureMetaExtras(rawSnap);")
rep('readSlot-tail',
    "    paused=false;\n    scene='run';\n    transition=null;\n    keys['e']=false;\n    return true;",
    "    paused=false;\n    scene='run';\n    transition=null;\n    keys['e']=false;\n    guideCur=null;guideQueue=[];monoCur=null;monoQueue=[];storyOverlay=null;storyQueue=[];\n    ensureStarterGuide();\n    if(meta.story&&meta.story.seen&&!meta.story.seen.prologue)triggerStory('prologue');\n    return true;")

# ---------------- 5. BGM engine after toggleSfx ----------------
bgm_code = r'''
// ===== 背景音乐：四首内嵌曲，独立增益链，不经音效总线，场景切换 0.9s 交叉淡化 =====
let bgmMaster=null,bgmCur=null,bgmFading=[],bgmWanted='',bgmUnlocked=false,bgmHalted=false;
const bgmBufs={},bgmLoading={},bgmFailed={};
const BGM_VOL={main:0.5,explore:0.95,battle:0.55,boss:0.6};
function bgmOn(){return !meta||meta.bgm!==false}
function bgmDesiredTrack(){
  if(scene==='menu'||scene==='slots'||scene==='dead'||scene==='win'||scene==='hall')return 'main';
  if(scene==='run'&&game){
    const br=game.bossIntro||(game.curRoom&&game.curRoom.bossRoom&&game.enemies.some(e=>!e.dead&&e.boss));
    if(br)return 'boss';
    if(typeof inBattle==='function'&&inBattle(game))return 'battle';
    return 'explore';
  }
  return 'main';
}
function bgmVolFor(name){
  let v=BGM_VOL[name]||0.45;
  if(scene==='hall')v*=0.42;
  else if(scene==='dead'||scene==='win'||scene==='slots')v*=0.8;
  if(scene==='run'&&game&&(paused||game.showHelp||game.meditate))v*=0.35;
  return v;
}
function bgmApproach(cur,target,dt,sec){
  if(!(dt>0))return cur;
  const step=dt/sec;
  return cur<target?Math.min(target,cur+step):Math.max(target,cur-step);
}
function bgmEnsure(){
  if(!audioCtx)audioCtx=new (window.AudioContext||window.webkitAudioContext)();
  if(audioCtx.state==='suspended')audioCtx.resume();
  if(!bgmMaster){bgmMaster=audioCtx.createGain();bgmMaster.gain.value=0;bgmMaster.connect(audioCtx.destination);}
  return true;
}
function bgmReq(name){
  if(!name)return null;
  if(bgmBufs[name])return bgmBufs[name];
  if(bgmLoading[name]||bgmFailed[name])return null;
  if(!audioCtx)return null;
  const raw=(window.BGM_RAW||{})[name];
  if(!raw){bgmFailed[name]=true;return null;}
  bgmLoading[name]=true;
  try{
    const bin=atob(raw),n=bin.length,u8=new Uint8Array(n);
    for(let i=0;i<n;i++)u8[i]=bin.charCodeAt(i);
    let p=null;
    try{p=audioCtx.decodeAudioData(u8.buffer);}catch(e){p=null;}
    if(p&&typeof p.then==='function'){
      p.then(buf=>{bgmBufs[name]=buf;bgmLoading[name]=false;}).catch(()=>{bgmFailed[name]=true;bgmLoading[name]=false;});
    }else{
      audioCtx.decodeAudioData(u8.buffer,buf=>{bgmBufs[name]=buf;bgmLoading[name]=false;},()=>{bgmFailed[name]=true;bgmLoading[name]=false;});
    }
  }catch(e){bgmFailed[name]=true;bgmLoading[name]=false;}
  return null;
}
function bgmStart(name){
  const b=bgmReq(name);if(!b)return false;
  try{
    const src=audioCtx.createBufferSource();src.buffer=b;src.loop=true;
    const g=audioCtx.createGain();g.gain.value=0;
    src.connect(g);g.connect(bgmMaster);src.start(0);
    if(bgmCur)bgmFading.push(bgmCur);
    bgmCur={name:name,src:src,gain:g};
    return true;
  }catch(e){return false;}
}
function bgmStopAll(){
  if(bgmCur){try{bgmCur.src.stop()}catch(e){}bgmCur=null;}
  for(const tr of bgmFading){try{tr.src.stop()}catch(e){}}
  bgmFading=[];bgmWanted='';
  if(bgmMaster){try{bgmMaster.gain.value=0}catch(e){}}
}
function bgmHalt(){bgmHalted=true;bgmStopAll();}
function bgmUnlock(){
  try{bgmEnsure();bgmUnlocked=true;if(!document.hidden)bgmHalted=false;}catch(e){}
  try{bgmTick(0)}catch(e){}
}
function bgmResume(){
  if(document.hidden)return;
  bgmHalted=false;
  if(bgmUnlocked){try{bgmEnsure()}catch(e){}try{bgmTick(0)}catch(e){}}
}
function bgmTick(dt){
  if(!bgmUnlocked||!bgmMaster||!audioCtx)return;
  const want=bgmDesiredTrack();
  if(want!==bgmWanted){
    bgmWanted=want;
    if(bgmCur&&bgmCur.name!==want){bgmFading.push(bgmCur);bgmCur=null;}
  }
  const canPlay=bgmOn()&&!bgmHalted&&!document.hidden&&!!want;
  if(!bgmCur&&canPlay&&bgmVolFor(want)>0){
    const b=bgmReq(want);
    if(b)bgmStart(want);
  }
  for(let i=bgmFading.length-1;i>=0;i--){
    const tr=bgmFading[i];
    tr.gain.gain.value=bgmApproach(tr.gain.gain.value,0,dt,0.9);
    if(tr.gain.gain.value<=0.002){try{tr.src.stop()}catch(e){}bgmFading.splice(i,1);}
  }
  if(bgmCur)bgmCur.gain.gain.value=bgmApproach(bgmCur.gain.gain.value,1,dt,0.9);
  const target=(canPlay&&want)?bgmVolFor(want):0;
  bgmMaster.gain.value=bgmApproach(bgmMaster.gain.value,target,dt,0.6);
  if(!bgmOn()&&bgmCur&&bgmMaster.gain.value<=0.002){bgmFading.push(bgmCur);bgmCur=null;}
}
function toggleBgm(){
  if(!meta)return;
  meta.bgm=meta.bgm===false;
  saveMeta();
  if(meta.bgm){bgmUnlock();}
  try{bgmTick(0)}catch(e){}
  beep(meta.bgm?900:300,0.07,'triangle',0.04);
}
addEventListener('blur',bgmHalt);
addEventListener('focus',bgmResume);
document.addEventListener('visibilitychange',function(){if(document.hidden)bgmHalt();else bgmResume();});
addEventListener('pointerdown',bgmUnlock,true);
addEventListener('keydown',bgmUnlock,true);
'''
rep('bgm-engine',
    "  if(meta.sfx)beep(760,0.09,'triangle',0.06);\n}\nfunction beep(",
    "  if(meta.sfx)beep(760,0.09,'triangle',0.06);\n}\n" + bgm_code + "\nfunction beep(")

# ---------------- 6. keydown / wheel / mouse / blur ----------------
rep('keydown',
    "  if(e.key.toLowerCase()==='v'&&!e.repeat){toggleSfx();e.preventDefault();return}\n  if(e.key==='Tab')e.preventDefault();",
    "  if(e.key.toLowerCase()==='v'&&!e.repeat){toggleSfx();e.preventDefault();return}\n"
    "  if(e.key.toLowerCase()==='n'&&!e.repeat){toggleBgm();e.preventDefault();return}\n"
    "  if(storyOverlay){\n"
    "    e.preventDefault();\n"
    "    if(!e.repeat){\n"
    "      if(e.key==='Escape')closeStory();\n"
    "      else if(e.key===' '||e.key==='Enter'||e.key.toLowerCase()==='e')advanceStory();\n"
    "    }\n"
    "    return;\n"
    "  }\n"
    "  if(e.key==='Tab')e.preventDefault();")
rep('mousedown-story',
    "canvas.addEventListener('mousedown',e=>{\n  mouse.down=true;\n  updateMousePos(e);\n  if(scene==='run'&&game){",
    "canvas.addEventListener('mousedown',e=>{\n  mouse.down=true;\n  updateMousePos(e);\n  if(storyOverlay){mouse.down=false;advanceStory();return}\n  if(scene==='run'&&game){")
rep('mousedown-help',
    "    if(game.showHelp){game.showHelp=false;paused=!!game._pauseHold;return}",
    "    if(game.showHelp){\n"
    "      if(helpReplayBtn&&hitBtn(helpReplayBtn)){game.showHelp=false;paused=!!game._pauseHold;openStoryBeat('prologue',true);mouse.down=false;return}\n"
    "      if(helpGuideResetBtn&&hitBtn(helpGuideResetBtn)){game.showHelp=false;paused=!!game._pauseHold;resetGuide();mouse.down=false;return}\n"
    "      game.showHelp=false;paused=!!game._pauseHold;return\n"
    "    }")
rep('mousedown-menu-replay',
    "  if(hitBtn(btnMain)){advanceFromMenu();beep(660,0.12,'triangle',0.06);return}\n});",
    "  if(scene==='menu'&&btnPrologueReplay&&hitBtn(btnPrologueReplay)){openStoryBeat('prologue',true);mouse.down=false;return}\n"
    "  if(hitBtn(btnMain)){advanceFromMenu();beep(660,0.12,'triangle',0.06);return}\n});")
rep('wheel-story',
    "addEventListener('wheel',e=>{\n  if(scene!=='run'||!game||paused||game.meditate||game.showHelp)return;",
    "addEventListener('wheel',e=>{\n  if(storyOverlay)return;\n  if(scene!=='run'||!game||paused||game.meditate||game.showHelp)return;")
rep('blur',
    "addEventListener('blur',()=>{\n  mouse.down=false;\n  for(const k in keys)keys[k]=false;\n  if(scene==='run')paused=true;\n});",
    "addEventListener('blur',()=>{\n  mouse.down=false;\n  for(const k in keys)keys[k]=false;\n  if(scene==='run'&&!storyOverlay)paused=true;\n});")

# ---------------- 7. story + guide core after paused vars ----------------
story_code = r'''
// ===== 分阶段剧情 + 新手引导 =====
const STORY_DB={
  prologue:{type:'full',speaker:'旁白',pages:[
    '你从一场大梦里醒来。掌心攥着半枚魂玉，梦里有人一遍遍唤你，却听不清那个名字。',
    '抬头，是一座九层妖塔。塔下的石碑上刻着三个字——锁妖塔。',
    '识海里有个声音，很轻，却很清晰：「往上走。走到塔顶，把欠下的还了。」',
    '第一层的石门在身后缓缓合拢。你握紧魂玉，踏入了塔中。'
  ]},
  firstDeath:{type:'full',speaker:'轮回殿主',pages:[
    '死了？不必惊慌。塔里的死，不过是把这一世的名字抹去重写。',
    '魂玉留下，悟过的东西留下。其余的，下一世再挣。'
  ]},
  ascend:{type:'full',speaker:'轮回殿主',pages:[
    '九层已尽，你终于替我把这盏灯点亮了。',
    '魂玉还差最后一块。下一世你再来，我告诉你——我等的究竟是谁。'
  ]},
  floor3Clear:{type:'full',speaker:'轮回殿主',pages:[
    '第三层……已经很久没有人走到这里了。',
    '你身上的魂火，和很久以前那个人很像。别急着问，先往上走。'
  ]},
  floor4Enter:{type:'full',speaker:'旁白',pages:[
    '九层妖塔，每三层镇着一头大妖。前头三层，不过是试你够不够格进门。从现在起，妖气会吃人。'
  ]},
  floor6Clear:{type:'full',speaker:'轮回殿主',pages:[
    '六层了。再往上，塔就不肯再把你当外人看了。',
    '我把魂玉的真相留到第九层。你若怕，现在回头还来得及。'
  ]},
  realm_1:{type:'full',speaker:'你',pages:['浊气沉下去了，灵力像泉水一样稳在气海里。这一步，叫筑基。']},
  realm_2:{type:'full',speaker:'你',pages:['灵力在丹田里凝成了一颗丹……我能感觉到，自己比从前更重了。']},
  realm_3:{type:'full',speaker:'你',pages:['丹田里坐着一个极小的自己，闭着眼，像在打坐。原来这就是元婴。']},
  realm_4:{type:'full',speaker:'你',pages:['神识铺开了，连墙缝里的风声都听得见。化神——这一世，竟走到了这里。']},
  realm_5:{type:'full',speaker:'你',pages:['肉身与神魂不再分彼此，灵力一涨，便如潮水漫过四肢百骸。']},
  realm_6:{type:'full',speaker:'你',pages:['再往上，只差一步就要叩问天门。塔里的妖气，仿佛也静了一瞬。']},
  realm_7:{type:'full',speaker:'你',pages:['头顶隐隐有雷声滚过。渡劫……再往前一步，就是这方天地不肯放人了。']},
  attr_jin:{type:'full',speaker:'你',pages:['金气锋锐……剑更快，也够得更远。原来功法也有自己的脾气。']},
  attr_mu:{type:'full',speaker:'你',pages:['木主生发。杀妖之后，气血会自己流回来一点。']},
  attr_shui:{type:'full',speaker:'你',pages:['水无常形。身法轻了，瞬身也更快了。']},
  attr_huo:{type:'full',speaker:'你',pages:['火气缠在法球上，打中的妖还要再烧一阵。']},
  attr_tu:{type:'full',speaker:'你',pages:['土性厚重。气血更足，也更经打些。']},
  attr_xie:{type:'full',speaker:'你',pages:['以魂养煞，杀得越快修为涨得越快……可理智也会被一点点吞掉。']},
  firstGongfa:{type:'mono',speaker:'你',text:'识海里多了几行字……这就是功法？寻个没有妖气的地方，静下心参悟。'},
  firstMishu:{type:'mono',speaker:'你',text:'秘术卷轴？和功法不一样。先收进识海，回头按 T 参悟。'},
  firstPill:{type:'mono',speaker:'你',text:'气血丹，闻着有药香。受伤时，能救命。'},
  firstQingxin:{type:'mono',speaker:'你',text:'清心丹……能压住邪修的躁，也能缓一口气。'},
  firstLingdan:{type:'mono',speaker:'你',text:'灵力丹。灵力见底的时候，它能再撑一式法诀。'},
  firstFulu:{type:'mono',speaker:'你',text:'符里封着一式秘术，能用三次。境界不够硬撕，会多耗灵力。'}
};
const GUIDE_DEFS={
  move:{key:'WASD',text:'移动角色，离开出生小屋（方向键同样可用）'},
  aim:{key:'鼠标',text:'瞄准妖物，按住左键连发飞剑'},
  dash:{key:'空格',text:'瞬身闪避，约 2 秒冷却'},
  meditate:{key:'T',text:'脱战按 T 打坐参悟：答题攒进度，修成功法才能突破'},
  mishu_cast:{key:'Tab',text:'在 T 参悟中修成主动秘术，再按 Tab 开法诀盘，点卡片或数字键 1~6 施放'},
  pill:{key:'R',text:'按 R 服气血丹，回 20 气血；滚轮或点击道具栏切换选中格'},
  qingxin:{key:'R',text:'按 R 服清心丹：邪修时回理智，平常回 10 气血'},
  lingdan:{key:'R',text:'按 R 服灵力丹，回复约三成灵力上限'},
  fulu:{key:'R',text:'用滚轮选中符箓，按 R 激发；一张三用，用完化灰'},
  shop:{key:'E',text:'走到货栈摊位前按 E 购买：灵石本局用，死亡清空'},
  stairs:{key:'E',text:'守将已除，走到楼梯处按 E 进入下一层'}
};
const GUIDE_STARTERS=['move','aim','dash','meditate'];
let storyOverlay=null,storyQueue=[];
let monoCur=null,monoQueue=[];
let guideCur=null,guideQueue=[];
let btnPrologueReplay=null,helpReplayBtn=null,helpGuideResetBtn=null;
const _guideDomCache={disp:null,monoDisp:null,who:null,mono:null,key:null,text:null,closeDisp:null};

function storySeen(id){return !!(meta&&meta.story&&meta.story.seen&&meta.story.seen[id])}
function markStorySeen(id){
  if(!meta)return;
  if(!meta.story)meta.story={v:1,seen:{}};
  if(!meta.story.seen)meta.story.seen={};
  if(!meta.story.seen[id]){meta.story.seen[id]=true;saveMeta();}
}
function triggerStory(id){
  if(!meta||!STORY_DB[id]||storySeen(id))return;
  const def=STORY_DB[id];
  if(def.type==='mono'){
    if(monoCur&&monoCur.id===id)return;
    if(monoQueue.indexOf(id)<0)monoQueue.push(id);
  }else{
    if(storyOverlay&&storyOverlay.id===id)return;
    if(storyQueue.indexOf(id)<0)storyQueue.push(id);
  }
}
function openStoryBeat(id,replay){
  const def=STORY_DB[id];if(!def)return;
  const pages=def.pages||[def.text];
  storyOverlay={id:id,def:def,replay:!!replay,pages:pages,idx:0,t:0};
  keys[' ']=false;keys['enter']=false;keys['e']=false;keys['escape']=false;mouse.down=false;
}
function openNextStory(){
  while(storyQueue.length){
    const id=storyQueue.shift(),def=STORY_DB[id];
    if(!def||def.type!=='full'||storySeen(id))continue;
    openStoryBeat(id,false);return true;
  }
  return false;
}
function openQueuedStory(){
  if(storyOverlay||!storyQueue.length)return false;
  if(scene==='hall')return openNextStory();
  if(scene==='run'&&game&&!paused&&!game.intro&&!game.mbook&&!game.meditate&&!game.showHelp&&!game.bossIntro)return openNextStory();
  return false;
}
function advanceStory(){
  const so=storyOverlay;if(!so)return;
  keys[' ']=false;keys['enter']=false;keys['e']=false;
  if(so.idx<so.pages.length-1){so.idx++;so.t=0;beep(520,0.04,'triangle',0.03);}
  else closeStory();
}
function closeStory(){
  const so=storyOverlay;if(!so)return;
  storyOverlay=null;
  if(!so.replay)markStorySeen(so.id);
  beep(420,0.06,'triangle',0.04);
}
function updateStory(dt){if(storyOverlay)storyOverlay.t+=dt;}
function drawStory(){
  const so=storyOverlay;if(!so)return;
  const def=so.def,page=so.pages[so.idx]||'';
  ctx.save();
  ctx.fillStyle='rgba(4,3,8,0.93)';ctx.fillRect(0,0,VW,VH);
  const pw=452,ph=196,px=(VW-pw)/2,py=62;
  ctx.fillStyle='rgba(19,15,27,0.99)';roundRect(px,py,pw,ph,10);ctx.fill();
  ctx.strokeStyle='#c8a860';ctx.lineWidth=1.5;roundRect(px+0.75,py+0.75,pw-1.5,ph-1.5,10);ctx.stroke();ctx.lineWidth=1;
  ctx.font=font(9,true);ctx.fillStyle='#ffd76a';ctx.textAlign='center';
  ctx.fillText('— '+def.speaker+' —',VW/2,py+28);
  ctx.font=font(11);ctx.fillStyle='#f0e6d2';
  const lines=wrapLines(page,pw-56,5,11,false);
  const lh=18,blockH=lines.length*lh,top=py+ph/2-blockH/2+5;
  lines.forEach((ln,i)=>ctx.fillText(ln,VW/2,top+i*lh));
  ctx.font=font(8);ctx.fillStyle='#9a92a6';
  ctx.fillText((so.idx+1)+' / '+so.pages.length,VW/2,py+ph-36);
  ctx.fillStyle='#8a8496';ctx.font=font(8);
  ctx.fillText('点击 / 空格继续 · Esc 跳过',VW/2,VH-20);
  ctx.restore();
}
function guideDone(id){return !!(meta&&meta.guide&&meta.guide.done&&meta.guide.done[id])}
function requestGuide(id){
  if(!meta||!GUIDE_DEFS[id]||guideDone(id)||meta.guide.muted)return;
  if(guideCur===id||guideQueue.indexOf(id)>=0)return;
  if(GUIDE_STARTERS.indexOf(id)>=0)guideQueue.unshift(id);else guideQueue.push(id);
}
function ensureStarterGuide(){
  for(const id of GUIDE_STARTERS){if(!guideDone(id)){requestGuide(id);break;}}
}
function completeGuide(id){
  if(!meta||!GUIDE_DEFS[id])return;
  if(!meta.guide)meta.guide={v:1,done:{},muted:false};
  if(!meta.guide.done)meta.guide.done={};
  if(!meta.guide.done[id]){meta.guide.done[id]=true;saveMeta();}
  if(guideCur===id)guideCur=null;
  if(guideQueue.length)guideQueue=guideQueue.filter(x=>x!==id);
  if(GUIDE_STARTERS.indexOf(id)>=0)ensureStarterGuide();
}
function resetGuide(){
  if(!meta)return;
  if(!meta.guide)meta.guide={v:1,done:{},muted:false};
  meta.guide.done={};meta.guide.muted=false;saveMeta();
  guideCur=null;guideQueue=[];
  ensureStarterGuide();
}
function updateMono(dt){
  if(!monoCur&&monoQueue.length){
    while(monoQueue.length&&!monoCur){
      const id=monoQueue.shift(),def=STORY_DB[id];
      if(!def||def.type!=='mono'||storySeen(id))continue;
      monoCur={id:id,def:def,t:5};
      markStorySeen(id);
    }
  }
  if(monoCur){monoCur.t-=dt;if(monoCur.t<=0)monoCur=null;}
}
function updateGuide(g,dt){
  if(!g||scene!=='run'||paused||storyOverlay||g.intro||g.mbook||g.meditate||g.showHelp||g.bossIntro||dt<=0)return;
  updateMono(dt);
  if(meta.guide.muted){guideCur=null;guideQueue=[];return;}
  if(guideCur&&guideDone(guideCur))guideCur=null;
  if(!guideCur&&guideQueue.length){
    while(guideQueue.length&&!guideCur){
      const id=guideQueue.shift();
      if(!guideDone(id))guideCur=id;
    }
  }
  if(guideCur==='move'&&g.player){
    if(typeof g._guidePX!=='number'){g._guidePX=g.player.x;g._guidePY=g.player.y;g._guideMoved=0;}
    const d=Math.hypot(g.player.x-g._guidePX,g.player.y-g._guidePY);
    g._guideMoved=(g._guideMoved||0)+d;g._guidePX=g.player.x;g._guidePY=g.player.y;
    if(g._guideMoved>=48)completeGuide('move');
  }else if(g.player){
    g._guidePX=g.player.x;g._guidePY=g.player.y;
  }
}
function syncGuideDom(){
  const gb=document.getElementById('guideBar');if(!gb)return;
  const want=scene==='run'&&!!game&&!storyOverlay&&(!meta.guide.muted||!!monoCur);
  const disp=want?'flex':'none';
  if(_guideDomCache.disp!==disp){_guideDomCache.disp=disp;gb.style.display=disp;fitCanvas();}
  if(!want)return;
  const monoEl=document.getElementById('guideMono');
  const showMono=!!monoCur;
  const mdisp=showMono?'flex':'none';
  if(_guideDomCache.monoDisp!==mdisp){_guideDomCache.monoDisp=mdisp;monoEl.style.display=mdisp;}
  const who=monoCur?(monoCur.def.speaker||'你'):'';
  const mtext=monoCur?(monoCur.def.text||''):'';
  if(_guideDomCache.who!==who){_guideDomCache.who=who;document.getElementById('guideWho').textContent=who;}
  if(_guideDomCache.mono!==mtext){_guideDomCache.mono=mtext;document.getElementById('guideMonoText').textContent=mtext;document.getElementById('guideMonoText').title=mtext;}
  let gk='？',gt='按「？关于」查看操作 · V 音效 · N 音乐';
  if(meta.guide.muted){gk='';gt='新手引导已关闭 · 可在「？关于」里重开';}
  else if(guideCur&&GUIDE_DEFS[guideCur]){gk=GUIDE_DEFS[guideCur].key;gt=GUIDE_DEFS[guideCur].text;}
  if(_guideDomCache.key!==gk){_guideDomCache.key=gk;const ke=document.getElementById('guideKey');ke.textContent=gk;ke.style.display=gk?'inline-block':'none';}
  if(_guideDomCache.text!==gt){_guideDomCache.text=gt;const te=document.getElementById('guideText');te.textContent=gt;te.title=gt;}
  const closeDisp=meta.guide.muted?'none':'inline-block';
  if(_guideDomCache.closeDisp!==closeDisp){_guideDomCache.closeDisp=closeDisp;document.getElementById('guideClose').style.display=closeDisp;}
}
function initGuideDom(){
  const b1=document.getElementById('guideMonoClose');
  if(b1)b1.addEventListener('click',function(e){e.stopPropagation();monoCur=null;});
  const b2=document.getElementById('guideClose');
  if(b2)b2.addEventListener('click',function(e){
    e.stopPropagation();
    if(!meta)return;
    if(!meta.guide)meta.guide={v:1,done:{},muted:false};
    meta.guide.muted=true;saveMeta();guideCur=null;guideQueue=[];beep(420,0.05,'triangle',0.04);
  });
}
function drawMiniBtn(rect,label){
  ctx.save();
  const hot=hitBtn(rect);
  ctx.fillStyle=hot?'rgba(232,200,96,0.24)':'rgba(232,200,96,0.10)';
  roundRect(rect.x,rect.y,rect.w,rect.h,4);ctx.fill();
  ctx.strokeStyle=hot?'#ffe9a8':'#8a7650';ctx.lineWidth=1;
  roundRect(rect.x+0.5,rect.y+0.5,rect.w-1,rect.h-1,4);ctx.stroke();
  ctx.fillStyle='#ffe9a8';ctx.font=font(8,true);ctx.textAlign='center';ctx.textBaseline='middle';
  ctx.fillText(label,rect.x+rect.w/2,rect.y+rect.h/2+0.5);
  ctx.restore();
}
'''
rep('story-core', "let transition=null;\nlet paused=false;\n\nfunction newRun(){", "let transition=null;\nlet paused=false;\n" + story_code + "\nfunction newRun(){")

# ---------------- 8. game-flow hooks ----------------
rep('startRun',
    "function startRun(){\n  paused=false;\n  game=newRun();\n  genFloor(game);\n  snapCam(game);\n  scene='run';\n}",
    "function startRun(){\n  paused=false;\n  game=newRun();\n  genFloor(game);\n  snapCam(game);\n  scene='run';\n  guideCur=null;guideQueue=[];monoCur=null;monoQueue=[];storyOverlay=null;storyQueue=[];\n  ensureStarterGuide();\n  triggerStory('prologue');\n}")
rep('advanceFromMenu',
    "function advanceFromMenu(){\n  if(scene==='menu')openSlots('start');\n  else if(scene==='hall')openSlots('start','hall');\n  else if(scene==='dead'||scene==='win'){scene='hall';paused=false}\n}",
    "function advanceFromMenu(){\n  if(scene==='menu')openSlots('start');\n  else if(scene==='hall')openSlots('start','hall');\n  else if(scene==='dead'||scene==='win'){\n    const won=scene==='win';\n    scene='hall';paused=false;\n    triggerStory(won?'ascend':'firstDeath');\n  }\n}")

# ---------------- 9. Update / render / frame ----------------
rep('update-fn',
    "function update(dt){\n  if(scene==='menu')menuTimer+=dt;\n  else if(scene==='hall')updateHall(dt);\n  else if(scene==='run'&&game&&!paused)updateRun(game,dt);\n}",
    "function update(dt){\n  if(!storyOverlay)openQueuedStory();\n  if(storyOverlay)updateStory(dt);\n  else if(scene==='menu')menuTimer+=dt;\n  else if(scene==='hall')updateHall(dt);\n  else if(scene==='run'&&game&&!paused)updateRun(game,dt);\n  try{bgmTick(dt)}catch(e){}\n}")
rep('render-sync',
    "  else if(scene==='slots')renderSlots(dt);\n  if(telemetryOn&&scene==='run'&&game)drawTelemetry(game,dt);",
    "  else if(scene==='slots')renderSlots(dt);\n  syncGuideDom();\n  if(telemetryOn&&scene==='run'&&game)drawTelemetry(game,dt);")
rep('render-pause-story',
    "    drawTextCenter('按 V 音效：'+(sfxOn()?'开':'关'),VH/2+20,'#8e8878',8);\n  }\n}",
    "    drawTextCenter('按 V 音效：'+(sfxOn()?'开':'关')+' · 按 N 音乐：'+(bgmOn()?'开':'关'),VH/2+20,'#8e8878',8);\n  }\n  if(storyOverlay)drawStory();\n}")
rep('init-guide-dom', "initItemBarDom();\ninitArtIcons();", "initItemBarDom();\ninitArtIcons();\ninitGuideDom();")

# ---------------- 10. updateRun hooks ----------------
rep('updateRun-story',
    "function updateRun(g,dt){\n  // 命中顿帧：刀砍进肉里、或者自己被拍中时，整段模拟真停几十毫秒（dt=0），\n  // 倒计时按真实 dt 走，输入照常读；上限由 requestHitStop 控制\n  dt=tickHitStop(g,dt);",
    "function updateRun(g,dt){\n  // 命中顿帧：刀砍进肉里、或者自己被拍中时，整段模拟真停几十毫秒（dt=0），\n  // 倒计时按真实 dt 走，输入照常读；上限由 requestHitStop 控制\n  dt=tickHitStop(g,dt);\n  if(storyOverlay){updateStory(dt);return}")
rep('updateRun-guide',
    "  if(g.bossIntro){\n    g.bossIntro.t-=dt;\n    if(g.bossIntro.t<=0)g.bossIntro=null;\n  }",
    "  updateGuide(g,dt);\n  if(g.bossIntro){\n    g.bossIntro.t-=dt;\n    if(g.bossIntro.t<=0)g.bossIntro=null;\n  }")

# ---------------- 11. item / pickup / train / realm / combat / room hooks ----------------
rep('fireSword-guide',
    "  if(tide)g.fx.push({type:'ring',x:hx,y:hy,r:3,max:18,color:'#7fc8ff',t:0.25});\n  sndShoot();\n}",
    "  if(tide)g.fx.push({type:'ring',x:hx,y:hy,r:3,max:18,color:'#7fc8ff',t:0.25});\n  sndShoot();\n  completeGuide('aim');\n}")
rep('tryDash-guide',
    "  if(hasM(p,'liuzhuan'))addPBuf(p,'ratemul',1.5,0.30*mishuK(g));\n  beep(660,0.15,'triangle',0.06);\n}",
    "  if(hasM(p,'liuzhuan'))addPBuf(p,'ratemul',1.5,0.30*mishuK(g));\n  beep(660,0.15,'triangle',0.06);\n  completeGuide('dash');\n}")
rep('useFulu-guide',
    "  beep(900,0.16,'sine',0.06);\n}\n\n// 使用当前选中格的道具",
    "  beep(900,0.16,'sine',0.06);\n  completeGuide('fulu');\n}\n\n// 使用当前选中格的道具")
rep('useItem-guide',
    "  g.fx.push({type:'ring',x:pl.x,y:pl.y,r:3,max:20,color:def.color,t:0.3});\n  beep(880,0.15,'sine',0.07);\n}",
    "  g.fx.push({type:'ring',x:pl.x,y:pl.y,r:3,max:20,color:def.color,t:0.3});\n  beep(880,0.15,'sine',0.07);\n  completeGuide(it.type);\n}")
rep('pickup-gongfa',
    "    g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1.2,text:'拾得《'+gongfaName(pk.gfid)+'》',color:'#c79bff'});\n    sndPick();\n    return true;",
    "    g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1.2,text:'拾得《'+gongfaName(pk.gfid)+'》',color:'#c79bff'});\n    sndPick();\n    triggerStory('firstGongfa');\n    return true;")
rep('pickup-mishu',
    "    g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1.4,text:'拾得《'+mishuName(pk.mid)+'》'+(ready?'':'· 条件未足，先存着'),color:mishuTier(pk.mid).color});\n    sndPick();\n    return true;",
    "    g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1.4,text:'拾得《'+mishuName(pk.mid)+'》'+(ready?'':'· 条件未足，先存着'),color:mishuTier(pk.mid).color});\n    sndPick();\n    triggerStory('firstMishu');requestGuide('mishu_cast');\n    return true;")
rep('pickup-fulu',
    "    g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1.4,text:'拾得'+fuluName(f),color:realmColor(f.r||2)});\n    sndPick();\n    return true;",
    "    g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1.4,text:'拾得'+fuluName(f),color:realmColor(f.r||2)});\n    sndPick();\n    triggerStory('firstFulu');requestGuide('fulu');\n    return true;")
rep('pickup-pills',
    "    g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1,text:'拾得'+def.name,color:def.color});\n    sndPick();\n    return true;",
    "    g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1,text:'拾得'+def.name,color:def.color});\n    sndPick();\n    const sk={pill:'firstPill',qingxin:'firstQingxin',lingdan:'firstLingdan'}[pk.type];\n    if(sk)triggerStory(sk);\n    requestGuide(pk.type);\n    return true;")
rep('startMeditate-guide',
    "function startMeditate(g){\n  g.meditate={stage:'select',tab:'gongfa',sel:0,q:null,timeLeft:0,result:null,resultT:0,picked:-1,hint:'',hintT:0};\n}",
    "function startMeditate(g){\n  g.meditate={stage:'select',tab:'gongfa',sel:0,q:null,timeLeft:0,result:null,resultT:0,picked:-1,hint:'',hintT:0};\n  completeGuide('meditate');\n}")
rep('trainGongfa-story',
    "  // 修成先弹介绍卡，讲清效果、条件与各境界变化\n  openIntro(g,'gongfa',gfid);",
    "  // 修成先弹介绍卡，讲清效果、条件与各境界变化\n  openIntro(g,'gongfa',gfid);\n  triggerStory('attr_'+gongfaAttr(gfid));")
rep('trainMishu-guide',
    "  openIntro(g,'mishu',id);\n  return true;",
    "  openIntro(g,'mishu',id);\n  if(m.ty==='a')requestGuide('mishu_cast');\n  return true;")
rep('breakRealm-story',
    "  if(big)setTimeout(()=>beep(880,0.3,'triangle',0.1),150);\n  return true;\n}",
    "  if(big)setTimeout(()=>beep(880,0.3,'triangle',0.1),150);\n  if(big&&g.realm>0)triggerStory('realm_'+g.realm);\n  return true;\n}")
rep('castMishu-guide',
    "  g.fx.push({type:'text',x:p.x,y:p.y-28,t:1.1,text:m.n,color:mishuTier(id).color});\n  return true;\n}",
    "  g.fx.push({type:'text',x:p.x,y:p.y-28,t:1.1,text:m.n,color:mishuTier(id).color});\n  completeGuide('mishu_cast');\n  return true;\n}")

# shop purchase, room entry, stairs, boss death
rep('shop-guide',
    "          g.fx.push({type:'text',x:pk.x,y:pk.y-16,t:1,text:'购入 '+pk.name,color:'#ffd45a'});",
    "          g.fx.push({type:'text',x:pk.x,y:pk.y-16,t:1,text:'购入 '+pk.name,color:'#ffd45a'});\n          completeGuide('shop');")
rep('shop-room-guide',
    "  if(cur&&cur!==g.curRoom){\n    g.curRoom=cur;",
    "  if(cur&&cur!==g.curRoom){\n    g.curRoom=cur;\n    if(cur.roomType&&cur.roomType.id==='shop')requestGuide('shop');")
rep('stairs-guide',
    "        genFloor(g);\n        snapCam(g);\n        beep(520,0.3,'triangle',0.08);",
    "        genFloor(g);\n        snapCam(g);\n        beep(520,0.3,'triangle',0.08);\n        completeGuide('stairs');\n        if(g.floor===4)triggerStory('floor4Enter');")
rep('boss-death-story',
    "    g.fx.push({type:'text',x:gx,y:gy-30,t:1.6,text:g.floor>=FLOORS?'妖王已诛 · 飞升之门开启':'守将已诛 · 上行楼梯出现',color:'#e8c860'});\n  }\n}",
    "    g.fx.push({type:'text',x:gx,y:gy-30,t:1.6,text:g.floor>=FLOORS?'妖王已诛 · 飞升之门开启':'守将已诛 · 上行楼梯出现',color:'#e8c860'});\n    if(g.floor<FLOORS)requestGuide('stairs');\n    if(g.floor===3)triggerStory('floor3Clear');\n    else if(g.floor===6)triggerStory('floor6Clear');\n  }\n}")

# ---------------- 12. help panel + menu replay ----------------
rep('help-v-line',
    "      ['V','开关音效（关掉后全场静音，设置会记住）'],",
    "      ['V / N','V 开关音效 · N 开关音乐（分开记忆，关掉后彻底静音）'],")
rep('help-layout',
    "    const keyW=34;\n    const lineH=13;\n    const topY=py+42,bottomY=py+ph-26;",
    "    const keyW=34;\n    const lineH=12;\n    const topY=py+42,bottomY=py+ph-36;")
rep('help-bottom',
    "    drawTextCenter('九层妖塔：每层斩杀守关者才出现楼梯，第3/6/9层为大妖王，斩杀妖祖即飞升',py+ph-16,'#8a8496',8);\n  }\n}",
    "    drawTextCenter('九层妖塔：每层斩杀守关者才出现楼梯，第3/6/9层为大妖王，斩杀妖祖即飞升',py+ph-8,'#8a8496',8);\n"
    "    helpReplayBtn={x:px+18,y:py+ph-30,w:72,h:15};\n"
    "    helpGuideResetBtn={x:px+98,y:py+ph-30,w:84,h:15};\n"
    "    drawMiniBtn(helpReplayBtn,'重看序章');\n"
    "    drawMiniBtn(helpGuideResetBtn,'重开新手引导');\n"
    "  }\n}")
rep('menu-replay-btn',
    "  // 九、底部键帽提示，取代原来的两行长句\n  drawKeyHints();\n}",
    "  // 九、底部键帽提示，取代原来的两行长句\n  drawKeyHints();\n"
    "  // 十、序章回顾：只有看过序章才在主界面左下角出现\n"
    "  btnPrologueReplay=null;\n"
    "  if(meta&&meta.story&&meta.story.seen&&meta.story.seen.prologue){\n"
    "    btnPrologueReplay={x:16,y:VH-28,w:70,h:18};\n"
    "    drawMiniBtn(btnPrologueReplay,'序章回顾');\n"
    "  }\n}")

# ---------------- 13. write ----------------
out = s.encode('utf-8')
HTML.write_bytes(out)
print('PATCH OK bytes', len(raw), '->', len(out), 'lines', out.count(b'\n') + 1)
print('bgm base64 lengths', {k: len(v) for k, v in bgm_raw.items()})
