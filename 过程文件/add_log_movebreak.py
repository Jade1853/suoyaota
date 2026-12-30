# 记录：修炼/突破搬进 G 修炼台（需求记录第 35 条 + 工作记录）
def patch(path, anchor, insert, before=True):
    b = open(path, 'rb').read()
    eol = '\r\n' if b.count(b'\r\n') > b.count(b'\n') // 2 else '\n'
    s = b.decode('utf-8').replace('\r\n', '\n')
    assert s.count(anchor) == 1, (path, anchor[:40], s.count(anchor))
    ins = insert.replace('\n', eol)
    s = s.replace(anchor, (ins + anchor) if before else (anchor + ins))
    open(path, 'wb').write(s.replace('\n', eol).encode('utf-8'))
    print(path, 'eol', repr(eol), 'ok')

req = """35. 修炼、注灵石、突破全部搬进 G 修炼台，T 面板只管参悟（2026-12-30 用户提出"修炼突破的东西换到 G 按键那个界面里去"）
     - T 参悟面板：按 E 只做参悟答题；对已圆满的卷轴按 E 不再修炼，改为提示"此功法/秘术已圆满，修炼请到修炼台（G 键）"，列表右侧状态由"圆满可修炼"改为"圆满 · 去 G 修炼"；面板底部的修为条、B 突破、F 注灵石整体删除；非石室的提示改为"参悟请回清静石室 · 修炼与突破在修炼台（G 键）"
     - G 修炼台：星空视口高度 258→212，底部腾出一行修为条，样式与原 T 面板一致（修为 x/需求 灵石 + 一行状态字）。按 B 或用鼠标点修为条：没满就先把灵石注进去（一次注到满或注光）；满了且当前境界功法已修成就突破；要渡劫的进阶（化神→合体→大乘→渡劫）在条上写明"渡劫 →"。突破或进入渡劫成功后修炼台自动关闭，让结算卡片弹出来
     - G 里 F 仍是"收起侧枝回整树"，不再承担注灵石；顶部提示改为"… 双击/E 修炼 · B 注灵石/突破 · …"；开局引导语改为"脱战按 T 参悟：答题攒进度；修成功法、注灵石填修为、突破都在 G 修炼台"
     - 修树修复：修炼台被 B/E 关掉时松键那一帧树已经不在，按键边沿标记没清，重开后第一下会被吞；现在 openGfTree 时把所有 _gt* 标记清零
     - 代码位置：锁妖塔.html 的 `gfDrawBreakBar`（画条）、`gfBarStep`（一步动作：注灵石或突破）、`gfTreePress` 开头（点条）、`updateGfTree` 的 `edge('b','','_gtB')`；`GF_TREE.TV.h`=212。验收 过程文件/test_break2.mjs（已改为走 G）
"""
patch('需求记录.md', '\n## 待确认事项\n', req, before=True)

work = """## 2026-12-30 修炼/注灵石/突破搬进 G 修炼台，T 面板只剩参悟
- 需求：见 需求记录.md 第 35 条。用户说"修炼突破的东西换到 G 按键那个界面里去"
- 改动（锁妖塔.html，补丁 过程文件/patch_move_break.py；备份 备份/游戏/锁妖塔_备份_突破搬进修炼台前.html）：
  - T 面板：功法/秘术两条"圆满 → 修炼"分支改成提示去修炼台；B/F 键处理、鼠标点修为条、修为条绘制块整体删除；面板副标题、非石室提示、列表状态字（圆满 · 去 G 修炼）改文案；`meditBreakBtn` 变量保留但不再赋值
  - G 修炼台：`GF_TREE.TV.h` 258→212 让出底部；新增 `gfDrawBreakBar(g)`（在 drawGfTree 末尾 restore 前画）和 `gfBarStep(g)`（满且 qualified → tryBreak，成功后 `g.gfTree=null`；否则 `meditFill`）；`gfTreePress` 开头命中 `gfBarRect` 就执行一步；`updateGfTree` 加 `edge('b','','_gtB')`；`startJie` 同时关 `g.gfTree`；顶部提示加"B 注灵石/突破"
  - 引导语 `meditate` 改为"脱战按 T 参悟：答题攒进度；修成功法、注灵石填修为、突破都在 G 修炼台"；`tryBreak` 的修为未满提示改"按 B 注入灵石"；相关注释里"打坐面板"改"修炼台"
- 验收：test_break2.mjs 全部改走 G（`openGfTree` 替代 `startMeditate`，注灵石也按 B，逐期循环里每期重开树并等条件而不是睡固定毫秒）PASS 12 / FAIL 0；回归 test_prereq 15/15、test_hall 14/14、test_guard 9/9。截图 过程文件/_shot_prereq/gtree.png（0/30，灰字"按 B 注入灵石"）、gtree_full.png（30/30，金字"按 B 突破 → 炼气中期"）、meditate.png（T 面板只剩参悟）
- 坑：①树被 B 关掉后松键那一帧 updateGfTree 不跑，`_gtB` 等边沿标记留着，重开树第一下 B 被吞——测试里表现为"第一下注灵石没反应、第二下直接突破"；修法是 openGfTree 里 `for(const k in g)if(k.startsWith('_gt'))g[k]=false`，E 淬炼后重开树同理受益。②无头测试用固定 sleep 等按键会被帧时序坑，改成轮询条件（`until`）
- 没做：T 面板里的"修炼灵石 …"底部信息行没动（只是信息展示）

"""
patch('工作记录.md', '## 工作日志（新→旧）\n', work, before=False)
