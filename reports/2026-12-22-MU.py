"""Micron (MU) valuation at the 2026-12-22 close. Offline arithmetic only.

Run: python3 reports/2026-12-22-MU.py
Units: US$ per share unless noted; company figures in US$ billions.
Inputs marked OBS are reported/observed; ASSUME are our scenario assumptions.
"""

PRICE = 773.92            # OBS: 2026-12-22 last regular-session trade (Yahoo 5-min bars)
SHARES = 1.1307           # OBS: billions, 10-Q cover, as of 2026-12-10
CASH = 119.15             # OBS: cash + investments, quarter end 2026-12-03
DEBT = 4.74               # OBS
BUYBACK_AFTER_QE = 19.12  # OBS: ~25M shares bought Dec 9-17 (prepared remarks)
DEPOSITS = 13.7           # OBS: customer prepayments under SCAs; treated as owed back in product
NET_CASH = CASH - DEBT - BUYBACK_AFTER_QE - DEPOSITS
SHARES_POST = SHARES - 0.025 * 0.5  # ASSUME: about half the 25M buyback falls after the 12/10 count
NET_CASH_PS = NET_CASH / SHARES_POST

EPS_FY27 = 175.0          # consensus, about (TIKR); Q1 actual 39.93, Q2 guide 43.50
OWNER_CONV = 0.80         # ASSUME: owner cash = 80% of EPS (Q1 adj. FCF 36.52 / non-GAAP NI 45.90 = 0.80)
R = 0.10                  # ASSUME: discount rate


def pv(x, years):
    return x / (1 + R) ** years


def scenario(name, eps_path, terminal_eps, terminal_pe):
    """eps_path: EPS for FY27, FY28, ... ; cash arrives mid-year. Terminal at end of last year."""
    owner = sum(pv(e * OWNER_CONV, i + 0.5) for i, e in enumerate(eps_path))
    n = len(eps_path)
    term = pv(terminal_eps * terminal_pe, n)
    total = owner + term + NET_CASH_PS
    print(f"{name:<22} owner {owner:7.1f} + terminal {terminal_eps:.0f}x{terminal_pe:.0f} -> {term:7.1f}"
          f" + net cash {NET_CASH_PS:5.1f} = {total:7.1f}")
    return total


print(f"net cash {NET_CASH:.2f}B, {NET_CASH_PS:.1f}/share; shares {SHARES_POST:.4f}B")
print(f"P/E on FY27 consensus {PRICE / EPS_FY27:.2f}x; ex net cash {(PRICE - NET_CASH_PS) / EPS_FY27:.2f}x")
print(f"Q2 guide annualised {43.5 * 4:.0f}; P/E on it {PRICE / (43.5 * 4):.2f}x")

# 1) Bear: prices crack in 4Q27 (TrendForce bear case); FY28 EPS 110, then back to a normal cycle, EPS 35 x 10.
bear = scenario("bear (early crack)", [175, 110], 35, 10)
# 2) Pure cyclical: FY28 softer as prices fall from 1Q28 (TrendForce base), about half contracted, then a normal cycle, EPS 50 x 12.
cyc = scenario("cyclical (market)", [175, 160], 50, 12)
# 3) Structural HBM: a third strong year, then a higher floor, EPS 110 x 15 (a chipmaker multiple).
stru = scenario("structural HBM", [175, 190, 150], 110, 15)

W = {"bear": 0.10, "cyc": 0.60, "stru": 0.30}  # ASSUME: Vik's weights
base = W["bear"] * bear + W["cyc"] * cyc + W["stru"] * stru
print(f"weighted base value {base:.0f}  (weights {W})")
print(f"gap structural vs cyclical: {stru - cyc:.0f} per share, {stru / cyc:.2f}x")
print(f"price vs cyclical value {PRICE / cyc - 1:+.1%}; vs base {PRICE / base - 1:+.1%}")

# What the market price implies if you insist on the cyclical path: solve the terminal normalised EPS.
lo, hi = 0.0, 200.0
for _ in range(60):
    mid = (lo + hi) / 2
    v = sum(pv(e * OWNER_CONV, i + 0.5) for i, e in enumerate([175, 160])) + pv(mid * 12, 2) + NET_CASH_PS
    lo, hi = (mid, hi) if v < PRICE else (lo, mid)
print(f"price implies normalised EPS about {mid:.0f} at 12x after two peak years")

TIER1 = 800  # about the pure cyclical value, rounded down: HBM upside comes free
TIER2 = 600  # about the bear value: even an early 2028 crack is roughly covered
print(f"tier 1 <= {TIER1} (price is {PRICE / TIER1 - 1:+.1%} vs it); tier 2 <= {TIER2} ({TIER2 / PRICE - 1:+.1%} from price)")
