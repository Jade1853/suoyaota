# -*- coding: utf-8 -*-
"""轮回殿数据重设计 Phase B：烙印页（殿里复用局内修炼树看 148 节点；圆满功法花魂玉烙印；到达境界自动修成）
用法：python patch_hall_tree_b.py <目标html>；每处替换都断言恰好出现 count 次。
"""
import sys
P = sys.argv[1]
src = open(P, 'rb').read().decode('utf-8')
assert '\r\n' not in src
s = src
def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, 'count %d != %d for: %s' % (n, count, old[:80])
    s = s.replace(old, new)

# ---- 1. 功法节点状态：殿里看的是「烙印」而不是「本局修成」 ----
rep("function gfNodeStatus(g,fid){\n  const ji=gongfaJingjie(fid),J=JINGJIE[ji],ak=gongfaAttr(fid);\n",
"""function gfNodeStatus(g,fid){
  if(g.hallMode){
    const J=JINGJIE[gongfaJingjie(fid)],prog=(meta.gongfaProgress||{})[fid]||0;
    if(meta.hall.imprint[fid])return{s:'已烙印',c:'#7fe0b0',train:false,prog,full:J.full};
    if(prog>=J.full)return{s:'可烙印',c:'#ffd76a',train:true,prog,full:J.full};
    if(prog>0)return{s:'参悟中',c:'#8fb4ff',train:false,why:'先在塔内参悟面板答满 '+J.full+' 题，圆满后可在此烙印',prog,full:J.full};
    return{s:'未参悟',c:'#6a6478',train:false,why:'先在塔内参悟面板答满 '+J.full+' 题',prog,full:J.full};
  }
  const ji=gongfaJingjie(fid),J=JINGJIE[ji],ak=gongfaAttr(fid);
""")
# ---- 2. 秘术节点：殿里只显示，圆满的也不可操作 ----
rep("  if(prog<full)return{s:prog>0?'参悟中':'未参悟',c:prog>0?'#8fb4ff':'#6a6478',train:false,why:'先在 T 参悟面板答满 '+full+' 题，圆满后此处可直接修炼',prog,full};\n",
"""  if(prog<full)return{s:prog>0?'参悟中':'未参悟',c:prog>0?'#8fb4ff':'#6a6478',train:false,why:'先在 T 参悟面板答满 '+full+' 题，圆满后此处可直接修炼',prog,full};
  if(g.hallMode)return{s:'圆满',c:'#9ad0a0',train:false,why:'秘术只能在塔内用灵石修炼，殿里只看',prog,full};
""")
# ---- 3. 殿里的「修炼」= 烙印 ----
rep("""function gfTreeTrain(g,n){
  const t=g.gfTree;if(!n)return;
""", """function gfTreeTrain(g,n){
  const t=g.gfTree;if(!n||!t)return;
  if(g.hallMode){ // 烙印页：只对圆满功法生效，花魂玉；秘术不可操作
    if(n.kind!=='gf'){t.msg='秘术只能在塔内用灵石修炼';t.msgT=2.2;beep(160,0.1,'square',0.05);return}
    const st=gfNodeStatus(g,n.id);if(!st.train){t.msg=st.why||st.s;t.msgT=2.2;beep(160,0.1,'square',0.05);return}
    const cost=hallImprintCost(n.id);
    if(meta.jade<cost){t.msg='魂玉不足，需 '+cost+'（现有 '+meta.jade+'）';t.msgT=2;beep(160,0.1,'square',0.05);return}
    meta.jade-=cost;meta.hall.imprint[n.id]=true;saveMeta();
    t.msg='已烙印《'+gongfaName(n.id)+'》：到 '+JINGJIE[gongfaJingjie(n.id)].name+' 期且本局同系时自动修成';t.msgT=2.8;sndPick();return;
  }
""")
rep("  const ak=runGongfaAttr(g)||'jin',r=clamp(g.realm||0,0,JINGJIE.length-1);\n",
    "  const ak=g.hallMode?hallBestAttr():(runGongfaAttr(g)||'jin'),r=g.hallMode?0:clamp(g.realm||0,0,JINGJIE.length-1);\n")
# ---- 4. 画面：标题、提示、货币、金环、费用标签、图例 ----
rep("  const ci=Math.max(0,GF_TREE_ATTR.indexOf(runGongfaAttr(g)||t.attr)),cr=clamp(g.realm||0,0,JINGJIE.length-1);\n",
    "  const hall=!!g.hallMode;\n  const ci=hall?-1:Math.max(0,GF_TREE_ATTR.indexOf(runGongfaAttr(g)||t.attr)),cr=hall?-1:clamp(g.realm||0,0,JINGJIE.length-1);\n")
rep("  ctx.font=font(12,true);ctx.fillStyle='#ffe9a8';ctx.fillText('修炼台',28,25);\n",
    "  ctx.font=font(12,true);ctx.fillStyle='#ffe9a8';ctx.fillText(hall?'烙印页 · 轮回殿':'修炼台',28,25);\n")
rep("  ctx.font=font(6.5);ctx.fillStyle='#9a8f78';ctx.fillText('点主干展开秘术并推近 · F 收起回整树 · 滚轮缩放 · 拖动平移 · 双击/E 修炼 · ↑↓←→ 移动 · 1–6 换系 · G/ESC 关闭',76,25);\n",
    "  ctx.font=font(6.5);ctx.fillStyle='#9a8f78';ctx.fillText(hall?'圆满功法花魂玉烙印，到达境界自动修成 · 点主干展开秘术 · F 收起 · 滚轮缩放 · 拖动平移 · 双击/E 烙印 · ↑↓←→ 移动 · 1–6 换系 · Tab/ESC 回淬体页':'点主干展开秘术并推近 · F 收起回整树 · 滚轮缩放 · 拖动平移 · 双击/E 修炼 · ↑↓←→ 移动 · 1–6 换系 · G/ESC 关闭',76,25);\n")
rep("  ctx.font=font(8,true);ctx.fillStyle='#ffd76a';ctx.textAlign='right';ctx.fillText('灵石 '+(g.lingshi||0),536,25);ctx.textAlign='left';\n",
    "  ctx.font=font(8,true);ctx.fillStyle='#ffd76a';ctx.textAlign='right';ctx.fillText((hall?'魂玉 ':'灵石 ')+(hall?meta.jade:(g.lingshi||0)),536,25);ctx.textAlign='left';\n")
rep("      const cost=n.kind==='gf'?trainCost(n.id):mishuLsCost(n.id),enough=(g.lingshi||0)>=cost;\n",
    "      const cost=hall?hallImprintCost(n.id):(n.kind==='gf'?trainCost(n.id):mishuLsCost(n.id)),enough=(hall?meta.jade:(g.lingshi||0))>=cost;\n")
rep("ctx.fillText(st.s==='已修'?'已修成'+(n.kind==='gf'?' · 本局生效':' · 永久生效'):st.train?(enough?'双击 / E 修炼 · '+cost+' 灵石':'灵石不足，需 '+cost):'不可修炼 · '+st.s,C.x,y);y+=9;\n",
    "ctx.fillText(hall?(st.s==='已烙印'?'已烙印 · 到 '+JINGJIE[gongfaJingjie(n.id)].name+' 期自动修成':st.train?(enough?'双击 / E 烙印 · '+cost+' 魂玉':'魂玉不足，需 '+cost):(n.kind==='ms'?(st.s+' · 只能在塔内修'):('不可烙印 · '+st.s))):(st.s==='已修'?'已修成'+(n.kind==='gf'?' · 本局生效':' · 永久生效'):st.train?(enough?'双击 / E 修炼 · '+cost+' 灵石':'灵石不足，需 '+cost):'不可修炼 · '+st.s),C.x,y);y+=9;\n")
rep("  const lg=[['#7fe0b0','已修'],['#ffd76a','可修炼（双击 / E）'],['#8fb4ff','参悟中'],['#c07070','条件不足'],['#6a6478','未参悟']];\n",
    "  const lg=[['#7fe0b0',hall?'已烙印':'已修'],['#ffd76a',hall?'可烙印（双击 / E）':'可修炼（双击 / E）'],['#8fb4ff','参悟中'],['#c07070',hall?'不可烙印':'条件不足'],['#6a6478','未参悟']];\n")
# ---- 5. 自动修成：trainGongfa 加 free，applyImprints 在开局与突破时调用 ----
rep("function trainGongfa(g,gfid){\n", "function trainGongfa(g,gfid,free){\n")
rep("""  const cost=trainCost(gfid);
  if((g.lingshi||0)<cost){
    g.fx.push({type:'text',x:g.player.x,y:g.player.y-16,t:1.2,text:'灵石不足，无法修炼',color:'#ff8888'});
    beep(160,0.12,'square',0.05);
    return false;
  }
  g.lingshi-=cost;
""", """  const cost=trainCost(gfid);
  if(!free){ // free = 轮回殿烙印自动修成：不花灵石、不弹介绍卡
    if((g.lingshi||0)<cost){
      g.fx.push({type:'text',x:g.player.x,y:g.player.y-16,t:1.2,text:'灵石不足，无法修炼',color:'#ff8888'});
      beep(160,0.12,'square',0.05);
      return false;
    }
    g.lingshi-=cost;
  }
""")
rep("  openIntro(g,'gongfa',gfid);\n  triggerStory('attr_'+gongfaAttr(gfid));\n",
"""  if(free){g.fx.push({type:'text',x:g.player.x,y:g.player.y-30,t:1.8,text:'烙印生效：《'+gongfaName(gfid)+'》自动修成',color:'#c8a860'});return true}
  openIntro(g,'gongfa',gfid);
  triggerStory('attr_'+gongfaAttr(gfid));
""")
rep("// 参悟答题：键盘与鼠标共用同一套判分逻辑\nfunction answerQuestion(g,i){",
"""// 轮回殿烙印：到达功法所在境界、且本局没定别的系时自动修成（开局炼气期的也算「到达」）
function applyImprints(g){
  const imp=(meta.hall&&meta.hall.imprint)||{};let n=0;
  const locked=runGongfaAttr(g);
  for(const fid in imp){
    if(!imp[fid]||g.gongfaLearnedRun[fid])continue;
    if(gongfaJingjie(fid)>(g.realm||0))continue;
    const ak=gongfaAttr(fid);if(locked&&locked!==ak)continue;
    if(trainGongfa(g,fid,true))n++;
  }
  return n;
}
// 参悟答题：键盘与鼠标共用同一套判分逻辑
function answerQuestion(g,i){""")
rep("  // 秘术永久保留：开局按永久修炼记录自动装配全部被动\n  applyAllMishuPassives(g);\n  recalcPassives(g);\n",
    "  // 秘术永久保留：开局按永久修炼记录自动装配全部被动\n  applyAllMishuPassives(g);\n  applyImprints(g); // 轮回殿烙印：炼气期的功法开局就自动修成\n  recalcPassives(g);\n")
rep("  recalcPassives(g);\n  pl.hp=Math.min(pl.hpMax,Math.round(pl.hp*hpF));\n",
    "  applyImprints(g); // 轮回殿烙印：到达境界时自动修成\n  recalcPassives(g);\n  pl.hp=Math.min(pl.hpMax,Math.round(pl.hp*hpF));\n")
# ---- 6. 殿里：hallG 伪局、Tab 换页、绘制与鼠标/滚轮路由 ----
rep("let hallSel='hp';\nlet hallBtns=null;\n",
"""let hallSel='hp';
let hallBtns=null;
let hallG=null,btnHallTabC=null,btnHallTabI=null;
function hallImprintCost(fid){return 40*(gongfaJingjie(fid)+1)}
// 烙印页默认打开哪一系：圆满/烙印最多的那系；都空就金
function hallBestAttr(){
  let best='jin',bn=-1;
  for(const ak of GF_TREE_ATTR){let n=0;for(const fid in meta.gongfaProgress){if(gongfaAttr(fid)!==ak)continue;const J=JINGJIE[gongfaJingjie(fid)];if(meta.hall.imprint[fid]||(meta.gongfaProgress[fid]||0)>=J.full)n++}if(n>bn){bn=n;best=ak}}
  return best;
}
// 烙印页：借用局内修炼树的全部画法与操作，给它一个「伪局」——境界拉满只为显示，不读任何局内状态
function hallTreeOpen(){
  if(!hallG)hallG={hallMode:true,gfTree:null,fx:[],realm:JINGJIE.length-1,phase:0,lingshi:0,gongfaLearnedRun:{},gongfaInv:[],mishuInv:[],mishuCd:{},meditate:null};
  hallG.lingshi=meta.jade;
  openGfTree(hallG);
}
""")
rep("function updateHall(dt){\n",
"""function updateHall(dt){
  if(hallG&&hallG.gfTree){updateGfTree(hallG,dt);return}
  if(keys['tab']){keys['tab']=false;hallTreeOpen();beep(620,0.05,'triangle',0.03);return}
""")
rep("  ctx.fillText('←→↑↓ 选节点 · E 淬炼（点两下也行） · 点击按钮开始',VW/2,VH-5);\n",
"""  ctx.fillText('←→↑↓ 选节点 · E 淬炼（点两下也行） · Tab 看烙印页 · 点击按钮开始',VW/2,VH-5);
  // 右上：两页标签（淬体 / 烙印）
  const tabs=[['淬 体',btnHallTabC={x:VW-14-150,y:22,w:72,h:20}],['烙 印',btnHallTabI={x:VW-14-74,y:22,w:72,h:20}]];
  tabs.forEach(([lb,b])=>{
    ctx.fillStyle='rgba(30,27,42,0.85)';roundRect(b.x,b.y,b.w,b.h,4);ctx.fill();
    ctx.strokeStyle='rgba(200,168,96,0.5)';ctx.lineWidth=1;roundRect(b.x+0.5,b.y+0.5,b.w-1,b.h-1,4);ctx.stroke();
    ctx.fillStyle='#e8d8a8';ctx.font=font(9,true);ctx.textAlign='center';ctx.fillText(lb,b.x+b.w/2,b.y+14);ctx.textAlign='left';
  });
  ctx.fillStyle='#8a8098';ctx.font=font(7);ctx.textAlign='center';ctx.fillText('Tab',btnHallTabI.x+btnHallTabI.w/2,btnHallTabI.y+btnHallTabI.h+8);ctx.textAlign='left';
  if(hallG&&hallG.gfTree)drawGfTree(hallG);
""")
rep("  if(scene==='hall'&&btnHallBack&&hitBtn(btnHallBack)){openSlots('start','hall');beep(480,0.06,'triangle',0.04);mouse.down=false;return}\n",
"""  if(scene==='hall'&&hallG&&hallG.gfTree){gfTreePress(hallG);return}
  if(scene==='hall'&&btnHallTabI&&hitBtn(btnHallTabI)){hallTreeOpen();beep(620,0.05,'triangle',0.03);mouse.down=false;return}
  if(scene==='hall'&&btnHallBack&&hitBtn(btnHallBack)){openSlots('start','hall');beep(480,0.06,'triangle',0.04);mouse.down=false;return}
""")
rep("  if(scene!=='run'||!game||paused||game.meditate||game.showHelp)return;\n  e.preventDefault();\n  if(game.gfTree){gfTreeWheel(game.gfTree,e.deltaY);return}\n",
    "  if(scene==='hall'&&hallG&&hallG.gfTree){e.preventDefault();gfTreeWheel(hallG.gfTree,e.deltaY);return}\n  if(scene!=='run'||!game||paused||game.meditate||game.showHelp)return;\n  e.preventDefault();\n  if(game.gfTree){gfTreeWheel(game.gfTree,e.deltaY);return}\n")
rep("addEventListener('keydown',e=>{keys[e.key.toLowerCase()]=true;keys[e.code]=true;\n",
    "addEventListener('keydown',e=>{keys[e.key.toLowerCase()]=true;keys[e.code]=true;\n  if(e.key==='Tab'&&scene==='hall')e.preventDefault();\n")
open(P, 'wb').write(s.encode('utf-8'))
print('OK: 写回', P, '行数', s.count('\n'))
