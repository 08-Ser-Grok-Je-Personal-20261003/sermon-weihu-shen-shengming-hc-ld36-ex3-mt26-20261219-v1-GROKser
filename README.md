# 第三条诫命维护神的圣名 · 出埃及记3章 · 马太福音26:57–68 · 海德堡要理问答主日36
# The Third Commandment Guards God’s Holy Name · Exodus 3 · Matthew 26:57–68 · Heidelberg Catechism Lord’s Day 36

## 线上链接 / Live links

- GitHub Pages: https://08-ser-grok-je-personal-20261003.github.io/sermon-weihu-shen-shengming-hc-ld36-ex3-mt26-20261219-v1-GROKser/
- Surge: https://weihu-shen-shengming-hc-ld36-ex3-mt26-20261219-v1-grokser.surge.sh
- Repository: https://github.com/08-Ser-Grok-Je-Personal-20261003/sermon-weihu-shen-shengming-hc-ld36-ex3-mt26-20261219-v1-GROKser

讲题：第三条诫命维护神的圣名。要点：① 认识祂名的特权　② 使用祂名的责任。
口诀：先识名，后护名；恩典赐名，感恩护名。知、认、求、荣。戒咒、戒假、戒滥、戒默。
诗歌只列编号：圣诗第6首 · 韵诗3篇 · 韵诗29篇 · 韵诗第1篇 · 圣诗第9首。

静态多页网站（HTML / CSS / 原生 JS，无外部库）。结构与版式沿用主日34站点的玻璃拟态、近满宽布局、可折叠目录与三套主题。

## 结构 / Structure

| 文件 | 内容 |
|---|---|
| `index.html` | 总入口、一句话总结、三点默想、口诀、礼拜编号、视觉入口 |
| `sermon.html` | 完整讲章、释经、四个闭环、十二视角、十八道讨论、信条原文 |
| `points.html` | 两点专题：出3与太26对照、第99问两面、利24界限、主日37衔接 |
| `creeds-read.html` | 三大信经阅读与背诵 |
| `forms-read.html`, `hc.html`, `belgic.html`, `dort.html` | 本主日所用三项联合信条条文 |
| `compare.html` | 三信经、三信条、标明的威斯敏斯特准则摘要、四张对照表 |
| `memorize.html` | 闪卡、十五道填空、总结、金句、七天复习 |
| `resources.html` | 逐节大意、神的名参照表、历史保留、延伸参考网站 |
| `corpus/` | 信经与信条 JSON 与原始 HTML（CCI 文本，来自 ccifellowship.org） |
| `build.py` | 由 `src/` 与 `corpus/` 生成页面 |
| `verify_verbatim.py` | 对照 `corpus/raw/` 的逐字校验 |

## 版本说明 / Version notes

### v1.0 · 2026-12-19

- 新站：第三条诫命维护神的圣名（出埃及记3章；马太福音26:57–68；海德堡主日36，问99–100）。
- 两个要点贯穿首页、讲章与专题页。口诀：识、护。
- 三大普世信经与三项联合信条只由 `corpus/` 生成，并对照 `corpus/raw/` 核验。
- 讲章四处会众原文阅读位置分别载入问99与100、问99、问92（第三条诫命标出）、问122。
- 圣经讲解标为“大意”。威斯敏斯特小要理第53–56问、大要理第111–114问、信仰告白第21–22章只以标明的摘要出现。
- 诗歌只列编号，不转录歌词。指神时统一用“祂”。
- 历史保留：出埃及年代两说并列；何烈／西奈位置加框示意；公会夜审与《密西拿》只说有讨论；利未记24章死刑属旧约神权政体，不是今日教会的模式。

## 如何重新生成

```bash
python3 build.py
python3 verify_verbatim.py
python3 tools/check_links.py
python3 tools/qa.py /tmp/shots-ld36 --shots
python3 tools/contrast_audit.py /tmp/contrast-ld36
```

引文指令如 `{{HC 99}}`、`{{BC 26}}`、`{{DORT 1-14}}`、`{{CREED apostles}}` 只从 `corpus/` 取文。

## 保留与限制

- 地图标明为示意图。何烈／西奈确切山峰与米甸范围有多种说法，图上用虚线框，不指定唯一山峰。
- 出3:14的三种理解并列。马可14:62“我是”与出3:14的呼应只作默想联想。
- 闪卡进度只存在访问者浏览器的 localStorage。
- 延伸参考网站标为“延伸参考网站（未逐页引用）”。
