import math
from PIL import Image

W, H = 24, 28
TOP = 5.2
ROOT = 17.2          # 火苗根部落座在炭堆上
COAL_TOP = 17.4
COAL_BOT = 23.2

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

# 火苗半宽：窄而圆，绝不做从底到顶的直线锥
PROFILE = {
    5: 1.75, 6: 2.20, 7: 2.60, 8: 3.00, 9: 3.40,
    10: 3.80, 11: 4.15, 12: 4.35, 13: 4.15,      # 13 行收腰，破掉金字塔感
    14: 4.60, 15: 5.30, 16: 6.10, 17: 6.55,
}

# 侧舌：中轴在某几行横错，边缘单侧外凸，像火舌往外舔（与主体始终相连）
LICKS = [
    [(11.6, 0.95, 0.70, 1.75), (16.4, -0.85, 0.65, 1.65)],
    [(13.6, -0.95, 0.72, 1.70), (10.2, 0.75, 0.62, 1.55)],
]
SWAY = (1.55, -1.45)

CX = 11.8


def half_at(y, frame):
    y0 = int(math.floor(y))
    if y0 < 5 or y > ROOT:
        return -1.0
    h = float(PROFILE.get(y0, 1.55))
    for yc, off, amp, sg in LICKS[frame]:
        h += amp * math.exp(-(((y - yc) ** 2) / (2.0 * sg * sg)))
    return max(0.2, h)


def center_at(y, frame):
    k = max(0.0, (ROOT - y)) / float(ROOT - TOP)
    c = CX + SWAY[frame] * (k ** 1.4)
    for yc, off, amp, sg in LICKS[frame]:
        c += off * math.exp(-(((y - yc) ** 2) / (2.0 * sg * sg)))
    return c


def in_flame(x, y, frame):
    cx, cy = x + 0.5, y + 0.5
    if cy < 5 or cy > ROOT:
        return False
    h = half_at(cy, frame)
    return h > 0 and abs(cx - center_at(cy, frame)) <= h


def noise(x, y, frame):
    n = math.sin(x * 12.9898 + y * 78.233 + frame * 3.7) * 43758.5453
    return n - math.floor(n)


def coal_mask(x, y, frame):
    """炭堆轮廓：上窄下宽的软堆，边缘带随机起伏"""
    cy = y + 0.5
    if cy < COAL_TOP or cy > COAL_BOT:
        return False
    t = (cy - COAL_TOP) / (COAL_BOT - COAL_TOP)
    half = 6.6 + 2.9 * math.sin(t * 1.15) ** 0.75
    jag = 0.40 * math.sin(x * 1.7 + y * 0.8 + frame * 1.1) + 0.12 * math.sin(x * 3.6 - y)
    return abs((x + 0.5) - 11.8) <= half + jag


def build(frame):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = img.load()

    # 炭堆先画（火苗压在它上面）
    for y in range(int(COAL_TOP), int(COAL_BOT) + 1):
        for x in range(W):
            if not coal_mask(x, y, frame):
                continue
            cy = y + 0.5
            t = (cy - COAL_TOP) / (COAL_BOT - COAL_TOP)
            d = abs((x + 0.5) - 11.8) / (6.6 + 2.9 * math.sin(t * 1.15) ** 0.75)
            if d > 0.90:
                px[x, y] = (0x3a, 0x22, 0x17, 255)
            elif d > 0.74:
                px[x, y] = (0x52, 0x2c, 0x1d, 255)
            else:
                px[x, y] = (0x45, 0x28, 0x1b, 255)
            # 炭块与裂缝：深色间隔，露出下面的余烬
            if noise(x, y, frame + 7) > 0.72 and d < 0.86:
                px[x, y] = (0x2b, 0x18, 0x12, 255)

    # 炭堆上的余烬（两帧位置错开，看起来在跳动）
    embers = ([(8, 21), (9, 21), (13, 20), (15, 22), (11, 23), (6, 22), (17, 21)]
              if frame == 0 else
              [(9, 20), (14, 21), (16, 21), (8, 22), (12, 22), (5, 23), (18, 20)])
    for i, (x, y) in enumerate(embers):
        if 0 <= x < W and 0 <= y < H and coal_mask(x, y, frame):
            px[x, y] = PAL['6'] if i % 3 == 0 else (PAL['5'] if i % 3 == 1 else PAL['4'])

    # 炭堆顶端被火烤亮的一道
    for x in range(W):
        y = int(COAL_TOP)
        if coal_mask(x, y, frame) and noise(x, y, frame) > 0.35:
            px[x, y] = PAL['4']

    # 火苗
    for y in range(int(TOP), int(ROOT) + 1):
        xs = [x for x in range(W) if in_flame(x, y, frame)]
        if not xs:
            continue
        x0, x1 = min(xs), max(xs)
        mid = (x0 + x1) / 2.0
        half = max(1.0, (x1 - x0 + 1) / 2.0)
        vy = (ROOT - y) / float(ROOT - TOP)
        for x in xs:
            dirs = ((1, 0), (-1, 0), (0, -1)) if y >= ROOT - 1.4 else \
                ((1, 0), (-1, 0), (0, 1), (0, -1))
            edge = any(not (0 <= x + dx < W and in_flame(x + dx, y + dy, frame))
                       for dx, dy in dirs)
            if edge:
                px[x, y] = PAL['2']
                continue
            hx = 1.0 - abs((x + 0.5) - mid) / half
            heat = 0.40 * (1.0 - vy) + 0.145 * (hx ** 0.8) + 0.185
            if vy < 0.25 and abs((x + 0.5) - mid) < 1.2:
                heat += 0.12          # 火根正中一小块亮芯
            heat += 0.075 * math.sin(y * 0.85 - frame * 2.4 + hx * 1.1) \
                + 0.035 * math.sin((x + 0.5) * 2.2 + frame * 2.9)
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

    # 火星：一帧偏右上飘，一帧偏左上飘
    sparks = ([(16, 4), (15, 1), (18, 8)]
              if frame == 0 else
              [(8, 4), (9, 1), (6, 8)])
    for (x, y) in sparks:
        if 0 <= x < W and 0 <= y < H and px[x, y][3] == 0:
            px[x, y] = PAL['7'] if y < 6 else (PAL['6'] if y < 11 else PAL['4'])
    return img


if __name__ == '__main__':
    a = build(0)
    b = build(1)
    a.save('备份/临时/fire_a.png')
    b.save('备份/临时/fire_b.png')
    sheet = Image.new('RGBA', (W * 2 + 8, H + 4), (0x2b, 0x2a, 0x33, 255))
    sheet.paste(a, (2, 2), a)
    sheet.paste(b, (W + 6, 2), b)
    sheet.resize((sheet.width * 9, sheet.height * 9), Image.NEAREST).save('备份/临时/fire_sheet.png')
    print('done', a.size)
