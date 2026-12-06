import io,json,re

d=json.load(io.open('工具/秘术数据.json',encoding='utf-8'))
MISHU=d['MISHU'];TIER=d['MISHU_TIER'];JING=d['JINGJIE']
by={m['id']:m for m in MISHU}

def tier_rank(t):return {'huang':0,'xuan':1,'di':2,'tian':3}[t]
def ls(m):return round(JING[m['r']]['ls']*TIER[m['t']]['ls']/10)*10
def qi(m):return max(1,round(JING[m['r']]['full']*TIER[m['t']]['qi']))

def fmt_num(v):
    r=round(v*10)/10
    return str(int(round(r))) if abs(r-round(r))<0.05 else ('%.1f'%r)

def scale_text(text,realm):
    K=1+0.12*realm
    out=re.sub(r'(\d+(?:\.\d+)?)\s*倍攻击',lambda m:fmt_num(float(m.group(1))*K)+'倍攻击',text)
    def rep(m):
        pre,n=m.group(1),m.group(2)
        if re.search(r'耗|代价|移速\s*-|降低|损失',pre):return m.group(0)
        return pre+fmt_num(float(n)*K)+'%'
    out=re.sub(r'([^，。；、]{0,5})(\d+(?:\.\d+)?)%',rep,out)
    return out

attrs=[('', '通用', '#c8b890'),('jin','金','#e8d48a'),('mu','木','#7fc47f'),('shui','水','#7fb8e8'),('huo','火','#e87f5f'),('tu','土','#c8a878'),('xie','邪','#b266ff')]
order={'':0,'jin':1,'mu':2,'shui':3,'huo':4,'tu':5,'xie':6}

rows=[]
for m in MISHU:
    pre=[by[p]['n'] if p in by else p for p in (m.get('pre') or [])]
    pre_imp=[bool(by[p].get('imp')) if p in by else False for p in (m.get('pre') or [])]
    rows.append({
        'id':m['id'],'n':m['n'],'t':m['t'],'tn':TIER[m['t']]['name'],'tc':TIER[m['t']]['color'],
        'ty':m['ty'],'tyn':'被动' if m['ty']=='p' else '主动',
        'at':m.get('at') or '','r':m['r'],'rn':JING[m['r']]['name'],
        'pre':pre,'preImp':pre_imp,'ls':ls(m),'qi':qi(m),'cd':m.get('cd') or 0,
        'd':m['d'],'imp':bool(m.get('imp')),
        'rows':[scale_text(m['d'],r) for r in range(len(JING))]
    })
rows.sort(key=lambda x:(order[x['at']],tier_rank(x['t']),x['r'],x['n']))

counts={t:sum(1 for m in MISHU if m['t']==t) for t in ['huang','xuan','di','tian']}
act=sum(1 for m in MISHU if m['ty']=='a');pas=len(MISHU)-act
imp=sum(1 for m in MISHU if m.get('imp'))
data=json.dumps(rows,ensure_ascii=False,separators=(',',':'))
attr_json=json.dumps([{'k':a[0],'n':a[1],'c':a[2]} for a in attrs],ensure_ascii=False)
realm_json=json.dumps([j['name'] for j in JING],ensure_ascii=False)

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>锁妖塔 · 秘术总表</title>
<style>
:root{
  --bg:#0b0910;--panel:#16121d;--line:#3a3244;
  --ink:#e8e0d0;--dim:#9b93a6;--gold:#d8b978;
  --huang:#cfae5e;--xuan:#8f83c4;--di:#d2643c;--tian:#cfe8ff;
}
*{box-sizing:border-box;margin:0;padding:0}
body{
  background:radial-gradient(1200px 600px at 50% -10%,#211a2b 0%,#0b0910 60%) fixed,var(--bg);
  color:var(--ink);font-family:"Noto Serif SC","Songti SC","SimSun",serif;
  padding:26px 18px 60px;min-height:100vh;
}
.wrap{max-width:1180px;margin:0 auto}
header{text-align:center;padding:16px 0 20px;border-bottom:1px solid #2c2536;position:relative}
header:after{content:"";position:absolute;left:50%;bottom:-1px;width:220px;height:1px;transform:translateX(-50%);
  background:linear-gradient(90deg,transparent,var(--gold),transparent)}
h1{font-size:29px;letter-spacing:12px;font-weight:600;color:#f3e6c8;text-indent:12px;
  text-shadow:0 0 18px rgba(216,185,120,.22)}
.sub{margin-top:9px;color:var(--dim);font-size:12.5px;letter-spacing:2px}
.stats{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin:18px 0 6px}
.stat{background:linear-gradient(180deg,#1d1826,#141019);border:1px solid var(--line);border-radius:8px;
  padding:9px 15px;min-width:88px;text-align:center}
.stat b{display:block;font-size:19px;color:#f0e2c0;font-weight:600;font-family:"Noto Sans SC",sans-serif}
.stat span{font-size:10.5px;color:var(--dim);letter-spacing:1px}
.stat.h b{color:var(--huang)}.stat.x b{color:var(--xuan)}.stat.d b{color:var(--di)}.stat.t b{color:var(--tian)}

.tierbar{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:16px 0 10px}
.tierbar div{background:#141019;border:1px solid #2f2839;border-radius:7px;padding:9px 12px;
  display:flex;gap:10px;align-items:center;font-size:11.5px;color:#8b8298;line-height:1.5}
.tierbar b{flex:none;width:24px;height:24px;border-radius:4px;display:flex;align-items:center;justify-content:center;
  font-family:"Noto Sans SC",sans-serif;font-size:13px;color:#100d14}
.tierbar .note{grid-column:1/-1;background:none;border:none;padding:0 2px;color:#6f687c;font-size:11px;letter-spacing:.5px}
.tierbar .note em{font-style:normal;color:#8a7f6c}

.tools{display:flex;flex-wrap:wrap;gap:9px;align-items:center;margin:14px 0 16px;
  background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:11px 13px}
.group{display:flex;gap:5px;align-items:center;flex-wrap:wrap}
.group>label{font-size:11px;color:#7d7588;letter-spacing:1px;margin-right:2px}
.chip{cursor:pointer;border:1px solid #3a3244;background:#1a1522;color:#c9c0b2;font-family:inherit;
  font-size:12px;padding:4px 10px;border-radius:20px;transition:.15s;letter-spacing:.5px}
.chip:hover{border-color:#6b5c48;color:#f0e2c0}
.chip.on{background:#2a2130;border-color:var(--gold);color:#ffe9b8;box-shadow:0 0 10px rgba(216,185,120,.15)}
.chip.t-huang.on{border-color:var(--huang);color:var(--huang)}
.chip.t-xuan.on{border-color:var(--xuan);color:var(--xuan)}
.chip.t-di.on{border-color:var(--di);color:var(--di)}
.chip.t-tian.on{border-color:var(--tian);color:var(--tian)}
.search{margin-left:auto;display:flex;align-items:center;gap:6px}
.search input{background:#100d16;border:1px solid #3a3244;border-radius:20px;color:var(--ink);
  font-family:inherit;font-size:12.5px;padding:6px 14px;width:190px;outline:none}
.search input:focus{border-color:#7a6544}

.grp-title{display:flex;align-items:baseline;gap:10px;margin:22px 0 10px;padding-bottom:6px;
  border-bottom:1px solid #2c2536}
.grp-title b{font-size:15px;color:#e0d3b4;letter-spacing:3px;font-weight:600}
.grp-title i{font-style:normal;font-size:11px;color:#6f687c;letter-spacing:.5px}
.grp-title span{margin-left:auto;font-size:11px;color:#6f687c}

.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.card{background:linear-gradient(180deg,#191523,#141019);border:1px solid #322b3d;border-radius:9px;
  padding:13px 15px 11px;position:relative;overflow:hidden;transition:border-color .15s}
.card:before{content:"";position:absolute;left:0;top:0;bottom:0;width:2px;background:var(--tc,#3a3244);opacity:.75}
.card:hover{border-color:#4b4159}
.card.off{opacity:.62}
.c-head{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.seal{flex:none;width:23px;height:23px;border-radius:4px;display:flex;align-items:center;justify-content:center;
  font-family:"Noto Sans SC",sans-serif;font-size:12px;font-weight:700;color:#100d14}
.c-name{font-size:14px;color:#f2e8d4;font-weight:600;letter-spacing:.5px}
.c-type{font-size:11px;color:#8f8798;letter-spacing:.5px}
.c-type b{color:#c9bfae;font-weight:500}
.c-cost{margin-left:auto;font-size:11px;color:#8f8798;font-family:"Noto Sans SC",sans-serif;white-space:nowrap}
.c-cost b{color:#cfd8e8;font-weight:500}
.c-cond{margin-top:8px;display:flex;flex-wrap:wrap;gap:4px 16px;font-size:11.5px;color:#8b8298}
.c-cond span b{color:#c9bfae;font-weight:500}
.c-effect{margin-top:9px;padding:8px 10px;background:rgba(10,8,14,.5);border-radius:6px;
  font-family:"Noto Sans SC","Microsoft YaHei",sans-serif;font-size:12px;line-height:1.65;color:#ddd4c4}
.c-effect .cd{color:#8ab6f5;font-size:11px;margin-left:6px;white-space:nowrap}
.tag{display:inline-block;font-size:10px;padding:1px 6px;border-radius:3px;
  font-family:"Noto Sans SC",sans-serif;letter-spacing:.5px;vertical-align:2px}
.tag.ok{background:rgba(127,224,176,.12);color:#7fe0b0;border:1px solid rgba(127,224,176,.28)}
.tag.no{background:rgba(150,140,160,.08);color:#8a8296;border:1px solid #3a3244}
details{margin-top:7px}
summary{cursor:pointer;font-size:11px;color:#7f9ac0;letter-spacing:.5px;outline:none;user-select:none}
summary:hover{color:#a8c4ea}
summary::-webkit-details-marker{display:none}
summary:before{content:"▸ ";font-size:9px}
details[open] summary:before{content:"▾ "}
.realms{margin-top:7px;display:grid;grid-template-columns:1fr;gap:2px}
.realms div{display:flex;gap:8px;font-size:11.5px;line-height:1.5;color:#9a92a4}
.realms div b{flex:none;width:44px;color:#7f7788;font-weight:500}
.pre-miss{color:#6b6274;text-decoration:line-through dotted}
.empty{padding:40px;text-align:center;color:#7d7588;font-size:13px}
footer{margin-top:24px;color:#5f586b;font-size:11px;text-align:center;letter-spacing:1px;line-height:1.9}
@media (max-width:820px){
  .grid{grid-template-columns:1fr}
  .tierbar{grid-template-columns:1fr 1fr}
  h1{font-size:22px;letter-spacing:8px}
  .search{margin-left:0;width:100%}
  .search input{flex:1;width:auto}
}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>秘术总表</h1>
    <div class="sub">锁妖塔 · 天地玄黄四阶 · 通用与六系本源 · 共 __TOTAL__ 条</div>
  </header>

  <div class="stats">
    <div class="stat"><b>__TOTAL__</b><span>总条数</span></div>
    <div class="stat h"><b>__H__</b><span>黄阶</span></div>
    <div class="stat x"><b>__X__</b><span>玄阶</span></div>
    <div class="stat d"><b>__D__</b><span>地阶</span></div>
    <div class="stat t"><b>__T__</b><span>天阶</span></div>
    <div class="stat"><b>__A__ / __P__</b><span>主动 / 被动</span></div>
    <div class="stat"><b>__I__</b><span>已实装</span></div>
  </div>

  <div class="tierbar">
    <div><b style="background:var(--huang)">黄</b><span>掉落 100%<br>灵石 ×1.0 · 题数 ×1.0<br>炼气～筑基</span></div>
    <div><b style="background:var(--xuan)">玄</b><span>掉落 60%<br>灵石 ×1.5 · 题数 ×1.2<br>金丹～元婴</span></div>
    <div><b style="background:var(--di)">地</b><span>掉落 25%<br>灵石 ×2.2 · 题数 ×1.5<br>化神～合体</span></div>
    <div><b style="background:var(--tian)">天</b><span>掉落 8%<br>灵石 ×3.2 · 题数 ×1.8<br>大乘～渡劫 · 6 层起</span></div>
    <div class="note"><em>效果随境界提升：伤害倍率与正向百分比按 K = 1 + 0.12 × 境界放大，冷却、半径、持续、层数不变。前置只认具体条目，高阶必须压着低一阶修。</em></div>
  </div>

  <div class="tools">
    <div class="group" id="fTier">
      <label>阶位</label>
      <button class="chip on" data-v="all">全部</button>
      <button class="chip t-huang" data-v="huang">黄</button>
      <button class="chip t-xuan" data-v="xuan">玄</button>
      <button class="chip t-di" data-v="di">地</button>
      <button class="chip t-tian" data-v="tian">天</button>
    </div>
    <div class="group" id="fType">
      <label>类型</label>
      <button class="chip on" data-v="all">全部</button>
      <button class="chip" data-v="a">主动</button>
      <button class="chip" data-v="p">被动</button>
    </div>
    <div class="group" id="fAttr">
      <label>属性</label>
      <button class="chip on" data-v="all">全部</button>
      <button class="chip" data-v="none">通用</button>
      <button class="chip" data-v="jin">金</button>
      <button class="chip" data-v="mu">木</button>
      <button class="chip" data-v="shui">水</button>
      <button class="chip" data-v="huo">火</button>
      <button class="chip" data-v="tu">土</button>
      <button class="chip" data-v="xie">邪</button>
    </div>
    <div class="group">
      <label>状态</label>
      <button class="chip" data-v="imp" id="fImp">只看已实装</button>
    </div>
    <div class="search"><input id="q" placeholder="搜名称 / 效果 / 前置"></div>
  </div>

  <div id="list"></div>
  <div class="empty" id="empty" style="display:none">没有符合条件的秘术</div>

  <footer>数据取自当前游戏内秘术表 · 未实装条目只存在于表中，暂不掉落也不可修炼<br>
  “各境界效果”由描述按境界系数换算，冷却与范围不随境界变化</footer>
</div>

<script>
const ROWS=__DATA__;
const ATTRS=__ATTRS__;
const REALMS=__REALMS__;
const ACOL={},ANAME={};ATTRS.forEach(a=>{ACOL[a.k]=a.c;ANAME[a.k]=a.n});
const ORDER=['','jin','mu','shui','huo','tu','xie'];
const GROUP_DESC={'':'不限功法 · 人人可修','jin':'本源秘术 · 需修同系功法','mu':'本源秘术 · 需修同系功法','shui':'本源秘术 · 需修同系功法','huo':'本源秘术 · 需修同系功法','tu':'本源秘术 · 需修同系功法','xie':'本源秘术 · 需修同系功法'};
const st={tier:'all',type:'all',attr:'all',imp:false,q:''};
const $=s=>document.querySelector(s);
function esc(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}

function chipGroup(id,key){
  document.querySelectorAll('#'+id+' .chip').forEach(b=>{
    b.onclick=()=>{
      document.querySelectorAll('#'+id+' .chip').forEach(x=>x.classList.remove('on'));
      b.classList.add('on');st[key]=b.dataset.v;render();
    };
  });
}
chipGroup('fTier','tier');chipGroup('fType','type');chipGroup('fAttr','attr');
$('#fImp').onclick=function(){st.imp=!st.imp;this.classList.toggle('on',st.imp);render()};
$('#q').oninput=function(){st.q=this.value.trim();render()};

function show(r){
  if(st.tier!=='all'&&r.t!==st.tier)return false;
  if(st.type!=='all'&&r.ty!==st.type)return false;
  if(st.attr!=='all'){
    if(st.attr==='none'){if(r.at)return false}
    else if(r.at!==st.attr)return false;
  }
  if(st.imp&&!r.imp)return false;
  if(st.q){
    const s=(r.n+r.d+r.rn+r.pre.join('')+r.tyn+ANAME[r.at||'']).toLowerCase();
    if(s.indexOf(st.q.toLowerCase())<0)return false;
  }
  return true;
}

function card(r){
  const pre=r.pre.length
    ? r.pre.map((p,i)=>'<span class="'+(r.preImp[i]?'':'pre-miss')+'">'+esc(p)+'</span>').join('<span style="color:#5f586b"> + </span>')
    : '<span style="color:#5f586b">无</span>';
  const cd=r.ty==='a'&&r.cd?'<span class="cd">冷却 '+r.cd+' 秒</span>':'';
  const rows=r.rows.map((t,i)=>'<div><b>'+REALMS[i]+'期</b><span>'+esc(t)+'</span></div>').join('');
  return '<article class="card'+(r.imp?'':' off')+'" style="--tc:'+r.tc+'">'+
    '<div class="c-head">'+
      '<span class="seal" style="background:'+r.tc+'">'+r.tn+'</span>'+
      '<span class="c-name">'+esc(r.n)+'</span>'+
      '<span class="c-type"><b>'+r.tyn+'</b> · '+(r.at?ANAME[r.at]+'系':'通用')+'</span>'+
      (r.imp?'':'<span class="tag no">仅存表</span>')+
      '<span class="c-cost">灵石 <b>'+r.ls+'</b> · '+r.qi+' 题</span>'+
    '</div>'+
    '<div class="c-cond">'+
      '<span>境界 <b>'+r.rn+'期</b></span>'+
      '<span>前置 <b>'+pre+'</b></span>'+
    '</div>'+
    '<div class="c-effect">'+esc(r.d)+cd+'</div>'+
    '<details><summary>各境界效果</summary><div class="realms">'+rows+'</div></details>'+
  '</article>';
}

function render(){
  const box=$('#list');let html='',total=0;
  ORDER.forEach(k=>{
    const list=ROWS.filter(r=>(r.at||'')===k&&show(r));
    if(!list.length)return;
    total+=list.length;
    html+='<div class="grp-title"><b>'+(k?ANAME[k]+' 系':'通用')+'</b><i>'+GROUP_DESC[k]+'</i><span>'+list.length+' 条</span></div>';
    html+='<div class="grid">'+list.map(card).join('')+'</div>';
  });
  box.innerHTML=html;
  $('#empty').style.display=total?'none':'block';
}
render();
</script>
</body>
</html>"""

html=html.replace('__DATA__',data).replace('__ATTRS__',attr_json).replace('__REALMS__',realm_json)
html=html.replace('__TOTAL__',str(len(MISHU)))
html=html.replace('__H__',str(counts['huang'])).replace('__X__',str(counts['xuan']))
html=html.replace('__D__',str(counts['di'])).replace('__T__',str(counts['tian']))
html=html.replace('__A__',str(act)).replace('__P__',str(pas)).replace('__I__',str(imp))
io.open('秘术总表.html','w',encoding='utf-8').write(html)
print('written',len(html),'rows',len(rows))
