# -*- coding: utf-8 -*-
import sys
root = r'D:\DIY_game'
def read(p):
    return open(p, 'rb').read().decode('utf-8')
def write(p, s):
    open(p, 'wb').write(s.encode('utf-8'))
def nl_of(s):
    return '\r\n' if '\r\n' in s else '\n'

# 1) 工作记录.md：在最新日志前插入本次条目
p = root + r'\工作记录.md'
s = read(p)
nl = nl_of(s)
anchor = '> 每条日志以「### 日期（标题）」开头，按日期倒序排列（最新在上）。' + nl + nl + '### 2026-12-24（配乐四曲内嵌、剧情台词系统、新手引导条）'
assert s.count(anchor) == 1, ('worklog anchor', s.count(anchor))
entry = nl.join([
'### 2026-12-24（每三层一段妖塔氛围：玄墨夜塔 / 月白青玉 / 朱砂金箔）',
'',
'- **来源与范围**：用户看完三版样张后指出“人物建模很好看，但地板/障碍/怪物很粗糙”，认可氛围方向并定“先做每三层的妖塔氛围变动”。本次只改 `锁妖塔.html` 的画面色调与氛围层，不重画角色、怪物、障碍贴图，不改碰撞、数值、玩法与存档；角色/怪物/弹幕/HUD 保持原样，保证战斗可读。',
'- **楼段映射**：沿用 `floorStage(f)` 的 1–3→0、4–6→1、7–9→2；在 `renderRun(g)` 开头设 `RENDER_STAGE=floorStage(g.floor)`。三段主题：A 玄墨夜塔（冷蓝黑石 + 暖灯 + 冷灵光）、B 月白青玉（青玉砖 + 顶部冷月光 + 底部薄雾）、C 朱砂金箔（朱砂石 + 琥珀暖光 + 深暗角）。',
'- **实现**：① 新增 `STAGE_ATMO` 与 `stageToneColor(hex,stage,wall)`：按原色亮度算系数（地面 `k=0.55+0.75*lum`，墙 `k=0.50+0.65*lum`），把 `T.floor`/`T.brick` 映射到楼段基色，仅保留 14%/8% 原色相；rim 取各段固定色（`#5e9fb0`/`#c7b27d`/`#d0a25b`）。② `themePal`/`floorTile`/`floorPattern` 三处缓存全部从只按 `theme` 改为 `stage@theme` 键，避免跨楼段复用旧贴图。③ `floorTile` 的 `slab()` 按楼段加少量贴图细节：A 水光/湿苔、B 玉脉、C 金屑（烤进 480×480 贴图一次，每帧不重算）。④ 新增 `stageVignette(f)`（284×160 缓存：底色罩 + 径向暗角 + 顶部光/角灯池/中心光 + B 底部薄雾）与 `drawStageMotes(g)`（A 暖尘 16 粒、B 月雾微粒 22 粒、C 上升火星 22 粒）。⑤ `renderRun` 删掉原来在房间绘制后的中性 `vignetteImg()` 调用，改在障碍循环之后、`if(g.lockedRoom)` 之前画 `stageVignette(g.floor)` 和飘尘：压住地砖/墙/门/装饰/障碍，后面的楼梯、宝箱、弹幕、敌人、玩家、特效不被压暗；低血红晕与 HUD/小地图仍在 restore 之后。',
'- **踩坑**：① 三处缓存若只按 theme 键，下到第 4 层会拿到第 1 层贴图/色板，必须把 stage 带进 key；② `RENDER_STAGE` 只在 `renderRun` 首行刷新，在渲染之外提前调用 `themePal` 打印出来的是上一帧的 stage（无逻辑影响；截图验收看渲染帧）；③ 原 `redVignetteImg` 的缓存变量名是 `REDVIG_IMG` 而不是 `RED_VIG`，补丁脚本断言失败时尚未写盘，修正锚点后一次性替换成功；④ 无头测试用 `updateRun=function(){}` 冻结战斗、渲染循环继续跑，临时浏览器 profile 自动关闭。',
'- **验证**：`node --check` 抽出主脚本（1,091,293 字符，数据块 6,759,387 字符）通过；`过程文件/test_logic.js` 102 项断言全过；`过程文件/test_browser.mjs` 无头 Chrome 回归 `ERRORS=0 LOGS=0`（开局/配乐/剧情/引导未受影响）；`过程文件/test_stage_atmo.mjs` 在无头 Chrome 实机渲染 1/4/7 层，`ERRORS=0 LOGS=0`，三张 1136×640 画布截图目检差异明显（楼层 HUD 分别为第 1/4/7 层，A 蓝黑石、B 青玉、C 朱砂 + 金边 + 火星），拼图 `art_preview/stage_atmo_compare.jpg`（单图 `art_preview/stage_A_floor1.jpg` 等）。未做真人长时间试玩与帧率基准；每帧开销为一张 284×160 叠加 + 16~22 个 1~2px 粒子，实测无报错。',
'- **备份**：`备份/游戏/锁妖塔_备份_三层氛围前.html`（写盘前 cp 在受限模式被拒，改用提权一次复制；回滚时复制回根目录即可）。本次未提交 git，等用户确认视觉后再提交。',
''
])
s2 = s.replace(anchor, '> 每条日志以「### 日期（标题）」开头，按日期倒序排列（最新在上）。' + nl + nl + entry + nl + '### 2026-12-24（配乐四曲内嵌、剧情台词系统、新手引导条）', 1)
write(p, s2)
print('worklog OK bytes', len(s.encode('utf-8')), '->', len(s2.encode('utf-8')))

# 2) 需求记录.md：末尾追加本次范围说明
p2 = root + r'\需求记录.md'
t = read(p2)
nl2 = nl_of(t)
if not t.endswith(nl2):
    t += nl2
add = nl2.join([
'## 每三层妖塔氛围（2026-12-24）',
'',
'1. 1–3 层「玄墨夜塔」、4–6 层「月白青玉」、7–9 层「朱砂金箔」，每三层换一套整体氛围；进入对应楼层自动生效，不改数值、碰撞与存档。',
'2. 每段的差别由地砖/墙体/门边的色调、径向暗角、顶部光/角灯池与飘尘（暖尘/月雾/火星）共同形成；角色、怪物、弹幕与 HUD 不被氛围层压暗，保持可读。',
'3. 本次先做氛围；地板/障碍/怪物贴图本身的质感重绘留到下一步单独拍板（用户认为人物造型本身好看）。',
''
])
t2 = t + nl2 + add
write(p2, t2)
print('req OK bytes', len(t.encode('utf-8')), '->', len(t2.encode('utf-8')))
