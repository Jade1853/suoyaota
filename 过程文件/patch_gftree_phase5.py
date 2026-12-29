# -*- coding: utf-8 -*-
"""修炼树 Phase 5：侧枝按需展开。
把 Phase 4 星树块里的若干片段按「原文恰好出现 1 次」替换；任何一处对不上就整体不写盘。
用法：python patch_gftree_phase5.py
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = 'D:/DIY_game/锁妖塔.html'
raw = open(ROOT, 'rb').read()
assert b'\r\n' not in raw, 'HTML 不是 LF 行尾，停止'
s = raw.decode('utf-8')
n0 = len(s)

EDITS = [
# 1) 常量：主干展开时的推近倍数（两侧第 2 槽的名字刚好装进视口）
("ZMAX:2.4,ZFOCUS:1.8,WC:{x:0,y:-96}",
 "ZMAX:2.4,ZFOCUS:1.8,ZBRANCH:1.4,WC:{x:0,y:-96}"),
# 2) 建树：每门秘术记一条从主干出发的侧枝边
("""      nodes.push(n);byId[m.id]=n;
      for(const p of (m.pre||[]))if(byId[p])edges.push({type:'pre',a:p,b:m.id});""",
 """      nodes.push(n);byId[m.id]=n;
      edges.push({type:'branch',a:r+'_'+attr,b:m.id});
      for(const p of (m.pre||[]))if(byId[p])edges.push({type:'pre',a:p,b:m.id});"""),
# 3) 新助手：哪些秘术常亮、展开度、节点此刻坐标、可见性、收起
("function hexA(hex,a){",
 """// 哪些秘术在整树视图里也一直亮着：已修 / 可修炼 / 参悟中；其余要点开那一层主干才长出来
function gfMishuShown(g,n){if(n.kind!=='ms')return true;const st=mishuNodeStatus(g,n.id);return st.s==='已修'||st.train||st.s==='参悟中'}
// 侧枝展开度（0–1）：同层第 2 个槽比第 1 个晚一点长
function gfOa(oa,n){return clamp((oa-(n.kind==='ms'?n.slot*0.25:0))/0.75,0,1)}
function gfEase(x){return 1-Math.pow(1-x,3)}
// 节点此刻的世界坐标：正在展开的秘术从主干星那里往外长
function gfNodePos(n,oa,shown){const s=gfStar(n);if(shown)return s;const k=gfEase(gfOa(oa,n));return{x:s.x*k,y:-n.r*GF_TREE.ROWH+(s.y+n.r*GF_TREE.ROWH)*k}}
function gfNodeVisible(g,t,n){return n.kind==='gf'||gfMishuShown(g,n)||gfOa(t.oa[n.r]||0,n)>0.02}
// 收起侧枝：选中若落在刚藏起来的秘术上，改选它所在那层的主干
function gfTreeCollapse(g){const t=g.gfTree;t.open=-1;const n=t.sel?gfTreeBuild(t.attr).byId[t.sel]:null;if(n&&n.kind==='ms'&&!gfMishuShown(g,n))t.sel=n.r+'_'+t.attr}
function hexA(hex,a){"""),
# 4) 推近倍数：主干 1.5（装下两侧侧枝），秘术 1.8
("function gfTreeFocus(t,n,dur){const s=gfStar(n),z=Math.max(gfTreeFitZoom(),GF_TREE.ZFOCUS)",
 "function gfTreeFocus(t,n,dur){const s=gfStar(n),z=Math.max(gfTreeFitZoom(),n.kind==='gf'?GF_TREE.ZBRANCH:GF_TREE.ZFOCUS)"),
# 5) 命中测试：藏着的秘术点不到；展开中的按它此刻的位置算
("""  for(const n of L.nodes){
    const s=gfStar(n),p=gfW2S(t,s.x,s.y),rr=(s.r+5)*z;
    if((mx-p.x)*(mx-p.x)+(my-p.y)*(my-p.y)<=rr*rr)return n;""",
 """  for(const n of L.nodes){
    if(!gfNodeVisible(g,t,n))continue;
    const s=gfNodePos(n,t.oa[n.r]||0,gfMishuShown(g,n)),p=gfW2S(t,s.x,s.y),rr=(s.r+5)*z;
    if((mx-p.x)*(mx-p.x)+(my-p.y)*(my-p.y)<=rr*rr)return n;"""),
# 6) 方向键：跳过藏着的；在收着的主干上按 ←/→ = 先展开再走进那一侧
("""function gfTreeMove(g,dx,dy){
  const t=g.gfTree,L=gfTreeBuild(t.attr),cur=t.sel?L.byId[t.sel]:null;
  const o=cur?gfStar(cur):{x:0,y:-(g.realm||0)*GF_TREE.ROWH};
  let best=null,bc=1e9;
  for(const n of L.nodes){
    if(n===cur)continue;""",
 """function gfTreeMove(g,dx,dy){
  const t=g.gfTree,L=gfTreeBuild(t.attr),cur=t.sel?L.byId[t.sel]:null;
  const o=cur?gfStar(cur):{x:0,y:-(g.realm||0)*GF_TREE.ROWH};
  // 选中主干、这一层还收着、按的是它有秘术的那一侧 → 先展开，再走进那一侧的第一门秘术
  if(cur&&cur.kind==='gf'&&t.open!==cur.r&&dx!==0){
    const side=dx<0?'L':'R',kids=L.nodes.filter(n=>n.kind==='ms'&&n.r===cur.r&&n.side===side).sort((a,b)=>a.slot-b.slot);
    if(kids.length&&!gfMishuShown(g,kids[0])){t.open=cur.r;t.sel=kids[0].id;beep(760,0.04,'triangle',0.03);return}
  }
  let best=null,bc=1e9;
  for(const n of L.nodes){
    if(n===cur||!gfNodeVisible(g,t,n))continue;"""),
# 7) 打开时的状态
("clickT:0,growT:-0.3,growFast:false,openT:0,time:0,hoverT:0,bi:-1,hx:-999,hy:-999};",
 "clickT:0,growT:-0.3,growFast:false,openT:0,time:0,hoverT:0,bi:-1,hx:-999,hy:-999,open:-1,oa:[0,0,0,0,0,0,0,0]};"),
# 8) 换系：收起侧枝
("t.growFast=t.attr===a;t.attr=a;t.preview=-1;",
 "t.growFast=t.attr===a;t.open=-1;t.oa=[0,0,0,0,0,0,0,0];t.attr=a;t.preview=-1;"),
# 9) 每帧：展开度动画
("""if(k>=1)t.tw=null}
  // 按下 → 拖动平移""",
 """if(k>=1)t.tw=null}
  // 侧枝展开度：展开 / 收起各 0.35s
  if(!t.oa)t.oa=[0,0,0,0,0,0,0,0];
  for(let i=0;i<t.oa.length;i++){const tg=i===t.open?1:0;t.oa[i]=clamp(t.oa[i]+(tg>t.oa[i]?dt:-dt)/0.35,0,1)}
  // 按下 → 拖动平移"""),
# 10) 单击主干：展开 / 再点收起，并推近
("""        else{t.sel=p.node.id;t.clickT=now;gfTreeFocus(t,p.node);beep(500,0.04,'triangle',0.03)}""",
 """        else{
          t.sel=p.node.id;t.clickT=now;
          // 点主干：这一层的秘术侧枝展开（再点一下收起）；镜头推到 1.5 倍刚好装下两侧
          if(p.node.kind==='gf'){if(t.open===p.node.r)t.open=-1;else{t.open=p.node.r;beep(760,0.05,'triangle',0.03)}}
          gfTreeFocus(t,p.node);beep(500,0.04,'triangle',0.03)
        }"""),
# 11) F：收起 + 回整树
("""  // F：拉回整棵星树
  if(edge('f','','_gtF')){gfTreeFit(t,0.5);beep(540,0.05,'triangle',0.03)}""",
 """  // F：收起侧枝并拉回整棵星树
  if(edge('f','','_gtF')){gfTreeCollapse(g);gfTreeFit(t,0.5);beep(540,0.05,'triangle',0.03)}"""),
# 12) 绘制：预看时按「全部收起」画
("""L=gfTreeBuild(shownAttr),z=t.cam.zoom;
  const dt0=clamp(""",
 """L=gfTreeBuild(shownAttr),z=t.cam.zoom;
  const oaOf=i=>preview?0:(t.oa[i]||0);
  const dt0=clamp("""),
# 13) 连线：侧枝线跟着秘术往外长；前置线两头都长出来才画
("""    const pb=gfAppear(t,B);if(pb<=0)return;
    const sa=gfStar(A),sb=gfStar(B),pa=gfW2S(t,sa.x,sa.y),pt=gfW2S(t,sb.x,sb.y),ex=pa.x+(pt.x-pa.x)*pb,ey=pa.y+(pt.y-pa.y)*pb;""",
 """    // 侧枝线跟着秘术一起从主干往外长；秘术之间的前置线要两头都长出来才画
    const shA=gfMishuShown(g,A),shB=gfMishuShown(g,B),oaA=oaOf(A.r),oaB=oaOf(B.r);
    let pb=gfAppear(t,B);if(e.type==='branch')pb*=shB?1:gfOa(oaB,B);else if(e.type==='pre')pb*=Math.min(shA?1:gfOa(oaA,A),shB?1:gfOa(oaB,B));if(pb<=0)return;
    const sa=gfNodePos(A,oaA,shA),sb=gfNodePos(B,oaB,shB),pa=gfW2S(t,sa.x,sa.y),pt=gfW2S(t,sb.x,sb.y),ex=pa.x+(pt.x-pa.x)*pb,ey=pa.y+(pt.y-pa.y)*pb;"""),
("ctx.globalAlpha=treeA*(learned?0.95:0.4);",
 "ctx.globalAlpha=treeA*(learned?0.95:e.type==='branch'?0.5:0.4);"),
# 14) 星点：藏着的秘术按展开度长出来；主干加四道星芒、名字常显、收着时两侧点暗点提示
("""    const p=gfAppear(t,n);if(p<=0)return;
    const s=gfStar(n),pt=gfW2S(t,s.x,s.y),st=gfNodeStatusAny(g,n),hot=n===t.hover,sel=n.id===t.sel;""",
 """    const shown=gfMishuShown(g,n),oa=oaOf(n.r);let p=gfAppear(t,n);if(!shown)p*=gfOa(oa,n);if(p<=0)return;
    const s=gfNodePos(n,oa,shown),pt=gfW2S(t,s.x,s.y),st=gfNodeStatusAny(g,n),hot=n===t.hover,sel=n.id===t.sel;"""),
("""    if(n.kind==='gf'){ctx.strokeStyle=hexA(st.c,0.9);ctx.lineWidth=1;ctx.beginPath();ctx.arc(pt.x,pt.y,r+2.5,0,Math.PI*2);ctx.stroke()}""",
 """    if(n.kind==='gf'){
      ctx.strokeStyle=hexA(st.c,0.9);ctx.lineWidth=1;ctx.beginPath();ctx.arc(pt.x,pt.y,r+2.5,0,Math.PI*2);ctx.stroke();
      // 主干星：四道细星芒，看着是星不是球
      const gl=r*2.8;ctx.strokeStyle=hexA(st.c,0.55);ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(pt.x-gl,pt.y);ctx.lineTo(pt.x+gl,pt.y);ctx.moveTo(pt.x,pt.y-gl);ctx.lineTo(pt.x,pt.y+gl);ctx.stroke();
    }"""),
("""    if(n.kind==='gf'){ctx.textAlign='center';if(z>=1.25||sel||hot)ctx.fillText(gongfaName(n.id).split('·')[1],pt.x,pt.y+r+fs+1)}""",
 """    if(n.kind==='gf'){
      ctx.textAlign='center';ctx.globalAlpha=treeA*p*(sel||hot?1:0.85);ctx.fillText(gongfaName(n.id).split('·')[1],pt.x,pt.y+r+fs+1);ctx.globalAlpha=treeA*p;
      // 收着的那层：主干星两侧各点几粒暗点，提示这一层还藏着秘术
      const hidden={L:0,R:0};for(const m of L.nodes)if(m.kind==='ms'&&m.r===n.r&&!gfMishuShown(g,m))hidden[m.side]++;
      const fade=1-gfOa(oa,n);if(fade>0.02){ctx.fillStyle=attrOf(shownAttr).color;ctx.globalAlpha=treeA*p*0.5*fade;
        for(const sd of ['L','R']){const k=Math.min(3,hidden[sd]);for(let j=0;j<k;j++){ctx.beginPath();ctx.arc(pt.x+(sd==='L'?-1:1)*(r+5+j*3.5),pt.y+(j-1)*2.6,1.1*Math.max(0.7,z),0,Math.PI*2);ctx.fill()}}
        ctx.globalAlpha=treeA*p}
    }"""),
# 15) 文案
("'点节点推近 · F 回整树 · 滚轮缩放 · 拖动平移 · 双击/E 修炼 · ↑↓←→ 移动 · 1–6 换系 · G/ESC 关闭'",
 "'点主干展开秘术并推近 · F 收起回整树 · 滚轮缩放 · 拖动平移 · 双击/E 修炼 · ↑↓←→ 移动 · 1–6 换系 · G/ESC 关闭'"),
("'左侧点星换系 · 悬停预看 · F 拉回整树'",
 "'点星换系 · 悬停预看 · 点主干展开 · F 收起'"),
# 16) 节点卡：主干多一行展开提示
("""      ctx.fillText('参悟 '+st.prog+'/'+st.full,C.x,y);y+=8.5;
      if(st.why){""",
 """      ctx.fillText('参悟 '+st.prog+'/'+st.full,C.x,y);y+=8.5;
      if(n.kind==='gf'){const hidden=L.nodes.filter(m=>m.kind==='ms'&&m.r===n.r&&!gfMishuShown(g,m)).length;
        if(hidden>0){ctx.fillStyle='#8fb4ff';gfWrap(t.open===n.r?'再点一下或按 F：收起这一层':'这一层还有 '+hidden+' 门秘术没展开 · 点一下展开',C.w).slice(0,2).forEach(ln=>{ctx.fillText(ln,C.x,y);y+=8.5})}}
      if(st.why){"""),
# 21) edge 忽略空键名：合成 KeyboardEvent 的 code 为空会写进 keys['']，否则任何按键都触发 F
("  const edge=(a,b,flag)=>{const v=!!(keys[a]||keys[b]);",
 "  // 第二个键名留空时不能误读 keys['']（合成事件 code 为空会写进这个键）\n  const edge=(a,b,flag)=>{const v=!!(keys[a]||(b&&keys[b]));"),
# 22) 方向键不斜着跳到远处节点（在 gfTreeMove 的候选循环里）
("    if(along<=0)continue;",
 "    if(along<=0)continue;\n    if(Math.abs(vx*dy-vy*dx)>60)continue;"),
# 23) 展开中的秘术节点坐标要带半径 r，否则画星点时 s.r 为 undefined → createRadialGradient 收到 NaN（主循环吞掉异常，画面只剩「运行出错」）
("return{x:s.x*k,y:-n.r*GF_TREE.ROWH+(s.y+n.r*GF_TREE.ROWH)*k}}",
 "return{x:s.x*k,y:-n.r*GF_TREE.ROWH+(s.y+n.r*GF_TREE.ROWH)*k,r:s.r}}"),
# 24) 秘术名字不超出树视口：贴边时往里挪
("    else{ctx.textAlign=n.side==='L'?'right':'left';ctx.fillText(n.m.n,n.side==='L'?pt.x-r-3:pt.x+r+3,pt.y+fs*0.4)}",
 "    else{ctx.textAlign=n.side==='L'?'right':'left';const tw=ctx.measureText(n.m.n).width;let lx=n.side==='L'?pt.x-r-3:pt.x+r+3;if(n.side==='L'&&lx-tw<TV.x+2)lx=TV.x+2+tw;if(n.side==='R'&&lx+tw>TV.x+TV.w-2)lx=TV.x+TV.w-2-tw;ctx.fillText(n.m.n,lx,pt.y+fs*0.4)}"),
# 25) 点主干推近的倍数按这一层秘术的横向宽度自适应：最多 ZBRANCH，秘术更宽（一侧 3 个）时少推，保证名字不被裁掉
("function gfTreeFocus(t,n,dur){const s=gfStar(n),z=Math.max(gfTreeFitZoom(),n.kind==='gf'?GF_TREE.ZBRANCH:GF_TREE.ZFOCUS)",
 "function gfBranchZoom(t,r){const L=gfTreeBuild(t.attr);let mx=0;for(const n of L.nodes)if(n.kind==='ms'&&n.r===r)mx=Math.max(mx,Math.abs(gfStar(n).x));return Math.max(gfTreeFitZoom(),Math.min(GF_TREE.ZBRANCH,(GF_TREE.TV.w/2-4-34)/Math.max(1,mx+6)))}\nfunction gfTreeFocus(t,n,dur){const s=gfStar(n),z=Math.max(gfTreeFitZoom(),n.kind==='gf'?gfBranchZoom(t,n.r):GF_TREE.ZFOCUS)"),
]

for i, (old, new) in enumerate(EDITS, 1):
    c = s.count(old)
    if c != 1:
        print(f'[STOP] 第 {i} 处原文出现 {c} 次（应为 1）：{old[:70]!r}')
        sys.exit(2)
    s = s.replace(old, new, 1)

# 幂等保护：重跑时第 1 处会变成 0 次，上面已经拦下
out = s.encode('utf-8')
open(ROOT, 'wb').write(out)
print(f'[OK] {len(EDITS)} 处替换完成，{n0} → {len(s)} 字符（+{len(s)-n0}）')
