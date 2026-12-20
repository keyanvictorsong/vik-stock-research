"""KOID 2026-12-18 收盘估值：可离线复算。只用标准库。

观测数据（inputs/）：
  etf_metrics_20261218.csv     Stock Analysis 的 ETF 市盈率 / 预期市盈率（KOID 与对照基金同一口径）
  holdings_metrics_20261218.csv KraneShares 官方 50 只持仓权重 + Yahoo Finance 每只公司的市值、利润、营收、预期市盈率
  fx_20261218.csv               三组汇率，只用于财报币种与报价币种不同的公司
  koid_facts.json               基金资料与价格节点
情景假设（assumptions.json）：基础倍数、保守情景、档位折扣、数据处理规则。

运行：python3 calculate.py  → 打印结果，并重写同目录的 snapshot.json、lookthrough_by_holding.csv（数值应与存档一致）
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# 工作目录分 inputs/ outputs/；公开仓库里输入、输出与脚本放在同一目录
INP = ROOT / "inputs" if (ROOT / "inputs").is_dir() else ROOT
OUT = ROOT / "outputs" if (ROOT / "inputs").is_dir() else ROOT


def read_csv(name):
    with (INP / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def num(x):
    return None if x in ("", "None", None) else float(x)


def r2(x):
    return None if x is None else round(x, 2)


def fx_to_quote(fin_ccy, quote_ccy, fx):
    """把财报币种金额换算成报价币种的乘数。"""
    if fin_ccy == quote_ccy:
        return 1.0
    pair = {("CNY", "HKD"): fx["CNYHKD"], ("EUR", "SEK"): fx["EURSEK"], ("USD", "EUR"): 1 / fx["EURUSD"]}
    return pair[(fin_ccy, quote_ccy)]


def lookthrough(holdings, fx, rules):
    ex_t = set(rules["excluded_trailing"])
    ex_f = set(rules["excluded_forward"])
    fx_fix_forward = {"STMMI.MI", "9880.HK", "9660.HK"}
    rows = []
    for h in holdings:
        w = float(h["weight_pct"])
        mult = fx_to_quote(h["fin_ccy"], h["quote_ccy"], fx)
        mc = num(h["market_cap_quote_ccy"])
        ni = num(h["net_income_ttm_fin_ccy"])
        rev = num(h["revenue_ttm_fin_ccy"])
        price = num(h["price_local"])
        t_ey = None if h["yahoo"] in ex_t or ni is None else ni * mult / mc
        f_ey = None
        if h["yahoo"] not in ex_f:
            if h["yahoo"] in fx_fix_forward and num(h["forward_eps"]) is not None:
                f_ey = num(h["forward_eps"]) * mult / price
            elif num(h["forward_pe_yahoo"]) not in (None, 0):
                f_ey = 1 / num(h["forward_pe_yahoo"])
        sy = rev * mult / mc if rev else None
        rows.append(dict(rank=int(h["rank"]), name=h["name"], yahoo=h["yahoo"], group=h["group"], weight_pct=w,
                         trailing_earnings_yield=t_ey, forward_earnings_yield=f_ey, sales_yield=sy,
                         trailing_pe=(1 / t_ey if t_ey and t_ey > 0 else None),
                         forward_pe=(1 / f_ey if f_ey and f_ey > 0 else None),
                         price_to_sales=(1 / sy if sy else None),
                         loss_maker=(ni is not None and ni < 0 and h["yahoo"] not in ex_t)))
    return rows


def harmonic(rows, key, subset=None):
    """组合市盈率 = 覆盖权重 ÷ Σ(权重 × 盈利收益率)。亏损公司的负收益率计入。返回 (倍数, 覆盖权重%)。"""
    rs = [r for r in rows if (subset is None or subset(r)) and r[key] is not None]
    cov = sum(r["weight_pct"] for r in rs)
    s = sum(r["weight_pct"] * r[key] for r in rs)
    return (cov / s if s > 0 else None), cov


def weighted_median(values):
    values = sorted(values)
    total = sum(w for _, w in values)
    acc = 0
    for v, w in values:
        acc += w
        if acc >= total / 2:
            return v


def main():
    etf = {r["symbol"]: r for r in read_csv("etf_metrics_20261218.csv")}
    holdings = read_csv("holdings_metrics_20261218.csv")
    fx = {r["pair"]: float(r["close_2026_12_18"]) for r in read_csv("fx_20261218.csv")}
    facts = json.loads((INP / "koid_facts.json").read_text(encoding="utf-8"))
    a = json.loads((ROOT / "assumptions.json").read_text(encoding="utf-8"))
    assert len(holdings) == 50 and abs(sum(float(h["weight_pct"]) for h in holdings) - 99.58) < 0.05

    price = float(etf["KOID"]["close_usd"])
    assert price == facts["close_usd"] == 34.51
    pe, fpe = float(etf["KOID"]["pe"]), float(etf["KOID"]["forward_pe"])

    # ---------- 1. 观测：Stock Analysis 口径（与对照基金同口径，用于估值） ----------
    eps_trailing = price / pe          # 每份基金对应的过去 12 个月盈利
    eps_forward = price / fpe          # 每份基金对应的明年预期盈利
    growth = fpe and pe / fpe - 1      # 预期盈利隐含增长
    peers = {s: dict(pe=float(r["pe"]), forward_pe=float(r["forward_pe"]),
                     koid_forward_premium_pct=r2(100 * (fpe / float(r["forward_pe"]) - 1)))
             for s, r in etf.items() if s != "KOID"}

    # ---------- 2. 观测：逐只持仓穿透（交叉核对、亏损占比、分组） ----------
    rows = lookthrough(holdings, fx, a["data_rules"])
    lt_pe, cov_t = harmonic(rows, "trailing_earnings_yield")
    lt_pe_pos, _ = harmonic(rows, "trailing_earnings_yield",
                            lambda r: r["trailing_earnings_yield"] is not None and r["trailing_earnings_yield"] > 0)
    lt_fpe, cov_f = harmonic(rows, "forward_earnings_yield")
    lt_ps, cov_s = harmonic(rows, "sales_yield")
    total_w = sum(r["weight_pct"] for r in rows)
    loss_w = sum(r["weight_pct"] for r in rows if r["loss_maker"])
    over100_w = sum(r["weight_pct"] for r in rows
                    if r["trailing_earnings_yield"] is not None and 0 < r["trailing_earnings_yield"] < 0.01)
    med_t = weighted_median([(r["trailing_pe"], r["weight_pct"]) for r in rows if r["trailing_pe"]])
    med_f = weighted_median([(r["forward_pe"], r["weight_pct"]) for r in rows if r["forward_pe"]])
    suffix = {"SS": "中国 A 股", "SZ": "中国 A 股", "HK": "香港", "T": "日本", "KQ": "韩国", "KS": "韩国",
              "TW": "台湾", "ST": "欧洲", "MI": "欧洲", "DE": "欧洲", "BR": "欧洲", "AX": "澳大利亚"}
    markets = {}
    for r in rows:
        mk = suffix.get(r["yahoo"].rsplit(".", 1)[-1], "美国") if "." in r["yahoo"] else "美国"
        cnt, wt = markets.get(mk, (0, 0.0))
        markets[mk] = (cnt + 1, wt + r["weight_pct"])
    markets = {k: dict(count=c, weight_pct=r2(w)) for k, (c, w) in sorted(markets.items(), key=lambda x: -x[1][1])}
    groups = {}
    for g in sorted({r["group"] for r in rows}):
        sub = lambda r, g=g: r["group"] == g
        gp, gc = harmonic(rows, "trailing_earnings_yield", sub)
        gf, gfc = harmonic(rows, "forward_earnings_yield", sub)
        groups[g] = dict(weight_pct=r2(sum(r["weight_pct"] for r in rows if r["group"] == g)),
                         trailing_pe=r2(gp) if gp else "亏损合计为负", forward_pe=r2(gf) if gf else "预期合计为负",
                         loss_makers=[r["yahoo"] for r in rows if r["group"] == g and r["loss_maker"]])
    # 敏感性：缺失公司（尼得科、基恩士预期）按极端处理
    rows_hi = [dict(r) for r in rows]
    for r in rows_hi:
        if r["yahoo"] == "6594.T":
            r["trailing_earnings_yield"] = -0.10   # 假设亏损 = 市值的 10%
        if r["yahoo"] in ("6594.T", "6861.T") and r["forward_earnings_yield"] is None:
            r["forward_earnings_yield"] = 1 / 60   # 假设 60 倍
    sens_pe, _ = harmonic(rows_hi, "trailing_earnings_yield")
    sens_fpe, _ = harmonic(rows_hi, "forward_earnings_yield")

    # ---------- 3. 情景：估值与档位 ----------
    m = a["base_multiple"]
    base = eps_forward * m
    eps_cons = eps_trailing * (1 + growth * a["conservative_growth_realized"])
    cons = eps_cons * m
    t1 = base * a["tier1_factor_of_base"]
    t2 = cons * a["tier2_factor_of_conservative"]
    t3 = cons * a["tier3_factor_of_conservative"]
    stress_forecast_cut20 = eps_forward * 0.8 * m
    multiple_needed_at_price = price / eps_forward
    growth_needed_at_19x = price / (m * eps_trailing) - 1

    snap = {
        "quote": dict(symbol="KOID", date=facts["quote_date"], close_usd=price,
                      vs_peak_pct=r2(100 * (price / facts["peak_close"]["close_usd"] - 1)),
                      vs_first_close_pct=r2(100 * (price / facts["first_close"]["close_usd"] - 1)),
                      vs_2025_end_pct=r2(100 * (price / facts["close_2025_end"]["close_usd"] - 1)),
                      vs_close_before_old_record_pct=r2(
                          100 * (price / facts["close_before_old_record"]["close_usd"] - 1))),
        "observed_stockanalysis": dict(pe=pe, forward_pe=fpe, eps_trailing_per_share=round(eps_trailing, 4),
                                       eps_forward_per_share=round(eps_forward, 4),
                                       implied_earnings_growth_pct=r2(100 * growth),
                                       earnings_per_100usd_trailing=r2(100 / pe),
                                       earnings_per_100usd_forward=r2(100 / fpe), peers=peers),
        "observed_lookthrough": dict(trailing_pe=r2(lt_pe), trailing_coverage_pct=r2(100 * cov_t / total_w),
                                     trailing_pe_profitable_only=r2(lt_pe_pos),
                                     forward_pe=r2(lt_fpe), forward_coverage_pct=r2(100 * cov_f / total_w),
                                     price_to_sales=r2(lt_ps), sales_coverage_pct=r2(100 * cov_s / total_w),
                                     weighted_median_trailing_pe_profitable=r2(med_t),
                                     weighted_median_forward_pe=r2(med_f),
                                     loss_maker_weight_pct=r2(100 * loss_w / total_w),
                                     loss_makers=[r["yahoo"] for r in rows if r["loss_maker"]],
                                     trailing_pe_over_100_weight_pct=r2(100 * over100_w / total_w),
                                     implied_growth_pct=r2(100 * (lt_pe / lt_fpe - 1)),
                                     sensitivity_missing_as_bad=dict(trailing_pe=r2(sens_pe), forward_pe=r2(sens_fpe)),
                                     groups=groups, listing_markets=markets),
        "scenario": dict(base_multiple=m, base_value=r2(base), conservative_eps=round(eps_cons, 4),
                         conservative_value=r2(cons), tier1=r2(t1), tier2=r2(t2), tier3_not_for_video=r2(t3),
                         price_vs_base_pct=r2(100 * (price / base - 1)),
                         price_vs_conservative_pct=r2(100 * (price / cons - 1)),
                         drop_to_tier1_pct=r2(100 * (t1 / price - 1)), drop_to_tier2_pct=r2(100 * (t2 / price - 1)),
                         drop_to_tier3_pct=r2(100 * (t3 / price - 1)),
                         tier1_forward_pe=r2(t1 / eps_forward), tier2_forward_pe=r2(t2 / eps_forward),
                         tier3_forward_pe=r2(t3 / eps_forward),
                         forward_eps_needed_for_19x_at_price=r2(price / m),
                         stress_forecast_cut20_at_19x=r2(stress_forecast_cut20),
                         multiple_paid_now_forward=r2(multiple_needed_at_price),
                         growth_needed_at_19x_to_justify_price_pct=r2(100 * growth_needed_at_19x),
                         at_14_19_24x=[r2(eps_forward * k) for k in (14, 19, 24)]),
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "snapshot.json").write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (OUT / "lookthrough_by_holding.csv").open("w", newline="", encoding="utf-8") as f:
        cols = ["rank", "name", "yahoo", "group", "weight_pct", "trailing_pe", "forward_pe", "price_to_sales",
                "trailing_earnings_yield", "forward_earnings_yield", "loss_maker"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    return snap


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False, indent=2))
