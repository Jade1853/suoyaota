# 修炼/突破从 T 面板搬到 G 修炼台：T 只剩参悟；G 底部加修为条（B / 点击：先注灵石，满了突破）
import re, shutil
P = '锁妖塔.html'
B = '备份/游戏/锁妖塔_备份_突破搬进修炼台前.html'
shutil.copyfile(P, B)
s = open(P, 'rb').read().decode('utf-8')
CR0 = s.count('\r\n')
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)

# ---- T 面板：去掉修炼 / 突破 / 注灵石 ----
# 秘术分支：圆满 → 提示去修炼台
m = re.search(r"        if\(prog>=full\)\{\n          if\(mishuLearned\(id,g\)\)\{.*?\n        \}else if\(!mishuCanComprehend\(mm\)\)\{", s, re.S)
assert m and len(m.group(0)) < 1600, 'mishu 圆满分块定位失败'
rep(m.group(0), "        if(prog>=full){\n          m.hint='此秘术已圆满，修炼请到修炼台（G 键）';m.hintT=2.4;\n          beep(160,0.1,'square',0.05);\n        }else if(!mishuCanComprehend(mm)){")
# 功法分支：圆满 → 提示去修炼台
rep("""        if(prog>=full){
          // 已圆满：修炼
          if(g.gongfaLearnedRun[gfid]){
            g.fx.push({type:'text',x:g.player.x,y:g.player.y-16,t:1,text:'已修炼此功法',color:'#c8c0a8'});
            beep(160,0.1,'square',0.05);
          }else{
            trainGongfa(g,gfid);
          }
        }else if(gfPrevMissing(gfid)){""",
    """        if(prog>=full){
          m.hint='此功法已圆满，修炼请到修炼台（G 键）';m.hintT=2.4;
          beep(160,0.1,'square',0.05);
        }else if(gfPrevMissing(gfid)){""")
# 非石室提示不再提"只能修炼"
rep("m.hint='参悟秘术需回清静石室，此处只能修炼已圆满的';m.hintT=2.2;", "m.hint='参悟秘术需回清静石室';m.hintT=2.2;")
rep("m.hint='参悟功法需回清静石室，此处只能修炼已圆满的';m.hintT=2.2;", "m.hint='参悟功法需回清静石室';m.hintT=2.2;")
# 按键：B / F 两段删除
rep("""    // 手动突破：按 B（功法修成 + 修为条填满才成，要渡劫的进阶转去躲雷劫）；按 F 往修为条里注灵石
    if(keys['b']&&!g._bHeld){
      g._bHeld=true;
      if(tryBreak(g))meditBreakBtn=null;
    }
    if(keys['f']&&!g._fHeld){g._fHeld=true;meditFill(g)}
    if(!keys['f'])g._fHeld=false;
    if(!keys['b'])g._bHeld=false;
""", "")
# 鼠标：删掉点突破条
rep("""        if(meditBreakBtn&&hitBtn(meditBreakBtn)){if(barFull(game)&&hasBreakQual(game)){tryBreak(game);meditBreakBtn=null}else meditFill(game)}
""", "")
# 面板文案
rep("""    ?'清静石室 · 可参悟也可修炼 · T/ESC 关闭 · 上下选择 · 左右切页 · E 确认'
    :'此处非石室：只能修炼已圆满的 · 参悟请回清静石室 · T/ESC 关闭',""",
    """    ?'清静石室 · 按卷轴答题参悟 · T/ESC 关闭 · 上下选择 · 左右切页 · E 确认'
    :'此处非石室，参悟请回清静石室 · 修炼与突破在修炼台（G 键） · T/ESC 关闭',""")
rep("ctx.fillText(learned?'已修炼':'圆满可修炼',px+pw-110,y+17);", "ctx.fillText(learned?'已修炼':'圆满 · 去 G 修炼',px+pw-110,y+17);")
rep("else if(prog>=full){st='圆满可修炼';sc='#ffd76a'}", "else if(prog>=full){st='圆满 · 去 G 修炼';sc='#ffd76a'}")
# 修为条绘制块整体删除
m = re.search(r"  // 修为条 \+ 突破按钮：先把灵石注进修为条.*?    meditBreakBtn=\{x:bx2,y:by2,w:bw2,h:36\};\n  \}\n", s, re.S)
assert m, 'T 面板修为条块定位失败'
rep(m.group(0), "")
# 引导语、注释与提示
rep("text:'脱战按 T 打坐参悟：答题攒进度，修成功法后按 F 注灵石填修为、满了按 B 突破'", "text:'脱战按 T 参悟：答题攒进度；修成功法、注灵石填修为、突破都在 G 修炼台'")
rep("'修为未满（'+barExp(g)+'/'+barCost(g)+'），按 F 注入灵石'", "'修为未满（'+barExp(g)+'/'+barCost(g)+'），按 B 注入灵石'")
rep("// 修为条：每个小境界先在打坐面板里花灵石把修为填满", "// 修为条：每个小境界先在修炼台花灵石把修为填满")
rep("// 打坐面板里按 F：往修为条注灵石", "// 修炼台里按 B / 点修为条（没满时）：往修为条注灵石")
rep("// 打坐面板里按 B / 点按钮：先看功法，再看修为条；要渡劫的进阶转去躲雷劫", "// 修炼台里按 B / 点修为条（满了时）：先看功法，再看修为条；要渡劫的进阶转去躲雷劫")
rep("// 修炼后只获得突破资格，需在参悟面板按 B 或点击按钮手动突破", "// 修炼后只获得突破资格，需在修炼台（G）按 B 或点修为条手动突破")

# ---- G 修炼台：视口让出底部一行放修为条 ----
rep("TV:{x:70,y:40,w:306,h:258}", "TV:{x:70,y:40,w:306,h:212}")
# 顶部提示加 B
rep("'点主干展开秘术并推近 · F 收起回整树 · 滚轮缩放 · 拖动平移 · 双击/E 修炼 · ↑↓←→ 移动 · 1–6 换系 · G/ESC 关闭'",
    "'点主干展开秘术 · F 收起回整树 · 滚轮缩放 · 拖动平移 · 双击/E 修炼 · B 注灵石/突破 · ↑↓←→ 移动 · 1–6 换系 · G/ESC 关闭'")
# 修为条：绘制 + 一步动作
rep("function drawGfTree(g){",
    """// 修炼台底部的修为条：按 B 或点一下——没满就先注灵石；满了且功法修成就突破（要渡劫的进阶在条上写明），突破成功后关树让结算卡弹出
let gfBarRect=null;
function gfBarStep(g){
  if(barFull(g)&&hasBreakQual(g)){if(tryBreak(g))g.gfTree=null;return}
  meditFill(g);
}
function gfDrawBreakBar(g){
  const TV=GF_TREE.TV,bx=TV.x,by=TV.y+TV.h+8,bw=TV.w,bh=34,qual=hasBreakQual(g),full=barFull(g),cost=barCost(g),exp=barExp(g),jie=isJieBreak(g);
  ctx.fillStyle='rgba(40,30,16,0.92)';roundRect(bx,by,bw,bh,5);ctx.fill();
  ctx.strokeStyle=full&&qual?'#ffd76a':'#6a5a3a';ctx.lineWidth=1;roundRect(bx+0.5,by+0.5,bw-1,bh-1,5);ctx.stroke();
  ctx.fillStyle='#2a2012';roundRect(bx+10,by+9,110,8,4);ctx.fill();
  if(exp>0){ctx.fillStyle=full?'#ffd76a':'#c8a040';roundRect(bx+10,by+9,Math.max(4,110*exp/cost),8,4);ctx.fill()}
  ctx.font=font(7.5);ctx.fillStyle='#c8c0a8';ctx.textAlign='left';
  ctx.fillText('修为 '+exp+' / '+cost+' 灵石',bx+126,by+16);
  ctx.font=font(8.5,true);ctx.textAlign='center';
  ctx.fillStyle=full&&qual?'#ffe9a8':'#8a7d5e';
  ctx.fillText(!qual?'需先修炼当前境界功法':full?('按 B '+(jie?'渡劫 → ':'突破 → ')+nextRealmLabel(g)+(jie?'（雷劫 '+JIE_ROUNDS+' 轮）':'')):'按 B 注入灵石 · 下一期 '+nextRealmLabel(g),bx+bw/2,by+28);
  ctx.textAlign='left';
  gfBarRect={x:bx,y:by,w:bw,h:bh};
}
function drawGfTree(g){""")
rep("  ctx.restore();\n}\nfunction updateMeditate(g,dt){", "  gfDrawBreakBar(g);\n  ctx.restore();\n}\nfunction updateMeditate(g,dt){")
# 鼠标：点修为条
rep("""function gfTreePress(g){
  const t=g.gfTree;
""", """function gfTreePress(g){
  const t=g.gfTree;
  if(gfBarRect&&hitBtn(gfBarRect)){gfBarStep(g);t.press=null;return}
""")
# 键盘：B
rep("  if(edge('e','enter','_gtE'))gfTreeTrain(g,t.sel?gfTreeBuild(t.attr).byId[t.sel]:null);",
    "  if(edge('e','enter','_gtE'))gfTreeTrain(g,t.sel?gfTreeBuild(t.attr).byId[t.sel]:null);\n  if(edge('b','','_gtB'))gfBarStep(g);")
# 渡劫：也要关掉修炼台
# 开树时清掉所有 _gt* 边沿标记：上一棵树被 B/E 关掉时松键那一帧树已不在，标记没清，重开后第一下会被吞
rep("function openGfTree(g){\n  const ak=runGongfaAttr(g)||'jin'", "function openGfTree(g){\n  // 上一棵树是被 B/E 关掉的：松键那一帧树已经不在，边沿标记没清，重开后第一下会被吞——开树时全部清零\n  for(const k in g)if(k.startsWith('_gt'))g[k]=false;\n  const ak=runGongfaAttr(g)||'jin'")
rep("  g.meditate=null;meditBreakBtn=null;\n  g.jie={", "  g.meditate=null;g.gfTree=null;meditBreakBtn=null;\n  g.jie={")

assert s.count('\r\n') == CR0
open(P, 'wb').write(s.encode('utf-8'))
print('patched')
