# 主日36｜研究来源、释经取舍与原文接入笔记

核对日期：2026-12-19（Asia/Shanghai）。

配套稿：`ld36-sermon-content.md`；语料：`corpus/`。

## 0. 本次完成的范围

- 只做神学写作与原文核验，没有建仓库、没有部署。
- 结构与体例对照主日34成稿（`ld34-sermon-content.md`、`ld34-source-notes.md`）：一句话总结、最感动的3点、礼拜资料、讲章正文（两个指定要点）、释经与神学研读、18道讨论与答案分析、速记与可视化素材、原文引证库。
- 新增：快速记忆口诀（“识、护”）。
- 大纲两点原写作“认识他名的特权”“使用他名的责任”，正文指神时统一用“祂”，并在礼拜资料中说明。题目按大纲原样。

## 1. 原文来源与逐字核验

### 1.1 抓取

2026-12-19 用 curl 直接从 https://ccifellowship.org 抓取下列页面（全部 HTTP 200），原始 HTML 保存在 `corpus/raw/`。提取脚本 `corpus/build_corpus.py` 用 BeautifulSoup 取正文，把脚注 `<sup>n</sup>` 转成 `^n`（与主日34语料的标记方式相同），去掉站点参考经文列表（另存为 refs）。

| 块 | 来源 URL | 原始HTML SHA-256（前16位） |
|---|---|---|
| HC-1 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/lord-day-1 | `33e5c29ee9cb9572…` |
| HC-2 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/lord-day-1 | `33e5c29ee9cb9572…` |
| HC-31 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section2/part1/lord-day-12 | `1020e22ac4a843c7…` |
| HC-32 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section2/part1/lord-day-12 | `1020e22ac4a843c7…` |
| HC-92 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part1/lord-day-34 | `ab66742d84393e06…` |
| HC-93 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part1/lord-day-34 | `ab66742d84393e06…` |
| HC-94 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part1/lord-day-34 | `ab66742d84393e06…` |
| HC-95 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part1/lord-day-34 | `ab66742d84393e06…` |
| HC-99 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part1/lord-day-36 | `b687d8db59536ae9…` |
| HC-100 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part1/lord-day-36 | `b687d8db59536ae9…` |
| HC-101 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part1/lord-day-37 | `9f0d72bb1dbc221a…` |
| HC-102 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part1/lord-day-37 | `9f0d72bb1dbc221a…` |
| HC-122 | https://ccifellowship.org/books/book-of-praise/confessions/heidelberg-catechism/section3/part2/lord-day-47 | `db3962ddee7cf951…` |
| BC-1 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/1 | `b21e5e1293828abb…` |
| BC-2 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/2 | `8cd3abb35c763542…` |
| BC-8 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/8 | `d1952906410ce26c…` |
| BC-9 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/9 | `1dc6e4f92416641e…` |
| BC-10 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/10 | `39d2e6efe05a49e5…` |
| BC-21 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/21 | `2862f605b7289c42…` |
| BC-25 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/25 | `f522d4988df0bf03…` |
| BC-26 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/26 | `001360c8a723d01c…` |
| BC-27 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/27 | `37a5bf65f1c77903…` |
| BC-29 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/29 | `e2866d4b0c67d7ca…` |
| BC-34 | https://ccifellowship.org/books/book-of-praise/confessions/the-belgic-confession/34 | `6fcd17c2da0d0c4b…` |
| DORT-1-7 | https://ccifellowship.org/books/book-of-praise/confessions/canons-of-dort/section1/7 | `81fce52b3f5d7a74…` |
| DORT-1-14 | https://ccifellowship.org/books/book-of-praise/confessions/canons-of-dort/section1/14 | `d3e04469a88bac7e…` |
| DORT-3/4-6 | https://ccifellowship.org/books/book-of-praise/confessions/canons-of-dort/section3-4/6 | `1662565989204a48…` |
| DORT-5-6 | https://ccifellowship.org/books/book-of-praise/confessions/canons-of-dort/section5/6 | `a3d7deb7ef8e1702…` |
| DORT-5-15 | https://ccifellowship.org/books/book-of-praise/confessions/canons-of-dort/section5/15 | `b1636597c16e14d3…` |
| CREED-apostles | https://ccifellowship.org/books/book-of-praise/creeds/apostles-creed | `dced115dfc80a047…` |
| CREED-nicene | https://ccifellowship.org/books/book-of-praise/creeds/nicene-creed | `09c8eaa023c51594…` |
| CREED-athanasian | https://ccifellowship.org/books/book-of-praise/creeds/athanasian-creed | `8eeb9b6d5e2f8a68…` |

### 1.2 语料内容（32块）

- 海德堡：HC-99、HC-100（主日36）；HC-101、HC-102（主日37衔接）；HC-1、HC-2；HC-31、HC-32；HC-92（十诫全文，含第三条诫命）；HC-93、HC-94、HC-95（主日34语境）；HC-122（主祷文第一祈求）。
- 比利时信条：BC-1、2、8、9、10、21、25、26、27、29、34。
- 多特信经：DORT-1-7、DORT-1-14、DORT-3/4-6、DORT-5-6、DORT-5-15。
- 三大普世信经：使徒信经、尼西亚信经、亚他那修信经，清读全文。

### 1.3 核验结果（`corpus/verify_ld36.py` → `corpus/verify_report.txt`）

校验脚本**独立地**从 `corpus/raw/` 的原始 HTML 重新提取，而不是读取生成语料时的中间结果，然后比较：

```
A. corpus JSON vs fresh ccifellowship.org HTML: 32/32 match; mismatches: []
B. corpus markdown vs fresh HTML: 32/32 match; mismatches: []
C. /workspace/ld36/ld36-sermon-content.md: library verbatim blocks 32/32 match fresh HTML; mismatches: []
   referenced ids missing from library: []
   body passages (>= 12 chars) identical to confessional text: 1 ['“愿人都尊你的名为圣”。']
   secret strings found: []
```

- 32/32 块逐字一致，0 处不符。另与主日34时期保存的本地 CCI 语料（`/workspace/cci/*.json`）比对，海德堡与比利时正文、三大信经全文也一致，说明站点文本自那时以来没有变化。
- 正文引用的块 ID 全部存在于引证库。
- 泄漏扫描：正文（第一至第四部分）中与信条文本连续相同 12 字以上的片段，只剩 1 处：“愿人都尊你的名为圣”。这是主祷文的圣经祷文（太6:9；路11:2），不是信条作者的语句；第122问中引用它。正文一律把它当圣经祷文使用，网页若显示第122问，应从 HC-122 原文块载入。其余信条措辞已全部改为讲解式转述。
- 初次比对曾出现 5 个海德堡块“不符”，原因是校验脚本把外层包裹 article 中的下一问也读了进来，属于校验脚本的问题；限定为最内层 article 后全部一致。语料本身没有改动。

### 1.4 逐字规则

- 保留站点标点、空格与 `^n` 脚注标记。HC-92 中两处逗号后的空格是来源原样。
- 多特条文在本语料中只含条文正文，参考经文另列；主日34网站把多特参考经文并入了 `text` 字段。接入网站时以本 `corpus/` 为准，或统一格式但不得改字。
- 比利时与多特的条目标题取自页面 `<title>`／导航标题，与主日34语料的 title 字段一致。

## 2. 威斯敏斯特准则

- 参考本地保存的威斯敏斯特标准中文资料（`/workspace/pw_v21/data/westminster_rtf.json`），只用于写“威斯敏斯特准则摘要”：小要理第53–56问、大要理第111–114问、信仰告白第21、22章。
- 讲章第二部分第10节全部是摘要，已标明身份，没有逐字引用，也不与 CCI 文本混排。

## 3. 其他参考网站

- 本次没有另行打开 ccreformed.org、reformedbeginner.net、canrc.org、urcna.org、heritagereformed.com、prca.org、opc.org、canadianreformedseminary.ca、wts.edu、crts.edu 的具体页面；讲章的神学立场依据三项联合信条与三大信经本身。若网站“参考资料”页列出这些网站，应标为“推荐参考”，不要写成“已引用”。
- 历史背景（1563年海德堡、腓特烈三世、乌尔西努与奥利维亚努、重洗派拒绝起誓）依据改革宗教会史的通行叙述，没有逐条引用网页。

## 4. 历史与释经的保留事项

1. **出埃及年代**：早期说约主前1446年、晚期说约主前13世纪，并列；讲台说“约主前15或13世纪”。
2. **何烈山／西奈山**：通常认为是同一座山的两个名称，也有不同看法；传统位置穆萨山，另有塞巴尔山、拉兹山等说法。地图只作示意。
3. **米甸位置**：示意区域。
4. **摩西蒙召年龄**：据徒7:30与出7:7推算约八十岁。
5. **出3:14的含义**：自存、信实临在、主权自由三种理解并列。
6. **“耶和华的使者”（出3:2）**：改革宗常理解为神自己的显现，有人认为是道成肉身前的圣子；标为神学反思。
7. **荆棘的象征**：只作联想，标明是联想。
8. **钉十字架年份**：主后30年或33年，并列。
9. **公会夜审与《密西拿》**：后来的《密西拿·公会篇》规定死刑案不在夜间或节期审判；其与主后30年代实际程序的关系有学术讨论，讲章不定论“违法审判”。
10. **“亵渎”的定义**：《密西拿》把亵渎限定为说出神的名字，耶稣并未说出圣名；同样只说有讨论。
11. **福音书平行记载**：马可14:53–65、路加22:54、63–71、约翰18:19–24细节与次序略有不同；马可14:62“我是”与出3:14的呼应只作默想联想。
12. **利24章死刑**：明确限定为旧约神权政体，不是今日教会的刑罚模式。
13. **“最严重的罪”**：第100问的说法按罪的对象与性质理解；同时指出亵渎的话可得赦免（太12:31），避免令人绝望。
14. **静默旁观**：不是言语警察式的许可；劝阻要凭爱心、智慧、温柔。

## 5. 闭环与正统神学审核

| 审核项 | 结果 |
|---|---|
| 律法是否成为得救条件 | 否：十诫在感恩部分，强调先有救赎 |
| 基督神性 | 肯定：耶稣是神的儿子，公会的定罪是拒绝真理（尼西亚信经、BC-10） |
| 代赎 | 基督为我们承担亵渎的定罪与咒诅（加3:13；BC-21） |
| 救赎历史闭环 | 何烈山启示→西奈命令→人违背→基督承担→万民奉三一名→额上的名 |
| 圣约闭环 | 赐名立约→名放在百姓身上→违背→中保→新心→额上之名 |
| 圣经神学闭环 | 出3与太26:57–68互文对照表 |
| 罪—救赎—感恩 | 第三诫照镜→基督担当→感恩中认、求、荣 |
| 诗歌 | 只列编号 |
| 圣经经文 | 一律大意 |
| 凭据 | 文件不含任何账号、邮箱、密码或部署信息 |

## 6. 给建站方的接入提示

1. 首屏放一句话总结、最感动的3点、口诀“识、护”和两个要点。
2. 正文4处【会众原文阅读位置】：引言末 HC-99+100；第一点中 HC-99；第二点开头 HC-92 第三条诫命部分；第二点末 HC-122。用对应原文块就位，不要把提示文字显示给读者。
3. 三大信经与三项联合信条页面只从 `corpus/` 生成；完整阅读页可沿用主日34网站的完整语料 JSON。
4. 背景卡保留“较确定／须保留”两栏；地图标“示意”。
5. 诗歌只显示编号。
