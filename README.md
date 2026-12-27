# 深度价值投资研究档案库

个人美股研究记录：用一套固定的「深度价值 + 多周期投资分析」框架（Step 0–13、证据分 A/B/C 级、100 分评分、估值三档与证伪条件），逐家公司核查财报与一手证据后留下的全部产出。按「个股 / ETF → 行业大类 → 公司档案」三层整理，公司页汇总已有的评分、估值和历史复核记录。

> **免责声明 / Disclaimer**：本仓库为个人研究记录，经脱敏处理（不含任何个人持仓与账户信息）。所有内容仅供学习交流，**不构成投资建议**。估值与价格档位是研究框架的输出、不是买卖指令；市场有风险，决策请独立判断。
> This repository contains personal research notes, sanitized for publication. Nothing here is investment advice.

## 把这个链接直接发给 AI

把下面这段发给能联网读取网页的 AI，把公司名换成你想研究的股票。仓库里还没收录的公司，也能用同一套方法从头研究。

```text
https://github.com/keyanvictorsong/vik-stock-research
请先读这个仓库里的 skill/SKILL.md 和 skill/references/framework.md。
用这套方法分析开市客（COST）。如果有旧报告，先说明上次的结论和日期。如果没有，从最新财报和公开资料开始。
请附原始链接，分清财报数据、市场预测和你的假设。注明财报期间和报价时间，用两种方法分别估值，列出关键算式和会推翻结论的证据。
如果明年利润比预期少两成，每股估值如何变化？写明其他假设是否改变。
读不到网页或缺少资料就说明缺口，不要编数字。
```

**只想核对以前的估值**，可以改问“请读英伟达 2026 年 12 月 10 日的收盘专题，固定 2028 财年调整后每股盈利预测，比较 12 倍和 10 倍市盈率，列出算式和差额。” 新旧估值要分开看。

若助手只看到了首页，可把[估值步骤](skill/SKILL.md)和[完整框架](skill/references/framework.md)的正文一起给它。先核实它引用的原始资料，再判断假设是否合理。

## 第一次来，拿英伟达试一下

**只看结果，直接在网页上点。** [总表](valuations.csv) → 搜 `NVDA` → 看 `last_updated` → [英伟达公司页](stocks/ai-semiconductors/NVDA.md) → [2026 年 12 月 16 日甲骨文与英伟达专题](reports/2026-12-16-oracle-nvidia.md)。表里也有只跟踪、还没有完整估值的标的。更新日指这条研究记录的日期，具体行情时间、评分沿用情况和假设以当期报告为准。空白表示该项未给出。

**先改一个数。** 以[12 月 10 日的旧报告](reports/2026-12-10-NVDA-收盘估值与买入参考.md)举例。[当时的快照](models/NVDA/2026-12-10-snapshot.json)里，英伟达 2028 财年预期调整后每股盈利为 16.65 美元。假设盈利不变，市场愿意为每一美元盈利付多少钱？

| 假设的市盈率 | 每股盈利 × 倍数 | 模型值（美元/股） |
|---:|---:|---:|
| 12 倍 | 16.65 × 12 | 199.80 |
| 10 倍 | 16.65 × 10 | 166.50 |

两种情景相差 **33.30 美元/股**。这里沿用同一份历史预测，未扣减额外收入损失。12 月 10 日的基础值另含中国工作站显卡销售损失假设，详见[当日压力测试](reports/2026-12-10-NVDA-中国芯片出口与估值.md)。这些数值都不能当作实时股价或下单信号。

### 下载和更新

- **不用 Git**。在仓库主页点绿色 **Code → Download ZIP**，解压后打开包含这份 README 的文件夹。更新时重新下载并解压。
- **装了 Git**。第一次在终端逐行运行下面两行。以后在同一目录执行 `git pull --ff-only`，同步已经发布的文件。自己写的笔记建议另存，若遇到分支分叉或本地修改冲突，请先备份检查。拉取文件不会重新计算行情。

```sh
git clone https://github.com/keyanvictorsong/vik-stock-research.git
cd vik-stock-research
```

### 让 AI 跑一次

在仓库根目录启动已安装并登录的 [Claude Code](https://code.claude.com/docs/en/skills)，确认信任项目后，在 **Claude Code 对话里**选下面一个问题试试。使用 AI 可能消耗你的额度。

**历史复算**，只读仓库，不需要查询行情。

```text
/vik-value 只复算 NVDA 2026-12-10 快照，保持 FY2028 调整后每股盈利不变，比较 12 倍和 10 倍市盈率，列出输入文件路径、算式和差额。不要联网，不写文件。
```

**研究一家公司**，把代码换成你关心的公司。需要助手能查阅公开资料。

```text
/vik-value 分析 NVDA。核对最新财报、指引和报价，分别标明财报期间及报价时间，附原始链接。按完整框架给出两种估值方法、悲观和基础情景、考虑买入的条件与安全边际、什么证据会推翻结论。与上次报告比较。缺证据就写明，别补数字。
```

**没有斜杠命令或使用其他助手**，让能读文件的助手打开这个文件夹，将上面问题开头的 `/vik-value` 换成“先读 [skill/SKILL.md](skill/SKILL.md) 和 [skill/references/framework.md](skill/references/framework.md)，再按其中规则完成以下任务”。只用网页聊天时，附上这两份文件以及对应的报告、快照。不要上传账户、持仓或密钥。

**只想验算数字**，装有 Python 3.8 或更高版本时，在仓库根目录运行 `python3 models/NVDA/2026-12-10.py`。Windows 上也可用 `py -3 models/NVDA/2026-12-10.py`。查看 `No additional loss` 行的 `10x`、`12x` 两列。脚本只读本地数据，第一行的 126.19 是盘中参考价。收盘专题采用 125.57 美元。

[GitHub 下载说明](https://docs.github.com/en/get-started/start-your-journey/downloading-files-from-github) · [克隆说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository) · [Git 更新说明](https://git-scm.com/docs/git-pull)

## 分类导航

[公司介绍](introductions/README.md) 从顾客为什么付钱讲起。第一篇带你去便利店，看看 [Fortinet 的两张账单](introductions/FTNT.md)。

### 个股（[stocks/](stocks/README.md)）

- [大型科技与互联网](stocks/mega-tech/README.md)：GOOGL、MSFT、META、AMZN、NFLX · [奈飞 12 月 24 日收盘首次覆盖](reports/2026-12-25-NFLX.md) · [亚马逊](reports/2026-12-26-AMZN.md)、[微软](reports/2026-12-26-MSFT.md)、[谷歌](reports/2026-12-26-GOOGL.md) 12 月 24 日收盘复核
- [AI 半导体与网络](stocks/ai-semiconductors/README.md)：NVDA、AMD、AVGO、ANET、INTC、MU · [美光 12 月 22 日收盘复核](reports/2026-12-22-MU.md)
- [AI 算力与新云](stocks/ai-compute-cloud/README.md)：CBRS、NBIS、IREN、CRWV · 12 月 24 日收盘复核 [CoreWeave](reports/2026-12-26-CRWV.md)、[Nebius](reports/2026-12-26-NBIS.md)、[IREN](reports/2026-12-26-IREN.md)
- [AI 电力与能源](stocks/ai-power-energy/README.md)：CEG、VST、GEV、VRT、NEE、ETN、PWR
- [网络安全](stocks/cybersecurity/README.md)：CHKP、FTNT、PANW、CRWD、NET、ZS · [六家公司估值与换股情景](reports/2026-12-17-cybersecurity.md) · [Fortinet 12 月 24 日收盘复核](reports/2026-12-26-FTNT.md)
- [金融科技](stocks/fintech/README.md)：HOOD、SOFI、NU · [SoFi 与甲骨文 12 月 18 日收盘复核](reports/2026-12-20-oracle-sofi.md)
- [医疗健康](stocks/healthcare/README.md)：REGN、LLY、MRNA
- [航天太空](stocks/space/README.md)：RKLB、SPCX · [星舰两级回收后复核 SpaceX](reports/2026-12-22-SPCX.md) · [铱星交割后复核 Rocket Lab](reports/2026-12-22-RKLB.md)
- [服务器与存储](stocks/servers-storage/README.md)：DELL、HPE、SNDK · [戴尔 12 月 18 日收盘复核](reports/2026-12-20-DELL.md)
- [AI 与企业软件](stocks/ai-software/README.md)：ANT、ORCL、ZETA · [甲骨文财报与英伟达估值](reports/2026-12-16-oracle-nvidia.md) · [甲骨文与 SoFi 12 月 18 日收盘复核](reports/2026-12-20-oracle-sofi.md) · [甲骨文 12 月 24 日收盘复核](reports/2026-12-26-ORCL.md) · [Zeta 12 月 21 日首次覆盖](reports/2026-12-21-ZETA.md)
- [电动车与自动驾驶](stocks/ev-autonomy/README.md)：TSLA · [特斯拉 12 月 24 日收盘首次覆盖](reports/2026-12-25-TSLA.md)
- [消费餐饮](stocks/consumer/README.md)：MCD
- [工程机械与工业动力](stocks/industrials/README.md)：CAT
- [多元控股](stocks/conglomerate/README.md)：BRK.B

### ETF（[etfs/](etfs/README.md)）

- [主题 · 机器人](etfs/thematic-robotics/README.md)：KOID · [人形机器人 ETF 12 月 18 日收盘复核](reports/2026-12-20-KOID.md)
- [主题 · 航天](etfs/thematic-space/README.md)：ORBX
- [能源 · 核电 · 公用事业](etfs/energy-utilities/README.md)：XLU、VPU、GRID、XLE、NLR · [机房通电，五只 ETF 怎么选？](reports/2026-12-15-power-etfs.md)
- [网络安全 ETF](etfs/cybersecurity/README.md)：HACK、CIBR
- [宽基与动量](etfs/broad-momentum/README.md)：SPMO

## 给 AI 的读法（How AI agents should read this repo）

1. **先读总表**：[`valuations.csv`](valuations.csv)（或 `valuations.json`）——每家公司一行：代码、最近评分、基础价值、保守价值、三档买入价、仓位上限、最近更新日期、档案路径。部分字段可能为空或沿用上次评分，先核实状态和基准日。
   Raw: `https://raw.githubusercontent.com/keyanvictorsong/vik-stock-research/main/valuations.csv`
2. **再读公司档案**：按上面的分类导航进入 `stocks/<大类>/<代码>.md` 或 `etfs/<大类>/<代码>.md`——最新结论全文 + 历次复核时间线。
3. **原始报告**：`reports/` 按日期存档，只增不改（git 历史可查），需要核对某次判断的原文时看这里。
4. **分析框架**：`skill/` 是产出这些报告的框架原文（SKILL.md + references/framework.md）。沿用同一框架分析新公司时，请遵循其中的证据分级与输出模板。

## 给读者的话

- 每家公司先看分类里的档案页，先确认日期和当前可用的评分、价值与档位；想看推理过程再点进对应的日期报告。
- 评分与价值会随财报复核而变，变化都留在档案页的时间线和 git 历史里，不删旧判断——对错都留痕。

## 结构

| 路径 | 内容 |
|---|---|
| `valuations.csv` / `valuations.json` | 全部标的最新估值总表（机器可读） |
| `stocks/<大类>/<代码>.md` | 个股档案（最新结论 + 复核时间线） |
| `etfs/<大类>/<代码>.md` | ETF 档案 |
| `reports/` | 按日期存档的原始分析报告（脱敏公开版） |
| `skill/` | 深度价值 + 多周期分析框架原文 |

## 维护估值档案

完成新公司的估值后，在行业目录建公司页、登记行业索引，在 `reports/` 增加带日期的报告，并同步 `valuations.csv` 和 `valuations.json` 的同一行。复核已有公司时先读上次报告，按最新行情、财报、指引及影响结论的事件刷新，说明假设和估值变化，保留历史报告。专项复核应标明哪些估值和评分属于以前的版本。

每次更新只提交已脱敏的研究、公开来源和复算材料，核对两张总表与公司页一致。推送后从远端默认分支确认提交与报告链接。已完成的公开档案独立于单期视频工作目录。

在仓库根目录运行 `python3 tools/check_archive.py`，检查代码唯一性、两张总表、档案日期、行业导航和报告路径。工具只做结构核对，行情时效和估值公式仍需单独复核。
