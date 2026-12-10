"""Reproduce the December 10, 2026 NVDA sensitivity tables (Python 3, no downloads).

Inputs are the dated public snapshots cited in the accompanying research report.
Currency amounts are USD billions, shares are billions, and all prices are USD/share.
"""
import json
from pathlib import Path


snapshot = json.loads(Path(__file__).with_name("2026-12-10-snapshot.json").read_text())
price = snapshot["quote"]["price_usd"]
forecast = snapshot["earnings_forecast"]
fy27_eps = forecast["fy2027"]["adjusted_eps_usd"]
fy28_eps = forecast["fy2028"]["adjusted_eps_usd"]
fy28_revenue = forecast["fy2028"]["revenue_usd_billion"]
q4_revenue = 130.0                # NVIDIA Q4 FY27 guidance midpoints
q4_weeks = 14
gross_margin = 0.715
tax_rate = 0.17                   # Midpoint of company's full-year guidance
adjusted_operating_cost = 10.7
diluted_shares = 24.186           # Q3 FY27 weighted average
rtx_unit_price = 11000            # Industry estimate, not NVIDIA realized ASP


def lost_eps(revenue_loss):
    """Assume fixed operating expenses, no capacity resale, and full revenue inclusion."""
    return revenue_loss * gross_margin * (1 - tax_rate) / diluted_shares


def normalized_eps(revenue_cut):
    revenue = q4_revenue * (1 - revenue_cut)
    operating_income = revenue * gross_margin - adjusted_operating_cost
    quarterly_eps = operating_income * (1 - tax_rate) / diluted_shares
    return quarterly_eps * 52 / q4_weeks


def card_value(units_millions):
    return units_millions * rtx_unit_price / 1000


def main():
    print(f"Price {price:.2f} | FY27E P/E {price/fy27_eps:.2f} | FY28E P/E {price/fy28_eps:.2f}")
    print("FY28E incremental haircut | lost USD bn | % sales | EPS | 8x | 10x | 12x | break-even P/E")
    scenarios = [
        ("No additional loss", 0),
        ("RTX 0.7M", card_value(0.7)),
        ("RTX 2M", card_value(2)),
        ("RTX 6M", card_value(6)),
        ("RTX 10M indicative demand only", card_value(10)),
        ("20% of global revenue", fy28_revenue * 0.20),
    ]
    for label, revenue_loss in scenarios:
        eps = fy28_eps - lost_eps(revenue_loss)
        print(f"{label} | {revenue_loss:.3f} | {revenue_loss/fy28_revenue:.2%} | {eps:.2f}"
              f" | {8*eps:.2f} | {10*eps:.2f} | {12*eps:.2f} | {price/eps:.2f}")
    print("Q4 weekly run rate: revenue cut | 52-week EPS | 10x | 12x | 15x")
    for cut in (0, 0.2):
        eps = normalized_eps(cut)
        print(f"{cut:.0%} | {eps:.2f} | {10*eps:.2f} | {12*eps:.2f} | {15*eps:.2f}")

    # NVIDIA's historical FCF: CFO less PP&E/intangible purchases and related principal.
    nine_month_fcf = 122.675 - 8.856 - 0.147
    ttm_fcf = nine_month_fcf + 34.902
    current_shares = 24.0  # As of Dec 7 (SEC cover); billions, rounded as filed.
    equity_value = price * current_shares
    print(f"Trailing FCF {ttm_fcf:.3f} USD bn | yield {ttm_fcf/equity_value:.2%}"
          f" | price/FCF {equity_value/ttm_fcf:.2f}")


if __name__ == "__main__":
    main()
