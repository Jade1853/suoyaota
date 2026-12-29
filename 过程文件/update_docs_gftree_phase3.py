# -*- coding: utf-8 -*-
"""修炼树 Phase 3（圆球版）文档补记：工作记录.md 顶部加一条日志；需求记录.md 末尾加一节；设计方案状态同步。保留各文件原行尾。幂等：已存在则跳过。"""
ROOT = r'D:\DIY_game'
def rd(p): return open(p, 'rb').read().decode('utf-8')
def wr(p, s): open(p, 'wb').write(s.encode('utf-8'))
def eol_of(s): return '\r\n' if '\r\n' in s else '\n'

# ---- 工作记录.md ----
p = ROOT + r'\工作记录.md'; s = rd(p); E = eol_of(s)
anchor = '## 工作日志（新→旧）' + E
assert s.count(anchor) == 1, 'worklog anchor'
title = '### 2026-12-29 修炼树 Phase 3：圆球版（六球转盘 + 长树动画 + 悬停预看）'
if title not in s:
    entry = [
    title,
    '- 背景：用户在 Phase 2 交付后提出「整成圆球式的、动态的：开始只有六个球，选了之后变化出树；鼠标放在球上也能变化出树预看」，并拍板：六球围成一圈、点哪颗哪颗转到顶上并长出树；点球就展开，六系都能看，本局已定的标「本局」且只能修本系；通用秘术跟每棵树一起显示。',
    '- 代码：整段替换 Phase 2 修炼树块（`过程文件/gftree3_block.js` → `patch_gftree_phase3.py`，幂等）。新增 `GF_TREE_ATTR`（金木水火土邪）与 `gfTreeBuild(attr)`——每系一棵树 = 8 个境界主干节点 + 本系秘术 + 全部通用秘术侧枝（六棵树合计仍覆盖全部 100 个秘术，无重叠）；`gfW2S` / `gfS2W`（树根锚点 + 平移 + 缩放）、`gfTreeFitZoom` / `gfTreeFit` / `gfTreeClampView`、`gfTreeZoom`（以鼠标为中心）/ `gfTreeWheel`；转盘 `gfBallPos`（含轻微浮动）/ `gfBallAt`；`gfTreePress`（点球 = `gfTreeCommit` 换系；预看中点球 = 选定预看那颗；节点同点 320ms 内再点或 E = 修炼；空白 = 拖动）；`gfTreeCommit`（换系、默认选中当前境界、重新长树、复位视图、悬停解除待命）；`gfTreeMove`；`openGfTree` / `updateGfTree` / `drawGfTree` 重写：转盘用弹簧转向目标球（`rotV += (d*70 - rotV*9)*dt`，取最短方向），长树动画 `gfAppear`（下层先出、上层后出，侧枝再晚一点，预看时 3 倍速），悬停 0.14s 进入预看（半透明树 + 转盘转向该球 + 白环），移开切回；数字键改为 1–6 换系；F 回当前境界并复位；「本局」金环跟 `runGongfaAttr`（本局真正定下的那一系），不是当前查看的树。',
    '- 踩坑与修正（实机测出来的）：① 悬停每帧重算「鼠标下是哪颗球」，转盘转过去时球从静止的鼠标底下滑过，会一颗接一颗误触发预看、转盘来回摆——改为「鼠标动过才重新识别」（`hx/hy` 记录上次位置，位移 >3px 才重算 `bi`），预看中点球按预看那颗算；② 换系后鼠标还停在原处，转盘一转同样会误触发——`gfTreeCommit` 里把悬停解除待命（`bi=-1`，`hx/hy=当前鼠标`）；③ 树底部一行与转盘顶球只差 2px——转盘半径 34→30、中心下移 2px、树锚点上移 2px，留出 6px 间隙。',
    '- 验证：备份 `备份/游戏/锁妖塔_备份_修炼树圆球版前.html`；`node --check` 两段 script 通过；无头 Chrome 实机脚本 `过程文件/test_gftree3.mjs` 33/33 通过——几何（6 球、每树 8 主干 + 7 主干连线、通用秘术 16 每棵都有、本系秘术 14 全覆盖、无重叠、范围）、打开状态（本局球在顶、默认选中、整树适配 0.786）、长树动画顺序、点球换系 + 转盘转向、数字键、悬停预看 / 移开退出 / 本局球不预看 / 预看中点球选定、节点点选 / 双击修炼 / E 对已修节点不扣灵石给原因 / 异系标注 / 方向键 / 拖动 / 滚轮缩放且不切道具栏 / F 复位 / G 与 ESC 关闭且不暂停、全程无异常。截图 `过程文件/shot_gf3_growing / grown / huo / preview.png`。诊断脚本 `过程文件/diag_gf3.mjs` 保留了复现①的采样过程。',
    '- 留坑：整树适配 0.786 倍下节点字只有 5px，要看清得滚轮放大（与 Phase 2 相同的取舍，每棵树只有 38 个节点，放大后主干仍可见）；观感（球的大小、配色、弹簧快慢）未经用户试玩。',
    '']
    s = s.replace(anchor, anchor + E.join(entry), 1)
    wr(p, s); print('worklog ok', 'crlf' if E == '\r\n' else 'lf')
else:
    print('worklog: already')

# ---- 需求记录.md ----
p = ROOT + r'\需求记录.md'; s = rd(p); E = eol_of(s)
if '## 修炼树 Phase 3' not in s:
    sec = [
    '',
    '## 修炼树 Phase 3 · 圆球版（2026-12-29 用户提出并拍板，已实装）',
    '',
    '1. 形态：打开修炼树先是六个属性球（金木水火土邪）围成一圈，球轻微浮动，虚线轨道慢转；点哪颗球，转盘把它转到顶上，并从它那里长出一棵树（节点逐层弹出、连线逐段画出）。',
    '2. 六系都能看、都能点开；本局已定下的那一系标「本局」（金环），只能修炼本系功法，其他系节点标「异系」。',
    '3. 鼠标停在别的球上 0.14 秒：临时长出那棵树（半透明）预看，转盘也转向它；移开鼠标就切回本局树。预看中点那颗球 = 直接选定。',
    '4. 每棵树 = 该系功法主干（炼气在下、渡劫在上）+ 该系秘术侧枝 + 全部通用秘术侧枝；连线即前置；节点状态与不能修的原因与 Phase 2 相同。',
    '5. 保留：滚轮缩放（以鼠标为中心）、拖动平移、点选、双击/E 修炼、↑↓←→ 移动、F 回当前境界并复位、G/ESC 关闭；数字键改为 1–6 直接换系。',
    '6. 待定：观感（球的大小、配色、转盘快慢）由用户试玩后定；整树适配下字小，需要放大看。',
    '']
    if not s.endswith(E): s += E
    s += E.join(sec)
    wr(p, s); print('req ok', 'crlf' if E == '\r\n' else 'lf')
else:
    print('req: already')

# ---- 设计方案状态 ----
p = ROOT + r'\过程文件\设计分析\修炼树设计方案.md'; s = rd(p)
old = '已实装（Phase 2，2026-12-29），待用户试玩定观感'
if old in s:
    s = s.replace(old, '已实装（Phase 3 圆球版，2026-12-29），待用户试玩定观感', 1)
    wr(p, s); print('design ok')
else:
    print('design: status marker not found (skip)')
