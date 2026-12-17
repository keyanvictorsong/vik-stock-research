"""Reproduce the 2026-12-15 close scenarios. All monetary amounts are USD."""
import csv
import json
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def cents(number):
    return float(number.quantize(D("0.01"), rounding=ROUND_HALF_UP))


def calculate():
    weights = read("holdings.csv")
    dividends = read("distributions.csv")
    rows = read("metrics.csv")
    report = {}
    for row in rows:
        symbol = row["symbol"]
        price = D(row["close_USD"])
        forward = D(row["forward_pe"])
        old = D(row["previous_close_USD"])
        holdings = [item for item in weights if item["symbol"] == symbol]
        assert row["market_time_ET"] == "2026-12-15 16:00"
        assert len({item["as_of"] for item in holdings}) == 1
        output = {
            "close_USD": float(price),
            "price_change_since_last_report_ex_distributions_pct": cents(100 * (price / old - 1)),
            "expense_at_static_10000_USD": cents(100 * D(row["expense_pct"])),
            "holdings_as_of": holdings[0]["as_of"],
            "exposures_per_10000_USD": {
                item["holding"]: cents(100 * D(item["weight_pct"])) for item in holdings
            },
        }
        if symbol == "GRID":
            implied = price / forward
            base = implied * 16
            review = base * D("0.90")
            output.update(
                repricing_14_16_22x_USD=[cents(implied * k) for k in (14, 16, 22)],
                margin_10pct_at_16x_USD=cents(review),
                margin_10pct_if_forecast_cut_10pct_at_16x_USD=cents(review * D("0.90")),
                necessary_forecast_increase_pct_at_16x=cents(100 * (forward / 16 - 1)),
                mark_to_16x_pct=cents(100 * (base / price - 1)),
                mark_to_review_pct=cents(100 * (review / price - 1)),
            )
        if symbol in ("XLU", "VPU"):
            dist = [D(d["distribution_per_share_USD"]) for d in dividends
                    if d["symbol"] == symbol and "2025-12-15" < d["ex_date"] <= "2026-12-15"]
            assert len(dist) == 4
            annual = sum(dist)
            target = D("0.031") if symbol == "XLU" else D("0.0305")
            review = annual / target
            output.update(
                annual_dist_USD=float(annual),
                historical_dist_yield_pct=cents(100 * annual / price),
                review_yield_pct=float(target * 100),
                review_price_USD=cents(review),
                review_price_if_dist_lower_10pct_USD=cents(review * D("0.90")),
                percent_to_review=cents(100 * (review / price - 1)),
                price_at_15_17_19x=[cents(price / forward * k) for k in (15, 17, 19)],
            )
        if symbol == "XLE":
            output.update(PE_if_earnings_cut_30pct=cents(forward / D("0.70")))
        report[symbol] = output
    assert set(report) == {"GRID", "XLU", "VPU", "NLR", "XLE"}
    return report


if __name__ == "__main__":
    print(json.dumps(calculate(), ensure_ascii=False, indent=2))
