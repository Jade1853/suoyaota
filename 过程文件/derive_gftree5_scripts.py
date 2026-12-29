# -*- coding: utf-8 -*-
"""从 Phase 4 的实机脚本派生 Phase 5 的：改端口、改推近倍数预期、追加「按需展开」用例。"""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
P = 'D:/DIY_game/过程文件/'

def derive(src, dst, edits):
    s = open(P + src, encoding='utf-8').read()
    for old, new in edits:
        assert s.count(old) == 1, (src, old[:60], s.count(old))
        s = s.replace(old, new, 1)
    open(P + dst, 'w', encoding='utf-8', newline='\n').write(s)
    print('[OK]', dst)

TEST15 = r"""  // ---- 15. 侧枝按需展开：整树只亮主干 + 已修/可修/参悟中的秘术；点主干展开并推近 1.4 倍；F 收起 ----
  await evalExpr(`game.intro=null; storyOverlay=null; storyQueue=[]; game.realm=7;
    const jin=MISHU.filter(m=>(m.at||'general')==='jin'&&!m.pre).sort((a,b)=>a.r-b.r);
    meta.mishuLearned=Object.assign({},meta.mishuLearned||{},{[jin[0].id]:true});
    meta.mishuProgress=Object.assign({},meta.mishuProgress||{},{[jin[1].id]:mishuFull(jin[1]),[jin[2].id]:1});
    meta.gongfaProgress=Object.assign({},meta.gongfaProgress||{},{'0_jin':JINGJIE[0].full,'1_jin':JINGJIE[1].full,'2_jin':JINGJIE[2].full});
    for(const k of ['0_jin','1_jin','2_jin']){meta.gongfaLearned[k]=true;game.gongfaLearnedRun[k]=true}
    saveMeta(); openGfTree(game); 'open'`);
  await sleep(1200);
  const b0 = await evalExpr(`(()=>{const g=game,t=g.gfTree,L=gfTreeBuild(t.attr);const ms=L.nodes.filter(n=>n.kind==='ms');return{open:t.open,oa:Math.max(...t.oa),all:ms.length,shown:ms.filter(n=>gfMishuShown(g,n)).length,vis:ms.filter(n=>gfNodeVisible(g,t,n)).length,fit:+gfTreeFitZoom().toFixed(3),zoom:+t.cam.zoom.toFixed(3)}})()`);
  ok('打开时侧枝全部收起', b0.open === -1 && b0.oa === 0 && b0.vis === b0.shown, b0);
  ok('整树只亮着已修/可修/参悟中的秘术（其余藏起）', b0.shown >= 3 && b0.shown < b0.all, b0);
  await shot('shot_gf5_collapsed.png');
  const hid = await evalExpr(`(()=>{const t=game.gfTree,L=gfTreeBuild(t.attr),n=L.nodes.find(n=>n.kind==='ms'&&!gfMishuShown(game,n))||L.nodes.find(n=>n.kind==='ms');const s=gfStar(n),p=gfW2S(t,s.x,s.y);return{id:n.id,r:n.r,sx:p.x,sy:p.y,hit:(gfTreeHit(game,p.x,p.y)||{}).id||null}})()`);
  ok('收起时藏着的秘术点不到', hid.hit === null, hid);
  await clickNode(hid.r + '_jin'); await sleep(900);
  const b1 = await evalExpr(`(()=>{const t=game.gfTree,L=gfTreeBuild(t.attr),n=L.byId[${JSON.stringify(hid.id)}],s=gfNodePos(n,t.oa[n.r],gfMishuShown(game,n)),p=gfW2S(t,s.x,s.y);return{open:t.open,oa:+t.oa[${hid.r}].toFixed(2),zoom:+t.cam.zoom.toFixed(3),bz:+gfBranchZoom(t,n.r).toFixed(3),fit:+gfTreeFitZoom().toFixed(3),tw:!!t.tw,hit:(gfTreeHit(game,p.x,p.y)||{}).id||null,sel:t.sel}})()`);
  ok('点主干 → 这一层展开（展开度到 1）', b1.open === hid.r && b1.oa >= 0.9, b1);
  ok('点主干 → 镜头推近（最多 1.4 倍，这一层秘术更宽时自动少推）并停稳', b1.tw === false && Math.abs(b1.zoom - b1.bz) < 1e-3 && b1.zoom > b1.fit, b1);
  ok('展开后秘术点得到', b1.hit === hid.id, b1);
  await shot('shot_gf5_expanded.png');
  await evalExpr(`game.gfTree.sel=${JSON.stringify(hid.id)}; 'sel'`);
  await tap('f'); await sleep(800);
  const b2 = await evalExpr(`(()=>{const t=game.gfTree;return{open:t.open,sel:t.sel,zoom:+t.cam.zoom.toFixed(3),fit:+gfTreeFitZoom().toFixed(3),oa:Math.max(...t.oa)}})()`);
  ok('F → 收起侧枝、选中落回那层主干、镜头回整树', b2.open === -1 && b2.sel === hid.r + '_jin' && Math.abs(b2.zoom - b2.fit) < 1e-6 && b2.oa === 0, b2);
  await clickNode('4_jin'); await sleep(900);
  const b3 = await evalExpr(`({open:game.gfTree.open,oa:+game.gfTree.oa[4].toFixed(2)})`);
  ok('再点一下主干 → 展开', b3.open === 4 && b3.oa >= 0.9, b3);
  await clickNode('4_jin'); await sleep(900);
  const b4 = await evalExpr(`({open:game.gfTree.open,oa:+game.gfTree.oa[4].toFixed(2)})`);
  ok('再点一下已展开的主干 → 收起', b4.open === -1 && b4.oa === 0, b4);
  await tap('f'); await sleep(300);
  const lr = await evalExpr(`gfTreeBuild('jin').nodes.find(n=>n.kind==='ms'&&n.side==='L'&&!gfMishuShown(game,n)).r`);
  await evalExpr(`game.gfTree.sel='${lr}_jin'; 'sel'`);
  await tap('ArrowLeft'); await sleep(1000);
  const b5 = await evalExpr(`(()=>{const t=game.gfTree,n=t.sel&&gfTreeBuild(t.attr).byId[t.sel];return{open:t.open,sel:t.sel,kind:n&&n.kind,side:n&&n.side,r:n&&n.r,oa:+t.oa[${lr}].toFixed(2)}})()`);
  ok('收着的主干上按 ← → 展开并选到左侧第一门秘术', b5.open === lr && b5.kind === 'ms' && b5.side === 'L' && b5.r === lr && b5.oa > 0.9, b5);
  await tap('2'); await sleep(400);
  const b6 = await evalExpr(`({attr:game.gfTree.attr,open:game.gfTree.open,oa:Math.max(...game.gfTree.oa)})`);
  ok('换系 → 侧枝收起', b6.attr === 'mu' && b6.open === -1 && b6.oa === 0, b6);

  // ---- 14. 没有异常 ----"""

derive('test_gftree4.mjs', 'test_gftree5.mjs', [
    ("async function tap(k) { await key('keydown', k); await sleep(90); await key('keyup', k); await sleep(50); }",
     "// 无头 Chrome 帧率不稳：按键多按一会儿，保证至少被一帧看到\nasync function tap(k) { await key('keydown', k); await sleep(220); await key('keyup', k); await sleep(60); }"),
    ('const PORT = 9354;', 'const PORT = 9372;'),
    ("syta-chrome-gf4-", "syta-chrome-gf5-"),
    ("// 修炼树 Phase 4（星树）实机验收", "// 修炼树 Phase 5（侧枝按需展开）实机验收 = Phase 4 全部用例 + 展开/收起用例"),
    ("ok('0.7s 后镜头停在节点上', f2.tw === false && Math.abs(f2.zoom - 1.8) < 1e-3, f2);",
     "ok('0.7s 后镜头停在节点上（主干推近，最多 1.4 倍）', f2.tw === false && Math.abs(f2.zoom - (await evalExpr('gfBranchZoom(game.gfTree,5)'))) < 1e-3, f2);"),
    ("await shot('shot_gf4_focus.png');", "ok('点主干同时展开了这一层的侧枝', (await evalExpr('game.gfTree.open')) === 5, null); await shot('shot_gf5_focus.png');"),
    ("ok('按 F → 镜头回整树', f3.tw === false && Math.abs(f3.zoom - f3.fit) < 1e-6, f3);",
     "ok('按 F → 镜头回整树且侧枝收起', f3.tw === false && Math.abs(f3.zoom - f3.fit) < 1e-6 && (await evalExpr('game.gfTree.open')) === -1, f3);"),
    ("  // ---- 14. 没有异常 ----", TEST15),
    ("""  await evalExpr(`game.tutorial=false; game._tut=null; storyOverlay=null; storyQueue=[]; game.realm=3; game.lingshi=9999; paused=false; 'run'`);
  await sleep(300);
""", """  await evalExpr(`game.tutorial=false; game._tut=null; storyOverlay=null; storyQueue=[]; game.realm=3; game.lingshi=9999; paused=false; 'run'`);
  await sleep(300);
  // 游戏主循环用 try/catch 吞掉绘制异常（画面只显示「运行出错」），CDP 看不到：钩住 createRadialGradient 记下非有限参数
  await evalExpr(`(()=>{const o=CanvasRenderingContext2D.prototype.createRadialGradient;window.__gfBad=[];CanvasRenderingContext2D.prototype.createRadialGradient=function(...a){if(a.some(v=>typeof v==='number'&&!Number.isFinite(v)))window.__gfBad.push(a.map(v=>Number.isFinite(v)?+v.toFixed(1):String(v)).join(','));return o.apply(this,a)};return 'hooked'})()`);
"""),
    ("""  ok('无未捕获异常', errors.length === 0, errors.slice(0, 3));
""", """  ok('绘制参数全是有限数（游戏循环吞掉的「运行出错」也算失败）', (await evalExpr('window.__gfBad.length')) === 0, await evalExpr('window.__gfBad.slice(0,3)'));
  ok('游戏循环仍在跑', (await evalExpr('game.gfTree.time')) > 5, null);
  ok('无未捕获异常', errors.length === 0, errors.slice(0, 3));
"""),
])

SHOT = r"""  await sleep(1800);
  await shot('shot_gf5_hd_collapsed.png');
  await clickNode('2_jin'); await sleep(800);
  await shot('shot_gf5_hd_expanded.png');
  await tap('f'); await sleep(700);
"""
derive('shot_gf4.mjs', 'shot_gf5.mjs', [
    ('const PORT = 9362;', 'const PORT = 9373;'),
    ("syta-chrome-gf4-", "syta-chrome-gf5-"),
    ("""  await sleep(1800);
  await shot('shot_gf4_hd_grown.png');
  await clickNode('2_jin'); await sleep(800);
  await shot('shot_gf4_hd_focus.png');
  await tap('f'); await sleep(700);
""", SHOT),
    ("await shot('shot_gf4_hd_preview.png');", "await shot('shot_gf5_hd_preview.png');"),
    ("""  await sleep(300);
""", """  await sleep(300);
  // 游戏主循环用 try/catch 吞掉绘制异常（画面只显示「运行出错」），CDP 看不到：钩住 createRadialGradient 记下非有限参数
  await evalExpr(`(()=>{const o=CanvasRenderingContext2D.prototype.createRadialGradient;window.__gfBad=[];CanvasRenderingContext2D.prototype.createRadialGradient=function(...a){if(a.some(v=>typeof v==='number'&&!Number.isFinite(v)))window.__gfBad.push(a.map(v=>Number.isFinite(v)?+v.toFixed(1):String(v)).join(','));return o.apply(this,a)};return 'hooked'})()`);
"""),
    ("  console.log('shots done');", "  console.log('shots done'); console.log('绘制非有限参数:', JSON.stringify(await evalExpr('window.__gfBad')));"),
])
