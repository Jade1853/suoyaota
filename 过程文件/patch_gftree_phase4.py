# -*- coding: utf-8 -*-
"""修炼树 Phase 4（星树）补丁：把 锁妖塔.html 里 [// ===== 修炼树（Phase 2|3|4 … =====, function updateMeditate(g,dt){) 区间整段替换为 gftree4_block.js。
幂等：起始标记接受 Phase 2 / 3 / 4 头（三者合计必须恰好 1 处）。LF 保留。"""
import sys,io
HTML=r'D:\DIY_game\锁妖塔.html'
BLOCK=r'D:\DIY_game\过程文件\gftree4_block.js'
src=open(HTML,'rb').read()
assert b'\r\n' not in src,'HTML 不是 LF，停手'
s=src.decode('utf-8')
heads=['// ===== 修炼树（Phase 2','// ===== 修炼树（Phase 3','// ===== 修炼树（Phase 4']
idx=[s.find(h) for h in heads]
idx=[i for i in idx if i>=0]
assert len(idx)==1,f'起始标记数={len(idx)}'
a=idx[0]
b=s.find('function updateMeditate(g,dt){',a)
assert b>0,'终点没找到'
assert s.count('function updateMeditate(g,dt){')==1
block=open(BLOCK,'rb').read().decode('utf-8').replace('\r\n','\n')
if not block.endswith('\n'):block+='\n'
out=s[:a]+block+s[b:]
assert out.count('const GF_TREE_ATTR=')==1 and out.count('function drawGfTree(g){')==1 and out.count('function updateGfTree(g,dt){')==1
assert 'GF_TREE_BALLS' not in out,'旧的圆球版残留'
open(HTML,'wb').write(out.encode('utf-8'))
print('OK 写入',len(src),'->',len(out.encode('utf-8')),'bytes; 替换区间',a,b,'块长',len(block))
