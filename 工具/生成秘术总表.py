import io,json

d=json.load(io.open('工具/秘术数据.json',encoding='utf-8'))
MISHU=d['MISHU'];TIER=d['MISHU_TIER'];JING=d['JINGJIE']
by={m['id']:m for m in MISHU}

def tier_rank(t):return {'huang':0,'xuan':1,'di':2,'tian':3}[t]
def ls(m):
    return round(JING[m['r']]['ls']*TIER[m['t']]['ls']/10)*10
def qi(m):
    return max(1,round(JING[m['r']]['full']*TIER[m['t']]['qi']))

attrs=[('', '通用', '#c8b890'),('jin','金','#e8d48a'),('mu','木','#7fc47f'),('shui','水','#7fb8e8'),('huo','火','#e87f5f'),('tu','土','#c8a878'),('xie','邪','#b266ff')]

rows=[]
for m in MISHU:
    pre=[by[p]['n'] if p in by else p for p in (m.get('pre') or [])]
    rows.append({
        'id':m['id'],'n':m['n'],'t':m['t'],'tn':TIER[m['t']]['name'],'tc':TIER[m['t']]['color'],
        'ty':m['ty'],'tyn':'被动' if m['ty']=='p' else '主动',
        'at':m.get('at') or '','r':m['r'],'rn':JING[m['r']]['name'],
        'pre':pre,'ls':ls(m),'qi':qi(m),'cd':m.get('cd') or 0,
        'd':m['d'],'imp':bool(m.get('imp'))
    })
order={'':0,'jin':1,'mu':2,'shui':3,'huo':4,'tu':5,'xie':6}
rows.sort(key=lambda x:(order[x['at']],tier_rank(x['t']),x['r'],x['n']))

counts={t:sum(1 for m in MISHU if m['t']==t) for t in ['huang','xuan','di','tian']}
act=sum(1 for m in MISHU if m['ty']=='a');pas=len(MISHU)-act
imp=sum(1 for m in MISHU if m.get('imp'))
data=json.dumps(rows,ensure_ascii=False,separators=(',',':'))
attr_json=json.dumps([{'k':a[0],'n':a[1],'c':a[2]} for a in attrs],ensure_ascii=False)

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>锁妖塔 · 秘术总表</title>
<style>
:root{
  --bg:#0b0910;--panel:#16121d;--panel2:#1c1725;--line:#3a3244;
  --ink:#e8e0d0;--dim:#9b93a6;--gold:#d8b978;
  --huang:#cfae5e;--xuan:#8f83c4;--di:#d2643c;--tian:#cfe8ff;
}
*{box-sizing:border-box;margin:0;padding:0}
body{
  background:radial-gradient(1200px 600px at 50% -10%,#211a2b 0%,#0b0910 60%) fixed,var(--bg);
  color:var(--ink);font-family:"Noto Serif SC","Songti SC","SimSun",serif;
  padding:28px 20px 60px;min-height:100vh;
}
.wrap{max-width:1180px;margin:0 auto}
header{text-align:center;padding:18px 0 22px;border-bottom:1px solid #2c2536;position:relative}
header:after{content:"";position:absolute;left:50%;bottom:-1px;width:220px;height:1px;transform:translateX(-50%);
  background:linear-gradient(90deg,transparent,var(--gold),transparent)}
h1{font-size:30px;letter-spacing:12px;font-weight:600;color:#f3e6c8;text-indent:12px;
  text-shadow:0 0 18px rgba(216,185,120,.22)}
.sub{margin-top:10px;color:var(--dim);font-size:12.5px;letter-spacing:2px}
.stats{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;margin:20px 0 8px}
.stat{background:linear-gradient(180deg,#1d1826,#141019);border:1px solid var(--line);border-radius:8px;
  padding:10px 16px;min-width:96px;text-align:center}
.stat b{display:block;font-size:20px;color:#f0e2c0;font-weight:600;font-family:"Noto Sans SC",sans-serif}
.stat span{font-size:11px;color:var(--dim);letter-spacing:1px}
.stat.h b{color:var(--huang)}.stat.x b{color:var(--xuan)}.stat.d b{color:var(--di)}.stat.t b{color:var(--tian)}
.tierbar{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:18px 0 10px}
.tierbar div{background:#141019;border:1px solid #2f2839;border-radius:7px;padding:9px 12px;
  display:flex;gap:10px;align-items:center;font-size:11.5px;color:#8b8298;line-height:1.5}
.tierbar b{flex:none;width:24px;height:24px;border-radius:4px;display:flex;align-items:center;justify-content:center;
  font-family:"Noto Sans SC",sans-serif;font-size:13px;color:#100d14}
.tierbar .note{grid-column:1/-1;background:none;border:none;padding:0 2px;color:#6f687c;font-size:11px;letter-spacing:.5px}
.tierbar .note em{font-style:normal;color:#8a7f6c}
@media (max-width:760px){.tierbar{grid-template-columns:1fr 1fr}}

.tools{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:18px 0 14px;
  background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.group{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.group>label{font-size:11px;color:#7d7588;letter-spacing:1px;margin-right:2px}
.chip{cursor:pointer;border:1px solid #3a3244;background:#1a1522;color:#c9c0b2;font-family:inherit;
  font-size:12px;padding:5px 11px;border-radius:20px;transition:.15s;letter-spacing:.5px}
.chip:hover{border-color:#6b5c48;color:#f0e2c0}
.chip.on{background:#2a2130;border-color:var(--gold);color:#ffe9b8;box-shadow:0 0 10px rgba(216,185,120,.15)}
.chip.t-huang.on{border-color:var(--huang);color:var(--huang)}
.chip.t-xuan.on{border-color:var(--xuan);color:var(--xuan)}
.chip.t-di.on{border-color:var(--di);color:var(--di)}
.chip.t-tian.on{border-color:var(--tian);color:var(--tian)}
.search{margin-left:auto;display:flex;align-items:center;gap:6px}
.search input{background:#100d16;border:1px solid #3a3244;border-radius:20px;color:var(--ink);
  font-family:inherit;font-size:12.5px;padding:6px 14px;width:180px;outline:none}
.search input:focus{border-color:#7a6544}

.tablebox{background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:auto}
table{width:100%;border-collapse:collapse;font-size:12.5px;min-width:1020px}
thead th{position:sticky;top:0;z-index:2;background:#1a1523;color:#a99d86;font-weight:500;
  text-align:left;padding:11px 10px;border-bottom:1px solid #3a3244;font-size:11.5px;letter-spacing:1px;white-space:nowrap}
tbody tr{border-bottom:1px solid #241e2d;transition:background .12s}
tbody tr:hover{background:#1e1828}
tbody tr.off{opacity:.55}
td{padding:9px 10px;vertical-align:top;line-height:1.55}
.grp td{background:#151020;color:#9a8f7c;font-size:11px;letter-spacing:2px;padding:8px 12px;
  border-top:1px solid #2c2536;border-bottom:1px solid #2c2536}
.grp b{color:#d8c9a8;font-weight:500;letter-spacing:2px}
.grp em{font-style:normal;color:#6f687c;margin-left:8px;letter-spacing:.5px}
.seal{display:inline-flex;width:22px;height:22px;align-items:center;justify-content:center;border-radius:4px;
  font-family:"Noto Sans SC",sans-serif;font-size:12px;font-weight:700;color:#100d14}
.nm{color:#f0e6d2;font-weight:600;white-space:nowrap;font-size:13px}
.ty{color:#9b93a6;font-size:11.5px;white-space:nowrap}
.ty b{color:#cfc3ae;font-weight:500}
.rn{color:#c9bfae;white-space:nowrap}
.pre{color:#8f86a0;font-size:11.5px;max-width:190px}
.pre .miss{color:#6b6274;text-decoration:line-through dotted}
.num{font-family:"Noto Sans SC",sans-serif;color:#cfd8e8;white-space:nowrap}
.desc{color:#cfc6b6;font-family:"Noto Sans SC","Microsoft YaHei",sans-serif;font-size:12px;line-height:1.6;min-width:260px}
.tag{display:inline-block;font-size:10.5px;padding:1px 7px;border-radius:3px;white-space:nowrap;
  font-family:"Noto Sans SC",sans-serif;letter-spacing:.5px}
.tag.ok{background:rgba(127,224,176,.12);color:#7fe0b0;border:1px solid rgba(127,224,176,.28)}
.tag.no{background:rgba(150,140,160,.08);color:#8a8296;border:1px solid #3a3244}
.cd{color:#8ab6f5;font-family:"Noto Sans SC",sans-serif;font-size:11px}
.empty{padding:38px;text-align:center;color:#7d7588;font-size:13px}
footer{margin-top:22px;color:#5f586b;font-size:11px;text-align:center;letter-spacing:1px;line-height:1.9}
@media (max-width:640px){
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
    <div class="sub">锁妖塔 · 天地玄黄四阶 · 通用与六系本源</div>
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
    <div class="note"><em>掉落判定按天→地→玄→黄依次抽，抽不中才落到下一阶；前置只认具体条目，不能靠堆同阶凑数。</em></div>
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

  <div class="tablebox">
    <table>
      <thead><tr>
        <th style="width:44px">阶</th><th style="width:104px">秘术</th><th style="width:86px">类型</th>
        <th style="width:64px">境界</th><th style="width:168px">前置</th>
        <th style="width:56px">灵石</th><th style="width:46px">题数</th>
        <th>效果</th><th style="width:74px">状态</th>
      </tr></thead>
      <tbody id="tb"></tbody>
    </table>
    <div class="empty" id="empty" style="display:none">没有符合条件的秘术</div>
  </div>

  <footer>数据取自当前游戏内秘术表 · 未实装条目只存在于表中，暂不掉落也不可修炼<br>
  灵石与题数按“同境界功法 × 阶位系数”换算，实际消耗以游戏内面板为准</footer>
</div>

<script>
const ROWS=__DATA__;
const ATTRS=__ATTRS__;
const ACOL={};ATTRS.forEach(a=>ACOL[a.k]=a.c);
const ANAME={};ATTRS.forEach(a=>ANAME[a.k]=a.n);
const ORDER=['','jin','mu','shui','huo','tu','xie'];
const st={tier:'all',type:'all',attr:'all',imp:false,q:''};
const $=s=>document.querySelector(s);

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
function esc(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}

function render(){
  const tb=$('#tb');tb.innerHTML='';
  let total=0;
  ORDER.forEach(k=>{
    const list=ROWS.filter(r=>(r.at||'')===k&&show(r));
    if(!list.length)return;
    total+=list.length;
    const head=document.createElement('tr');
    head.className='grp';
    head.innerHTML='<td colspan="9"><b>'+(k?ANAME[k]+' 系':'通用')+'</b><em>'+
      (k?'本源秘术 · 需修同系功法':'不限功法 · 人人可修')+' · '+list.length+' 条</em></td>';
    tb.appendChild(head);
    list.forEach(r=>{
      const tr=document.createElement('tr');
      if(!r.imp)tr.className='off';
      const pre=r.pre.length?r.pre.map(p=>'<span class="'+(ROWS.some(x=>x.n===p&&x.imp)?'':'miss')+'">'+esc(p)+'</span>').join('<span style="color:#5f586b"> + </span>'):'<span style="color:#5f586b">无</span>';
      const cdtxt=r.ty==='a'&&r.cd?' <span style="color:#5f586b">·</span> <span class="cd">冷却 '+r.cd+'s</span>':'';
      tr.innerHTML=
        '<td><span class="seal" style="background:'+r.tc+'">'+r.tn+'</span></td>'+
        '<td class="nm">'+esc(r.n)+'</td>'+
        '<td class="ty"><b>'+r.tyn+'</b><br>'+(r.at?'<span style="color:'+(ACOL[r.at]||'#c8b890')+'">'+ANAME[r.at]+'系</span>':'通用')+'</td>'+
        '<td class="rn">'+r.rn+'期</td>'+
        '<td class="pre">'+pre+'</td>'+
        '<td class="num">'+r.ls+'</td>'+
        '<td class="num">'+r.qi+'</td>'+
        '<td class="desc">'+esc(r.d)+(cdtxt?' '+cdtxt:'')+'</td>'+
        '<td>'+(r.imp?'<span class="tag ok">已实装</span>':'<span class="tag no">仅存表</span>')+'</td>';
      tb.appendChild(tr);
    });
  });
  $('#empty').style.display=total?'none':'block';
}
render();
</script>
</body>
</html>"""

html=html.replace('__DATA__',data).replace('__ATTRS__',attr_json)
html=html.replace('__TOTAL__',str(len(MISHU)))
html=html.replace('__H__',str(counts['huang'])).replace('__X__',str(counts['xuan']))
html=html.replace('__D__',str(counts['di'])).replace('__T__',str(counts['tian']))
html=html.replace('__A__',str(act)).replace('__P__',str(pas)).replace('__I__',str(imp))
io.open('秘术总表.html','w',encoding='utf-8').write(html)
print('written',len(html),'rows',len(rows))
