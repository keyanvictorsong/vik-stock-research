"""CAT | 2026-12-11 close | offline Python 3.9+. USD millions, million shares.
Run python3 2026-12-12.py > 2026-12-12-snapshot.json
Sources and scenario rationale in reports/2026-12-12-CAT.md. No market data calls.
"""
import json
from statistics import median

price = 530.00
diluted = 460.9  # Q3 2026 weighted diluted, proxy for per-share DCF
fy26e = dict(power=13000, other=66000)
multiples = [17.95, 15.83, 14.51, 17.06, 27.73]  # 2021..25 year-end fwd
# FY25, 9M25, 9M26. 10-K Supplemental Cash Flow and Q3 release pp.24-25,
# use MP&E column only. Signed contributions to cash. "Other" incl. non-current.
bridge = {
    'MP&E FCF':[9484,5801,9525],
    'receivables':[-503,89,-1146], 'inventory':[-1473,-2012,-4114],
    'payables':[1217,1051,1635], 'accrued_expenses':[486,161,412],
    'accrued_comp':[185,-284,101], 'advances':[1933,1649,4002],
    'other_assets':[-48,-219,-317], 'other_liabilities':[-442,-475,-33]}
ttm = {k:a-b+c for k,(a,b,c) in bridge.items()}
cash = ttm['MP&E FCF']
net = sum(v for k,v in ttm.items() if k!='MP&E FCF')
normalized = cash-net
four = cash-sum(ttm[k] for k in ['advances','receivables','payables','inventory'])
# Simplified levered / distributable cash proxy including Financial Products dividends.
# No extra debt deduction, separate captive valuation or assumed buybacks.
def discounted(start, growth, rate, tail):
    assert rate > tail and growth and start>0
    flow = start
    pv = 0
    for year, g in enumerate(growth,1):
        flow *= 1+g
        pv += flow/(1+rate)**year
    terminal = flow*(1+tail)/(rate-tail)/(1+rate)**year
    return dict(per_share=(pv+terminal)/diluted, terminal_weight=terminal/(pv+terminal),
                last_explicit_flow=flow, pv_explicit=pv, pv_terminal=terminal)
def reverse(target):
    lo, hi = -.5, 1.0
    for _ in range(90):
        g=(lo+hi)/2
        if discounted(base['fcf0'],[g]*5,rate,tail)['per_share']<target: lo=g
        else: hi=g
    return (lo+hi)/2
def scenario(pg,other,margin,shares,pe,fcf,growth,rate,tail):
    sales=fy26e['power']*(1+pg)+fy26e['other']*(1+other)
    eps=sales*margin/shares
    return dict(power_growth=pg, other_growth=other, adjusted_net_margin=margin,
                diluted_shares=shares, forward_pe=pe, fcf0=fcf, cash_growth=growth,
                cost_of_equity=rate,terminal_growth=tail,revenue=sales,adjusted_eps=eps,
                value_pe=eps*pe, gap_to_close=eps*pe/price-1,
                cash_check=discounted(fcf,[growth]*5,rate,tail))
cases = {
 'stress':scenario(-.10,-.10,.115,465,13,cash-ttm['advances'],.02,.11,.02),
 'conservative':scenario(.10,.02,.14,460,16,10500,.05,.10,.025),
 'base':scenario(.25,.05,.155,460,17,normalized,.08,.095,.03),
 'upside':scenario(.40,.09,.17,455,20,four,.105,.09,.0325)}
base = cases['base']
fair = base['value_pe']
cons = cases['conservative']['value_pe']
earnings = base['adjusted_eps']
sales, shares, m, pe = (base[k] for k in ('revenue','diluted_shares','adjusted_net_margin','forward_pe'))
rate, tail = base['cost_of_equity'], base['terminal_growth']
def value(sales):
    return sales*m/shares*pe
reports = {
 'as_of':'2026-12-11 16:00 America/New_York','units':'USD million, million shares, USD/share, decimal rates',
 'close':price,'change_since_2026_06_30':price/1064.90-1,'2026e':fy26e,
 'fwd_pe_by_year_2021_to_2025':multiples,'median_forward_pe':median(multiples),
 'q3_power_share':3421/20682,'ttm_adjusted_margin':(2422+6361+3319)/(19133+58640),
 'ttm_adjusted_margin_less_tariff_recoveries':(12102-520*(1-.23))/77773,
 'cf_fy25_9m25_9m26':bridge, 'cf_ttm':ttm, 'normalized_fcf0':normalized,'dcf_shares':diluted,
 'scenarios':cases, 'base_pe_range':[earnings*(pe-1), earnings*(pe+1)],
 'watch_levels':[fair*.8,cons*.8,cons*.7], 'deep_value_60_70pct':[cons*.6,cons*.7],
 'implied_at_close':dict(eps_at_base_pe=price/pe, margin_at_base_pe=price/pe*shares/sales,
    sales_at_base_pe=price/pe*shares/m, multiple_at_base=price/earnings,
    cash_cagr_5y=reverse(price),cash_cagr_for_550=reverse(550),
    consensus_2027_at_base_pe=32.15*pe),
 'sensitivity_value_per_share':dict(margin_plus_1pp=sales*.01/shares*pe,
    power_growth_minus_10pp=-value(fy26e['power']*.10), other_growth_minus_5pp=-value(fy26e['other']*.05),
    pe_plus_one=earnings, no_other_growth=value(fy26e['power']*(1+base['power_growth'])+fy26e['other'])),
 'dcf_matrix_3pct_terminal':{str(r):{str(g):discounted(normalized,[g]*5,r,.03)['per_share']
    for g in [.05,.08,.11]} for r in [.085,.095,.105]},
 'dcf_same_rates_vary_fcf0':{str(f):discounted(f,[base['cash_growth']]*5,rate,tail)['per_share']
    for f in [cash-ttm['advances'],normalized,four,cash]},
 'illustration_only_15_then_10pct_our_inputs':discounted(base['fcf0'],[.15]*5+[.1]*5,rate,tail),
}
assert normalized==11273 and four==12434 and cash==13208 and ttm['advances']==4286
assert round(median(multiples),2)==17.06
assert abs(discounted(base['fcf0'],[reverse(price)]*5,rate,tail)['per_share']-price)<1e-8
if __name__=='__main__':
    print(json.dumps(reports,ensure_ascii=False,indent=2,allow_nan=False))
