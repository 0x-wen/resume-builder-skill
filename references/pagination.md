# 分页与溢出处理（Pagination）

简历排版的头号杀手是"内容超出固定页高被裁掉"。本项目的 `.page` 是固定高度（210mm × 296mm），溢出部分在打印时会被裁切——PDF 页数可能仍显示 3，但最后几行内容已经不见了。

## 页结构

```css
.page{
  width:210mm; height:296mm; padding:7mm 12mm 5mm;
  display:flex; flex-direction:column; position:relative;
}
.foil{margin-top:auto; ...}   /* 页脚自动贴底 */
```

正文区块在上，页脚用 `margin-top:auto` 贴底。当正文总高度超过可用高度时，页脚被顶下去，内容溢出被裁。

## 溢出诊断（必须量化，不要肉眼猜）

`qa.py` 内置 DOM 探针：遍历每页所有可见元素，取最深内容底部 `contentBottom`，减去页脚顶部 `foilTop`，得到 `overflowPx`。

- `overflowPx <= 0`：安全（负值越大余量越多，健康值 -10 ~ -30px）
- `overflowPx > 0`：**溢出，内容会被裁**，必须修复

修复后再跑 QA，直到所有页 `overflowPx <= 0`。

补充：也可直接查 PDF 文字确认末行有没有被裁：

```bash
pdftotext -f 2 -l 2 -layout resume.pdf - | tail -20
```

## 收紧顺序（不动字号、不删内容）

按影响从大到小依次收紧，每步后重新渲染 + QA：

1. **区块间距**：`.sec` margin-top、`.sec-h` margin-bottom
2. **卡片内边距**：`.proj` padding、`.proj.lite` padding/margin-top
3. **列表行距**：`ul.b li` line-height（1.5 → 1.46 → 1.42）、`li+li` margin-top（2px → 1px）
4. **成果区**：`.res` margin/padding、`.res-list li` line-height
5. **页脚/教育行**：`.foil` padding-top、`.edu` padding

**只对超出的那一页收紧**：用 `.proj.lite` 这类专属 class 影响第三页，不要动全局样式连带影响第一页。

字号底线：正文 ≥ 11px，行距 ≥ 1.4。仍放不下 → 加一页，用户要的"内容完整"优先于页数。

## 分页配置经验

- P1 信息密度最高（报头+定位+5条优势+6行技能+4段工作+6个指标），最容易溢出。若 P1 溢出，优先压指标格间距和核心优势行距。
- 详写项目放一起（P2），lite 项目 + 教育放最后（P3）。教育行不要单独占一页。
- 新增项目或给项目加成果行时，先跑 QA——很容易把最后一页顶出第 4 页（教育背景被挤走）。
- 页码页脚 `1 / 3` 由渲染器自动按 `pages` 数组长度生成，不用手写。

## 间距过紧的反面教训

用户要"一行展示"时如果一路压间距（标签列 50→34→auto、gap 7→4、padding 16→13），会出现"挤在一起不好看"，然后要求回退。正确做法见 `design-system.md` 的成果区经验：**精简文案实现单行，间距保持舒适值**。

## 页面配平目标

三页 overflow 都落在 -10 ~ -30px 最理想：既不溢出、也不留下大片空白。某页余量 > -40px（内容太靠上）时可适当放松间距或增大字号，让页面更饱满。
