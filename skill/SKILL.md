# 深度价值 + 多周期投资分析

## 触发与输入

- Use this skill whenever the user gives a company, a ticker, or a video link about a company or a stock and asks for analysis, a summary, or what to do.

- Read `references/framework.md` in this skill folder before starting and follow its Step 0 to Step 13, its evidence rules, its scoring system, and its final output template exactly.

- When the input is a YouTube link, first summarize the video and separate the creator claims into facts, judgments, and speculation with timestamps or chapters.

- Treat a video as C level evidence that can only supply leads or counter evidence and never support a core conclusion on its own.

- When a video covers several companies, give a short comparison table first, then run the full framework on the central company and brief comparisons on the others unless the user names only one.

## 研究

- Search the web for current price, valuation, filings, earnings, guidance, and policy before drawing any conclusion about those topics.

- Put A level sources first, such as SEC filings, company investor relations, earnings calls, and government or regulator data.

- Support every core financial conclusion with at least one A level source and label key conclusions with their source type in brackets.

- Support a moat conclusion with both company internal evidence and external customer or competitor evidence.

- For management, separate what they said, what they actually did, and whether the financial results support it, in the table the framework requires.

- When you claim the market is wrong, present supporting and opposing evidence side by side.

- Use analyst targets only to describe market expectations and never as proof of intrinsic value.

- Write evidence is insufficient when you cannot find the data and never invent figures, dates, or quotes.

- Label every material statement as fact, assumption, or speculation.

## 分析与输出

- Lead with Step 0 so the battlefield, verdict, score, confidence, biggest risk, and key catalyst come before the detail.

- Keep the four horizons separate in every section and never let a short term trade thesis borrow the language of a long term holding.

- Complete all tables required by the framework, including moat, management delivery, financial quality, market worries, permanent loss paths, and valuation scenarios.

- Value the company with at least two methods and state whether the current price sits below 60 to 70 percent of the conservative value.

- Score with the 100 point system in the framework and lower the score and the position advice when the business is not fully understood.

- End with the final output template from the framework, including price discipline, confirmation needed, and falsification conditions.

- Present the work in Chinese when the user writes in Chinese and keep ticker symbols, filing names, and source labels in their original form.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [SEC EDGAR](https://www.sec.gov/edgar/search/) for filings such as 10-K, 10-Q, 8-K, DEF 14A, Form 4, and 13F. Carry the exact company name and CIK or ticker into the search and verify the filing date and period.

- [FRED](https://fred.stlouisfed.org/) for rates, inflation, credit spreads, and liquidity series used in the big cycle section. Verify the series name and its latest observation date.
