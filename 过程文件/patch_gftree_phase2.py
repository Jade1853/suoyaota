# -*- coding: utf-8 -*-
"""修炼树 Phase 2 补丁：用 过程文件/gftree_block.js 替换 Phase 1 的修炼树代码块，
并在 canvas mousedown / window wheel 两个事件里加修炼树分支。
全部以字节读写，保留原文件行尾；每个锚点断言恰好出现 1 次，否则不落盘。"""
import sys, io
ROOT = r'D:\DIY_game'
HTML = ROOT + r'\锁妖塔.html'
BLOCK = ROOT + r'\过程文件\gftree_block.js'

data = open(HTML, 'rb').read()
assert b'\x00' not in data[:4096], 'not text'
crlf = b'\r\n' in data
eol = '\r\n' if crlf else '\n'
text = data.decode('utf-8')
block = open(BLOCK, 'rb').read().decode('utf-8').replace('\r\n', '\n').rstrip('\n') + '\n'
if crlf:
    block = block.replace('\n', '\r\n')

def once(s, name):
    n = text.count(s)
    assert n == 1, f'anchor {name} count={n}'
    return text.index(s)

# 1) 替换 Phase 1 修炼树块：从块首注释行 到 updateMeditate 之前
start_marker = '// ===== 修炼树：参悟圆满即可直接修炼'
end_marker = 'function updateMeditate(g,dt){'
s = once(start_marker, 'start'); e = once(end_marker, 'end')
assert s < e
old_block = text[s:e]
for fn in ('function openGfTree(', 'function gfNodeStatus(', 'function updateGfTree(', 'function drawGfTree('):
    assert old_block.count(fn) == 1, 'old block must contain ' + fn
text = text[:s] + block + text[e:]

# 2) canvas mousedown：试炼之后、介绍卡之前，交给修炼树处理
a = "    if(game.tutorial){return}" + eol + "    if(game.intro){game.intro=null;mouse.down=false;beep(520,0.06,'triangle',0.04);return}" + eol
i = once(a, 'mousedown')
text = text[:i + len(a)] + "    if(game.gfTree){gfTreePress(game);return}" + eol + text[i + len(a):]

# 3) window wheel：run 场景分支里，修炼树打开时滚轮=缩放，不切道具栏
a = "  e.preventDefault();" + eol + "  const dir=e.deltaY>0?1:-1;" + eol
i = once(a, 'wheel')
text = text[:i + len("  e.preventDefault();" + eol)] + "  if(game.gfTree){gfTreeWheel(game.gfTree,e.deltaY);return}" + eol + text[i + len("  e.preventDefault();" + eol):]

# 4) 落盘前自检：新旧函数各定义一次
for fn in ('function openGfTree(', 'function gfTreeLayout(', 'function gfTreePress(', 'function gfTreeWheel(', 'function gfTreeHit(', 'function gfNodeStatus(', 'function mishuNodeStatus(', 'function gfTreeTrain(', 'function updateGfTree(', 'function drawGfTree('):
    assert text.count(fn) == 1, 'define count ' + fn + ' = ' + str(text.count(fn))
assert text.count('gfTreePress(game)') == 1 and text.count('gfTreeWheel(game.gfTree') == 1

out = text.encode('utf-8')
open(HTML, 'wb').write(out)
print('PATCH_OK', 'crlf' if crlf else 'lf', 'bytes', len(data), '->', len(out))
