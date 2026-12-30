# 记录：功法参悟前置链 + 已参悟圆满卷轴拾取消散（需求记录第 34 条 + 工作记录）
import re
def patch(path, anchor, insert, before=True):
    b = open(path, 'rb').read()
    eol = '\r\n' if b.count(b'\r\n') > b.count(b'\n') // 2 else '\n'
    s = b.decode('utf-8').replace('\r\n', '\n')
    a = anchor
    assert s.count(a) == 1, (path, anchor[:40], s.count(a))
    ins = insert.replace('\n', eol)
    s = s.replace(a, (ins + a) if before else (a + ins))
    s = s.replace('\n', eol)
    open(path, 'wb').write(s.encode('utf-8'))
    print(path, 'eol', repr(eol), 'ok')

req = """34. 功法参悟前置链 + 已参悟圆满的卷轴拾取即消散（2026-12-30 用户提出"没有领悟上一部功法，这一部不能参悟；捡到已参悟的功法自动清除掉"，拍板：「领悟」= 参悟圆满；掉落表照旧；消散不给补偿）
     - 前置链：按功法所属的那一系（金/木/水/火/土/血煞）纵向连成一条链，要参悟某一境界的功法，必须先把上一境界同一系的功法参悟圆满；炼气期是链的头，没有上一部，不受限。例：想参悟《筑基·金剑诀》，先要把《炼气·金剑诀》答满
     - 参悟面板里缺上一部的卷轴，右侧用红字标出"需上一部《某某》"；按 E 会提示"需先参悟上一部《某某》"，不扣悟道值、不进答题。这一条只管参悟，修炼台不受影响（修炼台本来就要求参悟圆满，圆满了前置自然就满足了）
     - 已参悟圆满的功法卷轴：掉落表不改，照常会掉；但捡到时不进识海、不占格子，原地化作一句飘字"《某某》已参悟，卷轴消散"就没了，不给悟道值、不给灵石。进度没答满的卷轴照常拾取
     - 代码位置：锁妖塔.html 的 `gfPrevMissing(fid)`（前置判定，放在 `mishuAttrComprehended` 上面）；`updateMeditate` 功法分支按 E 的第一道检查；参悟面板列表第三种状态；`applyPickup` 功法卷轴分支开头。验收 过程文件/test_prereq.mjs
"""
if '34. 功法参悟前置链' not in open('需求记录.md',encoding='utf-8').read():
    patch('需求记录.md', '\n## 待确认事项\n', req, before=True)

work = """## 2026-12-30 功法参悟前置链，已参悟圆满的卷轴拾取即消散
- 需求：见 需求记录.md 第 34 条。用户要"没领悟上一部不能参悟下一部""捡到已参悟的功法自动清除"；三处拍板：「领悟」= 参悟圆满（和秘术前置同一口径）、掉落表照旧、消散无补偿
- 改动（锁妖塔.html，补丁 过程文件/patch_prereq.py；备份 备份/游戏/锁妖塔_备份_参悟前置链前.html）：
  - 新增 `gfPrevMissing(fid)`：炼气期返回空串；其他境界返回上一境界同系功法 id（如 `1_jin` → `0_jin`），上一部已参悟圆满则返回空串
  - `updateMeditate` 功法分支：按 E 时在"不在石室"之前先查 `gfPrevMissing`，缺上一部就写 `m.hint` 并低音提示，不动悟道值
  - `drawMeditate` 列表：卷轴右侧多一种红字状态"需上一部《炼气·金剑诀》"，其余两种（圆满可修炼 / 悟道 N/题）不变
  - `applyPickup` 功法卷轴：`gfComprehended(pk.gfid)` 为真时直接 `return true`（地上移除），推一条飘字，不 `push` 进 `gongfaInv`
- 验收：过程文件/test_prereq.mjs（无头 Chrome 真加载）15 项全过——前置判定 5 项、面板缺上一部按 E 不扣悟道并提示、上一部圆满后进答题按筑基价扣 20、已圆满卷轴拾取返回 true 且不进识海并有飘字、未圆满卷轴照常进识海、`drawMeditate` 渲染无异常；截图 过程文件/_shot_prereq/meditate.png 三行三种状态排版正常。回归 test_hall 14/14、test_break2 12/12、test_guard 9/9
- 坑：①无头测试里 `ws` 包没装，Node 24 自带全局 `WebSocket`，直接用；②测试顺序里先把 `0_jin` 设圆满再做"缺上一部"用例，会把前置放过去，用例前要 `meta.gongfaProgress={}` 重置；③`gongfaName('0_jin')` 是"炼气·金剑诀"（属性名 + 后缀），不是"炼气·金诀"
- 没做：识海里已有的、后来参悟圆满的卷轴不会自动清掉（只在拾取那一刻判断）；缺上一部的卷轴仍会拾取进识海（本局把上一部答满就能接着用）

"""
patch('工作记录.md', '## 工作日志（新→旧）\n', work, before=False)
