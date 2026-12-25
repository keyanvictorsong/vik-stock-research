"""Netflix (NFLX) valuation, priced at the 2026-12-24 close. Offline, standard library only.

Run: python3 2026-12-25-NFLX.py
All per-share figures are post 10-for-1 split (2025-11-17). Money in USD.
Inputs: Netflix Q3 2026 shareholder letter and 10-Q, Q4 2025 letter; consensus EPS from Yahoo Finance /
Simply Wall St (2026-12-22..25); peer multiples from stockanalysis.com and FactSet (2026-12-18..24).
"""

PRICE = 65.59            # 2026-12-24 close (half-day session), Yahoo Finance
SHARES_OUT = 4106.3      # M, 10-Q cover, 2026-09-30
SHARES_DIL = 4195.0      # M, Q3 2026 diluted weighted average
NET_DEBT = 7.1           # $B, letter: gross debt 15.3 - cash 8.2
R = 0.10                 # required return / discount rate (assumption)
UST10 = 0.0503           # 10-year Treasury yield, 2026-12-24 (Yahoo Finance ^TNX)
AVG_10Y = 50.27          # mean daily close over 2,520 sessions to 2026-12-24

# --- observed ---------------------------------------------------------------------------------------
EPS_2025 = 2.53
EPS_2026_CO = 1.23 + 0.80 + 0.87 + 0.67          # Q1-Q3 actual + Q4 guide = 3.57
FEE_PRETAX_PS = 2.8e3 / 4298                      # $2.8B termination fee / Q1 diluted shares
FEE_AFTERTAX_PS = FEE_PRETAX_PS * (1 - 0.15)      # assumption: ~15% effective tax rate
EPS_2026_CORE = EPS_2026_CO - FEE_AFTERTAX_PS     # ~3.02 (estimate)
CONS = {2026: 3.58, 2027: 3.76, 2028: 4.47}       # consensus EPS
FCF_2026 = 12.0                                   # $B guide, includes the fee
FCF_2026_CORE = FCF_2026 - 2.8 * (1 - 0.15)       # ~9.6 (estimate)
FCF_PS_CORE = FCF_2026_CORE * 1e3 / SHARES_OUT    # ~2.34

BUYBACK = [(21_803_403, 72.45), (20_889_061, 77.00), (21_225_515, 75.79)]   # Q3 2026, 10-Q Part II Item 2


def pv(x, years):
    return x / (1 + R) ** years


def method1(eps_2029, pe):
    """Three-year earnings x P/E: the stock at end-2029 priced at pe x 2029 EPS, discounted 3 years."""
    return pv(eps_2029 * pe, 3)


def method2(fcf0, g, exit_mult, years=5):
    """Owner cash flow: per-share core FCF grows g for 5 years, then exit at exit_mult x FCF."""
    total, f = 0.0, fcf0
    for t in range(1, years + 1):
        f *= 1 + g
        total += pv(f, t)
    return total + pv(f * exit_mult, years)


SCEN = {
    #            2029 EPS, P/E,  FCF g, FCF exit
    "bear":         (3.90, 13, 0.06, 13),
    "conservative": (4.40, 16, 0.09, 16),
    "base":         (5.15, 20, 0.14, 20),
    "bull":         (5.80, 24, 0.18, 24),
}


def main():
    shares = sum(s for s, _ in BUYBACK)
    spent = sum(s * p for s, p in BUYBACK)
    print(f"Q3 2026 buyback: {shares/1e6:.2f}M shares, ${spent/1e9:.2f}B, avg ${spent/shares:.2f}; "
          f"vs price {PRICE}: {PRICE/(spent/shares)-1:+.1%}")
    print(f"2026 EPS company basis {EPS_2026_CO:.2f}; fee pre-tax {FEE_PRETAX_PS:.2f}/sh, after-tax ~{FEE_AFTERTAX_PS:.2f}; "
          f"core ~{EPS_2026_CORE:.2f}")
    print(f"core FCF 2026 ~${FCF_2026_CORE:.1f}B = {FCF_PS_CORE:.2f}/sh; FCF yield {FCF_PS_CORE/PRICE:.1%}")
    print(f"market cap ${PRICE*SHARES_OUT/1e3:.0f}B, EV ${PRICE*SHARES_OUT/1e3+NET_DEBT:.0f}B")
    for y, e in CONS.items():
        print(f"P/E on {y} consensus {e}: {PRICE/e:.1f}x")
    print(f"P/E on 2026 core EPS: {PRICE/EPS_2026_CORE:.1f}x; trailing 2025: {PRICE/EPS_2025:.1f}x")
    print(f"implied 2026->2029 EPS CAGR in base (from core {EPS_2026_CORE:.2f}): "
          f"{(SCEN['base'][0]/EPS_2026_CORE)**(1/3)-1:.1%}; from consensus 2028 {CONS[2028]} x1.15 = {CONS[2028]*1.15:.2f}")
    print()
    print(f"{'scenario':13} {'M1 EPS×PE':>10} {'M2 FCF':>8} {'avg':>6}")
    vals = {}
    for k, (e, pe, g, m) in SCEN.items():
        a, b = method1(e, pe), method2(FCF_PS_CORE, g, m)
        vals[k] = (a + b) / 2
        print(f"{k:13} {a:10.1f} {b:8.1f} {vals[k]:6.1f}")
    print()
    base, cons = vals["base"], vals["conservative"]
    print(f"base ~{base:.0f}, conservative ~{cons:.0f}; price vs base {PRICE/base-1:+.1%}")
    print(f"tier1 ~ conservative = {cons:.1f} -> 50 ; tier2 ~ bear {vals['bear']:.1f} plus a margin -> 40")
    for cap in (PRICE * SHARES_OUT / 1e3, 200.0):
        print(f"market cap ${cap:.0f}B = ${cap*1e3/SHARES_OUT:.1f}/sh: core FCF yield {FCF_2026_CORE/cap:.1%} "
              f"(10-year Treasury {UST10:.2%} on 2026-12-24)")
    for t in (50, 40):
        print(f"tier {t}: {t/CONS[2027]:.1f}x 2027 consensus, market cap ${t*SHARES_OUT/1e3:.0f}B, core FCF yield {FCF_PS_CORE/t:.1%}")
    print(f"average daily close, last 2,520 sessions: {AVG_10Y} (Yahoo Finance, split-adjusted)")
    # what the price implies: method 1 solved for 2029 EPS at 16x and 20x
    for pe in (16, 20):
        print(f"price {PRICE} needs 2029 EPS {PRICE*(1+R)**3/pe:.2f} at {pe}x (10%/yr)")


if __name__ == "__main__":
    main()
