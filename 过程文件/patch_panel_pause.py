# 修「切屏回来暂停层压在修炼台上、ESC 要按两次」：
#   1) 窗口失焦自动暂停时，修炼树 / 图鉴 / 介绍卡已经接管并冻结战斗，不再叠「暂停」层；
#   2) 法诀盘 / 参悟面板不冻结战斗（切屏仍要暂停），但暂停层压在最上面时 ESC 先掀掉暂停：法诀盘顺手收起直接回游戏，参悟面板留着。
# 用法：python 过程文件/patch_panel_pause.py   （从备份重放：python 过程文件/patch_panel_pause.py --from-backup）
import sys, shutil, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / '锁妖塔.html'
BACKUP = ROOT / '备份' / '游戏' / '锁妖塔_备份_面板暂停修复前.html'

EDITS = [
    # ---- 2) ESC：暂停层在最上面时先掀掉它（法诀盘 / 参悟面板留着） ----
    (
        "    // 法诀盘与参悟面板优先吃掉 ESC\n",
        "    // 切屏回来时「暂停」层压在最上面：法诀盘不冻结战斗，ESC 一次掀掉暂停并收起法诀盘直接回游戏；\n"
        "    // 参悟面板留着（关掉它有代价，由玩家在面板里自己决定）\n"
        "    if(paused&&game&&(game.fajue||game.meditate)){paused=false;if(game.fajue)game.fajue=null;beep(600,0.08,'triangle',0.05);e.preventDefault();return}\n"
        "    // 法诀盘与参悟面板优先吃掉 ESC\n",
    ),
    # ---- 1) 失焦自动暂停：接管战斗的面板打开时不再暂停 ----
    (
        "  if(scene==='run'&&!storyOverlay)paused=true;\n",
        "  // 修炼树 / 图鉴 / 介绍卡已经接管并冻结战斗：切屏回来不叠「暂停」层，ESC 直接关面板回游戏\n"
        "  if(scene==='run'&&!storyOverlay&&!(game&&(game.gfTree||game.mbook||game.intro)))paused=true;\n",
    ),
]


def apply(src: bytes) -> bytes:
    out = src
    for old, new in EDITS:
        n = out.count(old.encode('utf-8'))
        assert n == 1, f'期望恰好 1 处，实际 {n} 处：{old[:40]!r}'
        out = out.replace(old.encode('utf-8'), new.encode('utf-8'))
    return out


if __name__ == '__main__':
    if '--from-backup' in sys.argv:
        src = BACKUP.read_bytes()
    else:
        src = HTML.read_bytes()
        if not BACKUP.exists():
            BACKUP.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HTML, BACKUP)
            print('备份 →', BACKUP)
    patched = apply(src)
    HTML.write_bytes(patched)
    print('已写入', HTML, '字节数', len(patched))
