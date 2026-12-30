# 以撒（Repentance）Basement/Cellar 普通战斗房的怪物点位统计：只读取 XML，输出规则与 JS 表
import xml.etree.ElementTree as ET, collections, json, os, statistics as st
XML_DIR=r'C:\Users\15350\AppData\Local\Temp\isaac_rooms\xml'
NAMES={5:'拾取物',6:'Pooter',8:'Gaper',9:'Horf',10:'Fly',11:'BoomFly',12:'AttackFly',14:'Spider',23:'Charger',37:'Fatty',48:'Globin',210:'Leaper',225:'Clotty?',226:'Clotty',29:'Mulligan',33:'Horf?',56:'Host',87:'移动炸弹?',90:'Keep?',900:'Dubious',940:'Coal Spider?'}
def mask(doors):
    return (1 if 'U' in doors else 0)|(2 if 'D' in doors else 0)|(4 if 'L' in doors else 0)|(8 if 'R' in doors else 0)
GRID={1000:'decor',1002:'r',1003:'b',1004:'spiked',1005:'u',1006:'tnt',1007:'f',1008:'f2',1009:'f3',1010:'f4',1009.1:'x'}
types=collections.Counter(); perRoom=[]; multi=0; totalSpawns=0; overlap=0; doorDistM=collections.Counter(); doorDistC=collections.Counter()
adjObs=collections.Counter(); symm=0; symmEligible=0; centerD=collections.Counter(); slotCell=collections.Counter(); pickupCells=collections.Counter()
roomsAll=[]
for fn in ['01.basement.xml','02.cellar.xml']:
    root=ET.parse(os.path.join(XML_DIR,fn)).getroot()
    for rm in root.findall('room'):
        if rm.get('type')!='1':continue
        W,H=int(rm.get('width')),int(rm.get('height'))
        doors=[];dset=set()
        for d in rm.findall('door'):
            x,y=int(d.get('x')),int(d.get('y'))
            if x<0:dset.add('L');doors.append((0,y))
            elif x>=W:dset.add('R');doors.append((W-1,y))
            elif y<0:dset.add('U');doors.append((x,0))
            else:dset.add('D');doors.append((x,H-1))
        obs=set();mons=[];picks=[]
        for sp in rm.findall('spawn'):
            x,y=int(sp.get('x')),int(sp.get('y'))
            ents=sp.findall('entity')
            if len(ents)>1:multi+=1
            for e in ents:
                t=int(e.get('type'));v=int(e.get('variant'));totalSpawns+=1
                if t>=1000:obs.add((x,y));continue
                if t==5:picks.append((x,y));pickupCells[(x,y)]+=1;continue
                mons.append((x,y,t,v));types[(t,v)]+=1;slotCell[(x,y)]+=1
        for (x,y,t,v) in mons:
            if (x,y) in obs:overlap+=1
            dm=min(abs(x-dx)+abs(y-dy) for dx,dy in doors) if doors else 99
            dc=min(max(abs(x-dx),abs(y-dy)) for dx,dy in doors) if doors else 99
            doorDistM[dm]+=1;doorDistC[dc]+=1
            if any((x+ax,y+ay) in obs for ax in (-1,0,1) for ay in (-1,0,1) if ax or ay):adjObs['adj']+=1
            else:adjObs['free']+=1
            centerD[(abs(x-6),abs(y-3))]+=1
        if mons:
            ms=set((x,y) for x,y,_,_ in mons)
            if set((12-x,y) for x,y in ms)==ms:symm+=1
            symmEligible+=1
        roomsAll.append((mask(dset),sorted(obs),sorted(set((x,y) for x,y,_,_ in mons)),len(mons),int(rm.get('difficulty')),float(rm.get('weight')),fn))
        perRoom.append(len(mons))
print('房间数(普通战斗房)',len(roomsAll),'有怪房间',symmEligible,'无怪房间',len(roomsAll)-symmEligible)
print('每间怪数 分布',sorted(collections.Counter(perRoom).items()))
print('怪总数',sum(perRoom),'多实体 spawn 数',multi,'怪物与障碍同格',overlap)
print('怪到最近门的曼哈顿距离',sorted(doorDistM.items()))
print('怪到最近门的切比雪夫距离',sorted(doorDistC.items()))
print('怪贴障碍(8邻)',dict(adjObs))
print('左右对称的房间',symm,'/',symmEligible)
print('怪格到中心(6,3)的 |dx|,|dy| 前12',centerD.most_common(12))
print('最常用怪格前15',slotCell.most_common(15))
print('拾取物格前8',pickupCells.most_common(8))
print('怪物种类 前20',[(NAMES.get(t,str(t)),v,c) for (t,v),c in types.most_common(20)])
print('难度分布',sorted(collections.Counter(r[4] for r in roomsAll).items()),'权重分布',sorted(collections.Counter(r[5] for r in roomsAll).items()))
# 以撒的"一到门边一格"规则：统计 1 格贴门(切比雪夫 1)的怪有几只
print('切比雪夫<=1 的怪占比', round((doorDistC[0]+doorDistC[1])/max(1,sum(doorDistC.values())),4))
