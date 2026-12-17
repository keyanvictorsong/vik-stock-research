"""Read the dated snapshot only. Monetary units are USD billions, prices are USD."""
import json
from pathlib import Path
from statistics import mean

S = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf8"))
M = S["market"]
F = S["adj_eps_forecast"]
O, N = S["ORCL"], S["NVDA"]
bars = M["ORCL"]["event_data"]
price = bars["2026-12-16"][3]
nv = M["NVDA"]["2026-12-16"]
A = O["assume"]


def show(label, *numbers):
    print(label.ljust(34), " ".join(f"{x:10.4f}" for x in numbers))


def oracle_cash(fcf29, r=A["rate"], g=A["steady_state_growth"]):
    """Approximate equity cash flow assuming zero net borrowing and no new capital."""
    f27, f28, _ = A["fcf_path"]
    h, cost = A["yrs"], A["annual_pref_equivalent"]
    assert r > g
    term = (fcf29-cost) * (1+g)/(r-g)
    return ((f27-cost/2)/(1+r)**(h-2) + (f28-cost)/(1+r)**(h-1)
            + (fcf29-cost+term)/(1+r)**h) / A["shr"]


def oracle():
    q, b = O["q2"], O["balance"]
    p, c, share = O["rpo_prior_current_next_share"]
    show("RPO delta / next-year conversion", c-p, c/p-1, c*share)
    show("OCF-capex / net capex", q["cfo"]-q["capex"], q["capex"]-q["prepayment"]
         -q["short_term_finance"]+q["supplier_finance_adjustment"])
    c0, s0, cost0 = O["prior_fiscal_sales_cloud_software_cost"]
    show("Cloud+SW margin prior / now", 1-cost0/(c0+s0), 1-q["cost_cloud_software"]/(q["cloud"]+q["software"]))
    gross = 1-(q["cost_cloud_software"]+q["cost_hardware"]+q["cost_services"])/q["sales"]
    show("Quarter gross/op/net/FCF margins", gross, q["op"]/q["sales"], q["net"]/q["sales"], (q["cfo"]-q["capex"])/q["sales"])
    show("EBIT / interest ORCL vs CRWV net", q["op"]/q["interest"], S["CRWV"]["op"]/S["CRWV"]["interest_net"])
    for shock in [0.2, 0.3, 0.5]:
        stressed = q["op"]-q["sales"]*shock*.70
        show(f"Revenue -{shock:.0%}: EBIT / coverage", stressed, stressed/q["interest"])
    t = {k: x+y-z for k, (x, y, z) in O["trailing_fy26_plus_h1fy27_less_h1fy26"].items()}
    debt = b["current_notes"]+b["noncurrent_notes"]
    nd = debt-b["cash"]-b["securities"]
    equity = b["shares_20261210"]*price
    ev = equity+nd+b["pref_equity"]
    fcf = t["cfo"]-t["capex"]
    ebitda = t["op"]+t["dep"]+t["amort"]
    show("Borrowings / net / mkt cap / EV", debt, nd, equity, ev)
    show("LTM sales / EBIT / EBITDA / FCF", t["revenue"], t["op"], ebitda, fcf)
    show("EV/EBIT / EV/EBITDA / FCF yield", ev/t["op"], ev/ebitda, fcf/equity)
    show("P/B, DPS yield, FY27/28 adj PE", equity/(b["total_equity"]-b["pref_equity"]), 2/price, *(price/e for e in F["ORCL_20261216_FY27_FY28"]))
    for label, (sal, op, interest, pe) in A["exit_sales_margin_interest_PE"].items():
        eps = ((sal*op-interest)*(1-A["tax_rate"])-A["annual_pref_equivalent"])/A["shr"]
        pv = eps*pe/(1+A["rate"])**A["yrs"]
        show(f"{label} EPS / exit / PV / upside", eps, eps*pe, pv, pv/price-1)
    case = A["fcf_path"][-1]
    for level in [case-5,case,case+5]:
        pv = oracle_cash(level)
        show(f"FCF {level} PV / less 20%", pv, pv*.80)
    show(f"FCF{case} r = 10 / 11 / 12%", *(oracle_cash(case,r) for r in [.1,.11,.12]))
    show("FCF29 required / 60% / 70%", (price-oracle_cash(0))/(oracle_cash(1)-oracle_cash(0)), .60*oracle_cash(case), .70*oracle_cash(case))
    sales, margin, interest, pe = A["exit_sales_margin_interest_PE"]["base"]
    req = price*(1+A["rate"])**A["yrs"]/pe
    oper = (req*A["shr"]+A["annual_pref_equivalent"])/(1-A["tax_rate"])+interest
    show("Required EPS / revenue / margin", req, oper/margin, oper/sales)
    f27 = O["half_cfo_capex"][0]-O["half_cfo_capex"][1]+A["fcf_path"][0]
    show("FY27 full FCF, H2 capex range", f27, 90-O["half_cfo_capex"][1],95-O["half_cfo_capex"][1])


def nvidia():
    e27,e28 = F["NVDA_20261215_FY27_FY28"]
    ocf, pp, principal = N["q3_cfo_purchases_principal"]
    fcf = sum(N["ttm_fcf_first9_prev4"])
    show("Q3 FCF / TTM FCF / P/FCF",ocf-pp-principal,fcf,nv*N["asof_shares"]/fcf)
    show("FY27/28 PE, implied EPS at 12x",nv/e27,nv/e28,nv/12)
    factor = (1-N["tax"])/N["q3_diluted_shares"]
    unit = N["assumed_unit_price_in_USD"]/1000
    for label, lost in [("No loss",0),("2M units",2*unit),("6M units",6*unit),("Global -20%", N["fy28_sales_consensus"]*.2)]:
        eps = e28-lost*N["gross"]*factor
        show(label+" EPS / 8x / 10x / 12x", eps, eps*8,eps*10,eps*12)
        if label in ("6M units", "Global -20%"):
            show(label+" 10x less 20% rounded",round(eps*10*.8, 2))
    for cut in [0,.2]:
        eps=(N["q4_midpoint"]*(1-cut)*N["gross"]-N["quarter_opcost"])*factor*52/N["weeks"]
        show(f"Q4 steady -{cut:.0%} EPS,12x, upside",eps,eps*12,eps*12/nv-1)


def backdrop():
    prev = [bars["2026-12-"+s][-1] for s in ("07","08","09","10","11")]
    show("ORCL 5d avg / rel vol / 20d SMA",mean(prev),bars["2026-12-15"][-1]/mean(prev),mean(M["ORCL"]["close_last20"]))
    show("ORCL next day / 2 days / MTD",bars["2026-12-15"][3]/bars["2026-12-14"][3]-1, price/bars["2026-12-14"][3]-1, price/M["ORCL"]["prior_close"]-1)
    for sym in ["SPY","QQQ","NVDA"]:
        z = M[sym]
        show(sym+" month / 2 days", z["2026-12-16"]/z["2026-11-30"]-1,z["2026-12-16"]/z["2026-12-14"]-1)
    for sym, (cfo,capex) in S["cloud_q3_group_cfo_less_purchases"].items():
        eps = mean(next(v for k,v in F.items() if k.startswith(sym+"_")))
        close = M[sym]["2026-12-16"]
        show(sym+" cash / EPS / PE /20x /16x", cfo-capex, eps, close/eps, eps*20, eps*16)
    a,b,c = S["finra"]["balance_USD_millions_Sep_to_Nov_2026"]
    show("FINRA USD bn MoM / pct / 2mo bn",(c-b)/1000,c/b-1,(c-a)/1000)


if __name__=="__main__":
    oracle()
    nvidia()
    backdrop()
