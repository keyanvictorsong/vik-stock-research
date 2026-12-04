> 公开版：个人研究记录，经脱敏处理，非投资建议。

# Megaspeed / NVIDIA AI 芯片走私·转运案核查报告
## 截至 2026 年 11 月 10 日（美西时间）｜针对《无之电台》2026-11-09 视频逐条核查

## Summary 总体结论

**不是“实锤”。核心指控——Megaspeed 把受管制 NVIDIA 芯片实物走私/转运进中国——至今仍是未证实的指控（unproven allegation），且被两名具名当事方公开否认。**

已坐实（实锤）的只是外围事实：Megaspeed 的公司沿革与巨额进口量、美新两国确有调查在进行、NVIDIA 董事会确在 2026-11-08 启动独立调查、黄仁勋确曾承认对妻子不忠、美国众议院确以 369–22 通过 Remote Access Security Act、新加坡与美国确有**其他**芯片走私/欺诈案件被起诉。但没有任何法院判决、DOJ 起诉书、BIS 处罚或实体清单动作认定 Megaspeed 违法转运；调查报道中最深入的 Bloomberg（2025-12-22）**明确没有找到芯片被转运到中国的直接证据**，并称美国调查“尚未确立任何违规”（has not established any violations）。

视频的主要问题是**把四个不同来源、不同口径的数字与案件拼成一条“实锤链”**：
1. $4.6B / 136,000 枚 GPU（Bloomberg，2023–2025 年 11 月，马来西亚+印尼**进口**记录）；
2. $4.8B（NYT 2026-10-29，马来西亚关联公司 2024-06–2026-02 购买的“含 NVIDIA 芯片的 AI 设备”，另一套贸易数据）；
3. 新加坡 Aperia 服务器欺诈案（2025 年 2 月起诉，与 Megaspeed 无公开关联）；
4. DOJ 起诉的 Super Micro 关联 $2.5B 案（2026 年 3 月解封，通路公司未具名、并非 Megaspeed）。
进口到马来西亚/印尼 ≠ 进口到中国；“现场只数到几千张 Blackwell”是库存差异与疑问，不是芯片去向的证明。

评级标准：(a) 官方/一手记录确认；(b) 权威媒体报道但未官方确认；(c) 被具名当事方否认；(d) 未找到可信证据。

| # | 视频主张 | 评级 | 一句话裁定 |
|---|---|---|---|
| 1 | 公司沿革/黄乐/Swiftdata/BVI | 大部分 (b)，注册事实近 (a) | 沿革与任期有企业登记支撑；最终实控人仍未解，Hexi 只是黄乐个人履历 |
| 2 | 13–13.6 万枚、过半 Blackwell、$4.8B 经马印“进口到中国”、2025 上半年为主、海关+法庭文件、2025 年 12 月诉讼 | 数字 (b) 但口径被混淆；“入华”与“12 月诉讼” (d) | 进口目的地是马/印，不是中国；无 2025 年 12 月诉讼存在 |
| 3 | $4.8B 进口 vs $5.7M 现金；柔佛未拆封；现场仅数千张卡 | (b) | 现金数字仅见转引 Bloomberg 的中文二手文；未拆封与“几千张”属实为报道，但 NVIDIA 称仓库另有清点、“大体全部”可对应 |
| 4 | 实物转运 vs 远程算力租赁；RASA 369–22；11-18 闭门简报 | 远程租赁 (b)；实物转运 (d)；RASA 与简报请求 (a) | 目前公开证据只支持“远程租赁”模式；RASA 尚未成法；简报只是被请求、尚未举行 |
| 5 | INF Tech 2,300 张经印尼“进口入华”；日本公司单笔 $1.2B 买 15,000 张 | 原始报道 (b)，视频版本 (d)/错误 | 两案都是芯片留在境外、远程租算力，不是实物进口入华，也不是单笔买断 |
| 6 | 官方行动 | 见正文逐项 | 调查真实存在（新警方 (a)、美方 (b)）；针对 Megaspeed 的起诉/处罚/清单：无 |
| 7 | 董事会独立调查；黄仁勋被情报盯上；与黄乐私人关系 | 董事会调查 (a) 已实时核验；“被盯上”为 (b) 情报评估报道；间谍指控遭中方 (c) 否认 | 黄仁勋只承认“不忠”、未点名黄乐；黄乐未被任何国家起诉 |

---

## Findings

### 1. Megaspeed 公司背景：7Road、黄乐、BVI、Swiftdata、Hexi Investment、陈永榜

**裁定：沿革主干 (b)（多家权威媒体依据企业登记文件报道，部分由研究机构汇编登记数据，可信度高）；“最终实控人是中国方面”仍未证实。**

- **注册与更名 (a/b)**：Megaspeed International Pte. Ltd. 于 2015 年在新加坡注册，原名 7Road International，2023 年 3 月更名为 Megaspeed International。Reuters 2026-11-10 Factbox 称此据其企业申报文件（business filings）；VendShare 汇编 ACRA 登记给出 UEN 201535940Z、2015-09-28 注册、注册地址 10 Collyer Quay。来源：Reuters Factbox（经 Northland News Radio 转载）https://northlandnewsradio.com/2026/11/09/factbox-what-we-know-about-megaspeed-singapore-based-customer-of-nvidia/（index，2026-11-10 读取）
- **与 7Road 的关系 (b)**：原为中国游戏公司 7Road（第七大道）的海外子公司，2023 年被剥离。NYT、Bloomberg、Reuters、参议员 Cotton 2025-10-13 致商务部长信（原文称其为 “spin-off of Chinese government-owned cloud company 7Road”）均如此描述；Cotton 信是**国会议员的指控性表述**，不是商务部认定。来源：https://www.cotton.senate.gov/news/press-releases/cotton-to-lutnick-investigate-chinese-government-spin-off-megaspeed-for-skirting-us-export-laws/（index/open，一手文件）
- **黄乐任期 (a/b)**：黄乐（Huang Le，英文名 Alice Huang，中国公民，与黄仁勋无亲属关系）2023 年 3 月起任董事总经理，约 8 个月后于 2023 年 11 月离任。Reuters Factbox 同上；C4ADS《Covert Compute》（2026 年 9 月）引企业数据称她同期任 PT Megaspeed International Indonesia 董事兼总经理（2023-03-06 至 2023-11-10），且 2023 年 3 月成为 Megaspeed 控股股东。来源：C4ADS 报告第 20–21 页 https://c4ads.org/wp-content/uploads/2026/09/Covert-Compute-C4ADS.pdf（index/open）
- **BVI 与 Swiftdata (b)**：2023 年 3 月股权先转至黄乐控制的英属维尔京群岛主体（中文报道称 Huang Le Limited）；2023 年 11 月 10 日先转 1 股、12 月 1 日其余 9,999,999 股全部转给新加坡新设公司 SwiftData Pte. Ltd.，C4ADS 称交易价据报为 US$10M，Swiftdata 自 2023-12-01 起持有全部 1,000 万股。C4ADS 同时明确指出核心未解问题是**“谁真正控制 SwiftData”**，并推测（assesses）黄乐 2025 年底可能仍有实际影响力——这是评估，不是登记事实。同上 C4ADS。
- **“陈永榜” (b，需注意姓名拼写)**：Reuters 更正后的 Factbox 写明 Swiftdata 董事人为新加坡公民 **Tan Yong Pong**（2023-10-31 任 Swiftdata 董事，不到两周后任 Megaspeed 董事），中文媒体所称“陈永邦/陈永榜”应为同一人的中文名转写。登记文件只证明他是董事/名义持有人，**没有任何官方文件认定他是或不是最终受益人**。
- **Hexi Investment / 上海和熙投资 (b，且与 Megaspeed 股权无直接关系)**：据 Bloomberg 经中文媒体转述，黄乐 2016 年在上海创办一家投资控股公司、曾任上海和熙投资董事，2017 年已转让其个人股份。这是黄乐的**个人履历背景**，视频若将其呈现为 Megaspeed 的持股通道，属于嫁接。
- **NVIDIA 云合作伙伴 (b)**：Megaspeed 官网自称亚太区 NVIDIA 算力云“核心合作伙伴”；Bloomberg 经中文媒体转述称其在 Swiftdata 接手后约 4 天（2023 年 11 月）成为 NVIDIA Cloud Partner；Bloomberg 2026 年 11 月后续报道称其**仍在** NVIDIA 官方云合作伙伴名单上。NVIDIA 官方名单本身未在本核查中逐项验证，故评 (b)。

### 2. 数量与金额：136,000 枚 / 过半 Blackwell / $4.8B / “经马印进口到中国” / 法庭文件与 2025 年 12 月诉讼

**裁定：进口数字本身 (b) 有出处，但视频把两套数据混为一谈；“进口到中国” (d) 无任何来源支持；“已公布法庭文件”与“2025 年 12 月诉讼/行动” (d) 查无此事。**

- **Bloomberg 的原始数字 (b)**：Bloomberg 2025-12-22 调查称，据马来西亚与印尼海关记录（由 Big Trade Data 汇编），Megaspeed 及其关联方自 2023 年至 2025 年 11 月进口**至少 $4.6B** 的 NVIDIA 硬件，涵盖约 **136,000 枚 GPU**，**过半为 Blackwell**；且大部分采购集中在 **2025 年 5 月 15 日之前的六周内**完成（赶在拜登时期东南亚许可制度原定生效前，该制度后被特朗普废止）。来源：Bloomberg 报道的完整二手摘要，Longbridge 2025-12-23 https://longbridge.com/news/270549423（index）；C4ADS 亦引用同一 $4.6B/2023–2025 口径（同上 PDF）。
- **$4.8B 是另一套数字 (b)**：NYT 2026-10-29 报道称，据 ImportGenius 贸易记录，Megaspeed 的**马来西亚关联公司**在 **2024 年 6 月至 2026 年 2 月**间购买了**至少 $4.8B 含 NVIDIA 芯片的 AI 设备**（注意：是“设备”总值、且窗口延续到 2026 年 2 月，不是 136,000 枚 GPU 的价款，也不是“2025 上半年进口到中国”）。来源：NYT 报道的二手摘要见 Arbiterz https://arbiterz.com/us-intelligence-suspects-chinese-spy-targeted-nvidia-ceo-jensen-huang/（index）与多家转载。
- **“经马来西亚和印尼进口到中国”——错误 (d)**：所有贸易记录显示的进口目的地都是**马来西亚（Speedmatrix Sdn Bhd）与印尼（PT Megaspeed International Indonesia）**，没有任何海关数据、海关查获或起诉文件显示这批货进入中国。C4ADS 2026 年 9 月报告中能举证的、经东南亚转运入港/入华的受管制 GPU 只有 **50 批、约 $13.4M**，且涉及的是其他实体（越南/印度/马来西亚通道），与 Megaspeed 的 $4.6B 是报告中分开的第三类“不透明股权结构”风险项；报告首页即声明“提及某实体不意味其违反任何法律”。同上 C4ADS。
- **“主要在 2025 年上半年”——部分吻合、需修正 (b)**：Bloomberg 的说法是大部分**采购**在 2025 年 5 月 15 日前六周内完成、大部分 Blackwell 在报道（2025 年 12 月）六个多月前已到货；NYT 2025-10 则称 Megaspeed 自 2025 年 7 月起已停止向 NVIDIA 下单。这支持“2025 年上半年集中到货”，但不支持“2025 年上半年集中入华”。
- **“已公布的法庭文件” (d)**：截至 2026-11-10，在 justice.gov 以 “Megaspeed” 检索**无任何结果**（无新闻稿、无起诉书）；没有任何法院文件认定或指控 Megaspeed 走私。与 Megaspeed 沾边的唯一法院文件是 **2026-11-09** 才提交的股东证券集体诉讼 *Kistenmacher v. NVIDIA Corporation and Jen-Hsun Huang*（加州北区联邦法院，案号 5:26-cv-13448），诉由是 NVIDIA/黄仁勋关于其与黄乐关系及 Megaspeed 表述涉嫌误导投资者——是**原告指控、未经审理**，且是 2026 年 11 月而非 2025 年 12 月。来源：Reuters 2026-11-09 https://www.reuters.com/world/nvidia-ceo-huang-sued-over-disclosures-related-suspected-chinese-spy-2026-11-09/（index）；案号见 https://lawfaculty.in/nvidia-and-ceo-jensen-huang-face-shareholder-class-action-over-alleged-misleading-disclosures-in-chinese-espionage-controversy/（index）
- **2025 年 12 月真实发生的是 (b)**：Bloomberg 调查发表（12 月 22 日）、Megaspeed 官网否认声明（12 月 23 日），以及据 NYT 2026-11-09 报道，**司法部在 2025 年底要求商务部暂停其行政调查、案件转为 DOJ 刑事调查**——是调查管辖的移交，不是诉讼，更不是定罪。视频所谓“December 2025 action/lawsuit”很可能是把这三件事（或 DOJ 另案中“2025 年 12 月布置假服务器”的情节，见 §6）误植为针对 Megaspeed 的法庭行动。

### 3. $5.7M 现金、柔佛未拆封服务器、现场仅数千张 GPU

**裁定：三项都是 (b) 报道层面的说法，其中后两项出处扎实但结论被夸大；没有任何一项构成“芯片已入华”的证据。**

- **$5.7M 现金 (b，证据链较弱)**：该数字仅见于转引 Bloomberg 的中文二手报道（TechFlowPost 2026-11-09：“2023 年底账上只有 $5.7M 现金，而此后不到两年进口的 NVIDIA 设备价值是其 800 多倍”）。Reuters Factbox 依据申报文件给出的可交叉验证数字是：总资产 2023 年 $33M → 2024 年约 $3B，营收 2023 年 0 → 2024 年 $294M，2024 年税后亏损 $20M；Reuters 未给出 $5.7M 现金一项。故 $5.7M 可标“据 Bloomberg 查阅的申报文件”，不能标官方确认。来源：https://www.techflowpost.com/en-US/article/35199（index）；Reuters Factbox 同 §1。
- **未拆封服务器 (b)**：NYT 2025-10 报道，2024 年底商务部官员到访 Megaspeed 在马来西亚的数据中心，发现 NVIDIA 设备仍在原包装箱中，由此引发 BIS 调查；Cotton 参议员 2025-10-13 信（
...[truncated 11021 chars]