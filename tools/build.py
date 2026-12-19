# -*- coding: utf-8 -*-
"""一键构建：把 src/ 源码 + assets/ 素材 + print_pdf_v2/ 印刷稿组装为可运行站点 dist/。

用法（在代码包根目录或任意位置）：
    python tools/build.py            # 完整构建（含 PDF base64 内嵌，dist/index.html 约27MB）
    python tools/build.py --no-embed # 轻量构建（不内嵌PDF，下载走HTTP回退，需本地服务器）

产物 dist/ 结构：
    index.html          主工具页（EMBED 内嵌9份PDF+ZIP，任何环境点击即下载）
    mobile3d/index.html 手机版3D预览（触屏优化，约17KB）
    sets/ mockups/      图案与3D贴图/样机图
    print_pdf_v2/       印刷PDF与合集ZIP（HTTP回退下载用）

构建幂等：可反复运行，EMBED 块按 /*EMBED_START*/.../*EMBED_END*/ 标记整体替换。
"""
import base64
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
DIST = os.path.join(ROOT, 'dist')
NO_EMBED = '--no-embed' in sys.argv


def copytree_merge(src, dst):
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        s, d = os.path.join(src, name), os.path.join(dst, name)
        if os.path.isdir(s):
            copytree_merge(s, d)
        else:
            shutil.copy2(s, d)


def main():
    # 1) 复制源码与素材
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    shutil.copy2(os.path.join(SRC, 'index.html'), os.path.join(DIST, 'index.html'))
    os.makedirs(os.path.join(DIST, 'mobile3d'))
    shutil.copy2(os.path.join(SRC, 'mobile3d.html'),
                 os.path.join(DIST, 'mobile3d', 'index.html'))
    # 图案：assets/sets/名称.png → dist/sets/名称/名称.png（与页面路径约定一致）
    for fn in os.listdir(os.path.join(ROOT, 'assets', 'sets')):
        if fn.lower().endswith('.png'):
            name = os.path.splitext(fn)[0]
            sub = os.path.join(DIST, 'sets', name)
            os.makedirs(sub, exist_ok=True)
            shutil.copy2(os.path.join(ROOT, 'assets', 'sets', fn),
                         os.path.join(sub, fn))
    copytree_merge(os.path.join(ROOT, 'assets', 'mockups'),
                   os.path.join(DIST, 'mockups'))
    copytree_merge(os.path.join(ROOT, 'print_pdf_v2'),
                   os.path.join(DIST, 'print_pdf_v2'))

    # 2) 内嵌 PDF/ZIP 为 base64（预览面板/静态服务器只放行图片时的根治方案）
    idx_path = os.path.join(DIST, 'index.html')
    html = open(idx_path, encoding='utf-8').read()
    embed = {}
    if not NO_EMBED:
        pdfdir = os.path.join(DIST, 'print_pdf_v2')
        for fn in sorted(os.listdir(pdfdir)):
            if fn.lower().endswith(('.pdf', '.zip')):
                data = open(os.path.join(pdfdir, fn), 'rb').read()
                embed['print_pdf_v2/' + fn] = base64.b64encode(data).decode('ascii')
    block = '/*EMBED_START*/const EMBED=' + json.dumps(embed, ensure_ascii=False) + ';/*EMBED_END*/'
    i = html.find('/*EMBED_START*/')
    j = html.find('/*EMBED_END*/')
    assert i != -1 and j != -1, 'src/index.html 缺少 EMBED 标记块'
    html = html[:i] + block + html[j + len('/*EMBED_END*/'):]
    open(idx_path, 'w', encoding='utf-8').write(html)

    size_mb = os.path.getsize(idx_path) / 1048576
    print(f'构建完成: dist/index.html {size_mb:.1f}MB, 内嵌文件 {len(embed)} 个')
    print('本地预览: 在 dist/ 目录运行  python -m http.server 8000  后访问 http://127.0.0.1:8000')
    print('双击 dist/index.html 亦可直接使用（下载走内嵌数据，无需服务器）')


if __name__ == '__main__':
    main()