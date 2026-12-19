"""把三套原创图案与三张样机图转换为可在页面下载的 PDF 成果。
运行：python tools/make_asset_pdfs.py
输出：print_pdf_v2/图案原稿_*.pdf（300DPI）、样机展示_*.pdf（150DPI）
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'print_pdf_v2')
os.makedirs(OUT, exist_ok=True)
FONT = 'C:/Windows/Fonts/simsun.ttc'

PATTERNS = [
    ('A_巴公房子', 'assets/sets/巴公房子.png', 300),
    ('B_黎黄陂路604米', 'assets/sets/黎黄陂路604米.png', 300),
    ('C_茶港花窗', 'assets/sets/茶港花窗.png', 300),
]
MOCKUPS = [
    ('明信片A', 'assets/mockups/明信片样机A.jpg', 150),
    ('帆布袋B', 'assets/mockups/帆布袋样机B.jpg', 150),
    ('冰箱贴C', 'assets/mockups/冰箱贴样机C.jpg', 150),
]


def to_pdf(src, dst, dpi, label):
    im = Image.open(os.path.join(ROOT, src)).convert('RGB')
    w, h = im.size
    # 底部加 72px 米白标识条（AI 生成声明 + 名称）
    try:
        font = ImageFont.truetype(FONT, 26)
    except Exception:
        font = ImageFont.load_default()
    bar = 76
    page = Image.new('RGB', (w, h + bar), '#F2E8D5')
    page.paste(im, (0, 0))
    d = ImageDraw.Draw(page)
    d.text((20, h + 18), label + '  ·  AI生成图案 · 汉口红砖档案', fill='#4A3228', font=font)
    page.save(os.path.join(OUT, dst), 'PDF', resolution=dpi)
    mm = lambda px: round(px / dpi * 25.4, 1)
    print(dst, '%dx%dmm @%dDPI' % (mm(w), mm(h + bar), dpi),
          os.path.getsize(os.path.join(OUT, dst)) // 1024, 'KB')


for name, path, dpi in PATTERNS:
    to_pdf(path, '图案原稿_%s.pdf' % name, dpi, name)
for name, path, dpi in MOCKUPS:
    to_pdf(path, '样机展示_%s.pdf' % name, dpi, name)
