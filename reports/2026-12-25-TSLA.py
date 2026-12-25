"""Tesla (TSLA) sum-of-the-parts, 2026-12-24 close. Offline: python3 reports/2026-12-25-TSLA.py
Money in USD billions unless noted. Observed inputs come from the Q3 2026 10-Q / shareholder update and the
FY2025 10-K; everything marked ASSUMPTION is ours. Nothing here is investment advice.
"""

PRICE = 393.52                 # 2026-12-24 close (half-day session)
SHARES_OUT = 3.953             # bn, 10-Q cover 2026-10-15, incl. ~0.424 bn unearned 2025 CEO award shares
SHARES_DILUTED = 3.541         # bn, Q3 2026 diluted weighted average (award shares excluded)
SHARES_BASE = 3.60             # ASSUMPTION: diluted + ~60 m for options/RSUs. Award tranches need >= $2T market cap
NET_CASH = 45.447 - 9.523      # cash & investments minus debt and finance leases, 2026-09-30
SPACEX_STAKE = 2.865           # fair value 2026-09-30 (10-Q), formerly the xAI preferred investment
DISCOUNT = 0.10                # ASSUMPTION
YEARS = 5                      # ASSUMPTION: value future businesses on 2031 profit, discounted back 5 years
TAX = 0.20                     # ASSUMPTION (2025 effective 27%, 2024 20%)

# Last four quarters (Q4'25-Q3'26), observed
TTM = dict(auto_services_gp=16.330, energy_gp=3.644, energy_rev=12.265, rnd=8.861, sga=7.485, op_income=3.466)


def pv(x):
    return x / (1 + DISCOUNT) ** YEARS


def today_business(case):
    """Car + services (incl. today's FSD subscriptions) + energy, valued on normalised profit x multiple."""
    # ASSUMPTION: car side carries ~85% of SG&A and ~40% of R&D; the rest of R&D funds AI / robotaxi / Optimus.
    auto_pre = TTM["auto_services_gp"] - 0.85 * TTM["sga"] - 0.40 * TTM["rnd"]
    energy_pre = TTM["energy_gp"] - 0.15 * TTM["sga"] - 0.05 * TTM["rnd"]
    auto_net, energy_net = auto_pre * (1 - TAX), energy_pre * (1 - TAX)
    m_auto, m_energy = {"conservative": (12, 15), "base": (25, 25), "bull": (30, 35)}[case]
    return dict(auto_net=auto_net, energy_net=energy_net, auto=auto_net * m_auto, energy=energy_net * m_energy,
                cash=NET_CASH + SPACEX_STAKE)


# Future businesses in 2031, all ASSUMPTIONS. Robotaxi: cars x paid miles x price x net margin.
FUTURE = {
    "conservative": dict(taxis=0.10, miles=50_000, per_mile=1.2, taxi_margin=0.20, fsd_subs=3.0, fsd_margin=0.50,
                         bots=0.0, bot_price=0, bot_margin=0, multiple=20),
    "base": dict(taxis=0.50, miles=60_000, per_mile=1.5, taxi_margin=0.30, fsd_subs=6.0, fsd_margin=0.60,
                 bots=0.10, bot_price=30_000, bot_margin=0.15, multiple=25),
    # bull = the 2025 CEO award's operating goals: 1 m robotaxis in service, 10 m FSD subscriptions, 1 m bots
    "bull": dict(taxis=1.0, miles=60_000, per_mile=1.5, taxi_margin=0.35, fsd_subs=10.0, fsd_margin=0.60,
                 bots=1.0, bot_price=25_000, bot_margin=0.20, multiple=35),
}
FSD_PRICE_YEAR = 99 * 12 / 1000  # $k per subscriber per year (US $99/month since 2026-02-14)


def future(case):
    f = FUTURE[case]
    taxi_rev = f["taxis"] * f["miles"] * f["per_mile"] / 1000          # m cars x $ -> $bn
    fsd_rev = f["fsd_subs"] * FSD_PRICE_YEAR
    bot_rev = f["bots"] * f["bot_price"] / 1000
    net = taxi_rev * f["taxi_margin"] + fsd_rev * f["fsd_margin"] + bot_rev * f["bot_margin"]
    return dict(taxi_rev=taxi_rev, fsd_rev=fsd_rev, bot_rev=bot_rev, net_2031=net,
                value_2031=net * f["multiple"], value_today=pv(net * f["multiple"]),
                taxi=pv(taxi_rev * f["taxi_margin"] * f["multiple"]),
                fsd=pv(fsd_rev * f["fsd_margin"] * f["multiple"]),
                bot=pv(bot_rev * f["bot_margin"] * f["multiple"]))


def main():
    print(f"Price {PRICE}; market cap on {SHARES_OUT} bn shares = ${PRICE * SHARES_OUT:,.0f} bn; "
          f"on {SHARES_BASE} bn = ${PRICE * SHARES_BASE:,.0f} bn; net cash {NET_CASH:.1f} bn")
    out = {}
    for case in ("conservative", "base", "bull"):
        t, f = today_business(case), future(case)
        shares = SHARES_OUT if case == "bull" else SHARES_BASE
        total = t["auto"] + t["energy"] + t["cash"] + f["value_today"]
        out[case] = total / shares
        print(f"\n[{case}]  shares {shares} bn")
        print(f"  car+services net {t['auto_net']:.1f} -> {t['auto']:.0f}; energy net {t['energy_net']:.1f} -> "
              f"{t['energy']:.0f}; cash+SpaceX {t['cash']:.0f}")
        print(f"  2031: robotaxi rev {f['taxi_rev']:.0f}, FSD rev {f['fsd_rev']:.1f}, Optimus rev {f['bot_rev']:.0f}; "
              f"net {f['net_2031']:.1f} -> worth {f['value_2031']:.0f} in 2031, {f['value_today']:.0f} today "
              f"(robotaxi {f['taxi']:.0f}, FSD {f['fsd']:.0f}, Optimus {f['bot']:.0f})")
        print(f"  per share: today's businesses {(t['auto'] + t['energy'] + t['cash']) / shares:.0f}, "
              f"future {f['value_today'] / shares:.0f}, total {total / shares:.0f}")

    base_today = today_business("base")
    existing = base_today["auto"] + base_today["energy"] + base_today["cash"]
    mcap = PRICE * SHARES_OUT
    implied = mcap - existing
    print(f"\nWhat the price asks you to believe: market cap {mcap:,.0f} - today's businesses {existing:,.0f} "
          f"= {implied:,.0f} bn for robotaxi / FSD growth / Optimus, i.e. {implied / existing:.1f}x today's businesses.")
    need_2031_net = implied * (1 + DISCOUNT) ** YEARS / 30
    print(f"  At 30x 2031 profit and 10% discount, that is ~{need_2031_net:,.0f} bn net profit a year from them by 2031 "
          f"(TTM GAAP operating income of the whole company: {TTM['op_income']:.1f} bn).")
    ten = 10 * mcap
    print(f"Ten-bagger: {ten / 1000:,.1f} T market cap (CEO award's top tranche: 8.5 T); "
          f"at 25x that needs ~{ten / 25:,.0f} bn net profit a year.")
    tiers = dict(tier1=140, tier2=100, tier3=50)
    print(f"\nTiers: {tiers}; base ~{out['base']:.0f}, conservative ~{out['conservative']:.0f}, bull ~{out['bull']:.0f}; "
          f"price vs base {PRICE / out['base'] - 1:+.0%}")


if __name__ == "__main__":
    main()
