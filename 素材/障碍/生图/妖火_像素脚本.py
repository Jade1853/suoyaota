import math
from PIL import Image

W, H = 24, 30
BASE = 26

PAL = {
    '1': (0x7f, 0x1a, 0x0c, 255),
    '2': (0xa8, 0x25, 0x11, 255),
    '3': (0xc9, 0x38, 0x15, 255),
    '4': (0xe3, 0x51, 0x18, 255),
    '5': (0xf6, 0x70, 0x1d, 255),
    '6': (0xff, 0x99, 0x2c, 255),
    '7': (0xff, 0xba, 0x4b, 255),
    '8': (0xff, 0xd9, 0x79, 255),
    '9': (0xff, 0xef, 0xb4, 255),
    '0': (0xff, 0xfb, 0xe4, 255),
}

TOP = 5.2      # 焰尖所在行
HALF = 8.0     # 火根半宽
CX = 11.3


def half_at(y, frame):
    if y < TOP or y > BASE:
        return -1.0
    k = (y - TOP) / (BASE - TOP)
    h = HALF * (k ** 0.58)          # 上端圆头、下端立壁，正是火苗的形
    # 左侧一道起伏，避免边缘太规整
    h += 0.5 * math.sin((y - 12.0) * 0.8 + (0.0 if frame == 0 else 1.3)) * \
        math.exp(-(((y - 16.0) / 5.5) ** 2))
    if y < TOP + 3.0:      # 焰尖钝圆，留 4 像素宽的头
        h = max(h, 2.05 - 0.35 * (y - TOP))
    if y > BASE - 1.0:
        h -= (y - (BASE - 1.0)) * 1.7
    return h


def center_at(y, frame):
    k = max(0.0, (BASE - y)) / float(BASE - TOP)
    lean = 1.5 * k * k
    if frame == 1:
        lean = -1.0 * k * k + 0.6 * k
    return CX + lean


def inside(x, y, frame):
    cx, cy = x + 0.5, y + 0.5
    if cy > BASE:
        return False
    h = half_at(cy, frame)
    return h > 0 and abs(cx - center_at(cy, frame)) <= h


def noise(x, y, frame):
    n = math.sin(x * 12.9898 + y * 78.233 + frame * 3.7) * 43758.5453
    return n - math.floor(n)


def build(frame):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = img.load()
    for y in range(BASE + 1):
        xs = [x for x in range(W) if inside(x, y, frame)]
        if not xs:
            continue
        x0, x1 = min(xs), max(xs)
        mid = (x0 + x1) / 2.0
        half = max(1.0, (x1 - x0 + 1) / 2.0)
        vy = (BASE - y) / float(BASE - TOP)
        for x in xs:
            edge = any(not (0 <= x + dx < W and 0 <= y + dy <= BASE and inside(x + dx, y + dy, frame))
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if edge:
                px[x, y] = PAL['2']
                continue
            hx = 1.0 - abs((x + 0.5) - mid) / half
            heat = 0.50 * (1.0 - vy) + 0.17 * (hx ** 0.8) + 0.09
            if vy < 0.14 and hx > 0.45:      # 火根正中给一小块最亮的芯
                heat += 0.20
            heat += 0.06 * math.sin(x * 1.5 + y * 0.55 + frame * 1.7)
            heat += 0.03 * (noise(x, y, frame) - 0.5)
            heat = max(0.0, min(1.0, heat))
            for lim, k in ((0.90, '0'), (0.82, '9'), (0.70, '8'), (0.57, '7'),
                           (0.45, '6'), (0.35, '5'), (0.26, '4'), (0.18, '3'),
                           (0.09, '2')):
                if heat > lim:
                    px[x, y] = PAL[k]
                    break
            else:
                px[x, y] = PAL['1']

    for y in range(BASE + 1, H):
        t = y - (BASE + 0.5)
        half = 8.8 - t * 1.05
        for x in range(W):
            cx = x + 0.5
            jag = 0.75 * math.sin(cx * 2.3 + y) + 0.45 * math.sin(cx * 5.1)
            if abs(cx - 11.5) <= half + jag:
                if abs(cx - 11.5) > half - 1.1:
                    px[x, y] = PAL['1']
                else:
                    px[x, y] = (0x4d, 0x1e, 0x13, 255)
    coals = [(8, 28), (14, 28), (11, 29), (7, 29), (15, 29)]
    for i, (x, y) in enumerate(coals):
        px[x, y] = PAL['5'] if i % 2 == 0 else PAL['4']
    px[12, 28] = PAL['3']

    sparks = [(3, 11), (20, 10), (12, 2)] if frame == 0 else [(4, 12), (19, 8), (8, 3)]
    for (x, y) in sparks:
        if 0 <= x < W and 0 <= y < H and px[x, y][3] == 0:
            px[x, y] = PAL['6'] if y < 8 else PAL['4']
    return img


if __name__ == '__main__':
    a = build(0)
    b = build(1)
    a.save('备份/临时/fire_a.png')
    b.save('备份/临时/fire_b.png')
    sheet = Image.new('RGBA', (W * 2 + 8, H), (0x2b, 0x2a, 0x33, 255))
    sheet.paste(a, (0, 0), a)
    sheet.paste(b, (W + 8, 0), b)
    sheet.resize(((W * 2 + 8) * 9, H * 9), Image.NEAREST).save('备份/临时/fire_sheet.png')
    print('done')
