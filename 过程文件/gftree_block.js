// ===== 修炼树（Phase 2）：整棵树缩放视图——六属性功法主干 + 秘术侧枝 + 通用列，连线即前置 =====
// 世界坐标与屏幕无关：7 列 金·木·水·通用·火·土·邪，炼气在最下、渡劫在最上；视口 {cx,cy,zoom} 把世界映射到面板中段
// 节点状态：已修 / 可修炼 / 参悟中 / 未参悟 / 需X期 / 异系 / 缺前置；不能修的原因直接写在节点与底部卡上
const GF_TREE_COL=['jin','mu','shui','general','huo','tu','xie'];
const GF_TREE={W:64,H:20,MW:36,MH:14,SLOT:40,PITCH:234,COL0:150,ROW0:48,ROWH:36,WW:1674,WH:324};
let _gfTreeLayout=null;
function gfTreeLayout(){
  if(_gfTreeLayout)return _gfTreeLayout;
  const T=GF_TREE,colX=i=>T.COL0+i*T.PITCH,rowY=r=>T.ROW0+(7-r)*T.ROWH;
  const nodes=[],edges=[],byId={};
  for(let c=0;c<GF_TREE_COL.length;c++){
    const col=GF_TREE_COL[c],cx=colX(c);
    if(col!=='general'){
      for(let r=0;r<JINGJIE.length;r++){
        const id=r+'_'+col;
        const n={id,kind:'gf',col:c,r,side:'T',slot:0,cx,inner:T.W/2,ry:rowY(r),x:cx-T.W/2,y:rowY(r)-T.H/2,w:T.W,h:T.H};
        nodes.push(n);byId[id]=n;
        if(r<JINGJIE.length-1)edges.push({type:'trunk',a:(r+1)+'_'+col,b:id});
      }
    }
    // 秘术侧枝：同层最多 4 个，左右各 2 槽（上下错开）；有同列前置的尽量跟前置同侧，减少连线穿干
    const list=MISHU.filter(m=>(m.at||'general')===col);
    const sideOf={};let alt=0;
    for(let r=0;r<JINGJIE.length;r++){
      const layer=list.filter(m=>m.r===r).sort((a,b)=>MISHU_TIER_ORDER.indexOf(a.t)-MISHU_TIER_ORDER.indexOf(b.t)||(a.id<b.id?-1:1));
      const used={L:0,R:0};
      for(const m of layer){
        let side=(m.pre||[]).map(p=>sideOf[p]).find(s=>s&&used[s]<2);
        if(!side){side=alt%2?'R':'L';alt++}
        if(used[side]>=2)side=side==='L'?'R':'L';
        const slot=used[side]++;sideOf[m.id]=side;
        const inner=col==='general'?0:T.W/2;
        const bx=side==='L'?cx-inner-6-slot*T.SLOT-T.MW:cx+inner+6+slot*T.SLOT;
        const by=rowY(r)+(slot===0?-9:9)-T.MH/2;
        const n={id:m.id,kind:'ms',m,col:c,r,side,slot,cx,inner,ry:rowY(r),x:bx,y:by,w:T.MW,h:T.MH};
        nodes.push(n);byId[m.id]=n;
        for(const p of (m.pre||[]))edges.push({type:(MISHU_BY_ID[p]&&MISHU_BY_ID[p].at||'general')===col?'pre':'xpre',a:p,b:m.id});
      }
    }
  }
  _gfTreeLayout={nodes,edges,byId,colX,rowY};
  return _gfTreeLayout;
}
function gfTreeTV(){
  const px=18,py=10,pw=VW-36,ph=VH-20;
  return{x:px+8,y:py+60,w:pw-16,h:ph-66-60,mm:{x:px+10,y:py+34,w:pw-20,h:22}};
}
function gfTreeClampView(t){
  const T=GF_TREE,TV=gfTreeTV(),hw=TV.w/(2*t.zoom),hh=TV.h/(2*t.zoom);
  t.cx=hw*2>=T.WW?T.WW/2:clamp(t.cx,hw,T.WW-hw);
  t.cy=hh*2>=T.WH?T.WH/2:clamp(t.cy,hh,T.WH-hh);
}
// 以屏幕点 (mx,my) 为中心缩放；最小缩放 = 整树宽度刚好放进视口
function gfTreeZoom(t,mx,my,f){
  const TV=gfTreeTV(),ox=mx-(TV.x+TV.w/2),oy=my-(TV.y+TV.h/2);
  const wx=t.cx+ox/t.zoom,wy=t.cy+oy/t.zoom;
  t.zoom=clamp(t.zoom*f,TV.w/GF_TREE.WW,1.6);
  t.cx=wx-ox/t.zoom;t.cy=wy-oy/t.zoom;gfTreeClampView(t);
}
function gfTreeWheel(t,deltaY){gfTreeZoom(t,mouse.x,mouse.y,deltaY>0?1/1.15:1.15);beep(520,0.03,'triangle',0.02)}
function gfTreeHit(g,mx,my){
  const t=g.gfTree,TV=gfTreeTV(),L=gfTreeLayout();
  if(mx<TV.x||mx>TV.x+TV.w||my<TV.y||my>TV.y+TV.h)return null;
  const wx=t.cx+(mx-(TV.x+TV.w/2))/t.zoom,wy=t.cy+(my-(TV.y+TV.h/2))/t.zoom;
  for(const n of L.nodes)if(wx>=n.x&&wx<=n.x+n.w&&wy>=n.y&&wy<=n.y+n.h)return n;
  return null;
}
// 画布 mousedown：缩略条跳转 / 点选 / 同节点 320ms 内再点 = 修炼 / 空白处开始拖动平移（mouseup 结束）
function gfTreePress(g){
  const t=g.gfTree,TV=gfTreeTV(),mm=TV.mm;
  if(mouse.x>=mm.x&&mouse.x<=mm.x+mm.w&&mouse.y>=mm.y&&mouse.y<=mm.y+mm.h){
    t.cx=(mouse.x-mm.x)/mm.w*GF_TREE.WW;t.cy=(mouse.y-mm.y)/mm.h*GF_TREE.WH;gfTreeClampView(t);mouse.down=false;beep(520,0.04,'triangle',0.03);return;
  }
  const n=gfTreeHit(g,mouse.x,mouse.y),now=performance.now();
  if(n){
    mouse.down=false;
    if(t.sel===n.id&&now-(t.clickT||0)<320){t.clickT=0;gfTreeTrain(g,n);return}
    t.sel=n.id;t.clickT=now;t.drag=null;beep(500,0.04,'triangle',0.03);return;
  }
  t.drag={sx:mouse.x,sy:mouse.y,cx:t.cx,cy:t.cy,moved:false};t.clickT=0;
}
function gfTreeEnsureVisible(t,n){
  const TV=gfTreeTV(),sx=x=>(x-t.cx)*t.zoom+TV.x+TV.w/2,sy=y=>(y-t.cy)*t.zoom+TV.y+TV.h/2;
  const l=sx(n.x)-14,r=sx(n.x+n.w)+14,tp=sy(n.y)-10,bt=sy(n.y+n.h)+10;
  if(l<TV.x)t.cx-=(TV.x-l)/t.zoom;else if(r>TV.x+TV.w)t.cx+=(r-TV.x-TV.w)/t.zoom;
  if(tp<TV.y)t.cy-=(TV.y-tp)/t.zoom;else if(bt>TV.y+TV.h)t.cy+=(bt-TV.y-TV.h)/t.zoom;
  gfTreeClampView(t);
}
// 方向键：跳到该方向最近的节点（沿方向距离 + 3×垂直偏差，按世界坐标）
function gfTreeMove(g,dx,dy){
  const t=g.gfTree,L=gfTreeLayout(),cur=t.sel?L.byId[t.sel]:null;
  const ox=cur?cur.x+cur.w/2:t.cx,oy=cur?cur.y+cur.h/2:t.cy;
  let best=null,bc=1e9;
  for(const n of L.nodes){
    if(n===cur)continue;
    const vx=n.x+n.w/2-ox,vy=n.y+n.h/2-oy,along=vx*dx+vy*dy;
    if(along<=0)continue;
    const c=along+Math.abs(vx*dy-vy*dx)*3;
    if(c<bc){bc=c;best=n}
  }
  if(best){t.sel=best.id;gfTreeEnsureVisible(t,best);beep(520,0.04,'triangle',0.03)}
}
function openGfTree(g){
  const L=gfTreeLayout(),ak=runGongfaAttr(g)||'jin',c=Math.max(0,GF_TREE_COL.indexOf(ak)),r=clamp(g.realm||0,0,JINGJIE.length-1);
  g.gfTree={sel:r+'_'+ak,cx:L.colX(c),cy:L.rowY(r),zoom:1,msg:'',msgT:0,clickT:0,drag:null};
  gfTreeClampView(g.gfTree);
}
// 功法节点：境界不足 / 本局已定他系 / 参悟未满 都不可修，原因写进 why
function gfNodeStatus(g,fid){
  const ji=gongfaJingjie(fid),J=JINGJIE[ji],ak=gongfaAttr(fid);
  const prog=(meta.gongfaProgress||{})[fid]||0;
  const learned=!!(g.gongfaLearnedRun&&g.gongfaLearnedRun[fid]);
  const ever=!!(meta.gongfaLearned&&meta.gongfaLearned[fid]);
  const locked=runGongfaAttr(g);
  if(learned)return{s:'已修',c:'#7fe0b0',train:false,prog,full:J.full};
  if(prog>=J.full){
    if(ji>(g.realm||0))return{s:'需'+J.name,c:'#c07070',train:false,why:'境界不足，需 '+J.name+' 期',prog,full:J.full};
    if(locked&&locked!==ak)return{s:'异系',c:'#c07070',train:false,why:'本局已定'+(GONGFA_ATTR.find(a=>a.key===locked)||{name:'？'}).name+'道，不可兼修',prog,full:J.full};
    return{s:'可修炼',c:'#ffd76a',train:true,prog,full:J.full};
  }
  if(prog>0)return{s:'参悟中',c:'#8fb4ff',train:false,why:'先在 T 参悟面板答满 '+J.full+' 题，圆满后此处可直接修炼',prog,full:J.full};
  if(ever)return{s:'已修过',c:'#9ad0a0',train:false,why:'往局修成过，本局需重新修炼',prog,full:J.full};
  return{s:'未参悟',c:'#6a6478',train:false,why:'先在 T 参悟面板答满 '+J.full+' 题，圆满后此处可直接修炼',prog,full:J.full};
}
// 秘术节点：判定顺序与 T 面板一致——境界 → 同系功法（本源）→ 前置
function mishuNodeStatus(g,id){
  const m=MISHU_BY_ID[id];if(!m)return{s:'？',c:'#888888',train:false,prog:0,full:1};
  const full=mishuFull(m),prog=mishuProg(id);
  if(mishuLearned(id))return{s:'已修',c:'#7fe0b0',train:false,prog,full};
  if(prog<full)return{s:prog>0?'参悟中':'未参悟',c:prog>0?'#8fb4ff':'#6a6478',train:false,why:'先在 T 参悟面板答满 '+full+' 题，圆满后此处可直接修炼',prog,full};
  if(!mishuRealmOK(g,m))return{s:'需'+JINGJIE[m.r].name,c:'#c07070',train:false,why:'境界不足，需 '+JINGJIE[m.r].name+' 期',prog,full};
  if(!mishuAttrOK(m))return{s:'需'+mishuAttrName(id).replace('系','')+'功法',c:'#c07070',train:false,why:'需先修成'+mishuAttrName(id)+'功法',prog,full};
  if(!mishuPreOK(m))return{s:'缺前置',c:'#c07070',train:false,why:'前置未修：'+(m.pre||[]).filter(p=>!mishuLearned(p)).map(p=>mishuName(p)).join('、'),prog,full};
  return{s:'可修炼',c:'#ffd76a',train:true,prog,full};
}
// 修炼：先按节点状态拦下并给原因，再扣灵石；修成后关树，让介绍卡与 g.fx 跳字正常弹出
function gfTreeTrain(g,n){
  const t=g.gfTree;if(!n)return;
  const st=n.kind==='gf'?gfNodeStatus(g,n.id):mishuNodeStatus(g,n.id);
  const cost=n.kind==='gf'?trainCost(n.id):mishuLsCost(n.id);
  if(!st.train){t.msg=st.why||'本局已修炼';t.msgT=2.2;beep(160,0.1,'square',0.05);return}
  if((g.lingshi||0)<cost){t.msg='灵石不足，需 '+cost+'（现有 '+(g.lingshi||0)+'）';t.msgT=1.6;beep(160,0.1,'square',0.05);return}
  if(n.kind==='gf'){if(trainGongfa(g,n.id))g.gfTree=null}
  else if(trainMishu(g,n.id))g.gfTree=null;
}
function updateGfTree(g,dt){
  const t=g.gfTree;
  t.msgT=Math.max(0,(t.msgT||0)-dt);
  // 拖动平移：mousedown 在空白处记起点，这里跟随鼠标，mouseup（mouse.down=false）结束
  if(t.drag){
    if(mouse.down){
      const dx=mouse.x-t.drag.sx,dy=mouse.y-t.drag.sy;
      if(Math.abs(dx)+Math.abs(dy)>3)t.drag.moved=true;
      if(t.drag.moved){t.cx=t.drag.cx-dx/t.zoom;t.cy=t.drag.cy-dy/t.zoom;gfTreeClampView(t)}
    }else t.drag=null;
  }
  const edge=(a,b,flag)=>{const v=!!(keys[a]||keys[b]);if(v&&!g[flag]){g[flag]=true;keys[a]=false;keys[b]=false;return true}if(!v)g[flag]=false;return false};
  if(edge('arrowup','w','_gtU'))gfTreeMove(g,0,-1);
  if(edge('arrowdown','s','_gtD'))gfTreeMove(g,0,1);
  if(edge('arrowleft','a','_gtL'))gfTreeMove(g,-1,0);
  if(edge('arrowright','d','_gtR'))gfTreeMove(g,1,0);
  // 1–7：跳到对应主干并把该列居中（通用列没有功法主干，只移动视图）
  for(let i=0;i<7;i++){
    const k=String(i+1),flag='_gtN'+i;
    if(keys[k]&&!g[flag]){g[flag]=true;keys[k]=false;const L=gfTreeLayout(),r=clamp(g.realm||0,0,JINGJIE.length-1);if(GF_TREE_COL[i]!=='general')t.sel=r+'_'+GF_TREE_COL[i];t.cx=L.colX(i);gfTreeClampView(t);beep(540,0.05,'triangle',0.03)}
    if(!keys[k])g[flag]=false;
  }
  if(edge('f','','_gtF')){const L=gfTreeLayout(),cur=t.sel?L.byId[t.sel]:null;t.cx=L.colX(cur?cur.col:0);t.cy=L.rowY(clamp(g.realm||0,0,JINGJIE.length-1));gfTreeClampView(t);beep(540,0.05,'triangle',0.03)}
  if(edge('e','enter','_gtE'))gfTreeTrain(g,t.sel?gfTreeLayout().byId[t.sel]:null);
  if((keys['g']&&!g._gHeld)||keys['escape']){keys['g']=false;keys['escape']=false;g.gfTree=null;beep(400,0.06,'triangle',0.04);return}
  if(!keys['g'])g._gHeld=false;
}
function drawGfTree(g){
  const t=g.gfTree;if(!t)return;
  const T=GF_TREE,L=gfTreeLayout(),TV=gfTreeTV(),px=18,py=10,pw=VW-36,ph=VH-20;
  ctx.save();
  ctx.fillStyle='rgba(8,6,14,0.93)';ctx.fillRect(0,0,VW,VH);
  ctx.fillStyle='rgba(20,16,30,0.98)';roundRect(px,py,pw,ph,10);ctx.fill();
  ctx.strokeStyle='#c8a860';ctx.lineWidth=1.5;roundRect(px+0.75,py+0.75,pw-1.5,ph-1.5,10);ctx.stroke();ctx.lineWidth=1;
  // 标题行
  ctx.font=font(12,true);ctx.fillStyle='#ffe9a8';ctx.textAlign='left';ctx.fillText('修 炼 台',px+14,py+19);
  ctx.font=font(7);ctx.fillStyle='#9a8a70';ctx.fillText('滚轮缩放 · 拖动平移 · 点选 · 双击/E 修炼 · ↑↓←→ 移动 · 1–7 跳主干 · F 回当前境界 · G/ESC 关闭',px+84,py+19);
  ctx.textAlign='right';ctx.font=font(9,true);ctx.fillStyle='#ffe9a8';ctx.fillText('灵石 '+(g.lingshi||0),px+pw-52,py+19);
  ctx.font=font(7);ctx.fillStyle='#9a8a70';ctx.fillText('×'+t.zoom.toFixed(2),px+pw-12,py+19);ctx.textAlign='left';
  // 缩略条：7 列主干 + 当前视口框，点击直接跳转
  const mm=TV.mm,sx=mm.w/T.WW,sy=mm.h/T.WH;
  ctx.fillStyle='rgba(0,0,0,0.35)';roundRect(mm.x,mm.y,mm.w,mm.h,4);ctx.fill();
  ctx.strokeStyle='rgba(200,168,96,0.3)';roundRect(mm.x+0.5,mm.y+0.5,mm.w-1,mm.h-1,4);ctx.stroke();
  for(let c=0;c<7;c++){
    const col=GF_TREE_COL[c],x=mm.x+L.colX(c)*sx;
    ctx.strokeStyle=col==='general'?'rgba(200,192,168,0.5)':GONGFA_ATTR.find(a=>a.key===col).color;ctx.lineWidth=1.5;
    ctx.beginPath();ctx.moveTo(x,mm.y+3);ctx.lineTo(x,mm.y+mm.h-3);ctx.stroke();
  }
  ctx.lineWidth=1;
  const x0=Math.max(mm.x,mm.x+(t.cx-TV.w/(2*t.zoom))*sx),y0=Math.max(mm.y,mm.y+(t.cy-TV.h/(2*t.zoom))*sy);
  const x1=Math.min(mm.x+mm.w,mm.x+(t.cx+TV.w/(2*t.zoom))*sx),y1=Math.min(mm.y+mm.h,mm.y+(t.cy+TV.h/(2*t.zoom))*sy);
  ctx.strokeStyle='#ffe9a8';ctx.strokeRect(x0+0.5,y0+0.5,Math.max(2,x1-x0-1),Math.max(2,y1-y0-1));
  // ---- 世界（裁剪到视口后按 zoom/平移绘制）----
  ctx.save();ctx.beginPath();ctx.rect(TV.x,TV.y,TV.w,TV.h);ctx.clip();
  ctx.fillStyle='#12101c';ctx.fillRect(TV.x,TV.y,TV.w,TV.h);
  ctx.translate(TV.x+TV.w/2,TV.y+TV.h/2);ctx.scale(t.zoom,t.zoom);ctx.translate(-t.cx,-t.cy);
  const cr=clamp(g.realm||0,0,JINGJIE.length-1),ry=L.rowY(cr);
  ctx.fillStyle='rgba(255,233,168,0.06)';ctx.fillRect(0,ry-18,T.WW,T.ROWH);
  ctx.font=font(7,true);ctx.textAlign='right';
  for(let r=0;r<JINGJIE.length;r++){ctx.fillStyle=r===cr?'#ffe9a8':'#8a7d5e';ctx.fillText(JINGJIE[r].name,30,L.rowY(r)+2.5)}
  ctx.textAlign='center';
  for(let c=0;c<7;c++){const col=GF_TREE_COL[c];ctx.font=font(8,true);ctx.fillStyle=col==='general'?'#c8c0a8':GONGFA_ATTR.find(a=>a.key===col).color;ctx.fillText(col==='general'?'通用':GONGFA_ATTR.find(a=>a.key===col).name+'系',L.colX(c),16)}
  // 通用列的虚线脊
  const gx=L.colX(GF_TREE_COL.indexOf('general'));
  ctx.strokeStyle='rgba(200,192,168,0.3)';ctx.setLineDash([3,3]);ctx.beginPath();ctx.moveTo(gx,L.rowY(0)+16);ctx.lineTo(gx,L.rowY(JINGJIE.length-1)-16);ctx.stroke();ctx.setLineDash([]);
  // 连线：先画线再画节点，节点盖住穿过的线
  for(const e of L.edges){
    const A=L.byId[e.a],B=L.byId[e.b];if(!A||!B)continue;
    let color,alpha,w=1,dash=null;
    if(e.type==='trunk'){color=GONGFA_ATTR.find(a=>a.key===GF_TREE_COL[A.col]).color;alpha=(g.gongfaLearnedRun&&g.gongfaLearnedRun[e.a]&&g.gongfaLearnedRun[e.b])?0.9:0.35;if(alpha>0.5)w=2}
    else if(e.type==='pre'){color=mishuTier(e.b).color;alpha=(mishuLearned(e.a)&&mishuLearned(e.b))?0.95:0.5}
    else{color='#9a8a70';alpha=0.45;dash=[3,3]}
    ctx.strokeStyle=color;ctx.globalAlpha=alpha;ctx.lineWidth=w;ctx.setLineDash(dash||[]);
    ctx.beginPath();ctx.moveTo(A.x+A.w/2,A.y);ctx.lineTo(B.x+B.w/2,B.y+B.h);ctx.stroke();
  }
  ctx.setLineDash([]);ctx.globalAlpha=1;ctx.lineWidth=1;
  // 侧枝与主干/脊之间的短接线
  for(const n of L.nodes){
    if(n.kind!=='ms')continue;
    ctx.strokeStyle=mishuTier(n.id).color;ctx.globalAlpha=0.45;
    ctx.beginPath();ctx.moveTo(n.side==='L'?n.x+n.w:n.x,n.y+n.h/2);ctx.lineTo(n.cx+(n.side==='L'?-n.inner:n.inner),n.ry);ctx.stroke();
  }
  ctx.globalAlpha=1;
  // 节点
  for(const n of L.nodes){
    const sel=t.sel===n.id,st=n.kind==='gf'?gfNodeStatus(g,n.id):mishuNodeStatus(g,n.id);
    ctx.fillStyle=st.s==='可修炼'?'rgba(92,72,30,0.95)':st.s==='已修'?'rgba(40,72,52,0.95)':'rgba(30,27,42,0.88)';
    roundRect(n.x,n.y,n.w,n.h,3);ctx.fill();
    ctx.strokeStyle=sel?'#ffe9a8':(n.kind==='gf'?GONGFA_ATTR.find(a=>a.key===GF_TREE_COL[n.col]).color:mishuTier(n.id).color);
    ctx.lineWidth=sel?1.6:0.8;roundRect(n.x+0.4,n.y+0.4,n.w-0.8,n.h-0.8,3);ctx.stroke();
    if(n.kind==='gf'){
      const col=GF_TREE_COL[n.col];
      ctx.font=font(8,true);ctx.fillStyle=st.c;ctx.textAlign='left';ctx.fillText(GONGFA_ATTR.find(a=>a.key===col).name+GONGFA_SUFFIX[col],n.x+4,n.y+9);
      ctx.font=font(6);ctx.textAlign='right';ctx.fillText(st.s,n.x+n.w-3,n.y+9);ctx.textAlign='left';
    }else{
      ctx.font=font(6,true);ctx.fillStyle=st.c;ctx.textAlign='center';ctx.fillText(n.m.n,n.x+n.w/2,n.y+9);ctx.textAlign='left';
    }
    if(st.full&&st.prog>0&&st.s!=='已修'){ctx.fillStyle=st.c;ctx.globalAlpha=0.7;ctx.fillRect(n.x+2,n.y+n.h-2.5,(n.w-4)*Math.min(1,st.prog/st.full),1.5);ctx.globalAlpha=1}
  }
  ctx.restore();
  // ---- 底部节点卡（固定坐标，缩小后信息不丢）----
  const n=t.sel?L.byId[t.sel]:null,fy=py+ph-62;
  ctx.strokeStyle='rgba(200,168,96,0.3)';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(px+16,fy);ctx.lineTo(px+pw-16,fy);ctx.stroke();
  if(n){
    const st=n.kind==='gf'?gfNodeStatus(g,n.id):mishuNodeStatus(g,n.id);
    const name=n.kind==='gf'?'《'+gongfaName(n.id)+'》':'《'+n.m.n+'》·'+mishuTier(n.id).name+'阶';
    const sub=n.kind==='gf'?GONGFA_ATTR.find(a=>a.key===gongfaAttr(n.id)).desc+'（本局生效，修成不占背包）':mishuTypeName(n.id)+' · '+mishuAttrName(n.id)+' · '+n.m.d+'（修成永久，跨局带入）';
    const cost=n.kind==='gf'?trainCost(n.id):mishuLsCost(n.id),enough=(g.lingshi||0)>=cost;
    ctx.font=font(10,true);ctx.fillStyle='#e8e0c8';ctx.textAlign='left';ctx.fillText(name,px+20,fy+16);
    ctx.textAlign='right';ctx.font=font(9,true);ctx.fillStyle=st.train?(enough?'#ffd76a':'#c07070'):'#8a7d5e';
    ctx.fillText(st.train?(enough?'E / 双击 修炼':'灵石不足'):'— 不可修炼 —',px+pw-20,fy+16);ctx.textAlign='left';
    ctx.font=font(8);ctx.fillStyle='#c8c0a8';ctx.fillText(sub,px+20,fy+30);
    const l3='参悟 '+st.prog+'/'+st.full+' · 修炼灵石 ';
    ctx.fillStyle='#c8c0a8';ctx.fillText(l3,px+20,fy+44);
    let xx=px+20+ctx.measureText(l3).width;
    ctx.fillStyle=enough?'#ffd76a':'#ff8888';ctx.fillText(String(cost),xx,fy+44);xx+=ctx.measureText(String(cost)).width;
    ctx.fillStyle=st.c;ctx.fillText(' · '+st.s,xx,fy+44);xx+=ctx.measureText(' · '+st.s).width;
    if(st.why){ctx.fillStyle='#c07070';ctx.fillText(' · '+st.why,xx,fy+44)}
  }else{
    ctx.font=font(8);ctx.fillStyle='#8a7d5e';ctx.textAlign='left';ctx.fillText('点一个节点查看详情；滚轮缩放，拖动平移',px+20,fy+16);
  }
  if((t.msgT||0)>0){ctx.textAlign='center';ctx.fillStyle='#ffd76a';ctx.font=font(9,true);ctx.fillText(t.msg,VW/2,fy+58);ctx.textAlign='left'}
  ctx.restore();
}
