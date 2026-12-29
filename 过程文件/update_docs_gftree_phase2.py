# -*- coding: utf-8 -*-
"""修炼树 Phase 2 文档补记：工作记录.md 顶部加一条日志；需求记录.md 末尾加一节；设计方案状态改为已实装。保留各文件原行尾。"""
ROOT = r'D:\DIY_game'
def rd(p): return open(p, 'rb').read().decode('utf-8')
def wr(p, s): open(p, 'wb').write(s.encode('utf-8'))
def eol_of(s): return '\r\n' if '\r\n' in s else '\n'

# ---- 工作记录.md ----
p = ROOT + r'\工作记录.md'; s = rd(p); E = eol_of(s)
anchor = '## 工作日志（新→旧）' + E
assert s.count(anchor) == 1, 'worklog anchor'
entry = [
'### 2026-12-29 修炼树 Phase 2：整棵树缩放视图（功法主干 + 秘术侧枝 + 前置连线）',
'- 背景：Phase 1 的修炼台只是「境界×属性」表格，没有连线与前置关系（上一手留的坑）。本轮按用户拍板的方案重做：范围=功法与秘术一起上树；境界=只能修当前境界及以下；视图=整棵树缩放（用户选定，未采用「一干一屏」）。',
'- 代码：新增常量 `GF_TREE_COL` / `GF_TREE` 与 `gfTreeLayout()`（世界坐标：7 列 金·木·水·通用·火·土·邪，主干 48 个节点；秘术 100 个侧枝节点按前置同侧分配、每层每侧最多 2 个；连线 127 条 = 主干 42 + 同列前置 84 + 跨列前置 1）、`gfTreeTV` / `gfTreeClampView` / `gfTreeZoom` / `gfTreeWheel` / `gfTreeHit` / `gfTreePress` / `gfTreeEnsureVisible` / `gfTreeMove`、`gfNodeStatus`（功法节点：已修 / 可修炼 / 需X期 / 异系 / 参悟中 / 已修过 / 未参悟，不能修的原因带 `why`）、`mishuNodeStatus`（秘术节点，判定顺序与 T 面板一致：境界→本源→前置）、`gfTreeTrain`（先按状态拦下并给原因，再扣灵石；修成后关树让介绍卡弹出）；重写 `openGfTree`（默认选中当前境界本系功法）/ `updateGfTree` / `drawGfTree`（视口裁剪 + 顶部缩略条 + 底部固定字号节点卡）。事件接线三处：canvas mousedown 在试炼判断之后加 `if(game.gfTree){gfTreePress(game);return}`；window wheel 的 run 分支加 `gfTreeWheel`（修炼树打开时滚轮=缩放，不切道具栏）；keydown 在「法诀盘与参悟面板优先吃掉 ESC」之后加一行，修炼树打开时 ESC 只关树、不触发全局暂停。',
'- 操作：滚轮缩放（最小 = 整树刚好放进视口 ≈0.31，最大 1.6，以鼠标位置为中心）、空白处拖动平移、点选、同一节点 320ms 内再点或按 E = 修炼、↑↓←→ 跳到该方向最近节点、1–7 跳到对应主干列、F 回当前境界、G/ESC 关闭、顶部缩略条点击跳转。',
'- 验证：备份 `备份/游戏/锁妖塔_备份_修炼树Phase2前.html`（cmp 一致）；`node --check` 两段 script 通过；无头 Chrome 实机脚本 `过程文件/test_gftree2.mjs` 37/37 通过——几何（48 主干 / 100 秘术 / 127 连线 / 同列无重叠 / 节点不出世界）、状态（未参悟→可修炼→需X期→异系；秘术缺本源/前置→可修炼）、真实事件（滚轮缩放且不切道具栏、mousedown 选中、双击修炼扣灵石并弹介绍卡、方向键 / 数字键 / E / 拖动平移 / G / ESC 均按预期）、全程无未捕获异常。截图 `过程文件/shot_gf2_open / selected / fit / zoom.png`。Phase 1 留的「`trainGongfa` 失败提示被面板冻住」已解决：失败原因直接写在修炼树底部卡上。',
'- 留坑：观感（配色、字号、连线粗细）未经用户试玩过目；秘术节点在 1.0 倍下只有 6px 字，需放大看。设计文档 `过程文件/设计分析/修炼树设计方案.md` §5 已同步为本实现。提交：本条与代码同一提交。',
'']
s = s.replace(anchor, anchor + E.join(entry), 1)
wr(p, s); print('worklog ok', 'crlf' if E == '\r\n' else 'lf')

# ---- 需求记录.md ----
p = ROOT + r'\需求记录.md'; s = rd(p); E = eol_of(s)
assert '## 修炼树 Phase 2' not in s, 'already'
sec = [
'',
'## 修炼树 Phase 2（2026-12-29 用户拍板，已实装）',
'',
'1. 范围：功法与秘术一起上树，一棵树看完所有可修项目。境界限制：只能修当前境界及以下，境界不足的节点标「需X期」。',
'2. 视图：整棵树缩放（用户在三个视图方案里选定，未采用推荐的「一干一屏」）：7 列 金·木·水·通用·火·土·邪，境界从下（炼气）到上（渡劫）；滚轮缩放、拖动平移、顶部缩略条点击跳转。',
'3. 连线即前置：主干连线 = 同系高一层；秘术侧枝连线指向它的前置秘术；跨列前置用虚线。修成后对应连线变亮变粗。',
'4. 节点状态与不能修的原因直接显示在节点与底部卡上：功法 已修 / 可修炼 / 需X期 / 异系 / 参悟中 / 已修过 / 未参悟；秘术 已修 / 可修炼 / 需X期 / 需X功法 / 缺前置 / 参悟中 / 未参悟。',
'5. 操作：点选；同一节点双击或 E 修炼；↑↓←→ 跳到该方向最近节点；1–7 跳主干列；F 回当前境界；G/ESC 关闭（ESC 不触发暂停）；修炼树打开时滚轮只缩放，不切道具栏。',
'6. 待定：观感由用户试玩后定；若嫌缩放操作复杂，可退回分页视图，规则与状态判定不丢。',
'']
if not s.endswith(E): s += E
s += E.join(sec)
wr(p, s); print('req ok', 'crlf' if E == '\r\n' else 'lf')

# ---- 设计方案状态 ----
p = ROOT + r'\过程文件\设计分析\修炼树设计方案.md'; s = rd(p)
old = '已拍板，待开工'
if old in s:
    s = s.replace(old, '已实装（Phase 2，2026-12-29），待用户试玩定观感', 1)
    wr(p, s); print('design ok')
else:
    print('design: status marker not found (skip)')
