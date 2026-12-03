import math
from PIL import Image

W, H = 24, 30

PAL = [
    (0x3a, 0x16, 0x0e),  # 0 焦黑
    (0x6b, 0x17, 0x0b),  # 1 暗红（外轮廓）
    (0x9c, 0x22, 0x10),  # 2 红
    (0xc4, 0x33, 0x14),  # 3 赤
    (0xdf, 0x4d, 0x17),  # 4 橙红
    (0xf1, 0x6b, 0x1b),  # 5 橙
    (0xff, 0x96, 0x28),  # 6 亮橙
    (0xff, 0xb8, 0x45),  # 7 琥珀
    (0xff, 0xd7, 0x73),  # 8 亮黄
    (0xff, 0xee, 0xb0),  # 9 淡黄
    (0xff, 0xfb, 0xe2),  # 10 焰心
]

# 三束火舌：主焰（高）、左舌（矮）、右舌（中）
LOBES = [
    dict(
        spine=[(11.6, 27.0), (11.9, 23.5), (11.3, 20.0), (10.6, 16.2),
               (10.9, 12.8), (10.2, 9.6), (10.7, 6.6), (9.9, 4.2), (10.1, 2.6)],
        radii=[7.3, 6.9, 6.0, 5.1, 4.2, 3.3, 2.5, 1.6, 0.9],
        pow=1.0,
    ),
    dict(
        spine=[(6.4, 26.0), (6.0, 22.5), (5.4, 19.2), (5.0, 16.2),
               (5.4, 13.6), (4.9, 11.6)],
        radii=[4.0, 3.4, 2.8, 2.2, 1.5, 0.8],
        pow=0.86,
    ),
    dict(
        spine=[(16.8, 26.0), (17.4, 22.6), (18.1, 19.4), (18.4, 16.4),
               (18.0, 13.8), (18.6, 11.9)],
        radii=[4.0, 3.4, 2.7, 2.1, 1.5, 0.8],
        pow=0.9,
    ),
]


def seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    L2 = vx * vx + vy * vy
    t = 0 if L2 == 0 else max(0.0, min(1.0, (wx * vx + wy * vy) / L2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy)), t


def sample(lobe, x, y, wob):
    """返回 (是否在轮廓内, 归一化热度)"""
    sp, rs = lobe['spine'], lobe['radii']
    best = None
    for i in range(len(sp) - 1):
        d, t = seg_dist(x, y, sp[i][0], sp[i][1], sp[i + 1][0], sp[i + 1][1])
        r = rs[i] * (1 - t) + rs[i + 1] * t
        # 轮廓上的锯齿：按高度做轻微起伏，避免边缘像刀切
        rr = r + wob
        if best is None or d - rr < best[0]:
            best = (d - rr, d / max(rr, 0.6))
    if best[0] > 0:
        return False, 0.0
    return True, max(0.0, min(1.0, 1.0 - best[1])) ** 0.85 * lobe['pow']


def build(frame):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = img.load()
    ph = 0.0 if frame == 0 else 1.7

    for y in range(H):
        for x in range(W):
            if y >= 27:
                continue
            cx, cy = x + 0.5, y + 0.5
            heat = 0.0
            inside = False
            for li, lobe in enumerate(LOBES):
                wob = 0.35 * math.sin(cy * 0.75 + ph + li * 2.1) + \
                    0.18 * math.sin(cy * 2.1 + li)
                ok, h = sample(lobe, cx, cy, wob)
                if ok:
                    inside = True
                    heat = max(heat, h)
            if not inside:
                continue
            ty = (26.5 - y) / 26.5
            # 底部整体更热，焰尖偏红
            heat = heat * (0.68 + 0.32 * (1.0 - ty))
            heat += 0.16 * max(0.0, (y - 21) / 6.0)
            # 内部竖向纹理，让火焰有流动感
            heat += 0.05 * math.sin(x * 1.9 + y * 0.42 + ph)
            heat = max(0.0, min(1.0, heat))
            idx = 1 + min(9, max(0, int(heat * 10 - 1.15)))
            px[x, y] = PAL[idx] + (255,)

    # 底部焦土与余烬（椭圆形，边缘故意做缺口）
    for y in range(27, H):
        t = y - 26.5
        half = 8.3 - t * 1.05
        for x in range(W):
            cx = x + 0.5
            jag = 0.75 * math.sin(cx * 2.3 + y) + 0.45 * math.sin(cx * 5.1)
            if abs(cx - 11.5) <= half + jag:
                if abs(cx - 11.5) > half - 1.1:
                    px[x, y] = PAL[0] + (255,)      # 焦黑外缘
                else:
                    px[x, y] = (0x4d, 0x1e, 0x13, 255)  # 灰烬
    coals = [(8, 28), (14, 28), (11, 29), (7, 29), (15, 29)]
    for i, (x, y) in enumerate(coals):
        px[x, y] = (PAL[5] if i % 2 == 0 else PAL[4]) + (255,)
    px[12, 28] = PAL[3] + (255,)

    # 飞散火星
    sparks = [(3, 11), (19, 10), (14, 1), (4, 18)] if frame == 0 else \
             [(4, 12), (20, 7), (8, 2), (19, 16)]
    for (x, y) in sparks:
        if 0 <= x < W and 0 <= y < H and px[x, y][3] == 0:
            px[x, y] = (PAL[6] if y < 8 else PAL[4]) + (255,)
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
