# -*- coding: utf-8 -*-
"""修炼树 Phase 2 补充：修炼树打开时 ESC 由修炼树自己吃掉（关树），不触发全局暂停。与法诀盘/参悟面板同一处理方式。"""
HTML = r'D:\DIY_game\锁妖塔.html'
data = open(HTML, 'rb').read()
assert b'\r\n' not in data[:1 << 20] or True
text = data.decode('utf-8')
assert '\r\n' not in text, 'expected LF file'
a = "    // 法诀盘与参悟面板优先吃掉 ESC\n    if(game&&game.fajue){game.fajue=null;e.preventDefault();return}\n"
assert text.count(a) == 1, 'anchor count ' + str(text.count(a))
ins = "    if(game&&game.gfTree){game.gfTree=null;beep(400,0.06,'triangle',0.04);e.preventDefault();return}\n"
assert text.count(ins) == 0, 'already inserted'
i = text.index(a) + len(a)
text = text[:i] + ins + text[i:]
open(HTML, 'wb').write(text.encode('utf-8'))
print('PATCH_ESC_OK')
