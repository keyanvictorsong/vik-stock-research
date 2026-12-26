"""AMZN 2026-12-24 close. Python 3, no network. USD bn except per share.
Run python3 2026-12-26-AMZN.py. Valuation needs no files. Price history needs AMZN-5Y.csv beside this file
(date,close_usd,volume, split-adjusted, 2021-12-27 to 2026-12-24), which you export from Yahoo yourself.
See companion report for dated sources.
"""
from pathlib import Path
import csv
from math import isclose
from statistics import mean

P, OUT, SH = 274.21, 10.813138306, 10.929  # cover 2026-10-21, Q3 diluted average as proxy
# 8-K earnings releases: 2025-02-06, 2025-07-31, 2026-10-29. From 2023Q4.
AWS = [24.204,25.037,26.281,27.452,28.786,29.267,30.873,33.006,35.579,37.587,42.232,45.984]
OI = [10.632,11.547,10.160,11.434,12.465,14.161,16.621,17.773]
ADS = [21.317,17.243,19.809,19.637]
SALES, EBIT, NI = 797.455, 104.366, 134.779
NONCLOUD = 37.585 + 5.761
RETAIL = sum([82.988,64.254,70.432,68.470,5.855,5.785,5.794,5.710,
              52.816,41.578,46.780,46.492,13.122,13.427,13.730,14.006,1.709,1.645,1.829,1.645])
# Q3 10-Q, 2026-12-04 8-K. Include finance leases/financing obligations, exclude operating leases.
LIQ = 55.783 + 58.443
DEBT = 173.125 + 6.827 + .380 + 14.495 + .426 + 9.300
ND = DEBT - LIQ + (13 - 12.960)  # other Q4 net changes assumed zero
# 424B4 pp.26,121-122 plus 2026-11-25 8-K. Exclude T/F without economic rights from FD.
ANT = 157.05
N, ROLL, GREEN = 1.936452353, 1.547676309, .147
BASIC = 13.219642276
FD = 7.585256149 + 7.766496616 + 1.712133811 + 1.073701297
OPEN = 50.0  # carrying amount, not latest transaction valuation
# Estimates from here on unless sourced. Q4 total midpoint. AWS +40%, ads +18%.
A26 = sum(AWS[-3:]) + AWS[-4]*1.40
D26 = sum(ADS[-3:]) + ADS[0]*1.18
RUN = [A26,D26,584.069+(240+247)/2-A26-D26]
TAX, WACC, G = .23, .10, .03
# Each row: AWS growth 27/28, ads/retail growth each year, EBIT margins, 2028 EV/EBIT,
# capex 27/28, recognition of N/rollover/OpenAI, NOPAT growth 29/30/31, FCFF/NOPAT 29/30/31.
CASES = {
 'bear': ((.20,.15),.07,.035,(.28,.26,.020),(16,14,11),(320,285),(.35,.10,.50),(.15,.12,.09),(.35,.60,.75)),
 'low':  ((.33,.28),.11,.055,(.34,.32,.029),(20,16,13),(310,290),(.50,.20,.70),(.20,.16,.12),(.50,.70,.80)),
 'base': ((.40,.35),.14,.065,(.36,.35,.034),(22,18,14),(300,290),(.60,.35,.80),(.24,.19,.14),(.60,.75,.85)),
 'bull': ((.45,.42),.18,.080,(.39,.40,.040),(25,21,16),(310,300),(.75,.55,1.),(.27,.22,.17),(.65,.80,.90))
}
# D&A less working capital and other reinvestment outside capex. SBC remains an expense.
ADD = (95.,145.)
def calc(case, rate=WACC, g=G, extra=0., margin_delta=0., aws_growth=None):
    ag,dg,rg,marg,mult,cap,hair,grow,conv = CASES[case]
    if aws_growth is not None:
        ag = aws_growth
    assets = [N*ANT*hair[0],ROLL*ANT*hair[1],OPEN*hair[2]]
    bridge = sum(assets)-ND
    rev = RUN[:]
    fc, annual = [], []
    for i in range(2):
        rev = [x*(1+y) for x,y in zip(rev,[ag[i],dg,rg])]
        op = [x*y for x,y in zip(rev,marg)]
        op[0] += margin_delta*rev[0]
        nopat = sum(op)*(1-TAX)
        fc.append(nopat+ADD[i]-cap[i]-extra)
        annual.append((rev,op,nopat))
    parts = [x*y/(1+rate)**2 for x,y in zip(op,mult)]
    def pv():
        return sum(x/(1+rate)**t for t,x in enumerate(fc,1))
    first = pv()
    sotp = (sum(parts)+first+bridge)/SH
    for y,c in zip(grow,conv):
        nopat *= 1+y
        fc.append(nopat*c)
    tail = (1+g)/(rate-g)/(1+rate)**5
    dcf = (pv()+fc[-1]*tail+bridge)/SH
    # Sole varying input: 2031 FCFF and the perpetual stream based on it.
    def reverse(price):
        return fc[-1]+(price-dcf)*SH/((1+rate)**-5+tail)
    return dict(bridge=bridge,assets=assets,annual=annual,fc=fc,parts=parts,first=first,
                sotp=sotp,dcf=dcf,mid=(sotp+dcf)/2,reverse=reverse,pv=pv(),tv=fc[-1]*tail)

def fmt(xs):
    return '/'.join(f'{x:.2f}' for x in xs)

def history(tiers):
    with Path(__file__).with_name('AMZN-5Y.csv').open(encoding='utf-8') as f:
        h=[(r['date'],float(r['close_usd']),int(r['volume'])) for r in csv.DictReader(f)]
    assert len(h)==len(set(d for d,_,_ in h))==1255 and h==sorted(h)
    assert h[0][0]=='2021-12-27' and h[-1][:2]==('2026-12-24',P)
    print(f"History n={len(h)}, SMA20/50/200={fmt(mean(x[1] for x in h[-n:]) for n in (20,50,200))}")
    for p in tiers:
        runs=[]
        for i,(d,x,_) in enumerate(h):
            if x<p:
                if not i or h[i-1][1]>=p:
                    runs.append([])
                runs[-1].append((d,x))
        print(f"<{p}: {sum(map(len,runs))} days, {len(runs)} runs, {sum(r[0][0]!=h[0][0] for r in runs)} crossings")
        for r in runs:
            d,x=min(r,key=lambda v:v[1])
            print(f"  {r[0][0]}..{r[-1][0]}  n={len(r)}  low={x:.2f} on {d}")

def main():
    assert isclose(RETAIL+sum(ADS)+sum(AWS[-4:]),SALES)
    assert isclose(NONCLOUD+sum(OI[-4:]),EBIT)
    assert isclose(1.840444962-.292768653,ROLL)
    print(f"AMZN {P:.2f}  cap={P*OUT:.2f}  diluted proxy={P*SH:.2f}  ND={ND:.3f}")
    ev=P*OUT+ND
    print(f"PE={P/12.37:.2f} FY27 adj PE={P/10.93:.2f} PB={P*OUT/613.601:.2f} EV/EBIT={ev/EBIT:.2f} EV/(EBIT+PPE D&A)={ev/(EBIT+41.860-29.747+41.845):.2f}")
    for i,op in enumerate(OI,4):
        print(f"{2023+(i+3)//4}Q{1+(i+3)%4} AWS={AWS[i]:.3f} YoY={AWS[i]/AWS[i-4]-1:.2%} OI={op:.3f} margin={op/AWS[i]:.2%}")
    print(f"AWS TTM share sales={sum(AWS[-4:])/SALES:.2%} OI={sum(OI[-4:])/EBIT:.2%}, Q3 OI={OI[-1]/28.076:.2%}")
    for m in (.25,.35,.45):
        ad=sum(ADS)*m
        print(f"TTM ads margin {m:.0%}: ads OI={ad:.3f} residual OI={NONCLOUD-ad:.3f} margin={(NONCLOUD-ad)/RETAIL:.2%}")
    for tag,cf,pp,rec in [('Q3',42.422,77.259,1.381),('9M',113.841,175.670,3.482),('TTM',168.300,215.192,4.535)]:
        print(f"{tag} OCF={cf:.3f} capex={pp-rec:.3f} FCF={cf-pp+rec:.3f}")
    print(f"FY26 FCF if Q4 OCF grows 0/20/40%: {fmt(113.841+54.459*k-220 for k in (1,1.2,1.4))}")
    print(f"ANT basic pre/post shoe {N/BASIC:.3%}/{N/(BASIC+GREEN):.3%}, FD={FD:.9f}+{GREEN}")
    for x in [FD,FD+GREEN]:
        print(f"  FD shares={x:.9f}: {N/x:.3%} + {ROLL/x:.3%} = {(N+ROLL)/x:.3%}")
    print(f"ANT gross N/notes/both={fmt([N*ANT,ROLL*ANT,(N+ROLL)*ANT])} OpenAI proxy={OPEN/852:.2%} at 1250: {OPEN/852*1250:.2f}")
    print('Order: AWS/Ads/Retail+; FY26E sales='+fmt(RUN))
    for k in CASES:
        v=calc(k)
        print(f"[{k}] assets={fmt(v['assets'])} bridge={v['bridge']:.2f}")
        for y,(rev,op,nop) in enumerate(v['annual'],2027):
            print(f"  {y} sales={fmt(rev)} EBIT={fmt(op)} NOPAT={nop:.2f}")
        print(f"  PV parts={fmt(v['parts'])} first2={v['first']:.2f} FCFF={fmt(v['fc'])} PV5={v['pv']:.2f} PVtail={v['tv']:.2f}")
        print(f"  SOTP={v['sotp']:.2f} DCF={v['dcf']:.2f} mid={v['mid']:.2f} vs price={v['mid']/P-1:+.1%}")
    b=calc('base')
    low=calc('low')['mid']
    tiers=[5*int(x//5) for x in (b['mid']*.85,low*.85)]
    print(f"base per share parts/FCFF/bridge={fmt(x/SH for x in b['parts']+[b['first'],b['bridge']])}")
    e28=sum(b['annual'][1][1])
    implied=[sum(b['parts']),P*SH-b['bridge']-b['first'],b['pv']+b['tv']-b['first']]
    print('2028 EV/EBIT SOTP/price/DCF='+fmt(y*1.21/e28 for y in implied))
    print(f"DCF tail share of EV={b['tv']/(b['pv']+b['tv']):.2%} 2028 EBIT={e28:.2f}")
    print('EBIT sales shocks -20/-30/-50%='+fmt(EBIT-SALES*.25*x for x in (.2,.3,.5)))
    print(f"tiers={tiers} 60-70% low={fmt([.6*low,.7*low])}")
    for p in [P,*tiers]:
        print(f"  price={p:.2f} required 2031 FCFF={b['reverse'](p):.2f}")
    print(f"AWS exit EV/EBIT at price={22*(1+(P-b['sotp'])*SH/b['parts'][0]):.2f}")
    for r in (.09,.10,.11):
        print(f"DCF {r:.0%} g=2/3/4%: {fmt(calc('base',r,g/100)['dcf'] for g in (2,3,4))}")
    print(f"mid extra capex 50 each / AWS margin -5pp / AWS +41% twice / no stakes: {fmt([calc('base',extra=50)['mid'],calc('base',margin_delta=-.05)['mid'],calc('base',aws_growth=(.41,.41))['mid'],b['mid']-sum(b['assets'])/SH])}")
    assert isclose(b["reverse"](b["dcf"]), b["fc"][-1])
    if Path(__file__).with_name('AMZN-5Y.csv').is_file():
        history(tiers)
    else:
        print('AMZN-5Y.csv absent: price history skipped')

if __name__=='__main__':
    main()
