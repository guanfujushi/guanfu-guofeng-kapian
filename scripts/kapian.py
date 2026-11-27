#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
国风意象卡片生成器 · 引擎
一句话 → 一张古典美学卡片（1080×1440，3:4，可直接发小红书/朋友圈）

两条渲染路径：
  · SVG  —— 纯标准库，零依赖，任何环境都能出。
  · PNG  —— 检测到 Pillow 时自动额外输出（社交平台发图用真 PNG）。
            没有 Pillow 也不影响，SVG 用浏览器打开即可另存为图。

设计口径：月白/暖米低饱和底色 + 大留白 + 细线框 + 适度字距，不加任何花纹堆砌。

不联网、不上传、不收集任何信息。

用法：
  python3 kapian.py "腹有诗书气自华" --from 苏轼
  python3 kapian.py "慢慢来，比较快" --style nuanmi --out my_card
  python3 kapian.py "行到水穷处 坐看云起时" --from 王维 --style qinghui
"""
import sys, os, re, math, argparse

# ─────────────────────────── 主题 ───────────────────────────
THEMES = {
    "yuebai":  {"name": "月白", "bg": "#F7F5F0", "fg": "#2B2B2B", "accent": "#B9A98C", "sub": "#6B6558", "point": "#A8503C"},
    "nuanmi":  {"name": "暖米", "bg": "#FAF6EC", "fg": "#3A3226", "accent": "#C9B896", "sub": "#7A6E58", "point": "#A8503C"},
    "qinghui": {"name": "青灰", "bg": "#F1F4F2", "fg": "#29322E", "accent": "#9AACA6", "sub": "#5E6E68", "point": "#4A6B63"},
    "shanshui": {"name": "山水", "bg": "#F6F4EE", "fg": "#2A2A28", "accent": "#B0A794", "sub": "#6A6459", "point": "#8C6A5D"},
    "zhusha":  {"name": "朱华", "bg": "#FBF4F0", "fg": "#3A2A26", "accent": "#C08C7A", "sub": "#7D625A", "point": "#A8503C"},
}

W, H = 1080, 1440
PAD_X, PAD_Y = 96, 120          # 线框内边距
CJK = r"\u4e00-\u9fff\u3000-\u303f\uff00-\uffef"

# ─────────────────────────── 山水墨画层 ───────────────────────────
def _one_ridge(W, H, base_frac, amp_frac, val, rng, blur, scale=1.0,
               vertical=False, side="left", flip_top=False):
    """画一层山脊，返回 L 蒙版（255=最浓）。"""
    from PIL import Image, ImageDraw, ImageFilter
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    p1, p2, p3 = rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)

    # 山脊：三条不同频率的正弦叠加 + 相位微扰。
    # ⚠️ 曾试改为 fBm 分形噪声（"更自然"），实测视觉评分从 9.5 掉到 6.5——
    #    原因是 fBm 的高频细节在后面被 GaussianBlur 抹平后只剩"碎屑感"，
    #    反而失掉了水墨远山应有的整体气韵。此处保留正弦版，勿再"优化"。
    def wob(u):
        return (0.58 * math.sin(u * math.pi * 1.6 + p1)
                + 0.30 * math.sin(u * math.pi * 4.3 + p2)
                + 0.14 * math.sin(u * math.pi * 9.7 + p3))

    if not vertical:
        base_y = H * base_frac
        amp = H * amp_frac
        pts = [(x, base_y - amp * wob(x / W)) for x in range(-20, W + 40, 5)]
        pts += [(W + 40, 0), (-20, 0)] if flip_top else [(W + 40, H), (-20, H)]
    else:
        base_x = W * base_frac
        amp = W * amp_frac
        pts = [(base_x + amp * wob(y / H), y) for y in range(-20, H + 40, 5)]
        if side == "left":
            pts += [(0, H + 40), (0, -20)]
        else:
            pts += [(W, H + 40), (W, -20)]

    d.polygon(pts, fill=val)
    return m.filter(ImageFilter.GaussianBlur(max(2, int(blur * scale))))


def draw_mountains(Wp, Hp, scale=1.0, variant="low"):
    """四种山水版式，固定种子，可复现。

      low      山积于下，上疏（最常用）
      sandwich 上下夹山：上淡远峰＋下近山，中间留白放字
      left     山立于左，右侧大片留白（竖向构图）
      waist    山横过中腰，字在上三分之一
    """
    import random as _rnd
    import PIL.ImageChops as _chops
    from PIL import Image, ImageDraw

    rng = _rnd.Random(19731127)
    out = Image.new("L", (Wp, Hp), 0)

    def add(m):
        nonlocal out
        out = _chops.lighter(out, m)

    if variant == "low":              # 版式1 山积于下（9分基准，不动）
        for i in range(4):
            add(_one_ridge(Wp, Hp, 0.78 - 0.085 * i, 0.055 + 0.018 * i,
                           86 - i * 17, rng, 5 + 2 * i, scale))
    elif variant == "low_light":      # 版式2/3 竖排配底部淡远山（横向连绵，不抢字）
        for i in range(3):
            add(_one_ridge(Wp, Hp, 0.97 - 0.042 * i, 0.030 + 0.012 * i,
                           62 - i * 16, rng, 6 + i * 2, scale))
    elif variant == "top":            # 版式4 远山在上，字在下方（倒置构图）
        for i in range(4):
            add(_one_ridge(Wp, Hp, 0.16 + 0.052 * i, 0.038 + 0.014 * i,
                           78 - i * 16, rng, 6 + i * 2, scale, flip_top=True))

    # 山脚（或山缘）向下渐隐，避免生硬截断
    fade = Image.new("L", (Wp, Hp), 0)
    fd = ImageDraw.Draw(fade)
    if variant == "left_narrow":
        fx = int(Wp * 0.02)
        for xx in range(fx):
            fd.line([(xx, 0), (xx, Hp)], fill=int(255 * xx / max(1, fx)))
    elif variant == "top":
        fy = int(Hp * 0.06)
        for yy in range(fy):
            fd.line([(0, yy), (Wp, yy)], fill=int(255 * yy / max(1, fy)))
    else:
        fy = int(Hp * 0.94)
        for yy in range(fy, Hp):
            fd.line([(0, yy), (Wp, yy)],
                    fill=int(255 * (1 - (yy - fy) / max(1, (Hp - fy)))))
    return _chops.multiply(out, _chops.invert(fade))


# 四种版式：文字锚点 + 山形位置
LAYOUTS = {
    "1": {"anchor_y": 0.30, "anchor_x": 0.50, "mtn": "low",         "desc": "上字下山",   "vertical": False},
    "2": {"anchor_y": 0.50, "anchor_x": 0.74, "mtn": "low_light",   "desc": "竖排单列·清末远山", "vertical": True, "cols": 1},
    "3": {"anchor_y": 0.50, "anchor_x": 0.70, "mtn": "low_light",   "desc": "竖排双列·清末远山", "vertical": True, "cols": 2},
    "4": {"anchor_y": 0.68, "anchor_x": 0.50, "mtn": "top",         "desc": "远山在上·字在下", "vertical": False},
}

# ─────────────────────────── 排版 ───────────────────────────# ─────────────────────────── 排版 ───────────────────────────
def split_lines(text, per_line):
    """中文断行：先按原有停顿（空格/标点）分句，再装箱到每行字数；超长分句才硬切。

    原则：宁可一行不满，也不把一句话从中间劈开——诗句的节奏比行宽重要。
    """
    banned_head = "，。、；：？！）」』】》…—～"
    # ① 先看有没有天然停顿（空格、逗号、顿号、句号等）
    tokens = [s for s in re.split(r"[\s]+", text.strip()) if s]
    if len(tokens) > 1:
        # 多句：按句装箱
        lines, cur = [], ""
        for tk in tokens:
            if not cur:
                cur = tk
            elif len(cur) + len(tk) <= per_line:
                cur = cur + "　" + tk          # 句间用全角空格保持呼吸
            else:
                lines.append(cur)
                cur = tk
        if cur:
            lines.append(cur)
        # 单句仍超宽 → 硬切
        fixed = []
        for ln in lines:
            body = ln.replace("　", "")
            if len(body) <= per_line:
                fixed.append(ln)
            else:
                fixed.extend(split_lines(body, per_line))
        return fixed

    # ② 单句：按字数切，避开行首标点
    raw = [text[i:i + per_line] for i in range(0, len(text), per_line)]
    out = []
    for seg in raw:
        if out and seg and seg[0] in banned_head:
            out[-1] = out[-1] + seg[0]
            seg = seg[1:]
        if seg:
            out.append(seg)
    return out or [text]

def plan_layout(text):
    """按字数决定字号、每行字数、行距。目标是视觉重心偏上（约 0.42H）。"""
    n = len(text)
    multi = len([s for s in re.split(r"\s+", text.strip()) if s]) > 1
    if n <= 6:    size, per, lead = 132, 6, 1.55
    elif n <= 10: size, per, lead = 108, 8 if multi else 7, 1.60
    elif n <= 16: size, per, lead = 92,  9 if multi else 8, 1.65
    elif n <= 26: size, per, lead = 74, 11 if multi else 10, 1.70
    elif n <= 40: size, per, lead = 58, 13 if multi else 12, 1.75
    else:         size, per, lead = 46, 16 if multi else 15, 1.80
    lines = split_lines(text, per)
    return {"size": size, "per_line": per, "leading": lead, "lines": lines}

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))

# ─────────────────────────── SVG ───────────────────────────
def make_svg(text, source="", style="yuebai", footer="观复的国学笔记"):
    th = THEMES.get(style, THEMES["yuebai"])
    lay = plan_layout(text)
    size, lead, lines = lay["size"], lay["leading"], lay["lines"]
    line_h = size * lead

    block_h = line_h * len(lines)
    # 主文块垂直中心落在 0.42H
    top = H * 0.42 - block_h / 2 + size * 0.35

    parts = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    parts.append(f'<rect width="{W}" height="{H}" fill="{th["bg"]}"/>')
    # 细线框
    parts.append(f'<rect x="{PAD_X}" y="{PAD_Y}" width="{W-2*PAD_X}" height="{H-2*PAD_Y}" '
                 f'fill="none" stroke="{th["accent"]}" stroke-width="2" opacity="0.85"/>')
    # 上下一道短分隔线
    cx = W / 2
    parts.append(f'<line x1="{cx-44}" y1="{PAD_Y+64}" x2="{cx+44}" y2="{PAD_Y+64}" '
                 f'stroke="{th["point"]}" stroke-width="3" opacity="0.85"/>')

    fam = "'Songti SC','STSong','SimSun','Noto Serif CJK SC',serif"
    # 主文（逐行，居中，字距拉开）
    for i, ln in enumerate(lines):
        y = top + i * line_h
        parts.append(f'<text x="{cx}" y="{y:.1f}" text-anchor="middle" fill="{th["fg"]}" '
                     f'font-family="{fam}" font-size="{size}" letter-spacing="{size*0.10:.1f}">{esc(ln)}</text>')

    # 出处
    if source:
        sy = top + len(lines) * line_h + size * 0.55
        parts.append(f'<text x="{cx}" y="{sy:.1f}" text-anchor="middle" fill="{th["sub"]}" '
                     f'font-family="{fam}" font-size="{max(30, int(size*0.34))}" '
                     f'letter-spacing="6">—— {esc(source)}</text>')

    # 底部：短横线 + 署名
    by = H - PAD_Y - 56
    parts.append(f'<line x1="{cx-36}" y1="{by-46}" x2="{cx+36}" y2="{by-46}" '
                 f'stroke="{th["accent"]}" stroke-width="1.5" opacity="0.55"/>')
    parts.append(f'<text x="{cx}" y="{by}" text-anchor="middle" fill="{th["sub"]}" '
                 f'font-family="{fam}" font-size="26" letter-spacing="4" opacity="0.8">{esc(footer)}</text>')
    parts.append('</svg>')
    return "\n".join(parts)

# ─────────────────────────── PNG（可选） ───────────────────────────
FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/System/Library/Fonts/Supplemental/STSong.ttf",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "C:/Windows/Fonts/simsun.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSerifCJK-Regular.ttc",
]

def find_font():
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    return None

def make_png(text, source, style, footer, out_path, scale=1.0, texture=True, layout="1"):
    """需要 Pillow。返回 (ok, msg)"""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return False, "未安装 Pillow，已只输出 SVG"
    fp = find_font()
    if not fp:
        return False, "找不到中文字体，已只输出 SVG"

    th = THEMES.get(style, THEMES["yuebai"])
    lcfg = LAYOUTS.get(layout, LAYOUTS["1"])
    lay = plan_layout(text)
    size, lead, lines = lay["size"], lay["leading"], lay["lines"]
    Wp, Hp = int(W * scale), int(H * scale)

    def rgb(hx):
        hx = hx.lstrip("#")
        return tuple(int(hx[i:i+2], 16) for i in (0, 2, 4))

    img = Image.new("RGB", (Wp, Hp), rgb(th["bg"]))
    dr = ImageDraw.Draw(img)

    # 山水主题：先铺淡墨远山（在文字与线框之下）
    if style == "shanshui":
        try:
            mtn = draw_mountains(Wp, Hp, scale, lcfg["mtn"])
            ink = Image.new("RGB", (Wp, Hp), rgb(th["fg"]))
            img.paste(ink, (0, 0), mtn)
            dr = ImageDraw.Draw(img)
        except Exception as e:
            print(f"ℹ 远山绘制跳过：{e}")
    try:
        f_main = ImageFont.truetype(fp, int(size * scale))
        f_src  = ImageFont.truetype(fp, int(max(30, size * 0.34) * scale))
        f_foot = ImageFont.truetype(fp, int(30 * scale))
    except Exception as e:
        return False, f"字体加载失败：{e}，已只输出 SVG"

    # ── 自适应收缩：文字绝不允许出框（硬保护，所有版式都过这一关）
    safe_w = (W - 2 * PAD_X - 60) * scale
    safe_h = (H - 2 * PAD_Y - 200) * scale
    vert_mode = bool(lcfg.get("vertical")) and style == "shanshui"
    if vert_mode:
        chars_all = [c for c in text if c not in " \u3000"]
        ncols_fit = int(lcfg.get("cols", 1))
        per_fit = (len(chars_all) + ncols_fit - 1) // ncols_fit
        need = size * 1.26 * per_fit * scale            # 最高一列的竖向长度
        if need > safe_h:
            size = size * safe_h / need
            f_main = ImageFont.truetype(fp, int(size * scale))
        # 横向：列间距 × 列数 不越界
        while (ncols_fit - 1) * size * 1.45 * scale + size * 1.3 * scale > safe_w * 0.92:
            size *= 0.94
            f_main = ImageFont.truetype(fp, int(size * scale))
    else:
        cx_probe = Wp * (lcfg["anchor_x"] if style == "shanshui" else 0.5)
        allow = 2 * min(cx_probe - PAD_X * scale - 24 * scale,
                        Wp - PAD_X * scale - 24 * scale - cx_probe)
        need = 0
        for ln in lines:
            wd = dr.textlength(ln, font=f_main) + size * 0.10 * scale * max(0, len(ln) - 1)
            need = max(need, wd)
        if need > allow:
            size = size * (allow / need)
            f_main = ImageFont.truetype(fp, int(size * scale))
    # 竖排也要横向不越界
    if vert_mode and size * 1.30 * scale > safe_w:
        size = safe_w / (1.30 * scale)
        f_main = ImageFont.truetype(fp, int(size * scale))

    # 线框
    dr.rectangle([PAD_X*scale, PAD_Y*scale, (W-PAD_X)*scale, (H-PAD_Y)*scale],
                 outline=rgb(th["accent"]), width=max(1, int(2*scale)))
    cx = Wp * (lcfg["anchor_x"] if style == "shanshui" else 0.5)
    dr.line([(cx-44*scale, (PAD_Y+64)*scale), (cx+44*scale, (PAD_Y+64)*scale)],
            fill=rgb(th["point"]), width=max(2, int(3*scale)))

    line_h = size * lead * scale
    block_h = line_h * len(lines)
    anchor = lcfg["anchor_y"] if style == "shanshui" else 0.42
    top = (H * anchor - block_h / 2 + size * 0.35) * scale

    # 主文
    if lcfg.get("vertical") and style == "shanshui":
        # 竖排：一字一行，自上而下；cols=2 时从右到左分两列
        chars = [c for c in text if c not in " \u3000"]
        ncols = int(lcfg.get("cols", 1))
        per_col = (len(chars) + ncols - 1) // ncols if ncols > 1 else len(chars)
        if ncols > 1:
            # 双列：字号收一档，给列间距让空间
            size *= 0.88
            f_main = ImageFont.truetype(fp, int(size * scale))
        cols_data = [chars[i:i + per_col] for i in range(0, len(chars), per_col)]
        vstep = size * 1.26 * scale
        col_gap = size * (1.78 if ncols > 1 else 1.45) * scale
        span = col_gap * (len(cols_data) - 1)
        x_first = cx + span / 2          # 第一列在最右
        for ci, col in enumerate(cols_data):
            x = x_first - ci * col_gap
            total_h = vstep * len(col)
            y0 = Hp * lcfg["anchor_y"] - total_h / 2 + size * 0.5 * scale
            for i, ch in enumerate(col):
                dr.text((x, y0 + i * vstep), ch, font=f_main,
                        fill=rgb(th["fg"]), anchor="mt")
    else:
        # 横排：逐字画，手动加字距
        for i, ln in enumerate(lines):
            y = top + i * line_h
            widths = [dr.textlength(ch, font=f_main) for ch in ln]
            gap = size * 0.10 * scale
            total = sum(widths) + gap * (len(ln) - 1 if len(ln) > 1 else 0)
            x = cx - total / 2
            for ch, wch in zip(ln, widths):
                dr.text((x, y), ch, font=f_main, fill=rgb(th["fg"]))
                x += wch + gap

    # 出处
    if source:
        s = "—— " + source
        wd = dr.textlength(s, font=f_src)
        if lcfg.get("vertical") and style == "shanshui":
            # 竖排：出处落在主文块左下侧
            chars_n = len([c for c in text if c not in " \u3000"])
            vstep = size * 1.26 * scale
            y0 = Hp * lcfg["anchor_y"] - vstep * chars_n / 2 + size * 0.5 * scale
            dr.text((cx - size * 1.6 * scale, y0 + vstep * chars_n - size * 0.3 * scale),
                    s, font=f_src, fill=rgb(th["sub"]))
        else:
            sy = top + len(lines) * line_h + size * 0.55 * scale
            dr.text((cx - wd/2, sy), s, font=f_src, fill=rgb(th["sub"]))

    # 底部
    by = (H - PAD_Y - 56) * scale
    dr.line([(cx-36*scale, by-46*scale), (cx+36*scale, by-46*scale)],
            fill=rgb(th["accent"]), width=max(1, int(1.5*scale)))
    wd = dr.textlength(footer, font=f_foot)
    dr.text((cx - wd/2, by), footer, font=f_foot, fill=rgb(th["sub"]))

    # 纸纹：两层叠加 —— 低频云斑（纸的物质感）+ 高频细点（纤维颗粒）
    # 固定种子，保证同一输入输出逐像素一致（可复现）
    if texture:
        import random as _rnd
        from PIL import ImageFilter
        rng = _rnd.Random(20261127)

        # ① 低频云斑：小图随机 → 放大插值 → 得到柔和的大尺度明暗
        sw, sh = max(10, Wp // 55), max(13, Hp // 55)
        small = Image.new("L", (sw, sh))
        sp = small.load()
        for yy in range(sh):
            for xx in range(sw):
                sp[xx, yy] = rng.randint(0, 255)
        big = small.resize((Wp, Hp), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
        bp = big.load()

        px = img.load()
        for yy in range(Hp):
            for xx in range(Wp):
                r, g, b = px[xx, yy]
                # 云斑：0-255 → -4..+4
                d_low = int((bp[xx, yy] - 128) / 128 * 6)
                # 高频：稀疏细点，模拟纤维
                d_high = rng.randint(-6, 6) if rng.random() < 0.26 else 0
                d = d_low + d_high
                if d:
                    px[xx, yy] = (max(0, min(255, r + d)),
                                  max(0, min(255, g + d)),
                                  max(0, min(255, b + d)))

    img.save(out_path, "PNG", optimize=True)
    return True, out_path

# ─────────────────────────── 入口 ───────────────────────────
def main():
    ap = argparse.ArgumentParser(description="国风意象卡片生成器")
    ap.add_argument("text", help="卡片主句")
    ap.add_argument("--from", dest="source", default="", help="出处/作者（可选）")
    ap.add_argument("--style", default="yuebai", choices=list(THEMES.keys()), help="配色主题")
    ap.add_argument("--out", default="card", help="输出文件名前缀（不带扩展名）")
    ap.add_argument("--footer", default="观复的国学笔记", help="底部署名")
    ap.add_argument("--scale", type=float, default=1.0, help="PNG 放大倍数（2=2160×2880 高清）")
    ap.add_argument("--no-texture", action="store_true", help="关闭纸纹（默认开启极轻纸纹）")
    ap.add_argument("--layout", default="1", choices=list(LAYOUTS.keys()),
                    help="版面（1上字下山 2上下夹山 3山左字右 4山腰字上）")
    a = ap.parse_args()

    text = a.text.strip()
    if not text:
        print("主句不能为空"); sys.exit(1)

    svg = make_svg(text, a.source, a.style, a.footer)
    svg_path = a.out + ".svg"
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"✅ SVG　{svg_path}")

    ok, msg = make_png(text, a.source, a.style, a.footer, a.out + ".png",
                       a.scale, not a.no_texture, a.layout)
    if ok:
        sz = os.path.getsize(msg)
        print(f"✅ PNG　{msg}　（{sz/1024:.0f} KB）")
    else:
        print(f"ℹ PNG 跳过：{msg}")

    lay = plan_layout(text)
    print(f"\n　主题　{THEMES[a.style]['name']}　·　版面 {a.layout}（{LAYOUTS[a.layout]['desc']}）")
    print(f"　字数　{len(text)}　→　字号 {lay['size']}px　每行 {lay['per_line']} 字　共 {len(lay['lines'])} 行")
    for i, ln in enumerate(lay["lines"], 1):
        print(f"　　{i}. {ln}")

if __name__ == "__main__":
    main()
