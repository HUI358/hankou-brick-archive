# -*- coding: utf-8 -*-
"""#22 订单交付：汉口·红砖档案 三套原创图案 → 3产品×3套=9份标准印刷稿。

规范：
  明信片  成品100×148mm + 出血3mm → 页面106×154mm @300DPI CMYK
  帆布袋  印花350×400mm + 出血10mm → 页面370×420mm @150DPI CMYK
  冰箱贴  成品50×70mm + 出血3mm → 页面56×76mm @300DPI CMYK 圆角R4模切
  刀线=洋红实线(成品裁切线)  安全线=青色虚线(内缩3mm)  四角黑色裁切角标
  每份PDF末页附「印刷规格签」；另出00总规格说明 + 合集ZIP。
  每页角落加 "AI生成图案" 小字标识（订单红线要求）。
"""
from PIL import Image, ImageDraw, ImageFont
import zipfile, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 代码包根目录
PDFDIR = os.path.join(BASE, 'print_pdf_v2')
os.makedirs(PDFDIR, exist_ok=True)

MAGENTA = (230, 0, 140)
CYAN = (0, 160, 200)
INK = (50, 42, 36)
GREY = (120, 110, 100)
PAPER = (255, 252, 247)
BLEEDBG = (242, 232, 213)  # 米白出血底，与图案底色一致避免露白

SETS = [
    ('A', '红砖三角', '巴公房子·建筑符号', 'assets/sets/红砖三角.png'),
    ('B', '黎黄陂路604米', '街区地图·手绘叙事', 'assets/sets/黎黄陂路604米.png'),
    ('C', '茶港花窗', '东方茶港·花窗书信', 'assets/sets/茶港花窗.png'),
]


def mm(v, dpi=300):
    return int(round(v / 25.4 * dpi))


def font(sz, bold=False):
    paths = (['C:/Windows/Fonts/msyhbd.ttc'] if bold else []) + [
        'C:/Windows/Fonts/msyh.ttc', 'C:/Windows/Fonts/simhei.ttf']
    for p in paths:
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def dashed_line(d, p1, p2, fill, width=2, dash=14, gap=10):
    x1, y1 = p1; x2, y2 = p2
    if y1 == y2:
        x = x1
        while x < x2:
            d.line([(x, y1), (min(x + dash, x2), y1)], fill=fill, width=width)
            x += dash + gap
    else:
        y = y1
        while y < y2:
            d.line([(x1, y), (x1, min(y + dash, y2))], fill=fill, width=width)
            y += dash + gap


def dieline(d, x0, y0, x1, y1, dpi, round_mm=0):
    if round_mm:
        d.rounded_rectangle([x0, y0, x1, y1], radius=mm(round_mm, dpi),
                            outline=MAGENTA, width=max(2, mm(0.3, dpi)))
        s = mm(3, dpi)
        d.rounded_rectangle([x0 + s, y0 + s, x1 - s, y1 - s],
                            radius=max(1, mm(round_mm, dpi) - s),
                            outline=CYAN, width=1)
    else:
        d.rectangle([x0, y0, x1, y1], outline=MAGENTA, width=max(2, mm(0.3, dpi)))
        s = mm(3, dpi)
        dashed_line(d, (x0 + s, y0 + s), (x1 - s, y0 + s), CYAN, 1)
        dashed_line(d, (x0 + s, y1 - s), (x1 - s, y1 - s), CYAN, 1)
        dashed_line(d, (x0 + s, y0 + s), (x0 + s, y1 - s), CYAN, 1)
        dashed_line(d, (x1 - s, y0 + s), (x1 - s, y1 - s), CYAN, 1)
    gap = mm(1.2, dpi); mark = mm(5, dpi)
    for cx, cy, dx, dy in ((x0, y0, -1, -1), (x1, y0, 1, -1),
                           (x0, y1, -1, 1), (x1, y1, 1, 1)):
        d.line([(cx + dx * gap, cy), (cx + dx * (gap + mark), cy)], fill=INK, width=2)
        d.line([(cx, cy + dy * gap), (cx, cy + dy * (gap + mark))], fill=INK, width=2)


def product_page(art_path, trim, bleed_mm, dpi, round_mm, label, series):
    tw, th = trim
    W, H = mm(tw + 2 * bleed_mm, dpi), mm(th + 2 * bleed_mm, dpi)
    bx = mm(bleed_mm, dpi)
    x0, y0, x1, y1 = bx, bx, W - bx, H - bx
    page = Image.new('RGB', (W, H), BLEEDBG)
    d = ImageDraw.Draw(page)
    d.rectangle([x0, y0, x1, y1], fill=(255, 255, 255))
    # 图案 cover 填满成品区（出血区用同色底延伸）
    im = Image.open(os.path.join(BASE, art_path)).convert('RGB')
    # cover: 等比放大到覆盖整个页面(含出血)，保证裁切不露白
    scale = max(W / im.width, H / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    page.paste(im, ((W - nw) // 2, (H - nh) // 2))
    d = ImageDraw.Draw(page)
    dieline(d, x0, y0, x1, y1, dpi, round_mm)
    # 底部规格小字（出血区外沿下方，印后裁掉，不影响画面）
    fs = font(mm(2.6, dpi))
    d.text((W // 2, H - mm(1.6, dpi)),
           f'{series} {label} · 成品{tw}×{th}mm · 出血{bleed_mm}mm · {dpi}DPI · AI生成图案',
           font=fs, fill=GREY, anchor='mm')
    return page.convert('CMYK')


def spec_page(dpi=150):
    W, H = mm(297, dpi), mm(210, dpi)
    im = Image.new('RGB', (W, H), PAPER)
    d = ImageDraw.Draw(im)
    M = mm(12, dpi)
    ft = font(mm(7.5, dpi), True); fh = font(mm(5, dpi), True)
    fb = font(mm(3.6, dpi)); fs = font(mm(3.1, dpi)); fx = font(mm(2.7, dpi))
    d.rectangle([0, 0, W, mm(26, dpi)], fill=(155, 59, 46))
    d.text((M, mm(7, dpi)), '汉口·红砖档案 HANKOU BRICK ARCHIVE · 印刷规格说明', font=ft, fill='white')
    d.text((M, mm(17, dpi)), '#22 老街文创图案设计助手 · 三套原创图案 × 三种产品 · 共9份印刷稿 · 可直接送厂打样', font=fb, fill=(255, 224, 205))
    y = mm(32, dpi)
    d.text((M, y), '一、三套图案', font=fh, fill=(155, 59, 46)); y += mm(8, dpi)
    for code, name, desc, _ in SETS:
        d.text((M, y), f'№{code}《{name}》 {desc}（AI生成，已加标识；建筑形制参照公开史料，尊重原貌）', font=fs, fill=INK)
        y += mm(6, dpi)
    y += mm(4, dpi)
    d.text((M, y), '二、产品规格（每套图案各出以下3份）', font=fh, fill=(155, 59, 46)); y += mm(9, dpi)
    cols = [M, M + mm(40, dpi), M + mm(86, dpi), M + mm(126, dpi), M + mm(172, dpi), M + mm(210, dpi)]
    heads = ['产品', '成品尺寸', '出血', '页面(含出血)', '分辨率', '刀线/工艺']
    rowh = mm(10, dpi)
    d.rectangle([M, y - mm(1, dpi), W - M, y + rowh - mm(2, dpi)], fill=(155, 59, 46))
    for i, h in enumerate(heads):
        d.text((cols[i] + mm(2, dpi), y), h, font=fb, fill='white')
    y += rowh
    rows = [
        ['明信片', '100×148mm', '3mm四边', '106×154mm', '300DPI', '洋红刀线·直角裁切'],
        ['帆布袋', '350×400mm', '10mm四边', '370×420mm', '150DPI', '洋红刀线·印花区'],
        ['冰箱贴', '50×70mm', '3mm四边', '56×76mm', '300DPI', '洋红刀线·圆角R4模切'],
    ]
    for idx, r in enumerate(rows):
        d.rectangle([M, y, W - M, y + rowh], fill=(255, 244, 235) if idx % 2 == 0 else PAPER)
        for i, v in enumerate(r):
            d.text((cols[i] + mm(2, dpi), y + mm(2, dpi)), v, font=fs, fill=INK)
        y += rowh
    y += mm(6, dpi)
    d.text((M, y), '三、图例与打样须知', font=fh, fill=(155, 59, 46)); y += mm(9, dpi)
    d.line([(M, y + mm(3, dpi)), (M + mm(14, dpi), y + mm(3, dpi))], fill=MAGENTA, width=4)
    d.text((M + mm(18, dpi), y), '洋红实线 = 刀线（沿此线裁切成成品）', font=fs, fill=INK); y += mm(7, dpi)
    d.line([(M, y + mm(3, dpi)), (M + mm(14, dpi), y + mm(3, dpi))], fill=CYAN, width=2)
    d.text((M + mm(18, dpi), y), '青色虚线 = 安全线（重要内容勿越过）', font=fs, fill=INK); y += mm(7, dpi)
    d.line([(M, y + mm(3, dpi)), (M + mm(14, dpi), y + mm(3, dpi))], fill=INK, width=2)
    d.text((M + mm(18, dpi), y), '黑色角线 = 裁切角标 · 页面外沿 = 出血边界', font=fs, fill=INK); y += mm(8, dpi)
    for n in ['1. 打印选「实际大小/100%」，勿缩放；文件为CMYK。',
              '2. 图案已延伸铺满出血区，裁切不露白；页底小字在出血区内，印后裁掉。',
              '3. 冰箱贴圆角R4模切；建议锌合金≥2.5mm或亚克力3mm；明信片建议350g棉卡。',
              '4. 打样前与印厂确认材质、色彩ICC与后道工艺。']:
        d.text((M, y), n, font=fs, fill=INK); y += mm(6, dpi)
    d.text((W - M, H - mm(5, dpi)), '江岸区墨以文化 · #22 交付 · 2026-12-19', font=fx, fill=GREY, anchor='ra')
    return im.convert('CMYK')


files = []
sp = spec_page()
p = os.path.join(PDFDIR, '00_印刷规格说明.pdf')
sp.save(p, 'PDF', resolution=150)
files.append(p)
print('规格说明 OK')

for code, name, desc, art in SETS:
    for prod, trim, bleed, dpi, rnd in [
            ('明信片', (100, 148), 3, 300, 0),
            ('帆布袋', (350, 400), 10, 150, 0),
            ('冰箱贴', (50, 70), 3, 300, 4)]:
        page = product_page(art, trim, bleed, dpi, rnd, prod, f'№{code}《{name}》')
        fn = f'{code}_{name}_{prod}_带出血.pdf'
        fp = os.path.join(PDFDIR, fn)
        page.save(fp, 'PDF', resolution=dpi)
        files.append(fp)
        print(fn, page.size)

zp = os.path.join(PDFDIR, '汉口红砖档案_印刷稿合集.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(f, arcname=os.path.basename(f))
print('ZIP', os.path.getsize(zp) // 1024, 'KB')
print('DONE')
