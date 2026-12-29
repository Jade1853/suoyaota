// ===== 修炼树（Phase 3 · 圆球版）：六个属性球围成一圈，点哪个就转到顶上并长出一棵树；悬停可预看 =====
// 每棵树 = 该系功法主干（炼气在下、渡劫在上）+ 该系秘术与通用秘术侧枝；连线即前置；节点状态判定与 Phase 2 相同
// 世界坐标：树根在 (0,0)，向上为负 y；屏幕位置 = 树根锚点 + 平移 + 世界×缩放
const GF_TREE_ATTR=['jin','mu','shui','huo','tu','xie'];
const GF_TREE={W:58,H:16,MW:32,MH:12,SLOT:34,ROWH:26,HALF:112,HEIGHT:206,RING:{x:VW/2,y:264,R:30,BR:13},OY:205,TV:{x:26,y:38,w:516,h:176},CARD:{x:378,y:48,w:160}};
const _gfTreeCache={};
function gfTreeBuild(attr){
  if(_gfTreeCache[attr])return _gfTreeCache[attr];
  const T=GF_TREE,nodes=[],edges=[],byId={};
  for(let r=0;r<JINGJIE.length;r++){
    const id=r+'_'+attr,wy=-r*T.ROWH;
    const n={id,kind:'gf',attr,r,side:'T',slot:0,x:-T.W/2,y:wy-T.H/2,w:T.W,h:T.H,cx:0,cy:wy};
    nodes.push(n);byId[id]=n;
    if(r<JINGJIE.length-1)edges.push({type:'trunk',a:(r+1)+'_'+attr,b:id});
  }
  // 秘术侧枝：该系秘术 + 通用秘术一起挂；同层左右各最多 2 个槽，有同树前置的跟前置同侧
  const list=MISHU.filter(m=>{const at=m.at||'general';return at===attr||at==='general'});
  const sideOf={};let alt=0;
  for(let r=0;r<JINGJIE.length;r++){
    const layer=list.filter(m=>m.r===r).sort((a,b)=>MISHU_TIER_ORDER.indexOf(a.t)-MISHU_TIER_ORDER.indexOf(b.t)||(a.id<b.id?-1:1));
    const used={L:0,R:0};
    for(const m of layer){
      let side=(m.pre||[]).map(p=>sideOf[p]).find(s=>s&&used[s]<2);
      if(!side){side=alt%2?'R':'L';alt++}
      if(used[side]>=2)side=side==='L'?'R':'L';
      const slot=used[side]++;sideOf[m.id]=side;
      const wy=-r*T.ROWH+(slot===0?-7:7);
      const bx=side==='L'?-(T.W/2+6+slot*T.SLOT+T.MW):T.W/2+6+slot*T.SLOT;
      const n={id:m.id,kind:'ms',m,r,side,slot,x:bx,y:wy-T.MH/2,w:T.MW,h:T.MH,cx:bx+T.MW/2,cy:wy};
      nodes.push(n);byId[m.id]=n;
      for(const p of (m.pre||[]))if(byId[p])edges.push({type:'pre',a:p,b:m.id});
    }
  }
  return _gfTreeCache[attr]={attr,nodes,edges,byId};
}
function gfTreeFitZoom(){return Math.min(1,(GF_TREE.TV.h-14)/GF_TREE.HEIGHT,(GF_TREE.TV.w-40)/(GF_TREE.HALF*2))}
function gfW2S(t,wx,wy){return{x:GF_TREE.RING.x+t.panx+wx*t.zoom,y:GF_TREE.OY+t.pany+wy*t.zoom}}
function gfS2W(t,sx,sy){return{x:(sx-GF_TREE.RING.x-t.panx)/t.zoom,y:(sy-GF_TREE.OY-t.pany)/t.zoom}}
function gfTreeClampView(t){
  const TV=GF_TREE.TV,z=t.zoom,ox=GF_TREE.RING.x,oy=GF_TREE.OY,hw=GF_TREE.HALF*z,hh=GF_TREE.HEIGHT*z;
  t.panx=clamp(t.panx,TV.x+40-ox-hw,TV.x+TV.w-40-ox+hw);
  t.pany=clamp(t.pany,TV.y-30-oy+hh,TV.y+TV.h-12-oy-10*z);
}
function gfTreeFit(t){const TV=GF_TREE.TV;t.zoom=gfTreeFitZoom();t.panx=0;t.pany=TV.y+TV.h-10-GF_TREE.OY-8*t.zoom;gfTreeClampView(t)}
// 以屏幕点 (mx,my) 为中心缩放；最小 = 整树刚好放进视口
function gfTreeZoom(t,mx,my,f){
  const w=gfS2W(t,mx,my);t.zoom=clamp(t.zoom*f,gfTreeFitZoom(),2);
  t.panx=mx-GF_TREE.RING.x-w.x*t.zoom;t.pany=my-GF_TREE.OY-w.y*t.zoom;gfTreeClampView(t);
}
function gfTreeWheel(t,deltaY){gfTreeZoom(t,mouse.x,mouse.y,deltaY>0?1/1.15:1.15);beep(520,0.03,'triangle',0.02)}
// 转盘上第 i 个球的屏幕位置（带轻微浮动）
function gfBallPos(t,i){const R=GF_TREE.RING,a=(-90+(i-t.rot)*60)*Math.PI/180;return{x:R.x+Math.cos(a)*R.R,y:R.y+Math.sin(a)*R.R+Math.sin(t.time*2+i)*1.2}}
function gfBallAt(t,mx,my){for(let i=0;i<6;i++){const p=gfBallPos(t,i),dx=mx-p.x,dy=my-p.y;if(dx*dx+dy*dy<=(GF_TREE.RING.BR+3)*(GF_TREE.RING.BR+3))return i}return -1}
function gfTreeHit(g,mx,my){
  const t=g.gfTree,TV=GF_TREE.TV;
  if(mx<TV.x||mx>TV.x+TV.w||my<TV.y||my>TV.y+TV.h)return null;
  const L=gfTreeBuild(t.attr);
  for(const n of L.nodes){
    const a=gfW2S(t,n.x,n.y),b=gfW2S(t,n.x+n.w,n.y+n.h);
    if(mx>=a.x&&mx<=b.x&&my>=a.y&&my<=b.y)return n;
  }
  return null;
}
// 画布 mousedown：点球 = 选定该系并长树 / 点节点 = 选中，同节点 320ms 内再点 = 修炼 / 空白处开始拖动平移
function gfTreePress(g){
  const t=g.gfTree,now=performance.now();
  // 预看中且鼠标没动过：点下去就是选定预看的那颗球（转盘可能已经把它转到别处了）
  const still=Math.abs(mouse.x-t.hx)+Math.abs(mouse.y-t.hy)<=3;
  const bi=(t.preview>=0&&still)?t.preview:gfBallAt(t,mouse.x,mouse.y);
  if(bi>=0){mouse.down=false;gfTreeCommit(g,bi);return}
  if(t.preview>=0){mouse.down=false;return}
  const n=gfTreeHit(g,mouse.x,mouse.y);
  if(n){
    mouse.down=false;
    if(t.sel===n.id&&now-(t.clickT||0)<320){t.clickT=0;gfTreeTrain(g,n);return}
    t.sel=n.id;t.clickT=now;t.drag=null;beep(500,0.04,'triangle',0.03);return;
  }
  t.drag={sx:mouse.x,sy:mouse.y,panx:t.panx,pany:t.pany,moved:false};t.clickT=0;
}
function gfTreeCommit(g,i){
  const t=g.gfTree,a=GF_TREE_ATTR[i],r=clamp(g.realm||0,0,JINGJIE.length-1);
  t.growFast=t.attr===a;t.attr=a;t.preview=-1;t.hoverT=0;t.sel=r+'_'+a;t.growT=0;t.clickT=0;t.msg='';t.msgT=0;gfTreeFit(t);
  // 换系后鼠标往往还停在刚才那颗球的位置，转盘一转球就从它底下滑过——把悬停「解除待命」：鼠标得先动一下才重新识别悬停，否则会一颗接一颗地误触发预看
  t.bi=-1;t.hx=mouse.x;t.hy=mouse.y;
  beep(620,0.05,'triangle',0.03);
}
function gfTreeEnsureVisible(t,n){
  const TV=GF_TREE.TV,a=gfW2S(t,n.x,n.y),b=gfW2S(t,n.x+n.w,n.y+n.h);
  if(a.x-14<TV.x)t.panx+=TV.x-(a.x-14);else if(b.x+14>TV.x+TV.w)t.panx-=b.x+14-TV.x-TV.w;
  if(a.y-10<TV.y)t.pany+=TV.y-(a.y-10);else if(b.y+10>TV.y+TV.h)t.pany-=b.y+10-TV.y-TV.h;
  gfTreeClampView(t);
}
// 方向键：跳到该方向最近的节点（按屏幕坐标）
function gfTreeMove(g,dx,dy){
  const t=g.gfTree,L=gfTreeBuild(t.attr),cur=t.sel?L.byId[t.sel]:null;
  const o=cur?gfW2S(t,cur.cx,cur.cy):{x:GF_TREE.RING.x+t.panx,y:GF_TREE.OY+t.pany};
  let best=null,bc=1e9;
  for(const n of L.nodes){
    if(n===cur)continue;
    const p=gfW2S(t,n.cx,n.cy),vx=p.x-o.x,vy=p.y-o.y,along=vx*dx+vy*dy;
    if(along<=0)continue;
    const c=along+Math.abs(vx*dy-vy*dx)*3;
    if(c<bc){bc=c;best=n}
  }
  if(best){t.sel=best.id;gfTreeEnsureVisible(t,best);beep(520,0.04,'triangle',0.03)}
}
function openGfTree(g){
  const ak=runGongfaAttr(g)||'jin',r=clamp(g.realm||0,0,JINGJIE.length-1);
  const t=g.gfTree={attr:ak,preview:-1,rot:Math.max(0,GF_TREE_ATTR.indexOf(ak)),rotV:0,sel:r+'_'+ak,panx:0,pany:0,zoom:1,msg:'',msgT:0,clickT:0,drag:null,growT:-0.35,growFast:false,openT:0,time:0,hoverT:0,bi:-1,hx:-999,hy:-999};
  gfTreeFit(t);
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
// 节点出现进度（长树动画）：按层依次弹出，秘术比同层主干晚一点；预看/回切时快速重长
function gfAppear(t,n){
  const k=t.growFast?0.35:1,delay=(n.r*0.085+(n.kind==='ms'?0.1+n.slot*0.04:0))*k;
  return clamp((t.growT-delay)/0.3,0,1);
}
function updateGfTree(g,dt){
  const t=g.gfTree;
  t.time+=dt;t.openT+=dt;t.growT+=dt;t.msgT=Math.max(0,(t.msgT||0)-dt);
  // 拖动平移：mousedown 在空白处记起点，这里跟随鼠标，mouseup（mouse.down=false）结束
  if(t.drag){
    if(mouse.down){
      const dx=mouse.x-t.drag.sx,dy=mouse.y-t.drag.sy;
      if(Math.abs(dx)+Math.abs(dy)>3)t.drag.moved=true;
      if(t.drag.moved){t.panx=t.drag.panx+dx;t.pany=t.drag.pany+dy;gfTreeClampView(t)}
    }else t.drag=null;
  }
  // 转盘：弹性转到目标球（预看的球优先，否则已选的球）
  const ci=Math.max(0,GF_TREE_ATTR.indexOf(t.attr)),target=t.preview>=0?t.preview:ci;
  let d=((target-t.rot)%6+6)%6;if(d>3)d-=6;
  t.rotV=(t.rotV||0)+(d*70-t.rotV*9)*dt;t.rot+=t.rotV*dt;
  // 悬停预看：停在同一颗非本局球上 0.14s，临时长出那棵树（半透明）；移开就切回本局树。
  // 球是「认鼠标有没有动」而不是每帧重算鼠标下是哪颗球——否则转盘转过去时球从静止的鼠标底下滑过，会一颗接一颗地误触发预看。
  if(Math.abs(mouse.x-t.hx)+Math.abs(mouse.y-t.hy)>3){t.hx=mouse.x;t.hy=mouse.y;t.bi=gfBallAt(t,mouse.x,mouse.y)}
  if(Math.abs(d)<0.12&&!t.drag){
    const bi=t.bi;
    if(bi>=0&&bi!==ci){
      t.hoverT+=dt;
      if(t.hoverT>0.14&&t.preview!==bi){t.preview=bi;t.growT=0;t.growFast=true;t.hoverT=0;beep(700,0.04,'triangle',0.02)}
    }else{
      t.hoverT=0;
      if(t.preview>=0){t.preview=-1;t.growT=0;t.growFast=true}
    }
  }
  const edge=(a,b,flag)=>{const v=!!(keys[a]||keys[b]);if(v&&!g[flag]){g[flag]=true;keys[a]=false;keys[b]=false;return true}if(!v)g[flag]=false;return false};
  if(edge('arrowup','w','_gtU'))gfTreeMove(g,0,-1);
  if(edge('arrowdown','s','_gtD'))gfTreeMove(g,0,1);
  if(edge('arrowleft','a','_gtL'))gfTreeMove(g,-1,0);
  if(edge('arrowright','d','_gtR'))gfTreeMove(g,1,0);
  // 1–6：换到对应属性的树
  for(let i=0;i<6;i++){
    const k=String(i+1),flag='_gtN'+i;
    if(keys[k]&&!g[flag]){g[flag]=true;keys[k]=false;gfTreeCommit(g,i)}
    if(!keys[k])g[flag]=false;
  }
  if(edge('f','','_gtF')){const r=clamp(g.realm||0,0,JINGJIE.length-1);t.sel=r+'_'+t.attr;gfTreeFit(t);beep(540,0.05,'triangle',0.03)}
  if(edge('e','enter','_gtE'))gfTreeTrain(g,t.sel?gfTreeBuild(t.attr).byId[t.sel]:null);
  if((keys['g']&&!g._gHeld)||keys['escape']){keys['g']=false;keys['escape']=false;g.gfTree=null;beep(400,0.06,'triangle',0.04);return}
  if(!keys['g'])g._gHeld=false;
}
function gfDark(hex){const n=parseInt(hex.slice(1),16),r=(n>>16)&255,gg=(n>>8)&255,b=n&255;return'rgb('+Math.round(r*0.4)+','+Math.round(gg*0.4)+','+Math.round(b*0.4)+')'}
function gfWrap(text,maxw){const out=[];let line='';for(const ch of text){if(ctx.measureText(line+ch).width>maxw&&line){out.push(line);line=ch}else line+=ch}if(line)out.push(line);return out}
function drawGfTree(g){
  const t=g.gfTree;if(!t)return;
  const T=GF_TREE,TV=T.TV,px=18,py=10,pw=VW-36,ph=VH-20;
  const preview=t.preview>=0,shownAttr=preview?GF_TREE_ATTR[t.preview]:t.attr,L=gfTreeBuild(shownAttr);
  const attrOf=a=>GONGFA_ATTR.find(x=>x.key===a)||{name:'?',color:'#888888',desc:''};
  // 「本局」金环跟本局真正定下的那一系（runGongfaAttr），不是当前查看的树
  const ci=Math.max(0,GF_TREE_ATTR.indexOf(runGongfaAttr(g)||t.attr));
  ctx.save();
  ctx.fillStyle='rgba(8,6,14,0.93)';ctx.fillRect(0,0,VW,VH);
  ctx.fillStyle='rgba(20,16,30,0.98)';roundRect(px,py,pw,ph,10);ctx.fill();
  ctx.strokeStyle='#c8a860';ctx.lineWidth=1.5;roundRect(px+0.75,py+0.75,pw-1.5,ph-1.5,10);ctx.stroke();ctx.lineWidth=1;
  // 标题行
  ctx.font=font(12,true);ctx.fillStyle='#ffe9a8';ctx.textAlign='left';ctx.fillText('修 炼 台',px+14,py+19);
  ctx.font=font(7);ctx.fillStyle='#9a8a70';ctx.fillText('点球换系 · 悬停预看 · 滚轮缩放 · 拖动平移 · 点选 · 双击/E 修炼 · ↑↓←→ 移动 · 1–6 换系 · F 复位 · G/ESC 关闭',px+84,py+19);
  ctx.textAlign='right';ctx.font=font(9,true);ctx.fillStyle='#ffe9a8';ctx.fillText('灵石 '+(g.lingshi||0),px+pw-52,py+19);
  ctx.font=font(7);ctx.fillStyle='#9a8a70';ctx.fillText('×'+t.zoom.toFixed(2),px+pw-12,py+19);ctx.textAlign='left';
  // ---- 树（裁剪到视口，按缩放/平移绘制；预看时半透明）----
  ctx.save();ctx.beginPath();ctx.rect(TV.x,TV.y,TV.w,TV.h);ctx.clip();
  ctx.fillStyle='#12101c';ctx.fillRect(TV.x,TV.y,TV.w,TV.h);
  ctx.globalAlpha=preview?0.55:1;
  const cr=clamp(g.realm||0,0,JINGJIE.length-1),A=attrOf(shownAttr),GC='#c8c0a8';
  // 当前境界行高亮 + 左侧境界名
  const r0=gfW2S(t,-T.HALF,-cr*T.ROWH+10),r1=gfW2S(t,T.HALF,-cr*T.ROWH-10);
  ctx.fillStyle='rgba(255,233,168,0.07)';ctx.fillRect(r0.x,r1.y,r1.x-r0.x,r0.y-r1.y);
  ctx.font=font(7,true);ctx.textAlign='right';
  for(let r=0;r<JINGJIE.length;r++){const p=gfW2S(t,-T.HALF+6,-r*T.ROWH);ctx.fillStyle=r===cr?'#ffe9a8':'#8a7d5e';ctx.fillText(JINGJIE[r].name,p.x,p.y+2.5)}
  const top=gfW2S(t,0,-(JINGJIE.length-1)*T.ROWH-16);ctx.textAlign='center';ctx.font=font(8,true);ctx.fillStyle=A.color;ctx.fillText(A.name+'道',top.x,top.y);ctx.textAlign='left';
  // 连线：父节点顶部 → 子节点底部，按子节点出现进度逐段画出
  for(const e of L.edges){
    const Pa=L.byId[e.a],Ch=L.byId[e.b];if(!Pa||!Ch)continue;
    const pc=gfAppear(t,Ch);if(pc<=0)continue;
    const a=gfW2S(t,Pa.cx,Pa.y),b=gfW2S(t,Ch.cx,Ch.y+Ch.h);
    let color,alpha,w=1;
    if(e.type==='trunk'){color=A.color;alpha=(g.gongfaLearnedRun&&g.gongfaLearnedRun[e.a]&&g.gongfaLearnedRun[e.b])?0.95:0.4;if(alpha>0.5)w=2}
    else{color=(MISHU_BY_ID[e.b].at&&MISHU_BY_ID[e.b].at!=='general')?GC:mishuTier(e.b).color;alpha=(mishuLearned(e.a)&&mishuLearned(e.b))?0.95:0.5}
    ctx.strokeStyle=color;ctx.globalAlpha=(preview?0.55:1)*alpha;ctx.lineWidth=w;
    ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(a.x+(b.x-a.x)*pc,a.y+(b.y-a.y)*pc);ctx.stroke();
  }
  // 侧枝到主干的短接线（通用秘术用灰色，同系秘术用品阶色）
  for(const n of L.nodes){
    if(n.kind!=='ms')continue;
    const p=gfAppear(t,n);if(p<=0)continue;
    const a=gfW2S(t,n.side==='L'?n.x+n.w:n.x,n.cy),b=gfW2S(t,0,n.r*-T.ROWH);
    ctx.strokeStyle=(n.m.at&&n.m.at!=='general')?mishuTier(n.id).color:GC;ctx.globalAlpha=(preview?0.55:1)*0.45;
    ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(a.x+(b.x-a.x)*p,a.y+(b.y-a.y)*p);ctx.stroke();
  }
  // 节点：弹出动画（缩放 + 渐显），可修炼的轻微呼吸
  for(const n of L.nodes){
    const p=gfAppear(t,n);if(p<=0)continue;
    const c=gfW2S(t,n.cx,n.cy),st=n.kind==='gf'?gfNodeStatus(g,n.id):mishuNodeStatus(g,n.id),sel=!preview&&t.sel===n.id;
    const pop=0.6+0.4*p,breath=st.train?1+Math.sin(t.time*4)*0.04:1;
    ctx.save();ctx.translate(c.x,c.y);ctx.scale(pop*breath,pop*breath);ctx.globalAlpha=(preview?0.55:1)*p;
    ctx.fillStyle=st.s==='可修炼'?'rgba(92,72,30,0.95)':st.s==='已修'?'rgba(40,72,52,0.95)':'rgba(30,27,42,0.9)';
    roundRect(-n.w/2,-n.h/2,n.w,n.h,3);ctx.fill();
    ctx.strokeStyle=sel?'#ffe9a8':(n.kind==='gf'?A.color:((n.m.at&&n.m.at!=='general')?mishuTier(n.id).color:GC));
    ctx.lineWidth=sel?1.6:0.8;roundRect(-n.w/2+0.4,-n.h/2+0.4,n.w-0.8,n.h-0.8,3);ctx.stroke();
    if(n.kind==='gf'){
      ctx.font=font(8,true);ctx.fillStyle=st.c;ctx.textAlign='left';ctx.fillText(A.name+GONGFA_SUFFIX[shownAttr],-n.w/2+4,-n.h/2+11.5);
      ctx.font=font(6);ctx.textAlign='right';ctx.fillText(st.s,n.w/2-3,-n.h/2+11);ctx.textAlign='left';
    }else{
      ctx.font=font(6,true);ctx.fillStyle=st.c;ctx.textAlign='center';ctx.fillText(n.m.n,0,2);ctx.textAlign='left';
    }
    if(st.full&&st.prog>0&&st.s!=='已修'){ctx.fillStyle=st.c;ctx.globalAlpha*=0.7;ctx.fillRect(-n.w/2+2,n.h/2-2.5,(n.w-4)*Math.min(1,st.prog/st.full),1.5)}
    ctx.restore();
  }
  ctx.restore();
  // ---- 转盘：虚线轨道慢慢转，六颗属性球浮动；本局那颗带金环 ----
  const R=T.RING;
  ctx.strokeStyle='rgba(200,168,96,0.22)';ctx.setLineDash([2,5]);ctx.lineDashOffset=-t.time*8;ctx.beginPath();ctx.arc(R.x,R.y,R.R,0,Math.PI*2);ctx.stroke();ctx.setLineDash([]);
  for(let i=0;i<6;i++){
    const p=gfBallPos(t,i),at=attrOf(GF_TREE_ATTR[i]),committed=i===ci,hot=i===t.preview;
    const sc=Math.min(1,Math.max(0,t.openT*3-i*0.1))*(committed?1.22:1)*(hot?1.15:1),br=R.BR*sc;
    if(br<=0)continue;
    const grd=ctx.createRadialGradient(p.x-br*0.35,p.y-br*0.4,br*0.1,p.x,p.y,br);
    grd.addColorStop(0,'#ffffff');grd.addColorStop(0.3,at.color);grd.addColorStop(1,gfDark(at.color));
    ctx.globalAlpha=committed||hot?1:0.78;
    ctx.fillStyle=grd;ctx.beginPath();ctx.arc(p.x,p.y,br,0,Math.PI*2);ctx.fill();
    ctx.globalAlpha=1;
    if(committed){ctx.strokeStyle='#ffe9a8';ctx.lineWidth=1.5;ctx.beginPath();ctx.arc(p.x,p.y,br+3,0,Math.PI*2);ctx.stroke();ctx.lineWidth=1}
    else if(hot){ctx.strokeStyle='rgba(255,255,255,0.8)';ctx.lineWidth=1;ctx.beginPath();ctx.arc(p.x,p.y,br+2,0,Math.PI*2);ctx.stroke()}
    ctx.font=font(11,true);ctx.fillStyle='#0b0812';ctx.textAlign='center';ctx.fillText(at.name.slice(0,1),p.x,p.y+4);ctx.textAlign='left';
    if(committed){ctx.font=font(6,true);ctx.fillStyle='#ffe9a8';ctx.fillText('本局',p.x+br+5,p.y+3)}
  }
  // ---- 右侧节点卡（预看时显示预看提示）----
  const C=T.CARD,cardTop=C.y;
  ctx.fillStyle='rgba(0,0,0,0.35)';roundRect(C.x-6,cardTop-12,C.w+12,preview?52:92,6);ctx.fill();
  ctx.strokeStyle='rgba(200,168,96,0.3)';roundRect(C.x-5.5,cardTop-11.5,C.w+11,preview?51:91,6);ctx.stroke();
  ctx.font=font(9,true);ctx.fillStyle=preview?attrOf(shownAttr).color:'#ffe9a8';ctx.fillText(preview?'预看 · '+attrOf(shownAttr).name+'道':attrOf(t.attr).name+'道 · 修炼树',C.x,cardTop);
  if(preview){
    ctx.font=font(7);ctx.fillStyle='#c8c0a8';
    gfWrap('点这颗球就切到'+attrOf(shownAttr).name+'道；移开鼠标回到本局的'+attrOf(t.attr).name+'道',C.w).forEach((ln,i)=>ctx.fillText(ln,C.x,cardTop+12+i*9));
  }else{
    const n=t.sel?L.byId[t.sel]:null;
    if(n){
      const st=n.kind==='gf'?gfNodeStatus(g,n.id):mishuNodeStatus(g,n.id);
      const name=n.kind==='gf'?'《'+gongfaName(n.id)+'》':'《'+n.m.n+'》·'+mishuTier(n.id).name+'阶';
      const sub=n.kind==='gf'?attrOf(gongfaAttr(n.id)).desc+'（本局生效，修成不占背包）':mishuTypeName(n.id)+' · '+mishuAttrName(n.id)+' · '+n.m.d+'（修成永久，跨局带入）';
      const cost=n.kind==='gf'?trainCost(n.id):mishuLsCost(n.id),enough=(g.lingshi||0)>=cost;
      let y=cardTop+13;
      ctx.font=font(8,true);ctx.fillStyle='#e8e0c8';ctx.fillText(name,C.x,y);y+=10;
      ctx.font=font(7,true);ctx.fillStyle=st.train?(enough?'#ffd76a':'#c07070'):'#8a7d5e';ctx.fillText(st.train?(enough?'双击 / E 修炼 '+cost+' 灵石':'灵石不足，需 '+cost):'不可修炼 · '+st.s,C.x,y);y+=9;
      ctx.font=font(6.5);ctx.fillStyle='#c8c0a8';
      gfWrap(sub,C.w).slice(0,2).forEach(ln=>{ctx.fillText(ln,C.x,y);y+=8});
      ctx.fillText('参悟 '+st.prog+'/'+st.full+' · '+st.s+(st.why?' · '+st.why:''),C.x,y);y+=8;
      gfWrap(st.why||'',C.w).slice(0,1).forEach(ln=>{ctx.fillStyle='#c07070';ctx.fillText(ln,C.x,y)});
    }else{
      ctx.font=font(7);ctx.fillStyle='#8a7d5e';ctx.fillText('点一个节点查看详情',C.x,cardTop+13);
    }
  }
  // ---- 左侧：当前境界 / 操作提示 / 消息 ----
  ctx.font=font(7,true);ctx.fillStyle='#ffe9a8';ctx.fillText('当前 '+JINGJIE[cr].name,28,cardTop);
  ctx.font=font(6.5);ctx.fillStyle='#8a7d5e';
  ['灰色侧枝 = 通用秘术，每棵树都有','连线 = 前置：修好下面的才能修上面的','高亮的那一行是你现在的境界','金色「可修炼」= 现在就能修，双击即可'].forEach((s,i)=>ctx.fillText(s,28,cardTop+12+i*9));
  if((t.msgT||0)>0){ctx.font=font(7,true);ctx.fillStyle='#ffd76a';gfWrap(t.msg,150).forEach((ln,i)=>ctx.fillText(ln,28,TV.y+TV.h-6-(i)*9))}
  ctx.restore();
}
