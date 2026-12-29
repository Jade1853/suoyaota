# -*- coding: utf-8 -*-
"""轮回殿数据重设计 Phase A：淬体树（数据 + 迁移 + 殿内树状界面 + 叶子效果接线）
用法：python patch_hall_tree_a.py <目标html>；每处替换都断言恰好出现 count 次，失败即整份不写。
"""
import sys
P = sys.argv[1]
src = open(P, 'rb').read().decode('utf-8')
assert '\r\n' not in src, '工作树不是 LF，先查行尾再改'
s = src

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, 'count %d != %d for: %s' % (n, count, old[:70])
    s = s.replace(old, new)

# ---- 1. 数据：HALL_TREE 定义 + 等级/价格读取，放在 defaultMeta 之前（profiles=loadProfiles() 在 1111 行顶层执行，必须晚于这里） ----
rep("function defaultMeta(){return{jade:0,wudao:0,shenhun:0,week:1,perm:{hp:0,atk:0,spd:0,rate:0},runs:0,",
"""// 轮回殿·淬体树：四条主干（就是旧的四项，各 10 级封顶）各往上长两片叶子。
// 叶子要主干先淬到 3 级，上叶还要下叶 1 级；价格 round(base × 1.35^级)。效果都在局内生效、永久保留。
const HALL_TREE=[
  {id:'hp',       name:'炼体',desc:'气血 +6',        base:30,max:10,pre:{},                 trunk:0,row:0},
  {id:'hp_armor', name:'厚甲',desc:'受伤 -2%',       base:60,max:5, pre:{hp:3},             trunk:0,row:1},
  {id:'hp_regen', name:'归元',desc:'每层回血 10',    base:80,max:5, pre:{hp:3,hp_armor:1},  trunk:0,row:2},
  {id:'atk',      name:'炼气',desc:'攻击 +3%',       base:40,max:10,pre:{},                 trunk:1,row:0},
  {id:'atk_boss', name:'破势',desc:'对妖王 +4%',     base:60,max:5, pre:{atk:3},            trunk:1,row:1},
  {id:'atk_lingshi',name:'蓄灵',desc:'开局灵石 +30', base:80,max:5, pre:{atk:3,atk_boss:1}, trunk:1,row:2},
  {id:'spd',      name:'身法',desc:'移速 +2.5',      base:35,max:10,pre:{},                 trunk:2,row:0},
  {id:'spd_dash', name:'轻身',desc:'瞬身冷却 -0.15s',base:60,max:5, pre:{spd:3},            trunk:2,row:1},
  {id:'spd_chest',name:'寻宝',desc:'箱子灵石 +20%',  base:80,max:5, pre:{spd:3,spd_dash:1}, trunk:2,row:2},
  {id:'rate',     name:'灵力',desc:'射速 +2.5%',     base:45,max:10,pre:{},                 trunk:3,row:0},
  {id:'rate_wd',  name:'凝神',desc:'悟道值 +5%',     base:60,max:5, pre:{rate:3},           trunk:3,row:1},
  {id:'rate_jade',name:'聚魂',desc:'魂玉 +5%',       base:80,max:5, pre:{rate:3,rate_wd:1}, trunk:3,row:2},
];
const HALL_COLORS=['#ff8080','#ffd070','#8fe0b0','#8fc8ff'];
const HALL_BY_ID={};HALL_TREE.forEach(n=>HALL_BY_ID[n.id]=n);
function hallLv(id){return (meta.hall&&meta.hall.nodes&&typeof meta.hall.nodes[id]==='number')?meta.hall.nodes[id]:0}
function hallPrice(n){return Math.round(n.base*Math.pow(1.35,hallLv(n.id)))}
function hallPreText(n){return Object.keys(n.pre).map(k=>HALL_BY_ID[k].name+' '+hallLv(k)+'/'+n.pre[k]).join('、')}
function hallPreShort(n){return Object.keys(n.pre).map(k=>HALL_BY_ID[k].name+n.pre[k]).join('·')}
function defaultMeta(){return{jade:0,wudao:0,shenhun:0,week:1,hall:{nodes:{hp:0,atk:0,spd:0,rate:0},imprint:{}},runs:0,""")

# ---- 2. 迁移：老档的 perm 四项原样搬进 hall.nodes 当主干；只跑一次（normMeta 是所有读档入口） ----
rep("  m.perm=Object.assign(defaultMeta().perm,m.perm||{});\n",
"""  // 轮回殿永久树：老档只有 perm 四项，原样当主干搬进 hall.nodes；新档已有 hall 就以 hall 为准
  if(!m.hall||typeof m.hall!=='object')m.hall={};
  m.hall.nodes=Object.assign({},defaultMeta().hall.nodes,m.perm||{},(raw&&raw.hall&&raw.hall.nodes)||{});
  m.hall.imprint=(m.hall.imprint&&typeof m.hall.imprint==='object')?m.hall.imprint:{};
  delete m.perm;
  HALL_TREE.forEach(n=>{const v=m.hall.nodes[n.id];m.hall.nodes[n.id]=(typeof v!=='number'||!isFinite(v)||v<0)?0:Math.min(n.max,Math.floor(v))});
""")

# ---- 3. 开局属性读淬体树 ----
rep("  const hpMax=Math.round((100+meta.perm.hp*6)*realmHp);", "  const hpMax=Math.round((100+hallLv('hp')*6)*realmHp);")
rep("spd:(130+meta.perm.spd*2.5)*realmSpd,", "spd:(130+hallLv('spd')*2.5)*realmSpd,")
rep("atk:12*(1+meta.perm.atk*0.03)*realmAtk,", "atk:12*(1+hallLv('atk')*0.03)*realmAtk,")
rep("rate:2*(1+meta.perm.rate*0.025)*realmRate,", "rate:2*(1+hallLv('rate')*0.025)*realmRate,")
rep("    wudaoGain:0,jadeGain:0,lingshi:0,\n", "    wudaoGain:0,jadeGain:0,lingshi:hallLv('atk_lingshi')*30,\n")

# ---- 4. 叶子效果 ----
rep("  p.dashT=0.16;p.dashCd=p.dashCdMax||2.2;p.inv=Math.max(p.inv,0.25+(p.dashInvBonus||0));",
    "  p.dashT=0.16;p.dashCd=Math.max(0.6,(p.dashCdMax||2.2)-hallLv('spd_dash')*0.15);p.inv=Math.max(p.inv,0.25+(p.dashInvBonus||0));")
rep("  if(p.gflags&&p.gflags.reduce){d*=(1-p.gflags.reduce)}\n",
    "  if(p.gflags&&p.gflags.reduce){d*=(1-p.gflags.reduce)}\n  // 轮回殿·厚甲：永久减伤\n  if(hallLv('hp_armor'))d*=(1-hallLv('hp_armor')*0.02)\n")
rep("  const dealt=d*enemyDmgTaken(e);\n",
    "  let dealt=d*enemyDmgTaken(e);\n  // 轮回殿·破势：对妖王的伤害\n  if(e.boss&&hallLv('atk_boss'))dealt*=1+hallLv('atk_boss')*0.04;\n")
rep("  let jade=randi(1,3)+Math.floor(wk*0.7);\n", "  let jade=Math.round((randi(1,3)+Math.floor(wk*0.7))*(1+hallLv('rate_jade')*0.05)); // 聚魂\n")
rep("  let wd=randi(2,5)+Math.floor(wk*0.9);\n", "  let wd=Math.round((randi(2,5)+Math.floor(wk*0.9))*(1+hallLv('rate_wd')*0.05)); // 凝神\n")
rep("  drop({type:'lingshi',amount:randi(6,12),x:x+rand(-18,18),y:y+rand(-8,8)});\n",
    "  const chestMul=1+hallLv('spd_chest')*0.2; // 轮回殿·寻宝\n  drop({type:'lingshi',amount:Math.round(randi(6,12)*chestMul),x:x+rand(-18,18),y:y+rand(-8,8)});\n")
rep("amount:randi(45,85)", "amount:Math.round(randi(45,85)*chestMul)", count=2)
rep("        g.floor++;\n",
    "        g.floor++;\n        // 轮回殿·归元：每上一层回血\n        if(hallLv('hp_regen'))p.hp=Math.min(p.hpMax,p.hp+hallLv('hp_regen')*10);\n")

# ---- 5. 殿内逻辑：PERM_SHOP 换成按节点读取、前置与上限校验 ----
rep("""const PERM_SHOP=[
  {key:'hp',name:'炼体',desc:'气血上限 +6',base:30},
  {key:'atk',name:'炼气',desc:'攻击 +3%',base:40},
  {key:'spd',name:'身法',desc:'移速 +2.5',base:35},
  {key:'rate',name:'灵力',desc:'射速 +2.5%',base:45},
];
function shopPrice(item){return Math.round(item.base*Math.pow(1.35,meta.perm[item.key]))}
let shopSel=0;
""", """let hallSel='hp';
let hallBtns=null;
let hallMsg='',hallMsgT=0;
// 淬炼一个节点：上限、前置、魂玉三道关都过了才写 meta.hall.nodes
function hallBuy(id){
  const n=HALL_BY_ID[id];if(!n)return;
  const lv=hallLv(id);
  if(lv>=n.max){hallMsg=n.name+' 已圆满';hallMsgT=1.4;beep(160,0.12,'square',0.06);return}
  for(const k in n.pre)if(hallLv(k)<n.pre[k]){hallMsg='先淬 '+hallPreText(n);hallMsgT=1.8;beep(160,0.12,'square',0.06);return}
  const price=hallPrice(n);
  if(meta.jade<price){hallMsg='魂玉不足，需 '+price+'（现有 '+meta.jade+'）';hallMsgT=1.8;beep(160,0.2,'square',0.08);return}
  meta.jade-=price;meta.hall.nodes[id]=lv+1;saveMeta();sndPick();
  hallMsg=n.name+' 淬到 '+(lv+1)+' 级';hallMsgT=1.4;
}
""")
rep("""  if(keys['arrowup']||keys['w']){shopSel=(shopSel+PERM_SHOP.length-1)%PERM_SHOP.length;keys['arrowup']=false;keys['w']=false}
  if(keys['arrowdown']||keys['s']){shopSel=(shopSel+1)%PERM_SHOP.length;keys['arrowdown']=false;keys['s']=false}
  if(keys['e']||keys['enter']){
    keys['e']=false;keys['enter']=false;
    const item=PERM_SHOP[shopSel];
    const price=shopPrice(item);
    if(meta.jade>=price){
      meta.jade-=price;meta.perm[item.key]++;
      saveMeta();
      sndPick();
    }else{
      beep(160,0.2,'square',0.08);
    }
  }
""", """  if(hallMsgT>0)hallMsgT-=dt;
  // ←→ 换主干，↑↓ 沿主干上下（叶子在上）
  const cur=HALL_BY_ID[hallSel]||HALL_TREE[0];hallSel=cur.id;
  const at=(tr,row)=>HALL_TREE.find(n=>n.trunk===tr&&n.row===row)||cur;
  let moved=false;
  if(keys['arrowleft']||keys['a']){hallSel=at(Math.max(0,cur.trunk-1),cur.row).id;keys['arrowleft']=false;keys['a']=false;moved=true}
  if(keys['arrowright']||keys['d']){hallSel=at(Math.min(3,cur.trunk+1),cur.row).id;keys['arrowright']=false;keys['d']=false;moved=true}
  if(keys['arrowup']||keys['w']){if(cur.row<2)hallSel=at(cur.trunk,cur.row+1).id;keys['arrowup']=false;keys['w']=false;moved=true}
  if(keys['arrowdown']||keys['s']){if(cur.row>0)hallSel=at(cur.trunk,cur.row-1).id;keys['arrowdown']=false;keys['s']=false;moved=true}
  if(moved)beep(520,0.04,'triangle',0.02);
  if(keys['e']||keys['enter']){keys['e']=false;keys['enter']=false;hallBuy(hallSel)}
""")

# ---- 6. 四卡：周目 → 轮回次数；右侧改画淬体树 ----
rep("    {label:'周目',val:meta.week,c:'#7fe0b0'}", "    {label:'轮回次数',val:meta.runs,c:'#7fe0b0'}")
a = s.index("  // 右侧：淬炼肉身（单列四卡）\n")
b = s.index("  btnHallBack={x:14,y:12,w:68,h:22};\n")
s = s[:a] + """  // 右侧：淬体树。四列 = 四条主干，主干在下、叶子往上长；连线在节点之间，亮的表示已淬过
  const shopX=180,shopW=VW-shopX-18;
  ctx.fillStyle='#8a8098';ctx.font=font(9);ctx.textAlign='center';
  ctx.fillText(hallMsgT>0?hallMsg:'以魂玉淬体，永久生效 · 叶子要主干先淬到 3 级',shopX+shopW/2,118);
  if(hallMsgT>0){ctx.fillStyle='rgba(20,18,32,0.85)';const mw=ctx.measureText(hallMsg).width+12;roundRect(shopX+shopW/2-mw/2,109,mw,13,3);ctx.fill();ctx.fillStyle=hallMsg.indexOf('不足')>=0||hallMsg.indexOf('先淬')>=0?'#e8a0a0':'#ffe9a8';ctx.fillText(hallMsg,shopX+shopW/2,118)}
  ctx.textAlign='left';
  const colGap=6,colW=(shopW-colGap*3)/4,nodeH=30;
  const rowY=[216,172,128];
  hallBtns=[];
  HALL_TREE.forEach(n=>{
    const x=shopX+n.trunk*(colW+colGap),y=rowY[n.row];
    const lv=hallLv(n.id),maxed=lv>=n.max;
    const locked=Object.keys(n.pre).some(k=>hallLv(k)<n.pre[k]);
    const price=hallPrice(n),can=meta.jade>=price;
    const sel=hallSel===n.id;
    const up=HALL_TREE.find(o=>o.trunk===n.trunk&&o.row===n.row+1);
    if(up){
      ctx.strokeStyle=lv>0?'rgba(232,200,96,0.55)':'rgba(90,82,120,0.6)';ctx.lineWidth=1.5;
      ctx.beginPath();ctx.moveTo(x+colW/2,y);ctx.lineTo(x+colW/2,rowY[up.row]+nodeH);ctx.stroke();
    }
    ctx.fillStyle=sel?'rgba(90,72,40,0.6)':'rgba(30,27,42,0.85)';
    roundRect(x,y,colW,nodeH,5);ctx.fill();
    ctx.strokeStyle=sel?'#e8c860':maxed?'#c8a860':'rgba(90,82,120,0.6)';
    ctx.lineWidth=sel?2:1;
    roundRect(x+0.5,y+0.5,colW-1,nodeH-1,5);ctx.stroke();
    const ic=HALL_COLORS[n.trunk];
    ctx.fillStyle=locked?'#5a5268':ic;ctx.font=font(10,true);
    ctx.fillText(n.name,x+7,y+13);
    ctx.fillStyle=locked?'#6a6278':(can?ic:'#6a5c48');ctx.font=font(9);ctx.textAlign='right';
    ctx.fillText(maxed?'圆满':('Lv'+lv+'·'+price+'玉'),x+colW-7,y+13);ctx.textAlign='left';
    ctx.fillStyle=locked?'#7a7290':'#8a8298';ctx.font=font(8);
    ctx.fillText(locked?('需 '+hallPreShort(n)):n.desc,x+7,y+25);
    if(sel&&!locked&&!maxed){ctx.fillStyle=can?'#ffe9a8':'#c07070';ctx.font=font(8);ctx.textAlign='right';ctx.fillText(can?'E 淬炼':'魂玉不足',x+colW-7,y+25);ctx.textAlign='left'}
    hallBtns.push({x,y,w:colW,h:nodeH,id:n.id});
  });

""" + s[b:]
rep("  ctx.fillText('↑↓ 选择强化项 · E 购买 · 点击按钮开始',VW/2,VH-8);",
    "  ctx.fillText('←→↑↓ 选节点 · E 淬炼（点两下也行） · 点击按钮开始',VW/2,VH-3);")

# ---- 7. 鼠标：点节点选中，再点一次淬炼 ----
rep("  if(scene==='hall'&&btnHallBack&&hitBtn(btnHallBack)){openSlots('start','hall');beep(480,0.06,'triangle',0.04);mouse.down=false;return}\n",
"""  if(scene==='hall'&&btnHallBack&&hitBtn(btnHallBack)){openSlots('start','hall');beep(480,0.06,'triangle',0.04);mouse.down=false;return}
  if(scene==='hall'&&hallBtns){for(const b of hallBtns){if(hitBtn(b)){if(hallSel===b.id)hallBuy(b.id);else{hallSel=b.id;beep(520,0.04,'triangle',0.02)}mouse.down=false;return}}}
""")

assert 'meta.perm' not in s, '还有 meta.perm 残留'
assert 'PERM_SHOP' not in s and 'shopSel' not in s and 'shopPrice' not in s, '旧商店残留'
open(P, 'wb').write(s.encode('utf-8'))
print('OK: 写回', P, '行数', s.count('\n'))
