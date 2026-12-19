# #22 老街文创图案设计助手 · 完整代码包

系列：**汉口·红砖档案 HANKOU BRICK ARCHIVE** · 发单方：江岸区墨以文化 · 2026-12-19

## 目录结构

```
完整代码包/
├── src/                        ← 全部前端源码（纯代码，无内嵌数据）
│   ├── index.html              主工具页源码（约45KB）
│   │     五节：①三套图案灯箱 ②3D样品预览+样机图 ③印刷规格表
│   │           ⑤下载印刷文件 ⑥素材来源合规
│   │     功能：中/EN一键切换、CSS 3D实体样品（拖拽/翻面/转一圈）、
│   │           base64内嵌下载（EMBED块）、灯箱、
│   │           右下角悬浮语言小助手（💬按钮唤起对话窗，7个快捷问题+手输问答，Esc关闭）
│   └── mobile3d.html           手机版3D预览源码（约17KB，触屏优化）
│         单指拖拽、双击翻面、自适应缩放、44px大按钮、中英切换
├── assets/
│   ├── sets/                   三套2K原创图案PNG（AI生成·已标识）
│   │     巴公房子.png / 黎黄陂路604米.png / 茶港花窗.png
│   └── mockups/                3D贴图tex_*.jpg（900px）+ 3张AI样机图jpg
├── tools/
│   ├── make_pdf_v2.py          印刷稿生成器：3图案×3产品=9份CMYK带出血PDF
│   │                           + 00规格说明 + 合集ZIP（Pillow实现）
│   └── build.py                一键构建：源码+素材+PDF → dist/ 可运行站点
│                               （自动把PDF/ZIP以base64嵌入EMBED块）
├── print_pdf_v2/               9份印刷PDF + 00规格说明 + 合集ZIP（成品）
├── docs/
│   ├── 交付说明与演示脚本_v2.md  订单逐项对照/5分钟演示/下载→打印三步/验证记录
│   └── 素材来源表_v2.md          AI生成明细/实拍参考用途/史料链接/红线自查
└── dist/                       构建产物（build.py生成，可直接部署/双击使用）
```

## 快速开始

```bash
# 依赖（仅印刷稿生成需要；纯前端零依赖）
pip install pillow pypdf

# 1. 重新生成9份印刷稿（换图案只需替换 assets/sets/ 下同名PNG）
python tools/make_pdf_v2.py

# 2. 一键构建站点（内嵌PDF，任何环境点击即下载）
python tools/build.py            # 完整构建，dist/index.html 约27MB
python tools/build.py --no-embed # 轻量构建（下载走HTTP，需服务器）

# 3. 本地预览
cd dist && python -m http.server 8000
# 浏览器打开 http://127.0.0.1:8000
# 或直接双击 dist/index.html（下载走内嵌数据，无需服务器）
# 手机版：http://127.0.0.1:8000/mobile3d/
```

## 关键实现说明

### 1. 下载为什么用 base64 内嵌（EMBED）
部分预览面板/静态服务器只放行图片，PDF/ZIP 请求一律 404。
`build.py` 把 9 份 PDF + ZIP 编码进 `const EMBED={路径:base64}`（`/*EMBED_START*/.../*EMBED_END*/` 标记块，幂等替换）。
页面 `save()` 优先 `atob→Uint8Array→Blob→<a download>` 强制落盘，fetch 回退，新窗口兜底——三层保障，断网/file:// 均可下载。
注意 `URL.revokeObjectURL` 延迟须 ≥15000ms，否则大文件下载会被取消。

### 2. 印刷规范（make_pdf_v2.py）
| 产品 | 成品 | 出血 | 页面 | DPI | 工艺 |
|---|---|---|---|---|---|
| 明信片 | 100×148mm | 3mm | 106×154mm | 300 | 直角裁切 |
| 帆布袋 | 350×400mm | 10mm | 370×420mm | 150 | 印花区 |
| 冰箱贴 | 50×70mm | 3mm | 56×76mm | 300 | 圆角R4模切 |

洋红实线=刀线，青色虚线=安全线（内缩3mm），黑色四角裁切角标；
图案 cover 铺满含出血页面防裁切露白；CMYK 输出；页脚印「AI生成图案」标识。
打印选**实际大小100%**，沿洋红刀线裁切即打样。

### 3. 3D 样品（纯CSS，零库）
`perspective + preserve-3d + backface-visibility`，正反面 + 四条厚度边；
明信片背面含邮票框/6格邮编/书写线；帆布袋双提手+织纹缝线；冰箱贴翻面磁吸背板。
Pointer Events 统一鼠标/触屏；手机版补 double-tap 翻面与按屏自适应 scale。

### 4. 中英切换
`body.lang-zh/en` 控制 `.zh-only/.en-only` 显隐；数据带 En 字段；
`setLang()` 重渲染全部动态区（图案/规格/对话/下载/3D/样机）。

### 5. 对话工具
纯前端离线问答：左任务栏快捷问题 + 关键词匹配应答（中英关键词），
覆盖尺寸/出血/打样/材质/定价/合规等订单相关问题。

## 验证记录
- pypdf 实测 10 份 PDF 毫米尺寸全部达标（误差≤0.1mm 为 DPI 取整）
- EMBED 11 个文件解码后与磁盘逐字节一致，魔数（%PDF/PK）正确
- 手机视口（390×844触屏）端到端：拖拽/双击翻面/图片加载/英文态 ALL_OK
- 本代码包内 `make_pdf_v2.py → build.py` 全链路复现通过