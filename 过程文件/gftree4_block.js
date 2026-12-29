// ===== 修炼树（Phase 4 · 星树）：左侧六颗属性星换系，中间一棵发光的技能树；点节点镜头推近，F 拉回整树 =====
// 每棵树 = 该系功法主干（炼气在下、渡劫在上）+ 该系秘术与通用秘术侧枝；连线即前置；节点状态判定与 Phase 2 相同
// 世界坐标：树根在 (0,0)，向上为负 y；镜头 cam={cx,cy,zoom}，屏幕位置 = 视口中心 + (世界 − 镜头) × 缩放
const GF_TREE_ATTR=['jin','mu','shui','huo','tu','xie'];
const GF_TREE={W:58,H:16,MW:32,MH:12,SLOT:36,ROWH:26,HALF:112,HEIGHT:206,BX:{x:44,y0:66,dy:40,R:12},TV:{x:70,y:40,w:306,h:258},CARD:{x:382,y:50,w:156},ZMAX:2.4,ZFOCUS:1.8,WC:{x:0,y:-96},HW:142,HH:116};
// 星空背景的固定随机点（确定性，不每帧变）
const GF_STARS=Array.from({length:70},(_,i)=>({x:(i*0.618034)%1,y:(i*0.414214)%1,r:i%9===0?2:1,p:i*1.7,c:i%5===0?'#ffe9a8':'#ffffff'}));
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
// 节点的星点：功法在框中心，秘术在靠主干的那一端，名字往外写
function gfStar(n){if(n.kind==='gf')return{x:n.cx,y:n.cy,r:7};return{x:n.side==='L'?n.x+n.w:n.x,y:n.cy,r:4.5}}
function hexA(hex,a){const n=parseInt(hex.slice(1),16);return'rgba('+((n>>16)&255)+','+((n>>8)&255)+','+(n&255)+','+a+')'}
function gfTreeFitZoom(){const T=GF_TREE;return Math.min(1,(T.TV.h-14)/(T.HH*2),(T.TV.w-14)/(T.HW*2))}
function gfW2S(t,wx,wy){const TV=GF_TREE.TV;return{x:TV.x+TV.w/2+(wx-t.cam.cx)*t.cam.zoom,y:TV.y+TV.h/2+(wy-t.cam.cy)*t.cam.zoom}}
function gfS2W(t,sx,sy){const TV=GF_TREE.TV;return{x:(sx-TV.x-TV.w/2)/t.cam.zoom+t.cam.cx,y:(sy-TV.y-TV.h/2)/t.cam.zoom+t.cam.cy}}
function gfClampCam(cx,cy,z){
  const T=GF_TREE,vw=T.TV.w/2,vh=T.TV.h/2;
  return{x:(T.HW*z>vw)?clamp(cx,-T.HW+vw/z,T.HW-vw/z):T.WC.x,y:(T.HH*z>vh)?clamp(cy,T.WC.y-T.HH+vh/z,T.WC.y+T.HH-vh/z):T.WC.y};
}
function gfTreeCamTo(t,cx,cy,z,dur){const c=t.cam;t.tw={t:0,dur:dur||0.45,fx:c.cx,fy:c.cy,fz:c.zoom,tx:cx,ty:cy,tz:z}}
function gfTreeFit(t,dur){const z=gfTreeFitZoom(),c=gfClampCam(GF_TREE.WC.x,GF_TREE.WC.y,z);if(dur)gfTreeCamTo(t,c.x,c.y,z,dur);else{t.cam={cx:c.x,cy:c.y,zoom:z};t.tw=null}}
function gfTreeFocus(t,n,dur){const s=gfStar(n),z=Math.max(gfTreeFitZoom(),GF_TREE.ZFOCUS),c=gfClampCam(s.x,s.y,z);gfTreeCamTo(t,c.x,c.y,z,dur||0.45)}
// 以屏幕点 (mx,my) 为中心缩放；最小 = 整树刚好放进视口
function gfTreeZoom(t,mx,my,f){
  const z=clamp(t.cam.zoom*f,gfTreeFitZoom(),GF_TREE.ZMAX),w=gfS2W(t,mx,my),TV=GF_TREE.TV;
  const c=gfClampCam(w.x-(mx-TV.x-TV.w/2)/z,w.y-(my-TV.y-TV.h/2)/z,z);
  t.cam={cx:c.x,cy:c.y,zoom:z};t.tw=null;
}
function gfTreeWheel(t,deltaY){gfTreeZoom(t,mouse.x,mouse.y,deltaY>0?1/1.15:1.15);beep(520,0.03,'triangle',0.02)}
// 左侧第 i 颗属性星的位置（带轻微浮动）
function gfBallPos(t,i){const B=GF_TREE.BX;return{x:B.x,y:B.y0+i*B.dy+Math.sin(t.time*1.6+i)*1.2}}
function gfBallAt(t,mx,my){for(let i=0;i<6;i++){const p=gfBallPos(t,i),dx=mx-p.x,dy=my-p.y;if(dx*dx+dy*dy<=(GF_TREE.BX.R+3)*(GF_TREE.BX.R+3))return i}return -1}
function gfTreeHit(g,mx,my){
  const t=g.gfTree,TV=GF_TREE.TV,z=t.cam.zoom;
  if(mx<TV.x||mx>TV.x+TV.w||my<TV.y||my>TV.y+TV.h)return null;
  const L=gfTreeBuild(t.attr);
  for(const n of L.nodes){
    const s=gfStar(n),p=gfW2S(t,s.x,s.y),rr=(s.r+5)*z;
    if((mx-p.x)*(mx-p.x)+(my-p.y)*(my-p.y)<=rr*rr)return n;
    if(n.kind==='gf'){if(Math.abs(mx-p.x)<=24*z&&my>=p.y&&my<=p.y+20*z)return n}
    else{const a=gfW2S(t,n.x,n.y),b=gfW2S(t,n.x+n.w,n.y+n.h);if(mx>=Math.min(a.x,b.x)-2&&mx<=Math.max(a.x,b.x)+2&&my>=a.y-2&&my<=b.y+2)return n}
  }
  return null;
}
// 画布 mousedown：属性星 = 立即换系；其他地方记下按下点——移动超过 3px 就当拖动平移，松开没动才算点击（点星 = 选中并推近，同节点 320ms 内再点 = 修炼）
function gfTreePress(g){
  const t=g.gfTree;
  const still=Math.abs(mouse.x-t.hx)+Math.abs(mouse.y-t.hy)<=3;
  const bi=(t.preview>=0&&still)?t.preview:gfBallAt(t,mouse.x,mouse.y);
  if(bi>=0){gfTreeCommit(g,bi);t.press=null;return}
  if(t.preview>=0){t.press=null;return}
  t.press={x:mouse.x,y:mouse.y,cx:t.cam.cx,cy:t.cam.cy,moved:false,node:gfTreeHit(g,mouse.x,mouse.y)};
  // 推近动画进行中星点会从鼠标底下滑走：第二下没命中、但离选中的星点不远，就当作点在它上面（保证双击可靠）
  if(!t.press.node&&t.sel&&t.tw){
    const n=gfTreeBuild(t.attr).byId[t.sel];
    if(n){const s=gfStar(n),p=gfW2S(t,s.x,s.y),rr=26*t.cam.zoom;if((mouse.x-p.x)*(mouse.x-p.x)+(mouse.y-p.y)*(mouse.y-p.y)<=rr*rr)t.press.node=n}
  }
}
function gfTreeCommit(g,i){
  const t=g.gfTree,a=GF_TREE_ATTR[i],r=clamp(g.realm||0,0,JINGJIE.length-1);
  t.growFast=t.attr===a;t.attr=a;t.preview=-1;t.hoverT=0;t.sel=r+'_'+a;t.growT=0;t.clickT=0;t.msg='';t.msgT=0;t.press=null;t.hover=null;
  // 换系后鼠标往往还停在刚才那颗球上——悬停「解除待命」，鼠标动一下才重新识别，否则会误触发预看
  t.bi=-1;t.hx=mouse.x;t.hy=mouse.y;
  gfTreeFit(t,0.35);beep(620,0.05,'triangle',0.03);
}
function gfTreeMove(g,dx,dy){
  const t=g.gfTree,L=gfTreeBuild(t.attr),cur=t.sel?L.byId[t.sel]:null;
  const o=cur?gfStar(cur):{x:0,y:-(g.realm||0)*GF_TREE.ROWH};
  let best=null,bc=1e9;
  for(const n of L.nodes){
    if(n===cur)continue;
    const s=gfStar(n),vx=s.x-o.x,vy=s.y-o.y,along=vx*dx+vy*dy;
    if(along<=0)continue;
    const c=along+Math.abs(vx*dy-vy*dx)*3;
    if(c<bc){bc=c;best=n}
  }
  if(best){t.sel=best.id;if(t.cam.zoom>gfTreeFitZoom()*1.05){const s=gfStar(best),c=gfClampCam(s.x,s.y,t.cam.zoom);gfTreeCamTo(t,c.x,c.y,t.cam.zoom,0.25)}beep(520,0.04,'triangle',0.03)}
}
function openGfTree(g){
  const ak=runGongfaAttr(g)||'jin',r=clamp(g.realm||0,0,JINGJIE.length-1);
  const t=g.gfTree={attr:ak,preview:-1,sel:r+'_'+ak,cam:{cx:0,cy:GF_TREE.WC.y,zoom:1},tw:null,press:null,hover:null,msg:'',msgT:0,clickT:0,growT:-0.3,growFast:false,openT:0,time:0,hoverT:0,bi:-1,hx:-999,hy:-999};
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
function gfNodeStatusAny(g,n){return n.kind==='gf'?gfNodeStatus(g,n.id):mishuNodeStatus(g,n.id)}
// 修炼：先按节点状态拦下并给原因，再扣灵石；修成后先在星上闪一下，再关树让介绍卡与跳字弹出来
function gfTreeTrain(g,n){
  const t=g.gfTree;if(!n)return;
  const st=gfNodeStatusAny(g,n);
  const cost=n.kind==='gf'?trainCost(n.id):mishuLsCost(n.id);
  if(!st.train){t.msg=st.why||'本局已修炼';t.msgT=2.2;beep(160,0.1,'square',0.05);return}
  if((g.lingshi||0)<cost){t.msg='灵石不足，需 '+cost+'（现有 '+(g.lingshi||0)+'）';t.msgT=1.6;beep(160,0.1,'square',0.05);return}
  let ok=false;
  if(n.kind==='gf')ok=!!trainGongfa(g,n.id);else ok=!!trainMishu(g,n.id);
  if(ok){g.gfTree=null}
}
// 节点出现进度（长树动画）：按层依次弹出，秘术比同层主干晚一点；预看/回切时快速重长
function gfAppear(t,n){
  const k=t.growFast?0.35:1,delay=(n.r*0.085+(n.kind==='ms'?0.1+n.slot*0.04:0))*k;
  return clamp((t.growT-delay)/0.3,0,1);
}
function updateGfTree(g,dt){
  const t=g.gfTree;
  t.time+=dt;t.openT+=dt;t.growT+=dt;t.msgT=Math.max(0,(t.msgT||0)-dt);
  // 镜头平滑移动
  if(t.tw){t.tw.t+=dt;const k=Math.min(1,t.tw.t/t.tw.dur),e=1-Math.pow(1-k,3),c=t.cam;c.cx=t.tw.fx+(t.tw.tx-t.tw.fx)*e;c.cy=t.tw.fy+(t.tw.ty-t.tw.fy)*e;c.zoom=t.tw.fz+(t.tw.tz-t.tw.fz)*e;if(k>=1)t.tw=null}
  // 按下 → 拖动平移（按在节点上也一样）；松开时没动过 → 点击
  if(t.press){
    if(mouse.down){
      const dx=mouse.x-t.press.x,dy=mouse.y-t.press.y;
      if(Math.abs(dx)+Math.abs(dy)>3)t.press.moved=true;
      if(t.press.moved){t.tw=null;const z=t.cam.zoom,c=gfClampCam(t.press.cx-dx/z,t.press.cy-dy/z,z);t.cam.cx=c.x;t.cam.cy=c.y}
    }else{
      const p=t.press;t.press=null;
      if(!p.moved&&p.node){
        const now=performance.now();
        if(t.sel===p.node.id&&now-(t.clickT||0)<420){t.clickT=0;gfTreeTrain(g,p.node)}
        else{t.sel=p.node.id;t.clickT=now;gfTreeFocus(t,p.node);beep(500,0.04,'triangle',0.03)}
      }
    }
  }
  // 悬停：鼠标动过才重新识别停在哪颗属性星上；停在别的星上 0.14s 临时长出那棵树（预看），移开切回
  if(Math.abs(mouse.x-t.hx)+Math.abs(mouse.y-t.hy)>3){t.hx=mouse.x;t.hy=mouse.y;t.bi=gfBallAt(t,mouse.x,mouse.y)}
  t.hover=(t.press&&t.press.moved)||t.bi>=0||t.preview>=0?null:gfTreeHit(g,mouse.x,mouse.y);
  const ci=Math.max(0,GF_TREE_ATTR.indexOf(t.attr));
  if(t.bi>=0&&t.bi!==ci&&!t.press){t.hoverT+=dt;if(t.hoverT>0.14&&t.preview!==t.bi){t.preview=t.bi;t.growT=0;t.growFast=true;t.hoverT=0;beep(700,0.04,'triangle',0.02)}}
  else{t.hoverT=0;if(t.preview>=0){t.preview=-1;t.growT=0;t.growFast=true}}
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
  // F：拉回整棵星树
  if(edge('f','','_gtF')){gfTreeFit(t,0.5);beep(540,0.05,'triangle',0.03)}
  if(edge('e','enter','_gtE'))gfTreeTrain(g,t.sel?gfTreeBuild(t.attr).byId[t.sel]:null);
  if((keys['g']&&!g._gHeld)||keys['escape']){keys['g']=false;keys['escape']=false;g.gfTree=null;beep(400,0.06,'triangle',0.04);return}
  if(!keys['g'])g._gHeld=false;
}
function gfDark(hex){const n=parseInt(hex.slice(1),16),r=(n>>16)&255,gg=(n>>8)&255,b=n&255;return'rgb('+Math.round(r*0.4)+','+Math.round(gg*0.4)+','+Math.round(b*0.4)+')'}
function gfWrap(text,maxw){const out=[];let line='';for(const ch of text){if(ctx.measureText(line+ch).width>maxw&&line){out.push(line);line=ch}else line+=ch}if(line)out.push(line);return out}
function drawGfTree(g){
  const t=g.gfTree,T=GF_TREE,TV=T.TV,preview=t.preview>=0,shownAttr=preview?GF_TREE_ATTR[t.preview]:t.attr,L=gfTreeBuild(shownAttr),z=t.cam.zoom;
  const dt0=clamp(t.time-(t._lastT===undefined?t.time:t._lastT),0,0.05);t._lastT=t.time;
  const attrOf=a=>GONGFA_ATTR.find(x=>x.key===a)||{name:'?',color:'#888888',desc:''};
  // 「本局」金环跟本局真正定下的那一系（runGongfaAttr），不是当前查看的树
  const ci=Math.max(0,GF_TREE_ATTR.indexOf(runGongfaAttr(g)||t.attr)),cr=clamp(g.realm||0,0,JINGJIE.length-1);
  const treeA=preview?0.55:1;
  ctx.save();
  // ---- 面板 ----
  ctx.fillStyle='rgba(0,0,0,0.72)';ctx.fillRect(0,0,VW,VH);
  ctx.fillStyle='rgba(18,14,30,0.96)';roundRect(16,8,528,302,10);ctx.fill();
  ctx.strokeStyle='rgba(200,168,96,0.55)';ctx.lineWidth=1;roundRect(16.5,8.5,527,301,10);ctx.stroke();
  ctx.font=font(12,true);ctx.fillStyle='#ffe9a8';ctx.fillText('修炼台',28,25);
  ctx.font=font(6.5);ctx.fillStyle='#9a8f78';ctx.fillText('点节点推近 · F 回整树 · 滚轮缩放 · 拖动平移 · 双击/E 修炼 · ↑↓←→ 移动 · 1–6 换系 · G/ESC 关闭',76,25);
  ctx.font=font(8,true);ctx.fillStyle='#ffd76a';ctx.textAlign='right';ctx.fillText('灵石 '+(g.lingshi||0),536,25);ctx.textAlign='left';
  // ---- 视口：星空 + 星云 + 境界行 ----
  ctx.save();roundRect(TV.x,TV.y,TV.w,TV.h,6);ctx.clip();
  const sky=ctx.createLinearGradient(0,TV.y,0,TV.y+TV.h);sky.addColorStop(0,'rgba(12,10,28,0.98)');sky.addColorStop(1,'rgba(26,20,44,0.98)');ctx.fillStyle=sky;ctx.fillRect(TV.x,TV.y,TV.w,TV.h);
  for(const s of GF_STARS){ctx.globalAlpha=0.2+0.4*(0.5+0.5*Math.sin(t.time*1.8+s.p));ctx.fillStyle=s.c;ctx.fillRect(TV.x+s.x*TV.w,TV.y+s.y*TV.h,s.r,s.r)}
  ctx.globalAlpha=1;
  const root=gfW2S(t,0,0),ng=ctx.createRadialGradient(root.x,root.y,0,root.x,root.y,120*z);ng.addColorStop(0,hexA(attrOf(shownAttr).color,0.22*treeA));ng.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=ng;ctx.fillRect(TV.x,TV.y,TV.w,TV.h);
  // 一团慢慢漂的星云（世界坐标固定、随镜头走），颜色跟当前属性
  const nb=gfW2S(t,Math.sin(t.time*0.31)*70,-150+Math.cos(t.time*0.23)*40),ng2=ctx.createRadialGradient(nb.x,nb.y,0,nb.x,nb.y,90*z);
  ng2.addColorStop(0,hexA(attrOf(shownAttr).color,0.14*treeA));ng2.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=ng2;ctx.fillRect(TV.x,TV.y,TV.w,TV.h);
  // 流星：每 2.2–4s 一颗，斜着划过视口
  t.shootT=(t.shootT===undefined?1.5:t.shootT)-dt0;
  if(t.shootT<=0){t.shootT=2.2+((t.time*7.3)%1.8);t.shoot={x:TV.x+TV.w*(0.15+((t.time*3.1)%0.7)),y:TV.y+8,t:0,vx:-90-((t.time*13)%60),vy:50+((t.time*7)%30)}}
  if(t.shoot){const sh=t.shoot;sh.t+=dt0;sh.x+=sh.vx*dt0;sh.y+=sh.vy*dt0;
    if(sh.t>1.1||sh.x<TV.x-40||sh.y>TV.y+TV.h+40)t.shoot=null;
    else{const a=Math.sin(Math.min(1,sh.t/0.9)*Math.PI)*0.9*treeA,len=26,ex=sh.x-sh.vx/140*len,ey=sh.y-sh.vy/140*len,lg=ctx.createLinearGradient(ex,ey,sh.x,sh.y);lg.addColorStop(0,'rgba(255,255,255,0)');lg.addColorStop(1,'rgba(255,246,214,'+a+')');ctx.strokeStyle=lg;ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(ex,ey);ctx.lineTo(sh.x,sh.y);ctx.stroke();ctx.fillStyle='rgba(255,255,255,'+a+')';ctx.beginPath();ctx.arc(sh.x,sh.y,1.6,0,Math.PI*2);ctx.fill();ctx.lineWidth=1}
  }
  ctx.font=font(6.5);
  for(let r=0;r<JINGJIE.length;r++){
    const y=gfW2S(t,0,-r*T.ROWH).y;if(y<TV.y-10||y>TV.y+TV.h+10)continue;
    if(r===cr){ctx.fillStyle='rgba(255,233,168,0.07)';ctx.fillRect(TV.x,y-T.ROWH*z/2,TV.w,T.ROWH*z);ctx.fillStyle='rgba(255,233,168,0.35)';ctx.fillRect(TV.x,y-T.ROWH*z/2,TV.w,1);ctx.fillRect(TV.x,y+T.ROWH*z/2-1,TV.w,1)}
    ctx.font=font(6.5,r===cr);ctx.fillStyle=r===cr?'#ffe9a8':'rgba(154,143,120,0.75)';ctx.textAlign='right';ctx.fillText(JINGJIE[r].name,TV.x+30,y+2.5);ctx.textAlign='left';
  }
  // ---- 连线（子节点出现到哪画到哪；已修成的连线是金色并带流光）----
  ctx.lineCap='round';
  L.edges.forEach((e,ei)=>{
    const A=L.byId[e.a],B=L.byId[e.b];if(!A||!B)return;
    const pb=gfAppear(t,B);if(pb<=0)return;
    const sa=gfStar(A),sb=gfStar(B),pa=gfW2S(t,sa.x,sa.y),pt=gfW2S(t,sb.x,sb.y),ex=pa.x+(pt.x-pa.x)*pb,ey=pa.y+(pt.y-pa.y)*pb;
    const stB=gfNodeStatusAny(g,B),learned=stB.s==='已修';
    if(learned){ctx.globalAlpha=treeA*0.16;ctx.strokeStyle='#ffd257';ctx.lineWidth=5*z;ctx.beginPath();ctx.moveTo(pa.x,pa.y);ctx.lineTo(ex,ey);ctx.stroke()}
    ctx.globalAlpha=treeA*(learned?0.95:0.4);ctx.strokeStyle=learned?'#ffd257':stB.c;ctx.lineWidth=(learned?2.2:e.type==='trunk'?1.6:1.1)*Math.max(0.7,z);
    ctx.beginPath();ctx.moveTo(pa.x,pa.y);ctx.lineTo(ex,ey);ctx.stroke();
    if(learned){const k=(t.time*0.55+ei*0.37)%1,px=pa.x+(pt.x-pa.x)*k,py=pa.y+(pt.y-pa.y)*k;ctx.globalAlpha=treeA;ctx.fillStyle='#fff6d0';ctx.beginPath();ctx.arc(px,py,2.2*Math.max(0.7,z),0,Math.PI*2);ctx.fill()}
  });
  ctx.globalAlpha=1;ctx.lineWidth=1;
  // ---- 星点 ----
  L.nodes.forEach((n,idx)=>{
    const p=gfAppear(t,n);if(p<=0)return;
    const s=gfStar(n),pt=gfW2S(t,s.x,s.y),st=gfNodeStatusAny(g,n),hot=n===t.hover,sel=n.id===t.sel;
    if(!t.ha)t.ha={};const ha=t.ha[n.id]=clamp((t.ha[n.id]||0)+(hot?dt0*9:-dt0*9),0,1);
    const r=Math.max(2.5,s.r*z*(0.3+0.7*p)*(1+0.3*ha));
    ctx.globalAlpha=treeA*p;
    const pulse=st.s==='可修炼'?1+0.12*Math.sin(t.time*4+idx):1,halo=r*(st.s==='可修炼'||st.s==='已修'?3:2.2)*pulse;
    const hg=ctx.createRadialGradient(pt.x,pt.y,r*0.2,pt.x,pt.y,halo);hg.addColorStop(0,hexA(st.c,st.s==='可修炼'?0.55:0.35));hg.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=hg;ctx.beginPath();ctx.arc(pt.x,pt.y,halo,0,Math.PI*2);ctx.fill();
    const bg=ctx.createRadialGradient(pt.x-r*0.3,pt.y-r*0.35,r*0.1,pt.x,pt.y,r);bg.addColorStop(0,'#ffffff');bg.addColorStop(0.35,st.c);bg.addColorStop(1,gfDark(st.c));
    ctx.fillStyle=bg;ctx.beginPath();ctx.arc(pt.x,pt.y,r,0,Math.PI*2);ctx.fill();
    if(n.kind==='gf'){ctx.strokeStyle=hexA(st.c,0.9);ctx.lineWidth=1;ctx.beginPath();ctx.arc(pt.x,pt.y,r+2.5,0,Math.PI*2);ctx.stroke()}
    if(st.s==='参悟中'&&st.full){ctx.strokeStyle='#8fb4ff';ctx.lineWidth=1.5;ctx.beginPath();ctx.arc(pt.x,pt.y,r+4,-Math.PI/2,-Math.PI/2+Math.PI*2*Math.min(1,st.prog/st.full));ctx.stroke()}
    if(st.s==='已修'){const a=t.time*0.8+idx,l=r*2.2;ctx.strokeStyle='rgba(255,240,180,0.85)';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(pt.x-Math.cos(a)*l,pt.y-Math.sin(a)*l);ctx.lineTo(pt.x+Math.cos(a)*l,pt.y+Math.sin(a)*l);ctx.moveTo(pt.x+Math.sin(a)*l,pt.y-Math.cos(a)*l);ctx.lineTo(pt.x-Math.sin(a)*l,pt.y+Math.cos(a)*l);ctx.stroke()}
    if(sel){ctx.setLineDash([3,3]);ctx.lineDashOffset=-t.time*12;ctx.strokeStyle='#ffffff';ctx.lineWidth=1.2;ctx.beginPath();ctx.arc(pt.x,pt.y,r+5,0,Math.PI*2);ctx.stroke();ctx.setLineDash([])}
    else if(hot){ctx.strokeStyle='rgba(255,255,255,0.55)';ctx.lineWidth=1;ctx.beginPath();ctx.arc(pt.x,pt.y,r+4,0,Math.PI*2);ctx.stroke()}
    const fs=Math.max(5.5,(n.kind==='gf'?7:6)*Math.min(z,1.4));ctx.font=font(fs,n.kind==='gf'||sel);
    ctx.fillStyle=sel?'#ffffff':hexA(st.c,st.train||st.s==='已修'?1:0.85);ctx.shadowColor='rgba(0,0,0,0.9)';ctx.shadowBlur=2;
    if(n.kind==='gf'){ctx.textAlign='center';if(z>=1.25||sel||hot)ctx.fillText(gongfaName(n.id).split('·')[1],pt.x,pt.y+r+fs+1)}
    else{ctx.textAlign=n.side==='L'?'right':'left';ctx.fillText(n.m.n,n.side==='L'?pt.x-r-3:pt.x+r+3,pt.y+fs*0.4)}
    ctx.shadowBlur=0;ctx.textAlign='left';
  });
  ctx.globalAlpha=1;ctx.lineWidth=1;
  // 消息（不能修的原因等）
  if((t.msgT||0)>0){ctx.font=font(7,true);const lines=gfWrap(t.msg,TV.w-16),w=Math.max(...lines.map(l=>ctx.measureText(l).width));ctx.fillStyle='rgba(0,0,0,0.7)';ctx.fillRect(TV.x+6,TV.y+TV.h-8-lines.length*9,w+10,lines.length*9+5);ctx.fillStyle='#ffd76a';lines.forEach((ln,i)=>ctx.fillText(ln,TV.x+11,TV.y+TV.h-10-(lines.length-1-i)*9))}
  ctx.restore();
  // ---- 左侧：六颗属性星（本局那颗带金环，预看的那颗带白环）----
  const B=T.BX;
  ctx.strokeStyle='rgba(200,168,96,0.25)';ctx.setLineDash([2,5]);ctx.lineDashOffset=-t.time*8;ctx.beginPath();ctx.moveTo(B.x,B.y0-B.dy*0.55);ctx.lineTo(B.x,B.y0+B.dy*5.55);ctx.stroke();ctx.setLineDash([]);
  ctx.font=font(6.5,true);ctx.fillStyle='#8a7d5e';ctx.textAlign='center';ctx.fillText('属性',B.x,B.y0-B.dy*0.55-5);ctx.textAlign='left';
  for(let i=0;i<6;i++){
    const p=gfBallPos(t,i),at=attrOf(GF_TREE_ATTR[i]),committed=i===ci,hot=i===t.preview,sc=Math.min(1,Math.max(0,t.openT*3-i*0.1))*(committed?1.15:1)*(hot?1.1:1),br=B.R*sc;
    if(br<=0)continue;
    const hg=ctx.createRadialGradient(p.x,p.y,br*0.5,p.x,p.y,br*2.3);hg.addColorStop(0,hexA(at.color,committed||hot?0.45:0.22));hg.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=hg;ctx.beginPath();ctx.arc(p.x,p.y,br*2.3,0,Math.PI*2);ctx.fill();
    const grd=ctx.createRadialGradient(p.x-br*0.35,p.y-br*0.4,br*0.1,p.x,p.y,br);grd.addColorStop(0,'#ffffff');grd.addColorStop(0.3,at.color);grd.addColorStop(1,gfDark(at.color));
    ctx.globalAlpha=committed||hot?1:0.78;ctx.fillStyle=grd;ctx.beginPath();ctx.arc(p.x,p.y,br,0,Math.PI*2);ctx.fill();ctx.globalAlpha=1;
    if(committed){ctx.strokeStyle='#ffe9a8';ctx.lineWidth=1.5;ctx.beginPath();ctx.arc(p.x,p.y,br+3,0,Math.PI*2);ctx.stroke();ctx.lineWidth=1;ctx.font=font(6,true);ctx.fillStyle='#ffe9a8';ctx.textAlign='center';ctx.fillText('本局',p.x,i===0?p.y+br+7:p.y-br-4);ctx.textAlign='left'}
    else if(hot){ctx.strokeStyle='rgba(255,255,255,0.8)';ctx.lineWidth=1;ctx.beginPath();ctx.arc(p.x,p.y,br+2,0,Math.PI*2);ctx.stroke()}
    ctx.font=font(11,true);ctx.fillStyle='#0b0812';ctx.textAlign='center';ctx.fillText(at.name.slice(0,1),p.x,p.y+4);ctx.textAlign='left';
  }
  // ---- 右侧节点卡（悬停的优先，其次选中的；预看时显示预看提示）----
  const C=T.CARD,cardTop=C.y;
  ctx.fillStyle='rgba(0,0,0,0.35)';roundRect(C.x-6,cardTop-12,C.w+12,preview?50:104,6);ctx.fill();
  ctx.strokeStyle='rgba(200,168,96,0.3)';roundRect(C.x-5.5,cardTop-11.5,C.w+11,preview?49:103,6);ctx.stroke();
  ctx.font=font(9,true);ctx.fillStyle=preview?attrOf(shownAttr).color:'#ffe9a8';ctx.fillText(preview?'预看 · '+attrOf(shownAttr).name+'道':attrOf(t.attr).name+'道 · 星树',C.x,cardTop);
  if(preview){
    ctx.font=font(7);ctx.fillStyle='#c8c0a8';
    gfWrap('点这颗星就切到'+attrOf(shownAttr).name+'道；移开鼠标回到本局的'+attrOf(t.attr).name+'道',C.w).forEach((ln,i)=>ctx.fillText(ln,C.x,cardTop+13+i*9));
  }else{
    const n=t.hover||(t.sel?L.byId[t.sel]:null);
    if(n){
      const st=gfNodeStatusAny(g,n);
      const name=n.kind==='gf'?'《'+gongfaName(n.id)+'》':'《'+n.m.n+'》·'+mishuTier(n.id).name+'阶';
      const sub=n.kind==='gf'?attrOf(gongfaAttr(n.id)).desc+'（本局生效，不占背包）':mishuTypeName(n.id)+' · '+mishuAttrName(n.id)+' · '+n.m.d+'（永久，跨局带入）';
      const cost=n.kind==='gf'?trainCost(n.id):mishuLsCost(n.id),enough=(g.lingshi||0)>=cost;
      let y=cardTop+14;
      ctx.font=font(8.5,true);ctx.fillStyle='#e8e0c8';ctx.fillText(name,C.x,y);y+=10;
      ctx.font=font(7.5,true);ctx.fillStyle=st.s==='已修'?'#7fe0b0':st.train?(enough?'#ffd76a':'#c07070'):'#8a7d5e';ctx.fillText(st.s==='已修'?'已修成'+(n.kind==='gf'?' · 本局生效':' · 永久生效'):st.train?(enough?'双击 / E 修炼 · '+cost+' 灵石':'灵石不足，需 '+cost):'不可修炼 · '+st.s,C.x,y);y+=9;
      ctx.font=font(7);ctx.fillStyle='#c8c0a8';
      gfWrap(sub,C.w).slice(0,2).forEach(ln=>{ctx.fillText(ln,C.x,y);y+=8.5});
      ctx.fillText('参悟 '+st.prog+'/'+st.full,C.x,y);y+=8.5;
      if(st.why){ctx.fillStyle='#c07070';gfWrap(st.why,C.w).slice(0,2).forEach(ln=>{ctx.fillText(ln,C.x,y);y+=8.5})}
    }else{
      ctx.font=font(7);ctx.fillStyle='#8a7d5e';ctx.fillText('点一颗星查看详情',C.x,cardTop+13);
    }
  }
  // ---- 右下：图例 ----
  const lg=[['#7fe0b0','已修'],['#ffd76a','可修炼（双击 / E）'],['#8fb4ff','参悟中'],['#c07070','条件不足'],['#6a6478','未参悟']];
  let ly=cardTop+104;
  ctx.font=font(6.5);
  lg.forEach((it,i)=>{const x=C.x+(i%2)*80,y=ly+Math.floor(i/2)*10;ctx.fillStyle=it[0];ctx.beginPath();ctx.arc(x+3,y-2,2.5,0,Math.PI*2);ctx.fill();ctx.fillStyle='#9a8f78';ctx.fillText(it[1],x+9,y)});
  ctx.fillStyle='#6f6654';ctx.fillText('左侧点星换系 · 悬停预看 · F 拉回整树',C.x,ly+26);
  ctx.restore();
}
