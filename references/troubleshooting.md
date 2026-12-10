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

`.res` 标签列宽（38px）小于标签文字宽度时会重叠。保持标签两字（"成果"），把"成效/不足"这类信息放进列表条目，不要加长标签。

## QA 脚本报告 placeholder leftovers

说明模板占位符没被完全替换，或示例数据里的 `demo@example.com` 没换成真实信息。检查 JSON 数据并重新渲染。正式投递前务必替换所有示例值。

## 想改样式但不想重新渲染

不要直接改生成的 HTML——下次渲染会覆盖。正确做法：改 `assets/template/resume.template.html` 的 CSS（会影响所有用户）或数据 JSON（改内容），然后重新跑 render + qa。

## 集成到 WorkBuddy / Claude 等 Agent

把整个目录放到 Agent 的 skills 目录：

- WorkBuddy 用户级：`~/.workbuddy/skills/resume-builder/`
- 项目级：`<项目>/.workbuddy/skills/resume-builder/`

Agent 会读取 `SKILL.md` 的 frontmatter（`name` / `description`）决定何时触发。目录名建议与 frontmatter 的 `name` 一致。
