# -*- coding: utf-8 -*-
"""Generates 3 visual-direction mockups for the in-game main screen.
Read-only against 锁妖塔.html; writes PNGs under 过程文件/美术方向样张/.
"""
import base64, io, math, os, random, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = Path(r'D:\DIY_game')
OUT = ROOT / '过程文件' / '美术方向样张'
OUT.mkdir(parents=True, exist_ok=True)

PAGE_W, PAGE_H = 1400, 952
SX, SY, SW, CH = 132, 64, 1136, 640
ROOM_W, ROOM_H = SW, CH
FONT_N = r'C:\Windows\Fonts\msyh.ttc'
FONT_B = r'C:\Windows\Fonts\msyhbd.ttc'
_fc = {}
def font(size, bold=False):
    k = (size, bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(FONT_B if bold else FONT_N, size)
    return _fc[k]

def load_sprites(html_path):
    s = Path(html_path).read_text(encoding='utf-8')
    i = s.find('const ASSETS_RAW={'); j = s.find('};', i)
    assert i > 0 and j > i
    out = {}
    for k, v in re.findall(r'([A-Za-z0-9_]+):"data:image/(?:png|jpeg);base64,([^"]+)"', s[i:j]):
        try:
            out[k] = Image.open(io.BytesIO(base64.b64decode(v))).convert('RGBA')
        except Exception:
            pass
    return out
SPR = load_sprites(ROOT / '锁妖塔.html')

def hx(c):
    if isinstance(c, (tuple, list)):
        return tuple(int(v) for v in c[:3])
    c = c.lstrip('#')
    return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
def shade(c, amt):
    if isinstance(c, str): c = hx(c)
    if amt >= 0: return tuple(min(255, int(v + (255 - v) * amt)) for v in c)
    return tuple(max(0, int(v * (1 + amt))) for v in c)
def rgbs(c): return tuple(int(v) for v in c)

PROFILES = {
    'A': dict(
        key='A', title='方向 A · 玄墨夜塔', tag='recommended',
        subtitle='冷石地砖 × 暖灯点睛 × 角色放大描边 × 紧凑 HUD',
        page_bg='#070a0f', panel_top='#121b24', panel_bot='#0a1017', panel_border='#3e5765',
        panel_outer='#263744', text='#e9f0f2', dim='#8fa0ac', accent='#7fd8e8', accent2='#ffcf7a',
        value='#ffffff', hp=('#ff7064', '#b42f30'), mp=('#6fd4f2', '#2b7ca8'),
        slot_bg=('#101820', '#0b1118'), slot_border='#344854', slot_sel='#ffcf7a',
        guide_bg='#0b1118', key_bg='#22303b',
        floor_joint='#10171f', slabs=['#2b3643', '#303d4b', '#354354', '#29333f', '#2e3a47', '#384857'],
        wall_base='#1a222b', wall_slabs=['#222d38', '#2a3743', '#1e2731', '#31404d', '#25313c'],
        wall_rim='#5e9fb0', wall_deep='#06090c',
        light_tint='#7fd8e8',
        hero_scale=0.63, hero_outline='#05090d', hero_rim='#7fd8e8', hero_glow='#3aa9c8',
        enemy_outline='#05090d', enemy_rim='#a9c0cc',
        vignette=0.60, beam_int=0.11, beam_col=hx('#ffc580'), beam_warm=True,
        lights=[(78, 74, 170, (255, 166, 84), 0.42), (ROOM_W-80, ROOM_H-76, 160, (255, 150, 76), 0.30),
                (380, 420, 190, (96, 190, 214), 0.15), (560, 170, 230, (255, 200, 130), 0.10)],
        inlay_style='moss', seed=11,
    ),
    'B': dict(
        key='B', title='方向 B · 月白青玉', tag='',
        subtitle='青玉细砖 × 云纹描金 × 雾月冷光 × 清透 HUD',
        page_bg='#050a0b', panel_top='#112629', panel_bot='#091719', panel_border='#4e7d78',
        panel_outer='#294643', text='#eef6ee', dim='#9ab7af', accent='#9fe8d2', accent2='#e6c27a',
        value='#ffffff', hp=('#f07a6e', '#a83232'), mp=('#8fe0ea', '#2f88a2'),
        slot_bg=('#0d1e20', '#091517'), slot_border='#3a605c', slot_sel='#9fe8d2',
        guide_bg='#091517', key_bg='#1a393b',
        floor_joint='#3d504b', slabs=['#728b83', '#7e968d', '#869e95', '#66807a', '#789088', '#8ea69d'],
        wall_base='#193236', wall_slabs=['#214145', '#2a4d50', '#1b383c', '#32575a', '#254447'],
        wall_rim='#c7b27d', wall_deep='#050c0d',
        light_tint='#9fe8d2',
        hero_scale=0.62, hero_outline='#061416', hero_rim='#b6f4e4', hero_glow='#58b9aa',
        enemy_outline='#061416', enemy_rim='#d9f0e8',
        vignette=0.42, beam_int=0.14, beam_col=hx('#cfe9e2'), beam_warm=False,
        lights=[(590, 150, 320, (160, 230, 214), 0.15), (380, 420, 210, (130, 220, 206), 0.14),
                (74, 520, 150, (255, 200, 120), 0.26), (ROOM_W-84, 84, 150, (255, 204, 128), 0.22)],
        inlay_style='jade', seed=23,
    ),
    'C': dict(
        key='C', title='方向 C · 朱砂金箔', tag='',
        subtitle='朱砂纹砖 × 鎏金法阵 × 高对比聚光 × 漆金 HUD',
        page_bg='#0b0606', panel_top='#23110e', panel_bot='#140808', panel_border='#7a4b2f',
        panel_outer='#4a2a1d', text='#f8ece1', dim='#bfa38f', accent='#ff9b6a', accent2='#f0c06a',
        value='#fff7ee', hp=('#ef6257', '#a42425'), mp=('#f2b25c', '#9c5d28'),
        slot_bg=('#1b0d0b', '#120706'), slot_border='#5d3625', slot_sel='#f0c06a',
        guide_bg='#120706', key_bg='#341a15',
        floor_joint='#2a1210', slabs=['#5b3330', '#683c36', '#71453c', '#512b28', '#603732', '#7a4b41'],
        wall_base='#281412', wall_slabs=['#371c19', '#42231f', '#2c1412', '#4c2923', '#3b1e1a'],
        wall_rim='#d0a25b', wall_deep='#0e0505',
        light_tint='#ffb46a',
        hero_scale=0.63, hero_outline='#100605', hero_rim='#ffcf8e', hero_glow='#d7803a',
        enemy_outline='#100605', enemy_rim='#ffd6a0',
        vignette=0.62, beam_int=0.13, beam_col=hx('#ffb76e'), beam_warm=True,
        lights=[(82, 70, 180, (255, 158, 84), 0.42), (ROOM_W-80, ROOM_H-78, 170, (255, 132, 70), 0.34),
                (380, 420, 200, (255, 170, 110), 0.14), (568, 180, 250, (255, 190, 120), 0.12)],
        inlay_style='gold', seed=37,
    ),
}


def slab_floor(prof):
    W, H = ROOM_W, ROOM_H
    c = prof
    img = Image.new('RGB', (W, H), hx(c['floor_joint']))
    d = ImageDraw.Draw(img)
    rnd = random.Random(c['seed'])
    y = 0; row = 0
    while y < H:
        rh = 52 if row % 2 == 0 else 68
        row_h = min(rh, H - y)
        x = -rnd.randint(0, 80)
        while x < W:
            sw = rnd.randrange(60, 124, 2)
            x0 = x + 2; x1 = min(x + sw - 2, W)
            if x1 - x0 >= 8:
                col = hx(rnd.choice(c['slabs']))
                # cautious per-slab brightness jitter
                j = rnd.uniform(-0.035, 0.035)
                col = shade(col, j)
                y0 = y + 2; y1 = y + row_h - 2
                d.rectangle([x0, y0, x1, y1], fill=rgbs(col))
                # pixel-style lighting: top-left light, bottom-right shadow
                d.line([(x0, y0), (x1, y0)], fill=rgbs(shade(col, 0.10)), width=2)
                d.line([(x0, y0), (x0, y1)], fill=rgbs(shade(col, 0.04)), width=2)
                d.line([(x0, y1), (x1, y1)], fill=rgbs(shade(col, -0.16)), width=2)
                d.line([(x1, y0), (x1, y1)], fill=rgbs(shade(col, -0.11)), width=2)
                # speckles / chips
                if x1 - x0 > 18 and y1 - y0 > 16:
                    for _ in range(rnd.randint(1, 4)):
                        px = rnd.randrange(x0 + 6, max(x0 + 8, x1 - 8), 2)
                        py = rnd.randrange(y0 + 6, max(y0 + 8, y1 - 6), 2)
                        cc = shade(col, 0.10) if rnd.random() < 0.5 else shade(col, -0.14)
                        d.rectangle([px, py, px + rnd.choice([2, 4]), py + 2], fill=rgbs(cc))
                    if rnd.random() < 0.10:
                        # hairline crack
                        cx, cy = rnd.randrange(x0 + 10, max(x0 + 12, x1 - 24), 2), rnd.randrange(y0 + 8, max(y0 + 10, y1 - 14), 2)
                        for k in range(rnd.randint(3, 6)):
                            d.line([(cx, cy), (cx + 2, cy + rnd.choice([-2, 0, 2]))], fill=rgbs(hx(c['floor_joint'])), width=2)
                            cx += 2; cy += rnd.choice([-2, 0, 0, 2])
                # occasional golden fleck for C
                if c['key'] == 'C' and rnd.random() < 0.10:
                    px = rnd.randrange(x0 + 4, max(x0 + 6, x1 - 4), 2); py = rnd.randrange(y0 + 4, max(y0 + 6, y1 - 4), 2)
                    d.rectangle([px, py, px + 2, py + 2], fill=rgbs((196, 152, 86)))
            x += sw
        y += rh; row += 1
    return img


def deco_overlay(prof):
    W, H = ROOM_W, ROOM_H
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(prof['seed'] * 7 + 3)
    style = prof['inlay_style']
    if style == 'moss':
        # damp moss patches hugging corners and wall edges
        for cx, cy, rx, ry, a in [(60, 580, 70, 44, 42), (W - 64, 590, 84, 40, 38), (56, 98, 52, 38, 30),
                                  (W - 70, 66, 60, 34, 26), (585, H - 44, 130, 24, 22), (280, 46, 90, 20, 18)]:
            for _ in range(16):
                jx = cx + rnd.randint(-rx, rx); jy = cy + rnd.randint(-ry, ry)
                if 30 < jx < W - 30 and 30 < jy < H - 30:
                    rr = rnd.randint(3, 9)
                    d.ellipse([jx - rr, jy - rr // 2, jx + rr, jy + rr // 2], fill=(62, 104, 84, a))
        # a few damp glints
        for _ in range(26):
            x = rnd.randrange(50, W - 50, 2); y = rnd.randrange(50, H - 50, 2)
            d.line([(x, y), (x + rnd.choice([2, 4, 6]), y)], fill=(150, 205, 210, 26), width=2)
    elif style == 'jade':
        # soft marble veins
        for _ in range(16):
            x = rnd.randrange(40, W - 80, 2); y = rnd.randrange(50, H - 50, 2)
            pts = [(x, y)]
            for _k in range(rnd.randint(4, 8)):
                x += rnd.choice([10, 16, 22]); y += rnd.choice([-8, -4, 0, 4, 8])
                x = max(40, min(W - 40, x)); y = max(45, min(H - 45, y))
                pts.append((x, y))
            d.line(pts, fill=(214, 232, 224, 34), width=2)
        # inset border + corner cloud scrolls
        d.rounded_rectangle([46, 46, W - 46, H - 46], radius=18, outline=(228, 216, 174, 58), width=2)
        for cx, cy, sx, sy in [(70, 70, 1, 1), (W - 70, 70, -1, 1), (70, H - 70, 1, -1), (W - 70, H - 70, -1, -1)]:
            for rr, start in [(58, 0), (36, 90), (78, 180)]:
                box = [cx - rr, cy - rr, cx + rr, cy + rr]
                st = start if sx * sy > 0 else 180 - start
                d.arc(box, st, st + 82, fill=(222, 235, 228, 46), width=2)
        # center rosette arcs
        cx, cy = W // 2, H // 2 + 10
        for rr, a0 in [(150, 20), (120, 200), (90, 20)]:
            d.arc([cx - rr, cy - rr, cx + rr, cy + rr], a0 + 14, a0 + 166, fill=(226, 238, 232, 32), width=2)
        d.ellipse([cx - 176, cy - 176, cx + 176, cy + 176], outline=(226, 238, 232, 30), width=2)
    elif style == 'gold':
        # big medallion / array inlay
        cx, cy = W // 2, H // 2 + 14
        for rr, wd, al in [(186, 3, 58), (170, 2, 40), (132, 2, 48), (96, 2, 34)]:
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(205, 160, 92, al), width=wd)
        # octagon + star lines
        for off in (0, 22.5):
            pts = []
            for k in range(8):
                a = math.radians(off + k * 45)
                rr = 150 if off == 0 else 118
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
            d.line(pts + [pts[0]], fill=(210, 166, 98, 34), width=2)
        # border with corner fret
        d.rounded_rectangle([48, 48, W - 48, H - 48], radius=10, outline=(214, 170, 100, 50), width=2)
        for cx, cy, sx, sy in [(64, 64, 1, 1), (W - 64, 64, -1, 1), (64, H - 64, 1, -1), (W - 64, H - 64, -1, -1)]:
            for k in range(3):
                a = 12 + k * 8
                x0, y0 = cx + sx * a, cy + sy * a
                d.rectangle([min(x0, x0 + sx * 38), min(y0, y0 + sy * 6), max(x0, x0 + sx * 38), max(y0, y0 + sy * 6)], outline=(214, 170, 100, 42), width=2)
                d.rectangle([min(x0, x0 + sx * 6), min(y0, y0 + sy * 38), max(x0, x0 + sx * 6), max(y0, y0 + sy * 38)], outline=(214, 170, 100, 42), width=2)
    return lay


def draw_bricks_region(d, prof, x0, y0, x1, y1, rnd):
    c = prof
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=rgbs(hx(c['wall_base'])))
    bw, bh = 56, 24
    row = 0; y = y0
    while y < y1:
        off = -28 if row % 2 else 0
        x = x0 + off
        while x < x1:
            bx0 = max(x, x0); bx1 = min(x + bw, x1)
            if bx1 - bx0 > 6:
                col = hx(rnd.choice(c['wall_slabs']))
                col = shade(col, rnd.uniform(-0.03, 0.03))
                yy0 = y + 1; yy1 = min(y + bh, y1) - 1
                d.rectangle([bx0 + 1, yy0, bx1 - 1, yy1], fill=rgbs(col))
                d.line([(bx0 + 1, yy0), (bx1 - 2, yy0)], fill=rgbs(shade(col, 0.10)), width=2)
                d.line([(bx0 + 1, yy0), (bx0 + 1, yy1)], fill=rgbs(shade(col, 0.04)), width=2)
                d.line([(bx0 + 1, yy1), (bx1 - 2, yy1)], fill=rgbs(shade(col, -0.18)), width=2)
            x += bw
        y += bh; row += 1


def draw_walls(img, prof):
    W, H = ROOM_W, ROOM_H
    c = prof
    d = ImageDraw.Draw(img)
    rnd = random.Random(c['seed'] + 101)
    T = 32
    door_l, door_r = 504, 632
    # top wall split by door
    draw_bricks_region(d, c, 0, 0, door_l - 10, T, rnd)
    draw_bricks_region(d, c, door_r + 10, 0, W, T, rnd)
    # bottom / left / right walls
    draw_bricks_region(d, c, 0, H - T, W, H, rnd)
    draw_bricks_region(d, c, 0, T, T, H - T, rnd)
    draw_bricks_region(d, c, W - T, T, W, H - T, rnd)
    # door passage and stone jambs
    d.rectangle([door_l, 0, door_r, T], fill=rgbs(shade(hx(c['floor_joint']), 0.08)))
    for jamb_x0, jamb_x1 in [(door_l - 10, door_l), (door_r, door_r + 10)]:
        d.rectangle([jamb_x0, 0, jamb_x1, T + 2], fill=rgbs(shade(hx(c['wall_base']), 0.15)))
        d.line([(jamb_x0, 0), (jamb_x0, T + 2)], fill=rgbs(shade(hx(c['wall_rim']), -0.15)), width=2)
        d.line([(jamb_x1, 0), (jamb_x1, T + 2)], fill=rgbs(hx(c['wall_deep'])), width=2)
    # lintel shadow at door top
    d.rectangle([door_l, 0, door_r, 4], fill=rgbs(hx(c['wall_deep'])))
    # inner rim highlight lines
    rim = rgbs(hx(c['wall_rim']))
    d.line([(T - 1, T - 1), (T - 1, H - T)], fill=rim, width=2)
    d.line([(W - T, T - 1), (W - T, H - T)], fill=rim, width=2)
    d.line([(T - 1, H - T), (W - T, H - T)], fill=rim, width=2)
    d.line([(T - 1, T - 1), (door_l - 10, T - 1)], fill=rim, width=2)
    d.line([(door_r + 10, T - 1), (W - T, T - 1)], fill=rim, width=2)
    # outer deep edge
    deep = rgbs(hx(c['wall_deep']))
    d.rectangle([0, 0, W - 1, 5], fill=deep)
    d.rectangle([0, H - 6, W - 1, H - 1], fill=deep)
    d.rectangle([0, 0, 5, H - 1], fill=deep)
    d.rectangle([W - 6, 0, W - 1, H - 1], fill=deep)
    # corner posts
    for cx0, cy0 in [(0, 0), (W - T, 0), (0, H - T), (W - T, H - T)]:
        d.rectangle([cx0, cy0, cx0 + T - 1, cy0 + T - 1], fill=rgbs(shade(hx(c['wall_base']), -0.20)))
        d.line([(cx0, cy0), (cx0 + T - 1, cy0)], fill=rgbs(shade(hx(c['wall_rim']), -0.35)), width=2)
    # extra gold inner trim for B/C
    if c['key'] in ('B', 'C'):
        tr = rgbs(shade(hx(c['wall_rim']), -0.05))
        d.line([(38, 38), (W - 44, 38)], fill=tr, width=2)
        d.line([(38, 38), (38, H - 44)], fill=tr, width=2)
        d.line([(W - 44, 38), (W - 44, H - 44)], fill=tr, width=2)
        d.line([(38, H - 44), (W - 44, H - 44)], fill=tr, width=2)


def wall_shadow_overlay(prof):
    W, H = ROOM_W, ROOM_H
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    T = 32; steps = 9
    for i in range(steps):
        a = int(64 * (steps - i) / steps)
        # top (leave door gap)
        d.rectangle([T, T + i * 2, 504 - 10, T + i * 2 + 1], fill=(0, 0, 0, a))
        d.rectangle([632 + 10, T + i * 2, W - T, T + i * 2 + 1], fill=(0, 0, 0, a))
        d.rectangle([T, T + i * 2 + 1, 504 - 10, T + i * 2 + 1], fill=(0, 0, 0, a // 2))
        # bottom
        d.rectangle([T, H - T - i * 2 - 2, W - T, H - T - i * 2], fill=(0, 0, 0, a))
        # left
        d.rectangle([T + i * 2, T, T + i * 2 + 1, H - T], fill=(0, 0, 0, int(a * 0.85)))
        # right
        d.rectangle([W - T - i * 2 - 2, T, W - T - i * 2, H - T], fill=(0, 0, 0, int(a * 0.85)))
    return lay


def build_room(prof):
    W, H = ROOM_W, ROOM_H
    base = slab_floor(prof)
    base = Image.alpha_composite(base.convert('RGBA'), deco_overlay(prof)).convert('RGB')
    draw_walls(base, prof)
    base = Image.alpha_composite(base.convert('RGBA'), wall_shadow_overlay(prof)).convert('RGB')
    arr = np.asarray(base, dtype=np.float32)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (X - W / 2) / (W / 2); dy = (Y - H / 2) / (H / 2)
    r2 = np.clip(dx * dx * 0.85 + dy * dy * 0.78, 0, 2.0)
    dark = np.clip((r2 - 0.28) / 1.05, 0, 1) ** 1.25
    arr *= (1.0 - dark * prof['vignette'])[..., None]
    for (cx, cy, rad, col, inten) in prof['lights']:
        g = np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * (rad * 0.55) ** 2)) * inten
        for k in range(3):
            arr[..., k] += g * col[k]
    # door light shaft
    half = 64.0 + np.clip(Y / 470.0, 0, 1) * 118.0
    inside = np.abs(X - W / 2) < half
    bi = inside * np.clip(1.0 - Y / 560.0, 0, 1) ** 1.5 * prof['beam_int']
    for k in range(3):
        arr[..., k] += bi * prof['beam_col'][k]
    # cool mist for B
    if prof['key'] == 'B':
        mist = np.clip((Y - 300.0) / 340.0, 0, 1) ** 1.4 * 22.0
        for k, v in enumerate((170, 220, 212)):
            arr[..., k] += mist * v / 255.0
    # subtle sensor grain
    rng = np.random.RandomState(prof['seed'])
    arr += rng.normal(0, 2.2, (H, W)).astype(np.float32)[..., None]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, 'RGB')


def solid_from_mask(mask, color, alpha=1.0):
    if isinstance(color, str):
        color = hx(color)
    col = Image.new('RGBA', mask.size, tuple(color) + (0,))
    if alpha != 1.0:
        mask = mask.point(lambda v: int(min(255, v * alpha)))
    col.putalpha(mask)
    return col


def sprite_layer(sprite, scale_final, outline_col, rim_col, glow_col, outline_px=2, rim_shift=(-2, -2), glow_blur=9):
    w = max(2, int(round(sprite.width * scale_final)))
    h = max(2, int(round(sprite.height * scale_final)))
    sp = sprite.resize((w, h), Image.NEAREST)
    pad = 18
    size = (w + pad * 2, h + pad * 2)
    a = Image.new('L', size, 0); a.paste(sp.split()[3], (pad, pad))
    k = outline_px * 2 + 1
    om = a.filter(ImageFilter.MaxFilter(k))
    gm = om.filter(ImageFilter.GaussianBlur(glow_blur))
    lay = Image.new('RGBA', size, (0, 0, 0, 0))
    lay = Image.alpha_composite(lay, solid_from_mask(gm, glow_col, 0.55))
    lay = Image.alpha_composite(lay, solid_from_mask(om, outline_col, 1.0))
    # rim highlight on upper-left edges
    rim_mask = ImageChops.offset(om, rim_shift[0], rim_shift[1])
    # only outer edge: subtract the solid outline shifted +1? keep simple: paint rim then sprite covers interior
    lay = Image.alpha_composite(lay, solid_from_mask(rim_mask, rim_col, 0.62))
    sp_full = Image.new('RGBA', size, (0, 0, 0, 0)); sp_full.paste(sp, (pad, pad), sp)
    lay = Image.alpha_composite(lay, sp_full)
    return lay, (w, h, pad)


def add_sprite(base_rgba, sprite, cx, foot_y, scale_final, prof, which='hero', outline_px=2, rim_shift=(-2, -2), glow_blur=9):
    lay, (w, h, pad) = sprite_layer(sprite, scale_final, prof[which + '_outline'], prof[which + '_rim'], prof.get(which + '_glow', prof['hero_glow']),
                                    outline_px, rim_shift, glow_blur)
    x = int(cx - w // 2 - pad); y = int(foot_y - h - pad)
    base_rgba.alpha_composite(lay, (x, y)) if x >= 0 and y >= 0 else base_rgba.alpha_composite(lay, (x, y))
    return w, h


def add_soft_shadow(base, cx, foot_y, rx, ry, alpha=135, blur=6):
    lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([cx - rx, foot_y - ry, cx + rx, foot_y + ry], fill=(0, 0, 0, alpha))
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(base, lay)


def add_bullet_and_dust(base, prof):
    W, H = ROOM_W, ROOM_H
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    accent = hx(prof['accent'])
    # projectile: glow + core + trail
    bx, by = 590, 345
    for rr, a in [(22, 22), (14, 50), (9, 95)]:
        d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=accent + (a,))
    d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(235, 255, 255, 240))
    for i in range(4):
        tx = bx - 18 - i * 13; ty = by + 3 + i * 2
        d.ellipse([tx - 4 + i, ty - 3 + i // 2, tx + 4 - i, ty + 3 - i // 2], fill=accent + (max(12, 80 - i * 18),))
    # particles around player and beam
    rnd = random.Random(prof['seed'] + 55)
    for _ in range(34):
        if rnd.random() < 0.55:
            x = rnd.randint(470, 690); y = rnd.randint(60, 420)
        else:
            x = rnd.randint(60, 1070); y = rnd.randint(50, 590)
        rr = rnd.choice([1, 2, 2, 3])
        col = accent if rnd.random() < 0.35 else tuple(prof['beam_col'])
        a = rnd.randint(28, 95)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (a,))
    lay = lay.filter(ImageFilter.GaussianBlur(0.6))
    return Image.alpha_composite(base, lay)


def draw_enemy_hp(page, x0, y0, cx, foot_y, en_w, en_h, frac, name, prof):
    d = ImageDraw.Draw(page)
    bar_w, bar_h = 68, 7
    bx0 = int(x0 + cx - bar_w / 2); by0 = int(y0 + foot_y - en_h - 20)
    # name
    d.text((x0 + cx + 1, by0 - 6 + 1), name, font=font(12, True), fill=(0, 0, 0), anchor='ms')
    d.text((x0 + cx, by0 - 6), name, font=font(12, True), fill=rgbs(hx(prof['text'])), anchor='ms')
    d.rounded_rectangle([bx0, by0, bx0 + bar_w, by0 + bar_h], radius=3, fill=(18, 10, 12, 255), outline=(0, 0, 0, 255), width=1)
    fw = int((bar_w - 2) * frac)
    if fw > 2:
        d.rounded_rectangle([bx0 + 1, by0 + 1, bx0 + 1 + fw, by0 + bar_h - 1], radius=2, fill=rgbs(hx(prof['hp'][0])))
        d.line([(bx0 + 3, by0 + 2), (bx0 + max(4, 1 + fw - 2), by0 + 2)], fill=rgbs(shade(prof['hp'][0], 0.35)), width=1)


def compose_room(prof):
    W, H = ROOM_W, ROOM_H
    room = build_room(prof)
    base = room.convert('RGBA')
    # shadows for characters and props
    for cx, fy, rx, ry in [(380, 426, 28, 9), (782, 338, 26, 8), (882, 482, 30, 9), (128, 488, 30, 9)]:
        base = add_soft_shadow(base, cx, fy, rx, ry, 120, 6)
    # props (natural size at 2x logical, like the game)
    if 'obsPillar' in SPR:
        lay, (w, h, pad) = sprite_layer(SPR['obsPillar'], 2.0, prof['hero_outline'], prof['enemy_rim'], prof['hero_glow'], 1, (-1, -1), 5)
        base.alpha_composite(lay, (int(128 - w / 2 - pad), int(488 - h - pad)))
    if 'obsRock' in SPR:
        lay, (w, h, pad) = sprite_layer(SPR['obsRock'], 2.0, prof['hero_outline'], prof['enemy_rim'], prof['hero_glow'], 1, (-1, -1), 4)
        base.alpha_composite(lay, (int(1010 - w / 2 - pad), int(400 - h - pad)))
    # player: 0.50 -> 0.63 logical (final 1.26x) — +26% bigger, dark outline + rim
    hw, hh = add_sprite(base, SPR['heroCastRight'], 380, 426, prof['hero_scale'] * 2.0, prof, 'hero', 2, (-2, -2), 10)
    # enemies
    ew, eh = add_sprite(base, SPR['bone'], 782, 338, 2.0, prof, 'enemy', 2, (-2, -2), 6)
    fw, fh = add_sprite(base, SPR['fox'], 882, 482, 2.0, prof, 'enemy', 2, (-2, -2), 6)
    base = add_bullet_and_dust(base, prof)
    return base.convert('RGB'), hw, hh, ew, eh, fw, fh


def rounded_panel(page, box, c1, c2, border, radius=8, bw=2):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    a = np.array(hx(c1), dtype=np.float32); b = np.array(hx(c2), dtype=np.float32)
    t = np.linspace(0, 1, h)[:, None, None]
    grad = (a[None, None, :] * (1 - t) + b[None, None, :] * t)
    grad = np.repeat(grad, w, axis=1).astype(np.uint8)
    im = Image.fromarray(grad, 'RGB').convert('RGBA')
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    page.paste(im, (x0, y0), mask)
    ImageDraw.Draw(page).rounded_rectangle([x0, y0, x1 - 1, y1 - 1], radius=radius, outline=border, width=bw)


def diamond(d, cx, cy, r, fill):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)


def stat_pair(d, x, y, label, value, prof, vcol=None, fsize=13):
    d.text((x, y), label, font=font(fsize), fill=rgbs(hx(prof['dim'])), anchor='lm')
    wl = d.textlength(label, font=font(fsize))
    d.text((x + wl + 5, y), value, font=font(fsize, True), fill=rgbs(hx(vcol or prof['value'])), anchor='lm')
    wv = d.textlength(value, font=font(fsize, True))
    return x + wl + wv + 5 + 16


def draw_hud(page, x0, y0, prof):
    W = SW; H = 84
    rounded_panel(page, (x0, y0, x0 + W, y0 + H), prof['panel_top'], prof['panel_bot'], prof['panel_border'], 8)
    d = ImageDraw.Draw(page)
    tx = x0 + 18
    # HP bar
    hp_x, hp_y, hp_w, hp_h = x0 + 18, y0 + 13, 184, 16
    d.rounded_rectangle([hp_x, hp_y, hp_x + hp_w, hp_y + hp_h], radius=4, fill=rgbs(hx('#2a1216')), outline=rgbs(shade(prof['hp'][1], -0.25)), width=1)
    d.rounded_rectangle([hp_x + 2, hp_y + 2, hp_x + hp_w - 2, hp_y + hp_h - 2], radius=3, fill=rgbs(hx(prof['hp'][1])))
    d.rounded_rectangle([hp_x + 2, hp_y + 2, hp_x + hp_w - 2, hp_y + hp_h - 4], radius=3, fill=rgbs(hx(prof['hp'][0])))
    d.line([(hp_x + 5, hp_y + 4), (hp_x + hp_w - 5, hp_y + 4)], fill=rgbs(shade(prof['hp'][0], 0.45)), width=1)
    d.text((hp_x + hp_w + 12, hp_y + hp_h / 2), '100 / 100', font=font(14, True), fill=rgbs(hx(prof['value'])), anchor='lm')
    # MP bar
    mp_x, mp_y, mp_w, mp_h = x0 + 296, y0 + 13, 132, 16
    d.rounded_rectangle([mp_x, mp_y, mp_x + mp_w, mp_y + mp_h], radius=4, fill=rgbs(hx('#101c26')), outline=rgbs(shade(prof['mp'][1], -0.25)), width=1)
    d.rounded_rectangle([mp_x + 2, mp_y + 2, mp_x + mp_w - 2, mp_y + mp_h - 2], radius=3, fill=rgbs(hx(prof['mp'][1])))
    d.rounded_rectangle([mp_x + 2, mp_y + 2, mp_x + mp_w - 2, mp_y + mp_h - 4], radius=3, fill=rgbs(hx(prof['mp'][0])))
    d.line([(mp_x + 5, mp_y + 4), (mp_x + mp_w - 5, mp_y + 4)], fill=rgbs(shade(prof['mp'][0], 0.45)), width=1)
    d.text((mp_x + mp_w + 12, mp_y + mp_h / 2), '60 / 60', font=font(14, True), fill=rgbs(hx(prof['value'])), anchor='lm')
    # separator + resources
    d.line([(x0 + 500, y0 + 11), (x0 + 500, y0 + 40)], fill=rgbs(hx(prof['panel_border'])), width=1)
    rx = x0 + 512
    for lab, val, col in [('魂玉', '0', prof['accent2']), ('灵石', '0', prof['accent']), ('悟道', '0', prof['text'])]:
        diamond(d, rx + 5, y0 + 22, 4, rgbs(hx(col)))
        d.text((rx + 15, y0 + 22), lab, font=font(13), fill=rgbs(hx(prof['dim'])), anchor='lm')
        rx += 15 + d.textlength(lab, font=font(13)) + 7
        d.text((rx, y0 + 22), val, font=font(14, True), fill=rgbs(hx(prof['value'])), anchor='lm')
        rx += d.textlength(val, font=font(14, True)) + 14
    # realm + floor
    realm_x = rx + 6
    d.text((realm_x, y0 + 22), '炼气初期', font=font(15, True), fill=rgbs(hx(prof['accent2'])), anchor='lm')
    floor_x = realm_x + d.textlength('炼气初期', font=font(15, True)) + 16
    d.text((floor_x, y0 + 22), '第1层 / 9', font=font(14, True), fill=rgbs(hx(prof['value'])), anchor='lm')
    turn_x = floor_x + d.textlength('第1层 / 9', font=font(14, True)) + 10
    d.text((turn_x, y0 + 22), '· 周目 1', font=font(13), fill=rgbs(hx(prof['dim'])), anchor='lm')
    # minimap
    mm_x, mm_y, mm_w, mm_h = x0 + W - 124, y0 + 9, 108, 64
    d.rounded_rectangle([mm_x, mm_y, mm_x + mm_w, mm_y + mm_h], radius=4, fill=rgbs(hx('#070c11')), outline=rgbs(hx(prof['panel_border'])), width=2)
    # mini floor grid
    cells = [(0, 0, 'cur'), (1, 0, 'room'), (2, 0, 'room'), (0, 1, 'room'), (1, 1, 'shop'), (2, 1, 'room')]
    for gx, gy, kind in cells:
        cx = mm_x + 14 + gx * 28; cy = mm_y + 12 + gy * 22
        col = rgbs(shade(hx(prof['panel_border']), 0.05)) if kind == 'room' else (rgbs(hx(prof['accent2'])) if kind == 'shop' else rgbs(hx(prof['accent'])))
        d.rectangle([cx, cy, cx + 20, cy + 14], outline=col, width=2)
        if kind == 'cur':
            d.rectangle([cx + 4, cy + 4, cx + 16, cy + 10], fill=col)
            d.rectangle([cx + 9, cy + 7, cx + 11, cy + 9], fill=(255, 255, 255))
    # row 2 stats
    y2 = y0 + 58
    sx = x0 + 18
    items = [('攻击', '12', None), ('射速', '2.0', None), ('射程', '330', None), ('身法', '130', None),
             ('气血', '100/100', None), ('神魂', '0', None), ('秘术', '无', None), ('瞬身', '就绪', prof['accent2'])]
    for i, (lab, val, vc) in enumerate(items):
        sx = stat_pair(d, sx, y2, lab, val, prof, vc, 13)
        if i < len(items) - 1:
            d.ellipse([sx - 10, y2 - 2, sx - 6, y2 + 2], fill=rgbs(hx(prof['panel_border'])))


def draw_item_bar(page, x0, y0, prof):
    W = SW; H = 62
    rounded_panel(page, (x0, y0, x0 + W, y0 + H), prof['panel_top'], prof['panel_bot'], prof['panel_border'], 8)
    d = ImageDraw.Draw(page)
    d.text((x0 + 20, y0 + 26), '道具栏', font=font(13, True), fill=rgbs(hx(prof['text'])), anchor='lm')
    d.text((x0 + 20, y0 + 44), '滚轮切换 · 点击使用', font=font(11), fill=rgbs(hx(prof['dim'])), anchor='lm')
    slots = 6; sw = 44; gap = 8; total = slots * sw + (slots - 1) * gap
    start = x0 + (W - total) // 2
    for i in range(slots):
        bx = start + i * (sw + gap); by = y0 + 9
        sel = i == 0
        if sel:
            d.rounded_rectangle([bx - 3, by - 3, bx + sw + 3, by + sw + 3], radius=9, outline=rgbs(hx(prof['slot_sel'])), width=2)
        bgc1, bgc2 = [hx(v) for v in prof['slot_bg']]
        d.rounded_rectangle([bx, by, bx + sw, by + sw], radius=6, fill=rgbs(bgc1), outline=rgbs(hx(prof['slot_sel'] if sel else prof['slot_border'])), width=2)
        # subtle inner gradient line
        d.line([(bx + 5, by + 3), (bx + sw - 5, by + 3)], fill=rgbs(shade(prof['slot_sel'] if sel else prof['panel_border'], 0.12)), width=1)
        d.text((bx + 4, by + 4), str(i + 1), font=font(10, True), fill=rgbs(hx(prof['dim'])), anchor='la')
        if i == 0 and 'pill' in SPR:
            ic = SPR['pill'].resize((30, 30), Image.NEAREST)
            page.paste(ic, (bx + 7, by + 8), ic)
            d.text((bx + sw - 4, by + sw - 4), '×3', font=font(10, True), fill=rgbs(hx(prof['value'])), anchor='rs')
        elif i == 1 and 'qingxin' in SPR:
            ic = SPR['qingxin'].resize((30, 30), Image.NEAREST)
            page.paste(ic, (bx + 7, by + 8), ic)
            d.text((bx + sw - 4, by + sw - 4), '×1', font=font(10, True), fill=rgbs(hx(prof['value'])), anchor='rs')
        else:
            diamond(d, bx + sw // 2, by + sw // 2, 3, rgbs(shade(hx(prof['panel_border']), 0.02)) + (110,) if False else rgbs(shade(hx(prof['panel_border']), 0.02)))


def draw_guide_bar(page, x0, y0, prof):
    W = SW; H = 40
    rounded_panel(page, (x0, y0, x0 + W, y0 + H), prof['guide_bg'], shade(prof['guide_bg'], -0.25), prof['panel_border'], 8, 1)
    d = ImageDraw.Draw(page)
    kx, ky, kw, kh = x0 + 14, y0 + 8, 48, 23
    d.rounded_rectangle([kx, ky, kx + kw, ky + kh], radius=5, fill=rgbs(hx(prof['key_bg'])), outline=rgbs(shade(prof['accent2'], -0.15)), width=1)
    d.text((kx + kw / 2, ky + kh / 2), 'WASD', font=font(11, True), fill=rgbs(hx(prof['accent2'])), anchor='mm')
    d.text((kx + kw + 12, y0 + H / 2), '移动角色，离开出生小屋（方向键同样可用）', font=font(13), fill=rgbs(hx(prof['text'])), anchor='lm')
    bx1 = x0 + W - 12; bx0 = bx1 - 68
    d.rounded_rectangle([bx0, y0 + 8, bx1, y0 + 31], radius=5, outline=rgbs(hx(prof['panel_border'])), width=1)
    d.text(((bx0 + bx1) / 2, y0 + 20), '关闭引导', font=font(11), fill=rgbs(hx(prof['dim'])), anchor='mm')
    # small hint marker dots
    for i in range(3):
        d.ellipse([bx0 - 22 + i * 6, y0 + 17, bx0 - 19 + i * 6, y0 + 20], fill=rgbs(hx(prof['panel_border'])))


def make_page(prof):
    page = Image.new('RGB', (PAGE_W, PAGE_H), rgbs(hx(prof['page_bg'])))
    d = ImageDraw.Draw(page)
    # top caption
    d.text((SX, 24), prof['title'], font=font(22, True), fill=rgbs(hx(prof['accent2'] if prof['key'] == 'A' else prof['accent'])), anchor='lm')
    tw = d.textlength(prof['title'], font=font(22, True))
    d.text((SX + tw + 22, 26), prof['subtitle'], font=font(13), fill=rgbs(hx(prof['text'])), anchor='lm')
    d.text((SX + SW, 26), '主画面概念样张 · 代码未改动', font=font(12), fill=rgbs(hx(prof['dim'])), anchor='rm')
    # stage: HUD + canvas + item + guide with 8px gaps
    hud_y = SY; canvas_y = SY + 84 + 8; item_y = canvas_y + CH + 8; guide_y = item_y + 62 + 8
    # room render
    room_rgb, hw, hh, ew, eh, fw, fh = compose_room(prof)
    # paste canvas clipped to rounded corners
    mask = Image.new('L', (SW, CH), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, SW - 1, CH - 1], radius=10, fill=255)
    page.paste(room_rgb, (SX, canvas_y), mask)
    # canvas border
    d.rounded_rectangle([SX, canvas_y, SX + SW - 1, canvas_y + CH - 1], radius=10, outline=rgbs(hx(prof['panel_outer'])), width=2)
    # HUD, item, guide
    draw_hud(page, SX, hud_y, prof)
    draw_item_bar(page, SX, item_y, prof)
    draw_guide_bar(page, SX, guide_y, prof)
    # enemy HP bars (draw on page coords after canvas is pasted)
    draw_enemy_hp(page, SX, canvas_y, 782, 338, ew, eh, 0.66, '白骨妖', prof)
    draw_enemy_hp(page, SX, canvas_y, 882, 482, fw, fh, 0.84, '妖狐', prof)
    # subtle stage outer frame line
    d.rounded_rectangle([SX - 1, hud_y - 1, SX + SW, guide_y + 40], radius=9, outline=rgbs(shade(hx(prof['page_bg']), 0.22)), width=1)
    # footer
    ft = '概念样张 · 仅用于对比选择方向，不代表最终成品；未改动任何游戏代码'
    d.text((SX, PAGE_H - 18), ft, font=font(11), fill=rgbs(shade(hx(prof['dim']), -0.15)), anchor='lm')
    return page


def main():
    for key, prof in PROFILES.items():
        page = make_page(prof)
        name = {'A': 'A_玄墨夜塔.png', 'B': 'B_月白青玉.png', 'C': 'C_朱砂金箔.png'}[key]
        out = OUT / name
        page.save(out, 'PNG', optimize=True)
        print('OK', out, page.size, out.stat().st_size)

if __name__ == '__main__':
    main()
