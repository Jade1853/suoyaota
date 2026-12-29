# -*- coding: utf-8 -*-
"""修炼树 Phase 3（圆球版）：用 gftree3_block.js 整段替换 HTML 里的 Phase 2 修炼树块。锚点 count==1 断言，保留文件行尾。"""
ROOT = r'D:\DIY_game'
HTML = ROOT + r'\锁妖塔.html'
BLOCK = ROOT + r'\过程文件\gftree3_block.js'
data = open(HTML, 'rb').read()
crlf = b'\r\n' in data
s = data.decode('utf-8')
blk = open(BLOCK, 'rb').read().decode('utf-8').replace('\r\n', '\n')
if crlf:
    blk = blk.replace('\n', '\r\n')
    E = '\r\n'
else:
    E = '\n'
starts = ['// ===== 修炼树（Phase 2）：整棵树缩放视图', '// ===== 修炼树（Phase 3 · 圆球版）']
end_marker = 'function updateMeditate(g,dt){'
counts = [s.count(m) for m in starts]
assert sum(counts) == 1, 'start marker counts=%r' % counts
start_marker = starts[counts.index(1)]
assert s.count(end_marker) == 1, 'end marker count=%d' % s.count(end_marker)
a = s.index(start_marker)
b = s.index(end_marker)
assert a < b, 'order'
old = s[a:b]
assert 'function drawGfTree(g){' in old and ('GF_TREE_COL' in old or 'GF_TREE_ATTR' in old), 'old block shape'
new = blk.rstrip(E) + E + E
s2 = s[:a] + new + s[b:]
open(HTML, 'wb').write(s2.encode('utf-8'))
print('PATCH3_OK', 'crlf' if crlf else 'lf', len(data), '->', len(s2.encode('utf-8')), 'old', len(old), 'new', len(new))
