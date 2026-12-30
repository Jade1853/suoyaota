# 以撒原版房间怪物点位：给 build_isaac_rooms.py 的 510 间障碍房各配上同一房型的怪物格，
# 再把"无障碍房"的怪物摆法单独收成一张样式表（给非以撒布局的房间套用）
# 输出 isaac_spawns.js：const ISAAC_ROOMS={k:...,rooms:[[门掩码,障碍格...,怪物格...],...],pats:[[门掩码,[[x,y],...]],...]};
import xml.etree.ElementTree as ET, collections, json, os
XML_DIR=r'C:\Users\15350\AppData\Local\Temp\isaac_rooms\xml'
KIND={1000:'r',1003:'r',1008:'r',1009:'r',1010:'r',1011:'r',1002:'r',1001:'b',1300:'b',
      1500:'u',1490:'u',1494:'u',1495:'u',1496:'u',1497:'u',1498:'u',1499:'u',1501:'u',1400:'f',1410:'f',1940:'w',1900:'r',1901:'r'}
def mask(d): return (1 if 'U' in d else 0)|(2 if 'D' in d else 0)|(4 if 'L' in d else 0)|(8 if 'R' in d else 0)
rooms=[];seen=set();pats=[];pseen=set();pcount=collections.Counter()
for fn in ['01.basement.xml','02.cellar.xml']:
    root=ET.parse(os.path.join(XML_DIR,fn)).getroot()
    for r in root.findall('room'):
        if r.get('shape')!='1' or r.get('type')!='1': continue
        doors=set()
        for d in r.findall('door'):
            if d.get('exists')!='True': continue
            x,y=int(d.get('x')),int(d.get('y'))
            if x==-1: doors.add('L')
            elif x==13: doors.add('R')
            elif y==-1: doors.add('U')
            elif y==7: doors.add('D')
        obs=[];mons=[]
        for s in r.findall('spawn'):
            x,y=int(s.get('x')),int(s.get('y'))
            if not (1<=x<=11 and 1<=y<=5): continue
            for e in s.findall('entity'):
                t=int(e.get('type'))
                if t>=1000:
                    k=KIND.get(t)
                    if k: obs.append((x,y,k))
                elif t!=0 and t!=5 and (x,y) not in mons:
                    mons.append((x,y))
        if obs:
            key=(tuple(sorted(doors)),tuple(sorted(obs)))
            if key in seen: continue
            seen.add(key); rooms.append([mask(doors),[[x,y,k] for x,y,k in obs],[list(m) for m in mons]])
        elif mons:
            key=(tuple(sorted(doors)),tuple(mons))
            if key in pseen: continue
            pseen.add(key); pats.append([mask(doors),[list(m) for m in mons]]); pcount[len(mons)]+=1
print('障碍房',len(rooms),'其中有怪',sum(1 for r in rooms if r[2]))
print('无障碍房样式',len(pats),'怪数分布',sorted(pcount.items()))
js='const ISAAC_ROOMS={k:{r:"rock",b:"barrel",u:"urn",f:"fire",w:"web"},rooms:'+json.dumps(rooms,separators=(',',':'))+',pats:'+json.dumps(pats,separators=(',',':'))+'};\n'
open(r'D:\DIY_game\过程文件\isaac_rooms\isaac_spawns.js','w',encoding='utf-8',newline='\n').write(js)
print('js bytes',len(js.encode()))
