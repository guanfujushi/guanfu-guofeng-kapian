# 国风意象卡片 · 免费版

**作者：观复居士 ·商务合作：13148728713；微信号：guanfujs**

<p align="center">
  <img src="assets/card_shanshui_sushi.png" width="30%" alt="demo card - shanshui theme">
  <img src="assets/card_yuebai_wangwei.png" width="30%" alt="demo card - yuebai theme">
  <img src="assets/card_nuanmi_quote.png" width="30%" alt="demo card - nuanmi theme">
</p>
<p align="center"><sub>All three cards above were rendered by this very engine — one command each, zero image assets, deterministic output.</sub></p>

**Quick start** — one command, no dependencies:

```bash
python3 scripts/kapian.py "行到水穷处 坐看云起时" --from 王维
```

> Full series catalog (57 skills): [guanfujushi](https://github.com/guanfujushi/guanfujushi) · SkillHub marketplace: search **观复居士**

> Chinese classical-style quote card generator — give it one sentence and it renders a minimal ink-wash card with five low-saturation themes, generous whitespace, thin-line frames and Song-style typography at 1080x1440 (3:4). Four layout variants (the featured one places the text in the upper third above layered mountain silhouettes). Reproducible paper-grain texture, deterministic seeded rendering. SVG output needs no dependencies; PNG via optional Pillow. Layout engine only — never rewrites your text.

> 一句话 → 一张古典美学语录卡（1080×1440，3:4）
> SVG 零依赖输出，装了 Pillow 再加 PNG。

---

## 这是什么

一个**版式工具**，不是绘图工具。

你给它一句话，它按字数选字号、按停顿断行、选一套低饱和配色，排成一张留白很大的卡片。

它**不改**你的字，**不画**任何图案，**不做**任何判断。

---

## 安装

```bash
python3 --version          # 需要 3.7 以上
cd guanfu-guofeng-kapian
python3 scripts/kapian.py "腹有诗书气自华" --from 苏轼
```

**关于依赖：**

| 输出 | 依赖 |
|:--|:--|
| SVG | 无（纯标准库） |
| PNG | Pillow（`pip install pillow`） |

没装 Pillow 也能用——SVG 用浏览器打开，右键另存为图片即可。

---

## 使用三步

**第一步 · 想好那句话**

主句就是一个字符串。中间想断开的地方，用空格隔开：

```bash
python3 scripts/kapian.py "行到水穷处 坐看云起时" --from 王维
```

**第二步 · 选配色**

```bash
python3 scripts/kapian.py "…" --style qinghui
```

五套可选：`yuebai`（月白）、`nuanmi`（暖米）、`qinghui`（青灰）、`shanshui`（山水）、`zhusha`（朱华）。

**第三步 · 拿图**

输出 `card.svg` + `card.png`（同名）。要高清加 `--scale 2` → 2160×2880。

---

## 输出讲什么

| 主题 | 底色 | 适合 |
|:--|:--|:--|
| 月白 | 米白 | 诗句、格言，最通用 |
| 暖米 | 暖黄白 | 温情、家常 |
| 青灰 | 冷调浅灰 | 禅意、静心 |
| 山水 | 宣纸米白＋淡墨远山 | 山水意境、禅意、最有画面感 |
| 朱华 | 粉白 | 情感、怀旧 |

---

## 关于断行（这个工具的用心处）

中文卡片最怕的不是字丑，是**断句断错了**。

「行到水穷处 坐看 / 云起时」——「坐看」和「云起时」被拆到两行，节奏就散了。

所以本工具的断行规则是：

1. **先找天然停顿**（空格、逗号、句号），在停顿处断；
2. 只有单句本身超过行宽，才硬切；
3. 切完检查行首，标点（，。、；：？！）」』】》…—～）一律提回上一行末。

一句话：**宁可一行不满，也不把一句话从中间劈开。**

---

## 关于山水主题的四种版面

`--style shanshui` 会在纸上画一层淡墨远山。**同一主题下有四种完全不同的版面**，避免做系列时每张都长一个样：

| 版面 | 山在哪 | 字在哪 |
|:--|:--|:--|
| `--layout 1` ⭐ | 下方 | 上方横排（**主推**，系列默认） |
| `--layout 2` | 底部淡远山 | 右侧竖排单列 |
| `--layout 3` | 底部淡远山 | 右侧竖排双列（长句用） |
| `--layout 4` | 上方 | 下方横排 |

```bash
python3 scripts/kapian.py "行到水穷处 坐看云起时" --from 王维 --style shanshui --layout 2
```

山是**程序化画出来的**，固定种子，同一句话跑一百遍山峰形状一致——不是随机图。

**出框保护**：绘制前会先量字，超出版面就自动缩字号。横排靠右、竖排双列这类锚点偏心的版式尤其依赖这一关。

## 关于纸纹

纸纹分两层：低频云斑（纸的厚薄不匀）+ 高频细点（纤维颗粒）。

用**固定种子**生成，所以同一句话、同一个主题，跑一百遍像素级一致。这一点和「随手加个噪点」不一样——可复现，才能存档、对比、复跑。

不想要纸纹：加 `--no-texture`。

---

## 隐私声明

**本工具不收集任何信息。**

- 不联网：无任何网络请求代码，断网可跑；
- 不收集：不索取姓名、账号等任何信息；
- 不上传：没有服务端，图片只写在你指定的本地路径；
- 只有你主动指定的输出文件，没有隐藏日志。

可以自己翻 `scripts/kapian.py` 核对——纯标准库 + 可选 Pillow。

---

## 免责声明

> **本工具只提供版式与配色。所用配色取自传统五色观，属民俗文化参考，不构成任何决策依据。**
>
> 卡片上写什么、发到哪里、有没有人看，都由使用者自己决定。

---

## 目录结构

```
guanfu-guofeng-kapian/
├── SKILL.md              # 技能说明（配色表/字号表/参数表）
├── README.md             # 本文件
└── scripts/
    └── kapian.py         # 卡片引擎
```

---

## 常见问题

**Q：能画水墨画、插画、背景图吗？**

不能。这不是绘图模型，只排文字版面。要图请用别的工具，把图当底、这个工具排字。

**Q：字体能换吗？**

当前用系统宋体（macOS: Songti，Windows: SimSun，Linux: Noto Serif CJK）。脚本会按顺序找第一个可用的。

**Q：为什么我的图只有 SVG，没有 PNG？**

没装 Pillow。`pip install pillow` 后重跑即可。

**Q：能批量生成吗？**

可以，命令行循环调用即可。同一套参数出来的卡片风格完全统一，适合做系列。

---

## 同系列

更多传统文化主题的免费工具，可在技能市场搜索「观复居士」查看本系列全部技能。

---

## 联系与合作

- 🤝 **商务合作**：`13148728713`
- 💬 **微信号**：`guanfujs`
- 📱 **技能市场**：在技能市场搜索「**观复居士**」，可以看到本系列全部技能
- 📰 **公众号**：观复的国学笔记（国学 · 命理文化 · AI 内容工程系列更新）

*定制技能、内容合作、批量授权，欢迎联系。*

*国风意象卡片 v1.0.0 · MIT License*
