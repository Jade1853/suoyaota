# 功法参悟前置链 + 已参悟圆满的卷轴拾取即消散
import re, shutil
P = '锁妖塔.html'
B = '备份/游戏/锁妖塔_备份_参悟前置链前.html'
shutil.copyfile(P, B)
s = open(P, 'rb').read().decode('utf-8')
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)

# 1) 前置判定：上一境界同系功法参悟圆满才能参悟这一部；炼气期没有上一部
rep("function mishuAttrComprehended(m){",
    "// 功法参悟前置链（2026-12-30）：第 ji 境界某系功法，要先把上一境界的同系功法参悟圆满；炼气期没有上一部，不受限\n"
    "function gfPrevMissing(fid){const ji=gongfaJingjie(fid);if(ji<=0)return '';const prev=(ji-1)+'_'+gongfaAttr(fid);return gfComprehended(prev)?'':prev}\n"
    "function mishuAttrComprehended(m){")
# 2) 参悟面板：按 E 参悟时先查上一部
rep("""        }else if(!inStoneRoom(g)){
          m.hint='参悟功法需回清静石室，此处只能修炼已圆满的';m.hintT=2.2;""",
    """        }else if(gfPrevMissing(gfid)){
          m.hint='需先参悟上一部《'+gongfaName(gfPrevMissing(gfid))+'》';m.hintT=2.4;
          beep(160,0.1,'square',0.05);
        }else if(!inStoneRoom(g)){
          m.hint='参悟功法需回清静石室，此处只能修炼已圆满的';m.hintT=2.2;""")
# 3) 参悟面板列表：缺上一部的卷轴标红
rep("""      }else{
        ctx.fillStyle='#8fb4ff';
        ctx.fillText('悟道 '+JINGJIE[ji].cost+'/题',px+pw-110,y+17);
      }""",
    """      }else if(gfPrevMissing(id)){
        ctx.fillStyle='#ff8888';
        ctx.fillText('需上一部《'+gongfaName(gfPrevMissing(id))+'》',px+pw-110,y+17);
      }else{
        ctx.fillStyle='#8fb4ff';
        ctx.fillText('悟道 '+JINGJIE[ji].cost+'/题',px+pw-110,y+17);
      }""")
# 4) 拾取：已参悟圆满的卷轴不进识海，就地消散（掉落表照旧）
rep("""  if(pk.type==='gongfa'){
    if(g.gongfaInv.length>=3){""",
    """  if(pk.type==='gongfa'){
    if(gfComprehended(pk.gfid)){ // 已参悟圆满的卷轴不进识海，就地消散，不占格子
      g.fx.push({type:'text',x:pl.x,y:pl.y-16,t:1.2,text:'《'+gongfaName(pk.gfid)+'》已参悟，卷轴消散',color:'#c8c0a8'});
      sndPick();return true;
    }
    if(g.gongfaInv.length>=3){""")
open(P, 'wb').write(s.encode('utf-8'))
print('patched')
