# 把《房间障碍设计器》导出的布局装进游戏
# 用法：
#   1) 在设计器里点「复制全部数据」，粘到项目根目录的 房间布局导出.txt 里（或直接存备份 json）
#   2) 运行：python 工具/导入房间布局.py
# 脚本会自动备份 锁妖塔.html，把 ROOM_LAYOUTS 整段换掉，并做一次语法检查。
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, '锁妖塔.html')
TXT = os.path.join(ROOT, '房间布局导出.txt')


def read_source():
    if len(sys.argv) > 1:
        p = sys.argv[1]
        if not os.path.isabs(p):
            p = os.path.join(ROOT, p)
        return open(p, encoding='utf-8').read(), p
    if os.path.exists(TXT):
        return open(TXT, encoding='utf-8').read(), TXT
    raise SystemExit('没找到 房间布局导出.txt。请先把设计器里「复制全部数据」的内容粘进去，'
                     '或用 python 工具/导入房间布局.py 路径/到/文件.txt')


def designs_from(text):
    """把导出文本或备份 json 统一成 [{name,cells,doors,obstacles}]"""
    text = text.strip()
    # 备份 json
    if text.startswith('{'):
        try:
            obj = json.loads(text)
            if isinstance(obj, dict) and isinstance(obj.get('designs'), list):
                return normalize(obj['designs'])
        except Exception:
            pass
    # 导出的 JS 片段：逐套切出来
    out = []
    for m in re.finditer(r"name\s*:\s*'([^']*)'([\s\S]*?)\}\s*,?\s*(?=name\s*:|\]\s*;?\s*$)", text):
        name, body = m.group(1), m.group(2)
        cells = [{'x': int(a), 'y': int(b)} for a, b in
                 re.findall(r'\{\s*x\s*:\s*(-?\d+)\s*,\s*y\s*:\s*(-?\d+)\s*\}', body)]
        obst = [{'kind': k, 'x': int(x), 'y': int(y)} for k, x, y in
                re.findall(r"kind\s*:\s*'(\w+)'\s*,\s*x\s*:\s*(-?\d+)\s*,\s*y\s*:\s*(-?\d+)", body)]
        doors = {'up': True, 'down': True, 'left': True, 'right': True}
        dm = re.search(r'doors\s*:\s*\{[^}]*up\s*:\s*(\d)[^}]*down\s*:\s*(\d)[^}]*'
                       r'left\s*:\s*(\d)[^}]*right\s*:\s*(\d)', body)
        if dm:
            doors = {k: dm.group(i + 1) == '1' for i, k in enumerate(['up', 'down', 'left', 'right'])}
        out.append({'name': name, 'cells': cells or [{'x': 0, 'y': 0}],
                    'doors': doors, 'obstacles': obst})
    if not out:
        raise SystemExit('这段文字里没读到布局，确认复制的是设计器「导出全部设计」框里的整段内容。')
    return normalize(out)


def normalize(designs):
    out = []
    for d in designs:
        cells = d.get('cells') or [{'x': 0, 'y': 0}]
        minx = min(c['x'] for c in cells)
        miny = min(c['y'] for c in cells)
        cells = sorted({(c['x'] - minx, c['y'] - miny) for c in cells})
        out.append({
            'name': d.get('name') or '布局',
            'cells': [{'x': x, 'y': y} for x, y in cells],
            'doors': d.get('doors') or {'up': True, 'down': True, 'left': True, 'right': True},
            'obstacles': d.get('obstacles') or d.get('obst') or [],
        })
    return out


def js_array(designs):
    lines = []
    for d in designs:
        cells = ','.join('{x:%d,y:%d}' % (c['x'], c['y']) for c in d['cells'])
        doors = ','.join('%s:%d' % (k, 1 if d['doors'].get(k) else 0)
                         for k in ['up', 'down', 'left', 'right'])
        obst = ','.join("{kind:'%s',x:%d,y:%d}" % (o['kind'], o['x'], o['y']) for o in d['obstacles'])
        lines.append("{name:'%s',cells:[%s],doors:{%s},obstacles:[%s]}"
                     % (d['name'].replace("'", ''), cells, doors, obst))
    return 'const ROOM_LAYOUTS=[' + ','.join(lines) + '];'


def main():
    text, src = read_source()
    designs = designs_from(text)
    html = open(GAME, encoding='utf-8').read()
    new_block = js_array(designs)
    # 只替换 ROOM_LAYOUTS 那一条 const 声明（单行，到 ]; 结束）
    m = re.search(r'const ROOM_LAYOUTS=\[.*?\];', html, re.S)
    if not m:
        raise SystemExit('锁妖塔.html 里没找到 ROOM_LAYOUTS，可能文件版本不对。')
    backup = os.path.join(ROOT, '备份', '游戏', '锁妖塔_备份_导入布局前.html')
    os.makedirs(os.path.dirname(backup), exist_ok=True)
    shutil.copy2(GAME, backup)
    html2 = html[:m.start()] + new_block + html[m.end():]
    open(GAME, 'w', encoding='utf-8').write(html2)
    print('已导入 %d 套布局（来源：%s）' % (len(designs), os.path.basename(src)))
    for d in designs:
        print('  - %s：%d 格，%d 个物件' % (d['name'], len(d['cells']), len(d['obstacles'])))
    print('备份：', backup)
    checker = os.path.join(ROOT, '备份', '临时', 'check_js.py')
    if os.path.exists(checker):
        subprocess.run([sys.executable, checker])


if __name__ == '__main__':
    main()
