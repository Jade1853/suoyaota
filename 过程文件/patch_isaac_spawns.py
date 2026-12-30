# 以撒式怪物点位：把带怪物格的 ISAAC_ROOMS 换进 HTML，加点位计算与取点逻辑（LF 断言式补丁）
import re
P='锁妖塔.html'
b=open(P,'rb').read(); s=b.decode('utf-8')
CR0=s.count('\r\n')   # 文件里本来就有 1 处 CRLF（HEAD 里也有），保持不变即可
BK='备份/游戏/锁妖塔_备份_以撒怪物点位前.html'
import os
if not os.path.exists(BK): open(BK,'wb').write(b)
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old))
    s=s.replace(old,new)
# 1. 数据表整行换掉
js=open('过程文件/isaac_rooms/isaac_spawns.js',encoding='utf-8').read().rstrip('\n')
assert js.startswith('const ISAAC_ROOMS=') and 'pats:' in js
m=re.search(r'(^const ISAAC_ROOMS=\{.*?\]\};)(\r?\n)',s,re.M|re.S); assert m and 'rooms:[' in m.group(1) and m.group(1).count('const ISAAC_ROOMS=')==1 and m.group(1).count('\n')<=1
s=s[:m.start()]+js+m.group(2)+s[m.end():]   # 数据行结尾那个 CRLF 是文件里唯一的一处，原样保留
# 2. 注释与 IIFE：带 spawns
rep("// 门掩码 U=1 D=2 L=4 R=8；坐标是以撒的 13×7 格（内圈 1..11 × 1..5），换算成像素 x=6+格×41。数据由 过程文件/isaac_rooms/build_isaac_rooms.py 生成。",
    "// 门掩码 U=1 D=2 L=4 R=8；坐标是以撒的 13×7 格（内圈 1..11 × 1..5），换算成像素 x=6+格×41。数据由 过程文件/isaac_rooms/build_isaac_rooms.py 生成。\n"
    "// 第三项是该房型自己的怪物格（2026-12-30 由 build_isaac_spawns.py 补上，340 间有怪）；pats 是以撒无障碍战斗房的 32 套怪物摆法，给非以撒布局的房间套用。")
rep("  for(const [dm,o] of ISAAC_ROOMS.rooms){","  for(const [dm,o,m] of ISAAC_ROOMS.rooms){")
rep("      obstacles:o.map(([x,y,k])=>({kind:ISAAC_ROOMS.k[k],x:6+(mirror?12-x:x)*41,y:6+y*41}))});",
    "      obstacles:o.map(([x,y,k])=>({kind:ISAAC_ROOMS.k[k],x:6+(mirror?12-x:x)*41,y:6+y*41})),\n"
    "      spawns:(m||[]).map(([x,y])=>[mirror?12-x:x,y])});")
# 3. 点位计算 + 取点（放在 freeSpot 后面）
rep("  return{x:r.cx,y:r.cy+40};\n}\n",
"""  return{x:r.cx,y:r.cy+40};\n}

// ===== 以撒式怪物点位（2026-12-30）=====
// 以撒的普通战斗房是"手摆"的：每个房型的怪物格固定写在房间数据里，和障碍一起设计，所以怪不会站在石头上，
// 也基本不贴门（Basement/Cellar 1139 间战斗房实测：怪到最近门格的曼哈顿距离 ≤1 格的只占 5%，3 格的最多）。
// 照搬两件事：① 用以撒原版房间当布局的房，直接用它自己的怪物格；② 其它布局的单格房，从以撒"无障碍房"的
// 32 套摆法里按门组合抽一套，再剔掉压障碍/贴门的格子。点用完了或一个点都不剩，才退回随机落点（同样要离门 44 像素以上）。
const SPAWN_DOOR_GAP=44;   // ≈ 一格多：门洞正前方那一格(20px)不要，隔一格(61px)可以
function doorGap(g,r,x,y){
  let best=Infinity;
  for(const d of (g.doors||[])){
    if(d.a!==r&&d.b!==r)continue;
    const dx=Math.max(d.x-x,0,x-(d.x+d.w)),dy=Math.max(d.y-y,0,y-(d.y+d.h));
    const q=Math.hypot(dx,dy);if(q<best)best=q;
  }
  return best;
}
function spawnPointOk(g,r,x,y,gap){
  if(!roomHasPoint(r,x,y))return false;
  if(!inAreas(g,x,y))return false;
  if(obstAt(g,x,y,12))return false;
  return doorGap(g,r,x,y)>=gap;
}
function freeSpotAway(g,r,margin,gap){
  for(let t=0;t<24;t++){
    const x=rand(r.x+margin,r.x+r.w-margin),y=rand(r.y+margin,r.y+r.h-margin);
    if(spawnPointOk(g,r,x,y,gap))return{x:x,y:y};
  }
  return freeSpot(g,r,margin);
}
// 以撒格（13×7 内圈）→ 本格像素中心
function cellCenter(c,cx,cy){
  return {x:c.x*CELL_W+WALL+6+cx*41+20.5,y:c.y*CELL_H+WALL+6+cy*41+20.5};
}
function computeSpawnSlots(g,r,doors){
  const cells=r.cells||[{x:r.gx,y:r.gy}];
  if(cells.length!==1)return [];          // 长厅不走点位，刷怪时退回随机落点
  const c=cells[0];
  let pts=[];
  if(r._spawnLay&&r._spawnLay.spawns&&r._spawnLay.spawns.length){
    pts=r._spawnLay.spawns.map(p=>cellCenter(c,p[0],p[1]));
  }else{
    const f=cellFaces(r,c,doors||g.doors);
    const dm=(f.up?1:0)|(f.down?2:0)|(f.left?4:0)|(f.right?8:0);
    const pool=ISAAC_ROOMS.pats.filter(p=>p[0]===dm);
    const pat=pool.length?pick(pool):pick(ISAAC_ROOMS.pats);
    // 以撒的摆法多左右对称且按"中心→对称对"排序：怪少时按顺序取前几个，站出来仍是对称的
    pts=pat[1].map(p=>cellCenter(c,p[0],p[1]));
  }
  const out=[];
  for(const p of pts)if(spawnPointOk(g,r,p.x,p.y,SPAWN_DOOR_GAP))out.push(p);
  return out;
}
// 刷怪落点：先房间自己的点位（以撒房型随机取一个；套样式的按顺序取），没了再退回离门 44 像素以上的随机点
function spawnSpot(g,r,margin){
  const sl=r.spawnSlots;
  while(sl&&sl.length){
    const ordered=r._spawnLay&&r._spawnLay.spawns&&r._spawnLay.spawns.length;
    const i=ordered?0:randi(0,sl.length-1);
    const p=sl.splice(i,1)[0];
    if(spawnPointOk(g,r,p.x,p.y,SPAWN_DOOR_GAP)&&!g.enemies.some(e=>!e.dead&&Math.hypot(e.x-p.x,e.y-p.y)<30))return p;
  }
  return freeSpotAway(g,r,margin,SPAWN_DOOR_GAP);
}
""")
# 4. genObstacles：开头清掉上次的记录，选到以撒布局时记下
rep("function genObstacles(r,doors){\n  if(r.isStart)return[];","function genObstacles(r,doors){\n  r._spawnLay=null;\n  if(r.isStart)return[];")
rep("    const lay=ROOM_LAYOUTS[layoutForCell(r,c,f,false)]||ROOM_LAYOUTS[0];\n    const clear=cellClearRects(r,c,doors);",
    "    const lay=ROOM_LAYOUTS[layoutForCell(r,c,f,false)]||ROOM_LAYOUTS[0];\n    if(lay&&lay.spawns)r._spawnLay=lay;   // 以撒原版房间：怪物也站它自己的格子\n    const clear=cellClearRects(r,c,doors);")
# 5. genFloor：障碍摆好后算点位
rep("    r.obstacles=genObstacles(r,doors);\n","    r.obstacles=genObstacles(r,doors);\n    r.spawnSlots=computeSpawnSlots(g,r,doors);\n")
# 6. 两处刷怪改走点位
rep("        const pos=freeSpot(g,r,40);\n        spawnEnemy(g,t,pos.x,pos.y,weekMul,r);","        const pos=spawnSpot(g,r,40);\n        spawnEnemy(g,t,pos.x,pos.y,weekMul,r);")
rep("    const pos=freeSpot(g,room,40);\n    spawnEnemy(g,t,pos.x,pos.y,weekMul,room);","    const pos=spawnSpot(g,room,40);\n    spawnEnemy(g,t,pos.x,pos.y,weekMul,room);")
open(P,'wb').write(s.encode('utf-8'))
print('patched, bytes',len(s.encode('utf-8')))
