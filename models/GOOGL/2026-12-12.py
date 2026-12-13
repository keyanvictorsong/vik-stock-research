"""Alphabet sensitivity analysis in USD billions and billions of shares. Python 3.9+."""
import json
from pathlib import Path

AS_OF = "2026-12-11"
CLOSE = 268.85
SHARES = 12.5
# Figures from 2026 Q3 10-Q. Public equities already sit in marketable securities.
CASH_NET = 265.098 - 90.384 - 125.102 - 1.016 - 3.705
PREFERRED = 0.385 * 50
INVESTMENTS = 90.384 + 135.230
NETWORK = 29
OTHER_REVENUE = 1.5

# Ordered as downside, partial delivery and upside. Costs enter with a minus sign.
VARIABLES = {
    "search": [253, 282, 308],
    "cloud": [144, 185, 217],
    "cloud_margin": [24, 32, 37],
    "youtube": [45, 50, 55],
    "subscriptions": [55, 64, 72],
    "services_margin": [37, 41, 43],
    "central_costs": [54, 42, 35],
    "regulation": [8, 2, 0],
    "asset_credit": [0, 50, 80],
    "multiple": [14, 17, 20],
}
BASE = {k: 1 for k in VARIABLES}
CASES = {
    "base": BASE,
    "cash_lag": dict(BASE, multiple=0),
    "strong_cash_lag": dict(BASE, search=2, cloud=2, cloud_margin=2, multiple=0),
    "ad_pressure": dict(BASE, search=0, services_margin=0, multiple=0),
    "weak": dict(BASE, search=0, cloud=0, cloud_margin=0, multiple=0),
    "strong": dict(BASE, search=2, cloud=2, cloud_margin=2, multiple=2),
    "full_downside_stress": {k: 0 for k in BASE},
    "full_upside_stress": {k: 2 for k in BASE},
}


def value(states):
    v = {k: VARIABLES[k][i] for k, i in states.items()}
    services = v["search"] + v["youtube"] + v["subscriptions"] + NETWORK
    sales = services + v["cloud"] + OTHER_REVENUE
    ebit = (services * v["services_margin"] / 100
            + v["cloud"] * v["cloud_margin"] / 100
            - v["central_costs"] - v["regulation"])
    assets = CASH_NET - PREFERRED + INVESTMENTS * v["asset_credit"] / 100
    price = (ebit * v["multiple"] + assets) / SHARES
    return dict(sales=sales, ebit=ebit, margin_pct=100 * ebit / sales,
                assets=assets, fair=price, entry_low=0.80 * price,
                entry_high=0.85 * price, upside_pct=100 * (price / CLOSE - 1))


def dcf(wacc=.10, roic=.25, terminal_g=.035, tax=.19):
    """Separate end-2026 FCFF check. All future cash flows are analyst scenarios."""
    assert wacc > terminal_g and roic > terminal_g
    base = value(BASE)
    sales = base["sales"]
    pv = 0
    annual = []
    # First two capex assumptions follow the Dec. 11 consensus snapshot.
    capex = [321.468, 367.139]
    da = [54.0, 85.0]
    delta_wc = [2.0, 3.0]
    growth_rates = [0, 20, 18, 15, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4]
    reinvestment_floor = [1.10, .90, .75, .60, .50, .40] + [0] * 6
    for i, growth in enumerate(growth_rates):
        sales *= 1 + growth / 100
        ebit = base["ebit"] if i == 0 else sales * (.32 if i == 1 else .33)
        nopat = ebit * (1 - tax)
        if i < 2:
            net_investment = capex[i] - da[i] + delta_wc[i]
        else:
            net_investment = nopat * max(growth / 100 / roic, reinvestment_floor[i-2])
        fcff = nopat - net_investment
        pv += fcff / (1 + wacc) ** (i+1)
        annual.append(dict(year=2027+i, sales=sales, ebit=ebit, nopat=nopat,
                           net_investment=net_investment, fcff=fcff))
    terminal_fcf = nopat * (1+terminal_g) * (1-terminal_g/roic)
    terminal_pv = terminal_fcf / (wacc-terminal_g) / (1+wacc)**len(annual)
    ev = pv + terminal_pv
    # Q3 asset bridge held fixed for both methods. $25bn cash use would cost $2/share.
    return dict(annual=annual, wacc=wacc, roic=roic, terminal_g=terminal_g,
                terminal_pv_share=terminal_pv / ev, fair=(ev+base["assets"])/SHARES)


def rounded(obj):
    if isinstance(obj, dict):
        return {key: rounded(v) for key, v in obj.items()}
    if isinstance(obj, list):
        return [rounded(v) for v in obj]
    if isinstance(obj, float):
        return round(obj, 4)
    return obj


def snapshot():
    base = value(BASE)
    sensitivity = {key: [value({**BASE, key: i})["fair"] for i in range(3)]
                   for key in VARIABLES}
    hurdle = {str(p): {"ebit_at_17x": (p * SHARES - base["assets"]) / 17,
                       "multiple_at_base_profit": (p * SHARES - base["assets"]) / base["ebit"],
                       "eps_at_20x": p / 20,
                       "discount_to_base_pct": (1-p/base["fair"])*100}
              for p in [215, 228, 230, 245, 260, CLOSE, 270, 280, 300, 350, 383, 400, 405, 417]}
    return rounded(dict(as_of=AS_OF, close=CLOSE, shares=SHARES,
                        cash_net=CASH_NET, preferred=PREFERRED, investments=INVESTMENTS,
                        network=NETWORK, other_revenue=OTHER_REVENUE, inputs=VARIABLES,
                        presets=CASES, cases={k: value(s) for k, s in CASES.items()},
                        sensitivities=sensitivity, hurdles=hurdle,
                        dcf=dcf(), dcf_matrix={str(w): {str(r): dcf(w, r)["fair"]
                            for r in (.18, .25, .30)} for w in (.09, .095, .10, .105, .11)},
                        street_2027_ebit=218.890, street_at_17x=(218.890*17+base["assets"])/SHARES,
                        street_implied_multiple=(CLOSE*SHARES-base["assets"])/218.890,
                        future_eps_2027q4_to_2028q3=17.44,
                        future_at_20x=17.44*20, future_at_24x=17.44*24))


if __name__ == "__main__":
    result = snapshot()
    for prices in result["sensitivities"].values():
        assert prices[0] < prices[1] < prices[2]
        assert prices[1] == result["cases"]["base"]["fair"]
    path = Path(__file__).with_name("2026-12-12-snapshot.json")
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["cases"], indent=2))
