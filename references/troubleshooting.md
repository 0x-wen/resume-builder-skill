# 常见问题排查（Troubleshooting）

## Chrome 导出失败：`sandbox initialization failed: Operation not permitted`

在受限环境（如沙盒）里 Chrome 需要 `--no-sandbox`。`qa.py` 已内置该参数。如果仍失败，确认 Chrome 路径：

```bash
python3 scripts/qa.py resume.html --chrome "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

Linux 常见路径：`/usr/bin/google-chrome`、`/usr/bin/chromium`。

## 中文乱码 / 字体不对

模板字体栈：`"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",...`。

- macOS 通常有苹方，无需额外字体。
- Linux 若无中文字体，安装 Noto CJK：`apt install fonts-noto-cjk`。
- 用 `pdffonts resume.pdf` 确认嵌入字体。

## 打印出来不是 3 页 / 有空白尾页

- 确认模板里 `@page { size: A4; margin: 0; }`，且 `.page` 高度 296mm（略小于 297mm 避免边界溢出）。
- 打印设置：纸张 A4、**边距选"无"**、**勾选"背景图形"**。
- 浏览器"页眉和页脚"要关掉，否则会多出空白。
- 用 `pdfinfo resume.pdf | grep Pages` 核实。

## 内容被裁切（PDF 页数对但内容缺失）

见 `pagination.md`：跑 `qa.py` 看 `overflowPx`，>0 就是溢出。收紧对应页间距后重导出。

## 页面在屏幕上缩小显示 / 右侧空白

模板底部的 JS `fit()` 会在窄屏用 `zoom` 整页缩放。这是屏幕预览行为，打印时 `@media print` 里 `#stage{zoom:1 !important}` 会还原。若导出后仍缩放异常，检查打印 CSS 是否完整。

## 标签/对勾重叠

`.res` 标签列宽（`minmax(38px,auto)`）在标签过长时会自动放宽，中文两字标签仍保持 38px。仍要避免把"成效与不足"这类四字标签塞进 38px 列——两字（"成果"）最稳，其余信息放进列表条目。

## 英文内容导致某页溢出

英文同等信息量通常比中文更占横向宽度，容易多出一两行。处理顺序：

1. 先看 `.skill` / `.spec` / `.res` 的标签列——英文标签（"Core Modules"、"Languages / Frameworks"）比中文长，模板已用 `minmax(最小宽, auto)` 自适应；若标签仍在换行，优先**缩短标签本身**（"Languages" 而非 "Languages / Frameworks"）。
2. 再压 `.metric .s`、`.job p`、`.spec dd` 这类说明句，让它们落在一行。
3. 最后才动正文要点，且只删冗余措辞，不删事实。

## 页脚被挤出纸张（QA 却报 0）

`.page` 是固定高度的 flex 列。内容超高时页脚会被 `margin-top:auto` 顶出纸外，此时"内容底部 vs 页脚顶部"恒为 0，旧版探针会漏判。现版本同时测 `boxOverflowPx`（内容高度 vs 纸张框），模板也用 `.page > *{flex-shrink:0}` 禁止子块被压缩——两个信号任一 > 0 都算溢出。

## QA 脚本报告 placeholder leftovers

说明模板占位符没被完全替换，或示例数据里的 `demo@example.com` 没换成真实信息。检查 JSON 数据并重新渲染。正式投递前务必替换所有示例值。

## 想改样式但不想重新渲染

不要直接改生成的 HTML——下次渲染会覆盖。正确做法：改 `assets/template/resume.template.html` 的 CSS（会影响所有用户）或数据 JSON（改内容），然后重新跑 render + qa。

## 集成到 WorkBuddy / Claude 等 Agent

把整个目录放到 Agent 的 skills 目录：

- WorkBuddy 用户级：`~/.workbuddy/skills/resume-builder/`
- 项目级：`<项目>/.workbuddy/skills/resume-builder/`

Agent 会读取 `SKILL.md` 的 frontmatter（`name` / `description`）决定何时触发。目录名建议与 frontmatter 的 `name` 一致。
