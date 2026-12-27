# -*- coding: utf-8 -*-
from pathlib import Path

root = Path(r'D:\DIY_game')

def eol_of(text):
    return '\r\n' if '\r\n' in text else '\n'

# ---------- 需求记录.md ----------
p_req = root / '需求记录.md'
s = p_req.read_text(encoding='utf-8')
nl = eol_of(s)
assert '配乐、剧情与新手引导' not in s, 'requirement section already exists'
req_add = nl.join([
'',
'## 配乐、剧情与新手引导（2026-12-24 用户提出并确认方案）',
'',
'### 音乐',
'',
'1. 四首 CC0 授权配乐内嵌在 `锁妖塔.html`：主界面/轮回殿 `menu`、塔内探索 `hall`、战斗 `battle`、妖王战 `boss`。曲名、作者、来源与许可见 `素材/音乐/音频素材清单.md` 与 `素材/音乐/DOWNLOAD_INFO.json`。',
'2. 按场景自动切换：主界面/轮回殿→主界面曲，塔内常规探索→探索曲，战斗中→战斗曲，妖王战→妖王曲；切换时淡出淡入。暂停、帮助、参悟/冥想时压低音量；切到后台自动停播，回来后恢复。',
'3. 浏览器只允许用户操作后播放声音：首次点击或按键之后自动开始出声，不需要额外点“开始”按钮。',
'4. 按键：V 开关音效（原有），N 开关音乐（新增），两者分别记忆、互不影响；暂停面板与帮助面板都写明。音乐关掉后彻底静音，重新打开从原曲继续。',
'5. 浏览器不支持音频或解码失败时静默跳过，不影响游戏；配乐内嵌，双击 HTML 即用，不需要联网。',
'6. 音频清单（曲名/作者/来源/许可/处理参数/响度/哈希）见 `素材/音乐/音频素材清单.md`。',
'',
'### 剧情',
'',
'1. 定调：克制短句、旁白/你/轮回殿主三种口吻，不写长篇对话；不给主角姓名与来历、不解释半枚魂玉机制，不绑定数值选择。既有殿主开场白保留，不另起一套。',
'2. 触发点：首次开局播序章（老存档不补播）；首次死亡回殿、首次飞升各一段；第 3 层守将、第 6 层守将击败各一段；首次踏入第 4 层、首次大境界突破各一段；首次修成六属性功法的该属性首段；首次获得符箓、气血丹、清心丹、灵力丹各一条短独白。',
'3. 每段只播一次，已读记录跨存档/跨轮回保留在 `SAVE_KEY` meta 的 `story.seen`；可点/空格/回车/E 翻页，Esc 跳过整段；全屏剧情期间游戏暂停，关闭后才进入正常操作。',
'4. 回看：主界面左下“序章回顾”重看序章；帮助面板底部“重看序章”“重开新手引导”。',
'5. 境界台词对应 `JINGJIE` 的 8 个境界；功法属性取自 `gongfaAttr`；魂玉、灵石、商店不单独做剧情。',
'',
'### 新手引导',
'',
'1. 不弹窗、不暂停、不挡操作；说明条放在道具栏下方、宽度与画布一致。上行是角色独白（5 秒自动收起，可点 × 提前关）；下行是键帽 + 操作提示，保留到做完该动作。',
'2. 引导条出现时画布上移避让（`fitCanvas` 计入其高度），不遮挡玩家；剧情全屏时隐藏引导条，剧情结束继续。',
'3. 必做四步：WASD 移动 48 像素 → 鼠标左键射击 → 空格瞬身闪避 → 脱战按 T 打坐参悟，做完自动出下一步。另有按拾取进度出现：秘术释放、丹药/清心丹/灵力丹/符箓使用、货栈购物、楼梯下楼提示。',
'4. 新开局默认开启；说明条右侧“关闭引导”可收起所有提示（同存档记住），独白不受影响。帮助里“重开新手引导”会清空本存档引导完成记录、恢复提示，但不动剧情已读。暂停/关于/参悟/弹窗/妖王登场时不推进、不弹出。',
'5. 未学秘术不提示秘术，没捡到丹药不提示吃药，按实际进度一步步出现；旧存档也能正常引导。',
'',
])
s = s.rstrip('\r\n') + nl + req_add
p_req.write_text(s, encoding='utf-8', newline='')

# ---------- 工作记录.md ----------
p_log = root / '工作记录.md'
s = p_log.read_text(encoding='utf-8')
nl = eol_of(s)
anchor = '> 每条日志以「### 日期（标题）」开头，按日期倒序排列（最新在上）。' + nl + nl
assert s.count(anchor) == 1, s.count(anchor)
assert '配乐四曲内嵌' not in s, 'worklog entry already exists'
entry_lines = [
'### 2026-12-24（配乐四曲内嵌、剧情台词系统、新手引导条）',
'',
'- **需求与取舍**：用户说“还有两件事，一个是音乐的事情，一个是剧情的事情（引导，新手教程）”，在方案选择框选“整套做”。原则：不塞长篇对话、不做加法堆料；配乐只做场景切换与开关，剧情只做最短的固定台词与触发，引导不弹窗不暂停并自动避让画布。',
'- **配乐来源**：从 OpenGameArt 一手页面核实 4 首 **CC0 1.0** 曲目（无需署名，证据与哈希在 `素材/音乐/DOWNLOAD_INFO.json`，清单在 `素材/音乐/音频素材清单.md`）：主界面《Fool\'s Philosophy》（iamoneabe）、探索《Dark Cavern Ambient》第 2 版（Paul Wortmann，作者标注 continuous loop）、战斗《Frozen Desert [1:12]》（Dizzy Crow）、妖王《Epic Boss Battle》（Juhani Junkala）。**未实耳试听**，按作者说明/标签/ffprobe/ebur128/静音检测筛选；曲风匹配见清单的“未验证项”，需人耳复核。',
'- **ffmpeg 处理**：目标 96~112 kbps 单声道 44.1kHz MP3，全部实测解码无报错（`素材/音乐/内嵌版/`）：menu 1,296,605 B / 162.000s / 64,029bps / -17.9 LUFS / 峰值 -4.3 dBFS（为保整曲 162s 无缝循环且 ≤1.5MB，唯一下降到 64k）；hall 1,440,750 B / 119.997823s / 96,051bps / -24.4 LUFS / -1.5 dBFS（原下载版立体声混音削波，改用原始 OGG 第 2 版 `pan=mono|c0=0.5*c0+0.5*c1,volume=-3.5dB`，探索主音量 0.95 补偿）；battle 849,860 B / 70.743991s / 96,105bps / -18.0 LUFS / -3.7 dBFS（剪掉尾部 1.318s 静音，`volume=-6.6dB`）；boss 1,482,278 B / 123.429637s / 96,072bps / -18.0 LUFS / -5.5 dBFS（`volume=-8.5dB`）。内嵌版合计 5,069,493 B，Base64 6,759,387 字符。',
'- **BGM 引擎**：四首内嵌到主脚本前的 `window.BGM_RAW`（键 menu/hall/battle/boss）；`bgmReq` 加逻辑名映射 `{main:\'menu\',explore:\'hall\',battle:\'battle\',boss:\'boss\'}` 后异步 `decodeAudioData`；WebAudio 独立 `bgmMaster→destination`，不经过 `sfxGain`（V 与 N 分开）。`BGM_VOL={main:0.5,explore:0.95,battle:0.55,boss:0.6}`，hall 系数 0.42、dead/win/slots 系数 0.8、run 的 paused/showHelp/meditate 系数 0.35；0.9s 交叉淡化与主音量 0.6s 逼近；首次 pointerdown/keydown 解锁，blur/visibilitychange 停播并 halt，focus/可见时恢复；N 键 `toggleBgm` 写 `meta.bgm`（旧存档由 `ensureMetaExtras` 补：原有 `sfx===false` 时 bgm 默认 false，否则 true），暂停面板与帮助同步显示；任何解码失败记 `bgmFailed` 并静默跳过。`update()` 末尾 `try{bgmTick(dt)}`。',
'- **剧情系统**：`STORY_DB` 共 25 条（full 19：prologue/firstDeath/ascend/floor3Clear/floor4Enter/floor6Clear + realm_1..7 + attr_jin,mu,shui,huo,tu,xie；mono 6：firstGongfa/firstMishu/firstPill/firstQingxin/firstLingdan/firstFulu）。每人称“旁白/你/轮回殿主”，不新增主角姓名/来历，不解释魂玉机制，不绑定数值选择；既有殿主开场白原样保留。`story.seen` 存 meta（跨存档跨轮回）；`triggerStory` 只播一次，`openQueuedStory` 在每个运行帧判断 hall 或 run 非暂停且无 intro/mbook/meditate/showHelp/bossIntro 时弹出；全屏剧情 `storyOverlay` 冻结 updateRun/updateHall；鼠标点击 override、空格/回车/E 翻页、Esc 跳过；`fitCanvas` 在剧情层打开时略过（本来冻结）；help 底部“重看序章/重开新手引导”两个按钮、主界面左下“序章回顾”（仅在已看序章时出现）。',
'- **触发点**：startRun 清运行态后 `ensureStarterGuide()+triggerStory(\'prologue\')`；advanceFromMenu 从 dead/win 回殿时分别 `firstDeath/ascend`；boss 死亡时第 3/6 层 `floor3Clear/floor6Clear` 并 `requestGuide(\'stairs\')`；下到第 4 层 `floor4Enter`；`trainGongfa` 首成某属性功法 `attr_<属性>`；`trainMishu` 首次成功提示秘术引导；`breakRealm` 进入新大境界时 `realm_<g.realm>`；拾取 gongfa→firstGongfa，mishu→firstMishu + 排队秘术引导，fulu→firstFulu + 符箓引导，pill/qingxin/lingdan→对应 mono + 对应引导；商店进入/购买→shop 引导；老存档 `ensureMetaExtras(raw)` 无 `raw.story` 时置 `seen.prologue=true`，不补播。',
'- **新手引导**：`GUIDE_DEFS` 11 条 + `GUIDE_STARTERS=[\'move\',\'aim\',\'dash\',\'meditate\']`；DOM `#guideBar` 在道具栏下方，含 `#guideMono`独白行与 `#guideHintRow`键帽/文本/关闭按钮，宽 100%、随画面缩放由 `fitCanvas` 读取 `offsetHeight` 并上移/缩画布保持底部完整；`updateGuide` 每帧在 run 末尾跑，遇到 paused/storyOverlay/各弹层/bossIntro/冻结 dt<=0 时 return 不推进；move 累计实际位移 ≥48px；starter 完成自动入队下一个；side 提示排队；`meta.guide={v:1,done:{},muted:false}`，关闭引导只置 muted（同存档记忆）并清当前/队列；帮助“重开新手引导”→`resetGuide()` 清 done/muted 与运行态 `_guideMoved` 并重建 starter 队列。与旧代码接点：fireSword→aim，tryDash→dash，startMeditate→meditate，castMishu→mishu_cast，useFulu→fulu，useItem(it.type)，商店购买→shop，楼梯→stairs，拾取→各 mono/引导。',
'- **踩坑与修复**：① 起初 `bgmReq` 直接用逻辑名去查 `BGM_RAW`（键是 menu/hall），Node 测试抓出 `main` 解不出 → 加映射；② `updateGuide` 用 `g._guideCurId` 判断引导切换时重清 `_guideMoved`，否则重开新手引导后沿用旧位移直接跳过 move；③ `resetGuide` 还清 `_guidePX/_guidePY`；④ 帮助面板 V/N 说明原来太长换到下一行，缩短为 `V 开关音效 · N 开关音乐（分别记忆）`。',
'- **验证**：`node --check` 抽出主脚本通过（1,084,768 字符，数据块 6,759,387 字符）；`过程文件/test_logic.js` 逻辑/状态机/拾取集成共 102 项断言全过（缺省/老存档迁移/剧情库完整性/只播一次/seen/翻页/跳过/mono 5 秒/引导队列/48px 冻结不推进/muted/reset/BGM 状态机/解码失败/拾取排队）；无头 Chrome（`过程文件/test_browser.mjs`，独立临时 profile，跑完关闭）实测：序章 4 页真实点击后正常关闭并进入引导；WASD 右移 1 秒推进 move 并切到 aim；开火推进 aim 到 dash；帮助渲染“重看序章/重开新手引导”热区；气血丹拾取后独白行显示、5 秒后收起；N 键将 bgm 置 false 并写入 meta；resetGuide 后 done 清空回到 move；首次死亡在轮回殿弹出 firstDeath、Esc 跳过并记 seen；**四首曲目在真实浏览器 decodeAudioData 全部成功**，菜单→探索→战斗→妖王 `want/cur` 全部吻合，`ERRORS=0 LOGS=0`。目检截图 `过程文件/shot_*.png`：序章/帮助/引导条不遮挡画布。未做人耳试听，曲风贴合度、实际音量平衡、循环接缝留待用户实际试听反馈。',
'- **未决/注意**：四首中 battle 偏中东风、boss 为西式史诗管弦，是否贴合仙侠主题需听感决定；hall 成品响度偏低是避削波的保守结果；若需调整只改 `BGM_VOL` 或换内嵌数据，不动逻辑。配乐文件保留在 `素材/音乐/原始版` 与 `内嵌版`，`DOWNLOAD_INFO.json` 的记录路径可能指向临时目录，以清单说明为准。',
'',
]
entry = nl.join(entry_lines)
s = s.replace(anchor, anchor + entry, 1)
p_log.write_text(s, encoding='utf-8', newline='')

# ---------- 素材/音乐/音频素材清单.md ----------
audio_md = '''# 音频素材清单（配乐）

> 生成日期：2026-12-24。四首曲目均为 **CC0 1.0 Universal**（公共领域贡献，可自由使用、修改、再分发，无需署名；保留本表仅作出处记录）。来源均为 OpenGameArt 页面一手核实；**未实耳试听**，推荐依据作者说明、标签、`ffprobe`、静音检测与响度检测（`ebur128`/`loudnorm`）。

## 曲目与使用场景

| 游戏内代号 | 曲名 | 作者 | 来源页 | 使用场景 | 循环策略 |
|---|---|---|---|---|---|
| `main`（数据键 `menu`） | Fool's Philosophy | iamoneabe | https://opengameart.org/content/fools-philosophy | 主界面、轮回殿、结算/选择存档 | 作者标注 loopable；整曲 0–162.000s 循环 |
| `explore`（数据键 `hall`） | Dark Cavern Ambient | Paul Wortmann | https://opengameart.org/content/dark-cavern-ambient | 塔内常规探索（含暂停/帮助/参悟压低音量） | 采用第 2 版（作者："2 is a continuous loop."），整曲循环 |
| `battle` | Frozen Desert [1:12] | Dizzy Crow | https://opengameart.org/content/frozen-desert-112 | 战斗（非妖王） | 原曲 72.062s 尾部有 1.318s 静音；循环区间 [0, 70.744)s |
| `boss`（数据键 `boss`） | Boss Battle Music（WAV 内嵌 title=Epic Boss Battle） | Juhani Junkala（OGA 发布账号 SubspaceAudio） | https://opengameart.org/content/boss-battle-music | 妖王战 | 作者："Loops seamlessly!"；整曲循环 |

许可文本：CC0 1.0 Universal — https://creativecommons.org/publicdomain/zero/1.0/ 。下载时的页面原文摘录、直链、SHA256 见 `DOWNLOAD_INFO.json`。

## 内嵌成品参数（`素材/音乐/内嵌版/`）

| 代号 | 内嵌文件 | 时长 (s) | 体积 (B) | 码率 (bps) | 声道/采样率 | 集成响度 (LUFS) | 真峰值 (dBFS) | 处理链 |
|---|---|---:|---:|---:|---|---:|---:|---|
| `menu` | `内嵌版/menu.mp3` | 162.000000 | 1,296,605 | 64,029 | 单声道 44.1kHz | -17.9 | -4.3 | 原 MP3 → 单声道、`volume=-4.1dB`、`libmp3lame 64k CBR`；保留完整 162s 作循环 |
| `hall` | `内嵌版/hall.mp3` | 119.997823 | 1,440,750 | 96,051 | 单声道 44.1kHz | -24.4 | -1.5 | 原始 OGG 第 2 版 → `pan=mono\\|c0=0.5*c0+0.5*c1`、`volume=-3.5dB`、`libmp3lame 96k CBR` |
| `battle` | `内嵌版/battle.mp3` | 70.743991 | 849,860 | 96,105 | 单声道 44.1kHz | -18.0 | -3.7 | 原 MP3 截取 `-t 70.744`、`volume=-6.6dB`、单声道、`libmp3lame 96k CBR` |
| `boss` | `内嵌版/boss.mp3` | 123.429637 | 1,482,278 | 96,072 | 单声道 44.1kHz | -18.0 | -5.5 | 原 MP3（源 WAV 已转 320k）→单声道、`volume=-8.5dB`、`libmp3lame 96k CBR` |

内嵌成品合计 **5,069,493 B**（`锁妖塔.html` 内 Base64 后 `window.BGM_RAW` 为 6,759,387 字符）。四首成品均经 `ffprobe` 验证 codec=mp3、44100Hz、mono，完整解码无报错；无头 Chrome 内 `decodeAudioData` 四首全部成功。

## 原下载版（`素材/音乐/`）

| 文件 | 体积 (B) | 说明 |
|---|---:|---|
| `menu.mp3` | 6,482,642 | 原始 MP3 320 kbps、44.1kHz stereo、162.000s（仅重命名） |
| `hall.mp3` | 4,802,395 | 从 OGG 160 kbps 标称转 320 kbps CBR（立体声，混音可能削波，**勿直接内嵌**） |
| `battle.mp3` | 2,885,007 | 从 OGG 192 kbps 标称转 320 kbps CBR |
| `boss.mp3` | 4,940,471 | 从 WAV PCM s16le 1411 kbps 转 320 kbps CBR |
| `DOWNLOAD_INFO.json` | 7,250 | 下载证据（原页摘录、直链、SHA256、循环建议、转码来源）；其中 `localPath` 指向的临时目录路径仅作记录 |

## 处理说明与偏差

- **码率违规项**：计划目标 96~112 kbps；`menu` 为保住整曲 162s 无缝循环并把单曲压在约 1.3MB 内，改用了 **64 kbps**，是唯一例外（输出体积 1,296,605 B）。
- **hall 的来源与响度**：原下载版 `hall.mp3` 立体声混音可能存在削波，最终版改从原始 Ogg Vorbis 第 2 版（作者标注 continuous loop）重新处理。`pan=mono|c0=0.5*c0+0.5*c1,volume=-3.5dB` 后响度仅 -24.4 LUFS（偏低是为不动原始峰值、避免失真）；游戏里用探索主音量 0.95 与 hall 系数 0.42 播放，实际听感需人耳确认。
- **响度**：四首最终以统一目标约 -18 LUFS 为基准（menu -17.9 / battle -18.0 / boss -18.0），hall 因上述原因例外为 -24.4；峰值均低于 0 dBFS，无削波。测量命令示例：`ffmpeg -i 文件 -af ebur128=peak=true -f null -`（同时用 `loudnorm` 打印输入响度）。
- **曲风诚实评价（来自作者说明/标签，不是试听）**：menu 仅确认“oriental style VGM”，未逐项确认古筝/笛；hall 为洞窟/地牢氛围（非旋律曲）；battle 作者自述受“西方对传统中东音乐的描绘”影响（太鼓/双簧管/弦乐等），**不是东亚仙侠风**；boss 为西式史诗管弦（作者称启发自 God of War 系列），源混音很响，已压到 -18 LUFS。四首是否贴合本作仙侠基调、实际音量平衡与循环接缝观感，**均未实耳验收**，需用户在浏览器实际听一遍后反馈再决定调 `BGM_VOL` 或换曲。
- **未篡改源文件**：`素材/音乐/*.mp3` 与 `DOWNLOAD_INFO.json` 保留原样；只有 `内嵌版/*.mp3` 经过处理。`素材/音乐/` 不参与运行时加载（配乐已 Base64 内嵌进 `锁妖塔.html`），仅作出处与复现材料。

## 复现命令（ffmpeg）

```bash
# menu（64k，保留整曲）
ffmpeg -y -i "素材/音乐/menu.mp3" -af "volume=-4.1dB" -ac 1 -ar 44100 -c:a libmp3lame -b:a 64k "素材/音乐/内嵌版/menu.mp3"

# hall（需从来源页重新取得原始 OGG：dark_cavern_ambient_002.ogg）
ffmpeg -y -i "hall_dark_cavern_ambient_002.ogg" -af "pan=mono\\|c0=0.5*c0+0.5*c1,volume=-3.5dB" -ar 44100 -c:a libmp3lame -b:a 96k "素材/音乐/内嵌版/hall.mp3"

# battle（截掉尾部静音）
ffmpeg -y -t 70.744 -i "素材/音乐/battle.mp3" -af "volume=-6.6dB" -ac 1 -ar 44100 -c:a libmp3lame -b:a 96k "素材/音乐/内嵌版/battle.mp3"

# boss
ffmpeg -y -i "素材/音乐/boss.mp3" -af "volume=-8.5dB" -ac 1 -ar 44100 -c:a libmp3lame -b:a 96k "素材/音乐/内嵌版/boss.mp3"
```

完成后再把新的 mp3 用 `base64 -w0` 替换 `锁妖塔.html` 中 `window.BGM_RAW` 对应键即可（文件级替换必须原样重写，勿文本模式转码）。
'''
p_audio = root / '素材' / '音乐' / '音频素材清单.md'
p_audio.write_text(audio_md, encoding='utf-8', newline='\n')

print('DOCS_OK', p_req.stat().st_size, p_log.stat().st_size, p_audio.stat().st_size)
print('LOG_FIRST_LINES:', p_log.read_text(encoding='utf-8').splitlines()[71:74])
