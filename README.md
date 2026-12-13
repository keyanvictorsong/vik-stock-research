# 深度价值投资研究档案库

个人美股研究记录：用一套固定的「深度价值 + 多周期投资分析」框架（Step 0–13、证据分 A/B/C 级、100 分评分、估值三档与证伪条件），逐家公司核查财报与一手证据后留下的全部产出。按「个股 / ETF → 行业大类 → 公司档案」三层整理，每家档案第一屏就是最新评分、估值区间与买入档位。

> **免责声明 / Disclaimer**：本仓库为个人研究记录，经脱敏处理（不含任何个人持仓与账户信息）。所有内容仅供学习交流，**不构成投资建议**。估值与价格档位是研究框架的输出、不是买卖指令；市场有风险，决策请独立判断。
> This repository contains personal research notes, sanitized for publication. Nothing here is investment advice.

## 分类导航

### 个股（[stocks/](stocks/README.md)）

- [大型科技与互联网](stocks/mega-tech/README.md)：GOOGL、MSFT、META、AMZN
- [AI 半导体与网络](stocks/ai-semiconductors/README.md)：NVDA、AMD、AVGO、ANET、INTC、MU
- [AI 算力与新云](stocks/ai-compute-cloud/README.md)：CBRS、NBIS、IREN、CRWV
- [AI 电力与能源](stocks/ai-power-energy/README.md)：CEG、VST、GEV、VRT、NEE、ETN、PWR
- [网络安全](stocks/cybersecurity/README.md)：CHKP、FTNT、PANW、CRWD、NET
- [金融科技](stocks/fintech/README.md)：HOOD、SOFI、NU
- [医疗健康](stocks/healthcare/README.md)：REGN、LLY、MRNA
- [航天太空](stocks/space/README.md)：RKLB、SPCX
- [服务器与存储](stocks/servers-storage/README.md)：DELL、HPE、SNDK
- [AI 与企业软件](stocks/ai-software/README.md)：ANT、ORCL
- [消费餐饮](stocks/consumer/README.md)：MCD
- [工程机械与工业动力](stocks/industrials/README.md)：CAT
- [多元控股](stocks/conglomerate/README.md)：BRK.B

### ETF（[etfs/](etfs/README.md)）

- [主题 · 机器人](etfs/thematic-robotics/README.md)：KOID
- [主题 · 航天](etfs/thematic-space/README.md)：ORBX
- [能源 · 核电 · 公用事业](etfs/energy-utilities/README.md)：XLU、VPU、GRID、XLE、NLR
- [网络安全 ETF](etfs/cybersecurity/README.md)：HACK、CIBR
- [宽基与动量](etfs/broad-momentum/README.md)：SPMO

## 给 AI 的读法（How AI agents should read this repo）

1. **先读总表**：[`valuations.csv`](valuations.csv)（或 `valuations.json`）——每家公司一行：代码、最近评分、基础价值、保守价值、三档买入价、仓位上限、最近更新日期、档案路径。这是最新结论的单一事实源。
   Raw: `https://raw.githubusercontent.com/keyanvictorsong/vik-stock-research/main/valuations.csv`
2. **再读公司档案**：按上面的分类导航进入 `stocks/<大类>/<代码>.md` 或 `etfs/<大类>/<代码>.md`——最新结论全文 + 历次复核时间线。
3. **原始报告**：`reports/` 按日期存档，只增不改（git 历史可查），需要核对某次判断的原文时看这里。
4. **分析框架**：`skill/` 是产出这些报告的框架原文（SKILL.md + references/framework.md）。沿用同一框架分析新公司时，请遵循其中的证据分级与输出模板。

## 给读者的话

- 每家公司先看分类里的档案页，第一屏就是最新评分、价值与档位；想看推理过程再点进对应的日期报告。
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
