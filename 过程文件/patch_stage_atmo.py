# -*- coding: utf-8 -*-
# 每三层一段的妖塔氛围：楼段色调映射 + 暗角/光池 + 飘尘 + 地砖细节
import io, sys
P = r'D:\DIY_game\锁妖塔.html'
s0 = open(P, 'rb').read()
s = s0.decode('utf-8')
reps = []
def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        print('MATCH FAIL count=%d expected=%d for: %r' % (c, n, old[:90]))
        sys.exit(1)
    s = s.replace(old, new)
    reps.append(n)

# 1) STAGE_ATMO + helpers before PAL_CACHE
old = "const PAL_CACHE={};\nfunction hexMix(a,b,t){"
new = """// ===== 每三层一段的妖塔氛围（2026-12-24）=====
// 1–3 层玄墨夜塔（A）：冷蓝黑石 + 暖灯；4–6 层月白青玉（B）：青玉砖 + 月雾；7–9 层朱砂金箔（C）：朱砂石 + 鎏金。
// 只接管色调、暗角与飘尘；不改房间结构、碰撞或任何数值。
const STAGE_ATMO=[
  {name:'玄墨夜塔', floorBase:'#39475c', wallBase:'#24313e', rim:'#5e9fb0'},
  {name:'月白青玉', floorBase:'#6c847c', wallBase:'#2a5052', rim:'#c7b27d'},
  {name:'朱砂金箔', floorBase:'#5e3430', wallBase:'#38201b', rim:'#d0a25b'}
];
let RENDER_STAGE=0;
function hexToRgb01(h){
  h=(h||'#000000').replace('#','');
  if(h.length===3)h=h[0]+h[0]+h[1]+h[1]+h[2]+h[2];
  return [parseInt(h.substr(0,2),16),parseInt(h.substr(2,2),16),parseInt(h.substr(4,2),16)];
}
function rgbToHex(r,g,b){
  const q=v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0');
  return '#'+q(r)+q(g)+q(b);
}
// 把房间主题基色映射到当前楼段：保留原主题一点色相（chroma），明度与主色交给楼段
function stageToneColor(hex,stage,wall){
  const st=STAGE_ATMO[stage]||STAGE_ATMO[0];
  const c=hexToRgb01(hex);
  const lum=(0.299*c[0]+0.587*c[1]+0.114*c[2])/255;
  const base=hexToRgb01(wall?st.wallBase:st.floorBase);
  const k=wall?(0.50+0.65*lum):(0.55+0.75*lum);
  const chroma=wall?0.08:0.14;
  const out=[0,1,2].map(i=>base[i]*k+(c[i]-lum*255)*chroma);
  return rgbToHex(out[0],out[1],out[2]);
}
const PAL_CACHE={};
function hexMix(a,b,t){"""
rep(old, new)

# 2) themePal header + footer
old = """function themePal(theme){
  if(PAL_CACHE[theme])return PAL_CACHE[theme];
  const T=THEMES[theme]||THEMES[0];
  const f=T.floor||'#c6bda9', b=T.brick||'#9a8f7c';"""
new = """function themePal(theme){
  const st=RENDER_STAGE||0;
  const key=theme+'@'+st;
  if(PAL_CACHE[key])return PAL_CACHE[key];
  const T=THEMES[theme]||THEMES[0];
  const A=STAGE_ATMO[st]||STAGE_ATMO[0];
  const f=stageToneColor(T.floor||'#c6bda9',st,false);
  const b=stageToneColor(T.brick||'#9a8f7c',st,true);"""
rep(old, new)
old = """    rim:hexMix(f,'#ffffff',0.26)
  };
  PAL_CACHE[theme]=P;"""
new = """    rim:A.rim||hexMix(f,'#ffffff',0.26)
  };
  PAL_CACHE[key]=P;"""
rep(old, new)

# 3) floorTile/floorPattern cache keys
old = """const FLOOR_TILE={};
function floorTile(theme){
  if(FLOOR_TILE[theme])return FLOOR_TILE[theme];
  const P=themePal(theme);"""
new = """const FLOOR_TILE={};
function floorTile(theme){
  const tk=(RENDER_STAGE||0)+'@'+theme;
  if(FLOOR_TILE[tk])return FLOOR_TILE[tk];
  const P=themePal(theme);"""
rep(old, new)
old = "  FLOOR_TILE[theme]=cv;"
new = "  FLOOR_TILE[tk]=cv;"
rep(old, new)
old = """function floorPattern(theme){
  if(FLOOR_PAT[theme])return FLOOR_PAT[theme];
  const p=ctx.createPattern(floorTile(theme),'repeat');
  FLOOR_PAT[theme]=p;"""
new = """function floorPattern(theme){
  const tk=(RENDER_STAGE||0)+'@'+theme;
  if(FLOOR_PAT[tk])return FLOOR_PAT[tk];
  const p=ctx.createPattern(floorTile(theme),'repeat');
  FLOOR_PAT[tk]=p;"""
rep(old, new)

# 4) slab stage details
old = """    if(hh>0.92){
      x.fillStyle=P.joint;
      let cx2=px+Math.floor(w*0.3),cy2=py+Math.floor(h*0.25);
      for(let k=0;k<5;k++){x.fillRect(cx2,cy2,2,1);cx2+=2;cy2+=h2(k+seed,seed)>0.5?1:-1}
    }
  };"""
new = """    if(hh>0.92){
      x.fillStyle=P.joint;
      let cx2=px+Math.floor(w*0.3),cy2=py+Math.floor(h*0.25);
      for(let k=0;k<5;k++){x.fillRect(cx2,cy2,2,1);cx2+=2;cy2+=h2(k+seed,seed)>0.5?1:-1}
    }
    // 楼段表面细节（只烤进贴图一次）：A 湿苔水光、B 玉脉、C 金屑
    const stg=RENDER_STAGE||0;
    if(stg===0&&hh>0.50&&w>16&&h>26){
      if(h2(seed*11+3,seed*2+9)>0.58){x.fillStyle='rgba(120,170,165,0.10)';x.fillRect(px+3,py+h-6,Math.min(12,w-8),1);}
      if(h2(seed*13+5,seed*7+1)>0.76){x.fillStyle='rgba(44,78,66,0.24)';x.fillRect(px+w-Math.min(9,w-6),py+h-5,Math.min(6,w-8),2);}
    }else if(stg===1&&hh>0.42&&w>14&&h>24){
      const vx=px+3+Math.floor(h2(seed,4)*(Math.max(4,w-10)));
      const vy=py+2+Math.floor(h2(seed,6)*(Math.max(4,h-8)));
      x.fillStyle='rgba(220,240,232,0.14)';
      for(let k=0;k<3;k++)x.fillRect(vx+Math.floor(k*1.5),vy+Math.floor(k*1.2),2,1);
    }else if(stg===2&&h2(seed*17+1,seed*3+7)>0.66&&w>12&&h>18){
      const fx=px+2+Math.floor(h2(seed,5)*(Math.max(4,w-8)));
      const fy=py+2+Math.floor(h2(seed,8)*(Math.max(4,h-8)));
      x.fillStyle='rgba(214,170,98,0.50)';x.fillRect(fx,fy,2,1);
      x.fillStyle='rgba(255,214,140,0.30)';x.fillRect(fx+1,fy-1,1,1);
    }
  };"""
rep(old, new)

# 5) stageVignette + drawStageMotes after redVignetteImg
old = """  REDVIG_IMG=c;
  return c;
}
"""
new = """  REDVIG_IMG=c;
  return c;
}
// ===== 楼段氛围层：每三层一段的暗角、色调与飘尘 =====
const STAGE_VIG={};
function stageVignette(f){
  const st=floorStage(f);
  if(STAGE_VIG[st])return STAGE_VIG[st];
  const w=284,h=160,c=document.createElement('canvas');c.width=w;c.height=h;
  const x=c.getContext('2d');
  const addRadial=(cx,cy,r,stops)=>{
    const gr=x.createRadialGradient(cx,cy,0,cx,cy,r);
    for(const [p0,col] of stops)gr.addColorStop(p0,col);
    x.fillStyle=gr;x.fillRect(0,0,w,h);
  };
  const addLinear=(x0,y0,x1,y1,stops)=>{
    const gr=x.createLinearGradient(x0,y0,x1,y1);
    for(const [p0,col] of stops)gr.addColorStop(p0,col);
    x.fillStyle=gr;x.fillRect(0,0,w,h);
  };
  if(st===0){
    // A 玄墨夜塔：冷蓝黑石 + 门洞/墙角暖灯 + 中部一点冷灵光
    x.fillStyle='rgba(12,24,42,0.14)';x.fillRect(0,0,w,h);
    addRadial(w*.5,h*.48,Math.max(w,h)*.62,[[0,'rgba(4,8,16,0)'],[.55,'rgba(4,8,16,0.08)'],[1,'rgba(1,4,10,0.62)']]);
    addRadial(w*.5,-h*.05,w*.62,[[0,'rgba(255,190,120,0.16)'],[.55,'rgba(255,170,90,0.06)'],[1,'rgba(255,150,80,0)']]);
    addRadial(w*.10,h*.16,w*.32,[[0,'rgba(255,170,90,0.20)'],[.55,'rgba(255,150,70,0.07)'],[1,'rgba(255,140,60,0)']]);
    addRadial(w*.90,h*.86,w*.28,[[0,'rgba(255,150,72,0.16)'],[1,'rgba(255,140,60,0)']]);
    addRadial(w*.5,h*.55,w*.42,[[0,'rgba(96,190,214,0.09)'],[1,'rgba(96,190,214,0)']]);
  }else if(st===1){
    // B 月白青玉：青玉砖 + 顶部冷月光 + 底部薄雾
    x.fillStyle='rgba(160,215,205,0.06)';x.fillRect(0,0,w,h);
    addRadial(w*.5,h*.46,Math.max(w,h)*.66,[[0,'rgba(4,16,16,0)'],[.55,'rgba(6,20,20,0.08)'],[1,'rgba(2,10,12,0.44)']]);
    addRadial(w*.5,-h*.08,w*.66,[[0,'rgba(205,242,232,0.14)'],[.55,'rgba(170,225,215,0.05)'],[1,'rgba(160,220,210,0)']]);
    addRadial(w*.5,h*.52,w*.48,[[0,'rgba(150,225,210,0.08)'],[1,'rgba(150,225,210,0)']]);
    addRadial(w*.10,h*.86,w*.24,[[0,'rgba(255,200,130,0.10)'],[1,'rgba(255,200,130,0)']]);
    addLinear(0,h*.55,0,h,[[0,'rgba(190,225,218,0)'],[.7,'rgba(190,225,218,0.05)'],[1,'rgba(190,225,218,0.14)']]);
  }else{
    // C 朱砂金箔：朱砂石 + 琥珀暖光 + 深暗角
    x.fillStyle='rgba(40,8,6,0.10)';x.fillRect(0,0,w,h);
    addRadial(w*.5,h*.48,Math.max(w,h)*.64,[[0,'rgba(8,1,1,0)'],[.5,'rgba(10,2,2,0.10)'],[1,'rgba(4,1,1,0.66)']]);
    addRadial(w*.5,-h*.05,w*.62,[[0,'rgba(255,180,110,0.15)'],[.55,'rgba(255,150,80,0.06)'],[1,'rgba(255,140,70,0)']]);
    addRadial(w*.10,h*.14,w*.32,[[0,'rgba(255,150,76,0.20)'],[.55,'rgba(255,130,60,0.07)'],[1,'rgba(255,120,50,0)']]);
    addRadial(w*.90,h*.86,w*.28,[[0,'rgba(255,130,70,0.16)'],[1,'rgba(255,120,50,0)']]);
    addRadial(w*.5,h*.55,w*.40,[[0,'rgba(255,120,70,0.08)'],[1,'rgba(255,120,70,0)']]);
  }
  STAGE_VIG[st]=c;
  return c;
}
// 楼段飘尘：A 暖尘、B 月雾微粒、C 上升火星；只画 16~22 粒，不碰实体
function drawStageMotes(g){
  const st=floorStage(g.floor);
  const t=performance.now()/1000;
  const cfg=[
    {n:16,col:'255,205,140',a:0.22,up:-3,drift:9,kind:0},
    {n:22,col:'205,238,228',a:0.18,up:-2,drift:12,kind:1},
    {n:22,col:'255,170,90',a:0.36,up:-14,drift:11,kind:2}
  ][st];
  ctx.save();
  for(let i=0;i<cfg.n;i++){
    const sd=i*137.5+1;
    const sx=((Math.sin(sd*1.3)*.5+.5)*VW+t*cfg.drift*(.5+.5*Math.sin(sd*2))+VW*4)%VW;
    let sy=((Math.sin(sd*1.7+.6)*.5+.5)*VH+t*cfg.up*(.4+.6*Math.abs(Math.sin(sd*3))));
    sy=((sy%VH)+VH)%VH;
    const tw=.55+.45*Math.sin(t*1.8+sd);
    const s=(cfg.kind===2?1.1:cfg.kind===1?1.0:1.2)*(.6+.6*(Math.sin(sd*5)*.5+.5));
    ctx.fillStyle='rgba('+cfg.col+','+(cfg.a*tw).toFixed(3)+')';
    if(cfg.kind===2){ctx.fillRect(g.camX+sx,g.camY+sy,1.2,s*2.4);}
    else if(cfg.kind===1){ctx.beginPath();ctx.arc(g.camX+sx,g.camY+sy,s*.9,0,6.2832);ctx.fill();}
    else {ctx.fillRect(g.camX+sx,g.camY+sy,s,s);}
  }
  ctx.restore();
}
"""
rep(old, new)

# 6) renderRun: set RENDER_STAGE, remove old vignette, add stage overlay after obstacles
old = """function renderRun(g){
  const p=g.player;
  ctx.save();"""
new = """function renderRun(g){
  const p=g.player;
  RENDER_STAGE=floorStage(g.floor);   // 1–3 / 4–6 / 7–9 层的色调与氛围都由它决定
  ctx.save();"""
rep(old, new)
old = "  ctx.drawImage(vignetteImg(),g.camX,g.camY,VW,VH);\n"
rep(old, "")
old = """  const OBST_HUE=[0,-16,140,-28,20];
  for(const r of g.rooms){
    if(!inView(r.x,r.y,r.w,r.h))continue;
    const T=THEMES[r.theme]||THEMES[0];
    const hue=OBST_HUE[r.theme]||0;
    for(const o of (r.obstacles||[])){
      if(o.broken||!inView(o.x,o.y,o.w,o.h))continue;
      drawObstacle(g,o,T,hue);
    }
  }

  if(g.lockedRoom){"""
new = """  const OBST_HUE=[0,-16,140,-28,20];
  for(const r of g.rooms){
    if(!inView(r.x,r.y,r.w,r.h))continue;
    const T=THEMES[r.theme]||THEMES[0];
    const hue=OBST_HUE[r.theme]||0;
    for(const o of (r.obstacles||[])){
      if(o.broken||!inView(o.x,o.y,o.w,o.h))continue;
      drawObstacle(g,o,T,hue);
    }
  }

  // 楼段氛围压在所有地砖、装饰、门与障碍之上；后面的楼梯/宝箱/弹幕/敌人/玩家保持清晰
  ctx.drawImage(stageVignette(g.floor),g.camX,g.camY,VW,VH);
  drawStageMotes(g);

  if(g.lockedRoom){"""
rep(old, new)

open(P, 'wb').write(s.encode('utf-8'))
print('PATCH OK bytes %d -> %d lines %d' % (len(s0), len(s.encode('utf-8')), s.count('\n')+1))
